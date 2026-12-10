/*
 * main.c — KHÉPRI : écran pilote sur Waveshare ESP32-S3-Touch-AMOLED-1.75.
 *
 * Même ossature que bsr_screen (télécommande BSR, AMOLED 1,64") :
 *   PARTIE 1  écran AMOLED en QSPI (pilote esp_lcd_sh8601, compatible CO5300 avec ses commandes)
 *   PARTIE 2  LVGL 8.3 : tampons DMA, tâche LVGL protégée par mutex, tactile
 *   PARTIE 3  liaison ESP-NOW vers le maître, molette (accéléromètre), bouton PWR, simulation
 *   PARTIE 4  liaison automatique avec l'écran énergie : il reçoit la télémétrie relayée par le rond,
 *             et lui seul va sur le Wi-Fi ; il pousse au rond ses mises à jour par ESP-NOW
 *   FAÇADE    inverseur VOL / SOL (mode MAINT : tactile, options), alarme incendie, bouton moteur
 *             (consigne, appui), anneau de LED : trames 0x682 / 0x690 en entrée, 0x691 / 0x692 /
 *             0x6F0 en sortie (kp_frames.h), par l'UART du STM32 sur la carte BSR, par ESP-NOW sinon.
 */
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "board.h"
#include "driver/spi_master.h"
#include "esp_app_desc.h"
#include "esp_err.h"
#include "esp_event.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_sh8601.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "freertos/idf_additions.h"
#include "esp_heap_caps.h"
#include "i2c_bsp.h"
#include "kh_board.h"
#include "kh_facade.h"
#include "kh_haptic.h"
#include "kh_model.h"
#include "kh_panel.h"
#include "kh_wire.h"
#include "khepri_link.h"
#include "khepri_screen.h"
#include "kh_ota.h"
#include "kh_peer.h"
#include "knob.h"
#include "lvgl.h"
#include "nvs.h"
#include "nvs_flash.h"
#include "qmi8658.h"
#include "sdkconfig.h"

static const char *TAG = "khepri_main";

#define LCD_HOST SPI2_HOST
#define LVGL_BUF_LINES 36 /* 2 × 466 × 36 × 2 o ≈ 67 Ko de DMA interne */
#define LVGL_TICK_MS 2
#define LVGL_TASK_MAX_DELAY_MS 500
#define LVGL_TASK_MIN_DELAY_MS 1

/* ══════════════════════════════════════════════
 *  Commandes d'initialisation du CO5300 (BSP Waveshare 1.75)
 * ══════════════════════════════════════════════ */
static const sh8601_lcd_init_cmd_t lcd_init_cmds[] = {
    {0xFE, (uint8_t[]){0x20}, 1, 0},
    {0x19, (uint8_t[]){0x10}, 1, 0},
    {0x1C, (uint8_t[]){0xA0}, 1, 0},
    {0xFE, (uint8_t[]){0x00}, 1, 0},
    {0xC4, (uint8_t[]){0x80}, 1, 0},
    {0x3A, (uint8_t[]){0x55}, 1, 0},
    {0x35, (uint8_t[]){0x00}, 1, 0},
    {0x53, (uint8_t[]){0x20}, 1, 0},
    {0x51, (uint8_t[]){0xFF}, 1, 0},
    {0x63, (uint8_t[]){0xFF}, 1, 0},
    {0x2A, (uint8_t[]){0x00, 0x06, 0x01, 0xD7}, 4, 0},
    {0x2B, (uint8_t[]){0x00, 0x00, 0x01, 0xD1}, 4, 600},
    {0x11, NULL, 0, 600},
    {0x29, NULL, 0, 0},
};

static SemaphoreHandle_t s_model_mux;
static esp_lcd_panel_io_handle_t s_io;

static kh_model_t s_model;
static kh_local_t s_local;
static knob_t s_knob;

/* ══════════════════════════════════════════════
 *  LVGL (même schéma que la télécommande BSR)
 * ══════════════════════════════════════════════ */
/* LVGL n'est pas réentrant : une seule tâche, lvgl_task, l'appelle. Les autres tâches lui
 * déposent un instantané des données (s_snap_*) et les crans de molette / clics (s_in_*). */
static SemaphoreHandle_t s_snap_mux;
static kh_model_t s_snap_model;
static kh_local_t s_snap_local;
static volatile bool s_snap_new;
static portMUX_TYPE s_in_lock = portMUX_INITIALIZER_UNLOCKED;
static int s_in_pushes, s_in_clicks;
/* Consigne de régime réglée au roulis [%] ; le roulis n'agit que sur la page principale, hors alerte */
static float s_throttle;
static int64_t s_throttle_ms;
static volatile bool s_roll_enabled = true;
#define THROTTLE_MAX_PCT 100.0f /* consigne en % de la pleine puissance : jamais plus de 100 % */

/* Carte d'essai sans maître : MAINT tant que l'inverseur n'a jamais parlé (kh_panel_view) */
#ifdef CONFIG_KHEPRI_MODE_BENCH
#define MODE_BENCH true
#else
#define MODE_BENCH false
#endif
/* Tactile autorisé : seulement en MAINT. Mis à jour par la tâche LVGL à chaque tour. */
static volatile bool s_touch_ok = MODE_BENCH;
/* Instant de la dernière trame du bouton moteur : tant qu'il parle, il remplace l'accéléromètre */
static volatile int64_t s_knob_ms;
/* Instant du dernier lot reçu par l'UART du STM32 (carte BSR) */
static volatile int64_t s_wire_ms;

static bool notify_flush_ready(esp_lcd_panel_io_handle_t io, esp_lcd_panel_io_event_data_t *ed, void *ctx)
{
    lv_disp_flush_ready((lv_disp_drv_t *)ctx);
    return false;
}

static void lvgl_flush_cb(lv_disp_drv_t *drv, const lv_area_t *a, lv_color_t *map)
{
    esp_lcd_panel_handle_t panel = (esp_lcd_panel_handle_t)drv->user_data;
    esp_lcd_panel_draw_bitmap(panel, a->x1, a->y1, a->x2 + 1, a->y2 + 1, map);
}

/* Le CO5300 exige des zones de largeur et de hauteur paires */
static void lvgl_rounder_cb(lv_disp_drv_t *drv, lv_area_t *a)
{
    a->x1 = (a->x1 >> 1) << 1;
    a->y1 = (a->y1 >> 1) << 1;
    a->x2 = ((a->x2 >> 1) << 1) + 1;
    a->y2 = ((a->y2 >> 1) << 1) + 1;
}

static void lvgl_touch_cb(lv_indev_drv_t *drv, lv_indev_data_t *data)
{
    uint16_t x, y;
    /* en vol : plus de tactile, une poussière ou une goutte sur la dalle ne doit rien déclencher */
    if (!s_touch_ok) {
        data->state = LV_INDEV_STATE_RELEASED;
        return;
    }
    if (kh_touch_read(&x, &y)) {
        data->point.x = x;
        data->point.y = y;
        data->state = LV_INDEV_STATE_PRESSED;
    } else {
        data->state = LV_INDEV_STATE_RELEASED;
    }
}

static void lvgl_tick_cb(void *arg) { lv_tick_inc(LVGL_TICK_MS); }

/* Mesure de fluidité : temps de rendu moyen, images par seconde, journalisés toutes les 10 s */
static void lvgl_monitor_cb(lv_disp_drv_t *drv, uint32_t time_ms, uint32_t px)
{
    static uint32_t n, sum_ms, max_ms, sum_px;
    static int64_t t0;
    n++, sum_ms += time_ms, sum_px += px;
    if (time_ms > max_ms) max_ms = time_ms;
    int64_t t = esp_timer_get_time() / 1000;
    if (!t0) t0 = t;
    if (t - t0 >= 10000) {
        ESP_LOGI(TAG, "affichage : %lu images/s, rendu moyen %lu ms (max %lu), %lu px/image",
                 (unsigned long)(n * 1000 / (t - t0)), (unsigned long)(sum_ms / n), (unsigned long)max_ms,
                 (unsigned long)(sum_px / n));
        n = sum_ms = max_ms = sum_px = 0;
        t0 = t;
    }
}

static void lvgl_task(void *arg)
{
    static kh_model_t model;
    static kh_local_t local;
    static bool have;
    int64_t last = 0;
    for (;;) {
        portENTER_CRITICAL(&s_in_lock);
        int pushes = s_in_pushes, clicks = s_in_clicks;
        s_in_pushes = s_in_clicks = 0;
        portEXIT_CRITICAL(&s_in_lock);
        if (pushes) kh_screen_push();
        if (clicks) kh_screen_button();
        s_roll_enabled = kh_screen_page() == KH_PAGE_MOTORS && !kh_screen_alarm_visible();

        /* consigne : directement depuis la tâche des gestes, à chaque tour (repère sans retard) */
        portENTER_CRITICAL(&s_in_lock);
        float thr = s_throttle;
        int64_t thr_ms = s_throttle_ms;
        portEXIT_CRITICAL(&s_in_lock);
        kh_screen_set_throttle(thr, thr_ms);

        /* données : dès qu'un nouvel instantané arrive (20 Hz), sinon toutes les 250 ms pour
         * faire vieillir l'affichage (« --- ») si plus rien n'arrive */
        int64_t t = esp_timer_get_time() / 1000;
        bool fresh = false;
        if (s_snap_new && xSemaphoreTake(s_snap_mux, 0) == pdTRUE) { /* jamais bloquant */
            if (s_snap_new) {
                model = s_snap_model;
                local = s_snap_local;
                s_snap_new = false;
                have = fresh = true;
            }
            xSemaphoreGive(s_snap_mux);
        }
        if (have && (fresh || t - last >= 250)) {
            last = t;
            kh_screen_update(&model, &local, t);
        }
        if (have) { /* le mode peut changer (ou la trame vieillir) entre deux instantanés */
            kh_panel_view_t pv;
            kh_panel_view(&model, t, MODE_BENCH, &pv);
            s_touch_ok = kh_touch_allowed(&pv);
        }

        uint32_t delay = lv_timer_handler();
        if (delay > 10) delay = 10; /* revenir souvent : gestes et données sans attente */
        if (delay < LVGL_TASK_MIN_DELAY_MS) delay = LVGL_TASK_MIN_DELAY_MS;
        vTaskDelay(pdMS_TO_TICKS(delay));
    }
}

/* Luminosité : commande 0x51 du contrôleur AMOLED (pas de rétroéclairage PWM) */
static void set_brightness(int pct)
{
    if (pct < 5) pct = 5;
    if (pct > 100) pct = 100;
    uint8_t v = (uint8_t)(pct * 255 / 100);
    esp_lcd_panel_io_tx_param(s_io, (0x02 << 24) | (0x51 << 8), &v, 1);
    s_local.brightness_pct = pct;
}

/* ══════════════════════════════════════════════
 *  Diagnostic : cause du dernier redémarrage, compteur de redémarrages anormaux
 * ══════════════════════════════════════════════ */
static const char *reset_name(esp_reset_reason_t r)
{
    switch (r) {
    case ESP_RST_POWERON: return "mise sous tension";
    case ESP_RST_SW: return "logiciel";
    case ESP_RST_PANIC: return "PLANTAGE";
    case ESP_RST_INT_WDT: return "CHIEN DE GARDE INT";
    case ESP_RST_TASK_WDT: return "CHIEN DE GARDE TACHE";
    case ESP_RST_WDT: return "CHIEN DE GARDE";
    case ESP_RST_BROWNOUT: return "BAISSE DE TENSION";
    case ESP_RST_DEEPSLEEP: return "réveil";
    case ESP_RST_USB: return "USB";
    case ESP_RST_EXT: return "bouton reset";
    default: return "autre";
    }
}

static void boot_diag(void)
{
    esp_reset_reason_t r = esp_reset_reason();
    bool bad = r == ESP_RST_PANIC || r == ESP_RST_INT_WDT || r == ESP_RST_TASK_WDT || r == ESP_RST_WDT ||
               r == ESP_RST_BROWNOUT;
    uint32_t n = 0;
    nvs_handle_t h;
    if (nvs_open("khepri", NVS_READWRITE, &h) == ESP_OK) {
        nvs_get_u32(h, "bad_boots", &n);
        if (bad) {
            n++;
            nvs_set_u32(h, "bad_boots", n);
            nvs_commit(h);
        }
        nvs_close(h);
    }
    /* affiché seulement s'il y a quelque chose à signaler */
    if (bad || n) snprintf(s_local.reset_text, sizeof s_local.reset_text, "%s · %lu anomalie(s)", reset_name(r), (unsigned long)n);
    if (bad) ESP_LOGE(TAG, "redémarrage anormal : %s (%lu au total)", reset_name(r), (unsigned long)n);
    else ESP_LOGI(TAG, "démarrage : %s", reset_name(r));
}

/* ══════════════════════════════════════════════
 *  Réglages persistants
 * ══════════════════════════════════════════════ */
static void settings_save(void)
{
    nvs_handle_t h;
    if (nvs_open("khepri", NVS_READWRITE, &h) != ESP_OK) return;
    nvs_set_u8(h, "demo", s_local.demo);
    nvs_set_u8(h, "lum", (uint8_t)s_local.brightness_pct);
    nvs_commit(h);
    nvs_close(h);
}

static void settings_load(void)
{
    s_local.demo = CONFIG_KHEPRI_DEMO_DEFAULT;
    s_local.brightness_pct = 100;
    nvs_handle_t h;
    if (nvs_open("khepri", NVS_READONLY, &h) != ESP_OK) return;
    uint8_t v;
    if (nvs_get_u8(h, "demo", &v) == ESP_OK) s_local.demo = v;
    if (nvs_get_u8(h, "lum", &v) == ESP_OK) s_local.brightness_pct = v;
    nvs_close(h);
}

/* ══════════════════════════════════════════════
 *  Rappels écran → radio (appelés dans la tâche LVGL, verrou déjà pris)
 * ══════════════════════════════════════════════ */
static int64_t now_ms(void) { return esp_timer_get_time() / 1000; }

/* Liaison filaire avec le STM32 de la façade (carte BSR) : lots KH encadrés par kh_wire */
static bool wire_live(void)
{
#ifdef CONFIG_KHEPRI_BOARD_BSR
    return s_wire_ms && now_ms() - s_wire_ms < 3000;
#else
    return false;
#endif
}

static void wire_send(const khn_frame_t *f, int n)
{
#ifdef CONFIG_KHEPRI_BOARD_BSR
    static uint16_t seq;
    uint8_t buf[KH_WIRE_MAX];
    const size_t len = kh_wire_encode_frames(buf, sizeof buf, seq++, 0, f, (size_t)n);
    if (len) kh_facade_uart_write(buf, len);
#else
    (void)f;
    (void)n;
#endif
}

/* Commande vers le maître : par le STM32 s'il répond, sinon par ESP-NOW (essais) */
static bool send_cmd(uint8_t code, uint32_t arg)
{
    if (wire_live()) {
        khn_frame_t f = {.id = KP_ID_CMD, .dlc = 8};
        kp_cmd_pack(f.data, khn_cmd(code, arg));
        wire_send(&f, 1);
        return true;
    }
    return khepri_link_send_cmd(code, arg);
}

static void ui_on_bind(bool bind) { khepri_link_bind(bind); }

static void ui_on_mark(void)
{
    static uint16_t n;
    bool ok = send_cmd(KHN_CMD_MARK, ++n);
    ESP_LOGI(TAG, "REPÈRE %u %s", n, ok ? "envoyé" : "non envoyé (pas de maître)");
}

static void ui_on_demo(bool en)
{
    xSemaphoreTake(s_model_mux, portMAX_DELAY);
    s_local.demo = en;
    kh_model_init(&s_model);
    s_model.odrv_node[0] = CONFIG_KHEPRI_ODRV_NODE_M0;
    s_model.odrv_node[1] = CONFIG_KHEPRI_ODRV_NODE_M1;
    xSemaphoreGive(s_model_mux);
    settings_save();
}

static void ui_on_ack(void)
{
    xSemaphoreTake(s_model_mux, portMAX_DELAY);
    uint8_t node = s_model.alarm_node;
    bool was = s_model.alarm_pending;
    kh_model_ack_alarm(&s_model, now_ms());
    xSemaphoreGive(s_model_mux);
    if (was && !s_local.demo) send_cmd(KHN_CMD_ACK_ALARM, node);
}

/* Incendie : l'état est tenu par le maître (ou par la simulation) ; l'écran ne fait que demander */
static void ui_on_fire_ack(void)
{
    if (s_local.demo) {
        xSemaphoreTake(s_model_mux, portMAX_DELAY);
        kh_demo_fire_ack();
        xSemaphoreGive(s_model_mux);
    } else {
        send_cmd(KHN_CMD_ACK_FIRE, 0);
    }
}

static void ui_on_fire_reset(void)
{
    if (s_local.demo) {
        xSemaphoreTake(s_model_mux, portMAX_DELAY);
        kh_demo_fire_reset();
        xSemaphoreGive(s_model_mux);
    } else {
        send_cmd(KHN_CMD_FIRE_RESET, 0); /* le maître ne l'accepte qu'en SOL */
    }
}

/* Mise à jour autorisée : en MAINT (au sol), moteurs arrêtés (ou régime inconnu), aucune alerte en cours.
 * Renvoie KHP_REFUSE_NONE si oui, sinon la raison. */
static uint8_t ota_refusal(void)
{
    uint8_t r = KHP_REFUSE_NONE;
    int64_t t = now_ms();
    kh_panel_view_t v;
    xSemaphoreTake(s_model_mux, portMAX_DELAY);
    kh_panel_view(&s_model, t, MODE_BENCH, &v);
    for (int k = 0; k < 2; k++)
        if (!s_local.demo && kh_fresh(s_model.t_motor[k], t, KH_STALE_MS) && fabsf(s_model.rpm[k]) > 30.0f) r = KHP_REFUSE_MOTORS;
    if (!kh_update_allowed(&v)) r = KHP_REFUSE_MODE;
    if (s_model.alarm_pending || v.fire == KP_FIRE_ALARM || v.fire == KP_FIRE_ACK || kh_therm_locked(&v)) r = KHP_REFUSE_ALARM;
    xSemaphoreGive(s_model_mux);
    return r;
}

/* Mise à jour proposée par l'écran énergie : acceptée moteurs arrêtés, sans alerte, autre version */
static volatile bool s_upd_rx;
static volatile int s_upd_pct;

static void on_upd_progress(int pct, bool done, bool failed)
{
    s_upd_rx = !failed;
    s_upd_pct = pct;
}

static uint8_t on_offer(const khp_offer_t *o)
{
    if (!strcmp(o->ver, s_local.fw)) return KHP_REFUSE_SAME;
    const uint8_t refusal = ota_refusal();
    if (refusal != KHP_REFUSE_NONE) return refusal;
    ESP_LOGW(TAG, "l'écran énergie propose la version %s (%lu o) : acceptée", o->ver, (unsigned long)o->size);
    kh_ota_rx_accept(on_upd_progress);
    return KHP_REFUSE_NONE;
}

static void ui_on_brightness(int pct)
{
    set_brightness(pct);
    settings_save();
}

/* ══════════════════════════════════════════════
 *  Radio → modèle
 * ══════════════════════════════════════════════ */
/* Bouton moteur (trame 0x690, 50 Hz) : sa position EST la consigne de régime, son appui = bouton PWR.
 * Appelé dès la réception, pour ne perdre aucun appui bref. Il prime sur l'accéléromètre tant qu'il parle. */
static void facade_rx(const khn_frame_t *f, int n)
{
    static bool prev_pressed;
    for (int i = 0; i < n; i++) {
        if (f[i].id != KP_ID_KNOB || f[i].dlc < 8) continue;
        kp_knob_t k;
        kp_knob_unpack(f[i].data, &k);
        const bool pressed = k.flags & KP_KF_PRESSED;
        float pct = (float)k.value_pm / 10.0f;
        if (pct > THROTTLE_MAX_PCT) pct = THROTTLE_MAX_PCT;
        const int64_t t = now_ms();
        portENTER_CRITICAL(&s_in_lock);
        s_knob_ms = t;
        if (pressed && !prev_pressed) s_in_pushes++;
        if (fabsf(pct - s_throttle) > 0.05f) {
            s_throttle = pct;
            s_throttle_ms = t;
        }
        portEXIT_CRITICAL(&s_in_lock);
        prev_pressed = pressed;
    }
}

static void on_rx(const khn_hdr_t *h, const khn_frame_t *f, int n, int8_t rssi)
{
    facade_rx(f, n);
    if (s_local.demo) return; /* la simulation locale a la main */
    xSemaphoreTake(s_model_mux, portMAX_DELAY);
    kh_model_apply_packet(&s_model, h, f, n, rssi, now_ms());
    xSemaphoreGive(s_model_mux);
    if (!s_upd_rx) kh_peer_send_frames(f, n, h->flags); /* relayée telle quelle à l'écran énergie */
}

/* ══════════════════════════════════════════════
 *  Façade : anneau de LED et crans du bouton (sorties de l'écran rond)
 * ══════════════════════════════════════════════ */
/* L'écran décide de ce qui doit s'afficher et se ressentir ; le STM32 de la façade dessine l'anneau
 * (kh_ring : alarmes et voyant moteur, rien d'autre) et applique les crans (kh_haptic). Anneau 10 Hz ; profil des crans à chaque changement et 2 Hz.
 * En MAINT le bouton est verrouillé (consigne forcée à zéro côté STM32) : on ne règle pas le régime au sol. Il l'est
 * aussi pendant toute la procédure thermique (incendie, surchauffe) : la puissance est ramenée à 0 d'office. */
static void facade_tx(const kh_model_t *snap, int64_t t, float thr)
{
    static int64_t last_ring, last_cfg;
    static kp_knob_cfg_t last_kc;
    static kh_motled_t motled; /* hystérésis du voyant moteur : LED verte en marche, rouge à la puissance maximale */
    kh_pscale_t sc;
    kh_pscale_init(&sc, s_local.thrust_ref_w, s_local.thrust_max_w);
    kh_panel_view_t v;
    kh_panel_view(snap, t, MODE_BENCH, &v);
    const kh_energy_cfg_t cfg = {.batt_wh = s_local.batt_wh, .pv_peak_w = s_local.pv_peak_w, .level_w = s_local.level_w};
    kh_energy_t e;
    kh_energy(snap, t, &cfg, &e);
    float w = 0;
    const bool ok = kh_power_total(snap, t, &w);
    const float power_pm = ok ? kh_pscale_pm(&sc, w) : 0.0f; /* ‰ de la pleine puissance, jamais plus de 1000 */
    kh_alerts_t a;
    kh_alerts(snap, &v, &e, s_local.bound && !s_local.demo, t, &a);

    khn_frame_t f[2];
    int n = 0;
    if (t - last_ring >= 100) {
        last_ring = t;
        kp_ring_t r;
        kh_facade_ring(&a, &v, thr, power_pm, (uint8_t)(s_local.brightness_pct * 255 / 100), &r);
        kh_facade_motled(&motled, &v, power_pm, &r);
        f[n] = (khn_frame_t){.id = KP_ID_RING, .dlc = 8};
        kp_ring_pack(f[n].data, &r);
        n++;
    }
    kp_knob_cfg_t kc;
    kh_haptic_profile(&e, &cfg, &sc, CONFIG_KHEPRI_KNOB_STRENGTH, &kc);
    if (v.maint || kh_therm_locked(&v)) kc.profile = KP_KNOB_LOCKED; /* procédure thermique : la puissance repart à 0 toute seule */
    if (memcmp(&kc, &last_kc, sizeof kc) != 0 || t - last_cfg >= 500) {
        last_kc = kc;
        last_cfg = t;
        f[n] = (khn_frame_t){.id = KP_ID_KNOB_CFG, .dlc = 8};
        kp_knob_cfg_pack(f[n].data, &kc);
        n++;
    }
    if (n) wire_send(f, n);
}

#ifdef CONFIG_KHEPRI_BOARD_BSR
/* Réception de l'UART du STM32 : lots KH (télémétrie relayée du maître, trames 0x682 / 0x690) */
static void on_wire_pkt(const uint8_t *p, size_t len, void *ctx)
{
    (void)ctx;
    khn_hdr_t h;
    khn_frame_t f[KHN_MAX_FRAMES];
    const int n = khn_unpack(p, len, &h, f, KHN_MAX_FRAMES);
    if (n < 0) return;
    s_wire_ms = now_ms();
    facade_rx(f, n);
    if (s_local.demo) return;
    xSemaphoreTake(s_model_mux, portMAX_DELAY);
    kh_model_apply_packet(&s_model, &h, f, n, 0, now_ms()); /* rssi 0 = liaison filaire */
    xSemaphoreGive(s_model_mux);
    if (!s_upd_rx) kh_peer_send_frames(f, n, h.flags); /* l'écran énergie n'a pas encore d'UART : le rond lui relaie, comme en ESP-NOW */
}

static void wire_task(void *arg)
{
    static kh_wire_dec_t dec;
    uint8_t buf[128];
    kh_wire_init(&dec);
    for (;;) {
        const int n = kh_facade_uart_read(buf, sizeof buf, 20);
        if (n > 0) kh_wire_feed(&dec, buf, (size_t)n, on_wire_pkt, NULL);
        else if (n < 0) vTaskDelay(pdMS_TO_TICKS(100));
    }
}
#endif

/* ══════════════════════════════════════════════
 *  Tâches
 * ══════════════════════════════════════════════ */
/* 20 Hz : simulation éventuelle, puis instantané pour l'écran */
static void ui_task(void *arg)
{
    TickType_t last = xTaskGetTickCount();
    uint16_t seq = 0;
    for (;;) {
        vTaskDelayUntil(&last, pdMS_TO_TICKS(50)); /* 20 Hz : la jauge suit la puissance sans à-coups */
        int64_t t = now_ms();
        kh_model_t snap;
        xSemaphoreTake(s_model_mux, portMAX_DELAY);
        if (s_local.demo) {
            khn_frame_t fr[KHN_MAX_FRAMES];
            int n = kh_demo_frames(t, fr, KHN_MAX_FRAMES);
            khn_hdr_t h = {.version = KHN_VERSION, .type = KHN_T_CAN_BATCH, .seq = seq++, .count = (uint8_t)n,
                           .flags = KHN_HF_DEMO};
            kh_model_apply_packet(&s_model, &h, fr, n, -40, t);
            /* l'écran énergie affiche la même simulation (10 Hz) */
            if ((seq & 1) && !s_upd_rx) kh_peer_send_frames(fr, n, KHN_HF_DEMO);
        }
        snap = s_model;
        xSemaphoreGive(s_model_mux);

        /* procédure thermique : la consigne retombe à 0 d'office (le maître tient déjà la puissance à 0) */
        {
            kh_panel_view_t pv;
            kh_panel_view(&snap, t, MODE_BENCH, &pv);
            if (kh_therm_locked(&pv)) {
                portENTER_CRITICAL(&s_in_lock);
                s_throttle = 0;
                portEXIT_CRITICAL(&s_in_lock);
            }
        }

        /* consigne de régime : vers la simulation, et vers le maître (10 Hz au plus, et à chaque changement) */
        portENTER_CRITICAL(&s_in_lock);
        float thr = s_throttle;
        portEXIT_CRITICAL(&s_in_lock);
        kh_demo_set_throttle(thr);
        static uint32_t sent_pm = UINT32_MAX;
        static int64_t sent_t;
        uint32_t pm = (uint32_t)lroundf(thr * 10.0f);
        if (pm != sent_pm && t - sent_t >= 100 && s_local.bound && !s_local.demo) {
            if (khepri_link_send_cmd(KHN_CMD_THROTTLE, pm)) sent_pm = pm;
            sent_t = t;
        }

        facade_tx(&snap, t, thr);

        s_local.bound = khepri_link_bound();
        s_local.binding = khepri_link_binding();
        /* sans maître (ou en simulation), le rond peut suivre l'écran énergie sur le canal de son Wi-Fi */
        kh_peer_allow_hunt((s_local.demo || !s_local.bound) && !s_local.binding && !s_upd_rx);
        kh_peer_set_hello(s_local.demo ? KHP_F_DEMO : 0, KHP_UPD_NONE, 0, "", "");
        kh_peer_get(&s_local.peer);
        s_local.upd_rx = s_upd_rx;
        s_local.upd_rx_pct = s_upd_pct;
        khepri_link_master_mac(s_local.master_mac);
        /* instantané pour la tâche d'affichage (aucun appel LVGL ici) */
        xSemaphoreTake(s_snap_mux, portMAX_DELAY);
        s_snap_model = snap;
        s_snap_local = s_local;
        s_snap_new = true;
        xSemaphoreGive(s_snap_mux);
    }
}

/* 100 Hz : gestes à l'accéléromètre (poussée → page, roulis → régime) et bouton PWR */
static void input_task(void *arg)
{
    knob_cfg_t kc = {.push_mg = CONFIG_KHEPRI_PUSH_MG,
                     .push_dead_ms = 600,
                     .roll_dead_deg = CONFIG_KHEPRI_ROLL_DEAD_DEG,
                     .roll_full_deg = CONFIG_KHEPRI_ROLL_FULL_DEG,
                     .rate_max_pct_s = CONFIG_KHEPRI_ROLL_RATE_PCT_S,
#ifdef CONFIG_KHEPRI_ROLL_INVERT
                     .invert_roll = true,
#endif
#ifdef CONFIG_KHEPRI_PUSH_INVERT
                     .invert_push = true,
#endif
    };
    knob_init(&s_knob, &kc);
#ifdef CONFIG_KHEPRI_BOARD_BSR
    bool imu = false; /* pas d'accéléromètre sur la carte BSR : la consigne viendra du bouton haptique */
#else
    bool imu = qmi8658_init();
    if (!imu) ESP_LOGW(TAG, "QMI8658 absent : pas de gestes");
#endif
    bool btn_prev = false, long_done = false;
    int64_t btn_down = 0, clicks_t0 = 0, fire_test_until = 0;
    int clicks_n = 0;
    TickType_t last = xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&last, pdMS_TO_TICKS(10));
        const int64_t tnow = now_ms();
        knob_evt_t e = {0};
        qmi8658_accel_t a;
        /* le bouton moteur de la façade, quand il parle, remplace les gestes à l'accéléromètre */
        const bool knob_live = s_knob_ms && tnow - s_knob_ms < KH_KNOB_STALE_MS;
        if (imu && !knob_live && qmi8658_read_accel(&a)) knob_update(&s_knob, a.ax, a.ay, a.az, 10, &e);
        bool btn = kh_pwr_pressed();
        bool click = btn && !btn_prev;
        btn_prev = btn;

        /* Simulation, sans inverseur ni capteur : PWR maintenu 1,5 s = inverseur VOL ↔ SOL ;
         * trois appuis en moins de 1,5 s = surchauffe de la batterie simulée (70 °C pendant 12 s : toute la procédure
         * puis COOLING) ; trois appuis encore pendant la procédure = elle continue à monter (THERMAL RUNAWAY) */
        if (click) {
            btn_down = tnow;
            long_done = false;
            if (tnow - clicks_t0 > 1500) {
                clicks_t0 = tnow;
                clicks_n = 0;
            }
            clicks_n++;
        }
        if (s_local.demo) {
            if (btn && !long_done && tnow - btn_down >= 1500) {
                long_done = true;
                clicks_n = 0;
                xSemaphoreTake(s_model_mux, portMAX_DELAY);
                uint8_t sw = kh_demo_switches();
                sw = (sw & KP_SW_SOL) ? (uint8_t)((sw & ~KP_SW_SOL) | KP_SW_VOL) : (uint8_t)((sw & ~KP_SW_VOL) | KP_SW_SOL);
                kh_demo_set_switches(sw);
                xSemaphoreGive(s_model_mux);
                ESP_LOGI(TAG, "simulation : inverseur sur %s", (sw & KP_SW_SOL) ? KH_MODE_NAME : "VOL");
            }
            if (clicks_n >= 3) {
                clicks_n = 0;
                xSemaphoreTake(s_model_mux, portMAX_DELAY);
                const uint8_t ph = kh_demo_therm_phase();
                if (ph >= KP_THP_CUT && ph != KP_THP_RUNAWAY) {
                    kh_demo_set_temp(KP_TH_BATT, 110.0f);
                    fire_test_until = tnow + 20000;
                    ESP_LOGW(TAG, "simulation : emballement thermique");
                } else {
                    kh_demo_set_temp(KP_TH_BATT, 70.0f);
                    fire_test_until = tnow + 12000;
                    ESP_LOGW(TAG, "simulation : surchauffe de la batterie");
                }
                xSemaphoreGive(s_model_mux);
            }
        }
        if (fire_test_until && tnow >= fire_test_until) {
            fire_test_until = 0;
            xSemaphoreTake(s_model_mux, portMAX_DELAY);
            kh_demo_set_temp(KP_TH_BATT, NAN);
            xSemaphoreGive(s_model_mux);
        }

        float d = s_roll_enabled ? e.dthrottle_pct : 0;
        if (e.push || click || d != 0) {
            portENTER_CRITICAL(&s_in_lock);
            s_in_pushes += e.push;
            s_in_clicks += click;
            if (d != 0) {
                float v = s_throttle + d;
                s_throttle = v < 0 ? 0 : v > THROTTLE_MAX_PCT ? THROTTLE_MAX_PCT : v;
                s_throttle_ms = esp_timer_get_time() / 1000;
            }
            portEXIT_CRITICAL(&s_in_lock);
        }
    }
}

/* 1 Hz : appairage, battement de cœur vers le maître (peut bloquer quelques ms) */
static void link_task(void *arg)
{
    int t = 0;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(1000));
        khepri_link_tick();
        if (wire_live()) {
            static uint16_t hb;
            send_cmd(KHN_CMD_HEARTBEAT, ++hb); /* l'écran est vivant (par le STM32) */
        }
        kh_ota_rx_tick();
        if (++t == 20) kh_ota_mark_valid(); /* 20 s sans plantage : la nouvelle version est gardée */
    }
}

/* Création de tâche vérifiée : un échec (mémoire) ne doit plus passer inaperçu.
 * Les tâches qui n'écrivent jamais en flash peuvent avoir leur pile en PSRAM. */
static void start_task(TaskFunction_t fn, const char *name, uint32_t stack, UBaseType_t prio, BaseType_t core,
                       bool psram_stack)
{
    BaseType_t ok;
    if (psram_stack)
        ok = xTaskCreatePinnedToCoreWithCaps(fn, name, stack, NULL, prio, NULL, core, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    else
        ok = xTaskCreatePinnedToCore(fn, name, stack, NULL, prio, NULL, core);
    if (ok != pdPASS) {
        ESP_LOGE(TAG, "IMPOSSIBLE de créer la tâche %s (%lu o) : mémoire insuffisante", name, (unsigned long)stack);
        abort(); /* redémarrage visible (compteur d'anomalies) plutôt qu'un écran figé */
    }
}

/* ══════════════════════════════════════════════
 *  APP_MAIN
 * ══════════════════════════════════════════════ */
void app_main(void)
{
    static lv_disp_draw_buf_t disp_buf;
    static lv_disp_drv_t disp_drv;

    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    settings_load();
    boot_diag();

    /* ── PARTIE 1 : écran AMOLED CO5300 en QSPI ── */
    ESP_LOGI(TAG, "Bus QSPI de l'écran");
    const spi_bus_config_t buscfg = SH8601_PANEL_BUS_QSPI_CONFIG(PIN_LCD_PCLK, PIN_LCD_D0, PIN_LCD_D1, PIN_LCD_D2, PIN_LCD_D3);
    ESP_ERROR_CHECK(spi_bus_initialize(LCD_HOST, &buscfg, SPI_DMA_CH_AUTO));
    esp_lcd_panel_io_spi_config_t io_config = SH8601_PANEL_IO_QSPI_CONFIG(PIN_LCD_CS, notify_flush_ready, &disp_drv);
    io_config.pclk_hz = 40 * 1000 * 1000; /* 40 MHz comme le BSP Waveshare */
    sh8601_vendor_config_t vendor_config = {
        .init_cmds = lcd_init_cmds,
        .init_cmds_size = sizeof(lcd_init_cmds) / sizeof(lcd_init_cmds[0]),
        .flags = {.use_qspi_interface = 1},
    };
    ESP_ERROR_CHECK(esp_lcd_new_panel_io_spi((esp_lcd_spi_bus_handle_t)LCD_HOST, &io_config, &s_io));
    esp_lcd_panel_handle_t panel = NULL;
    const esp_lcd_panel_dev_config_t panel_config = {
        .reset_gpio_num = PIN_LCD_RST,
        .rgb_ele_order = LCD_RGB_ELEMENT_ORDER_RGB,
        .bits_per_pixel = 16,
        .vendor_config = &vendor_config,
    };
    ESP_ERROR_CHECK(esp_lcd_new_panel_sh8601(s_io, &panel_config, &panel));
    ESP_ERROR_CHECK(esp_lcd_panel_set_gap(panel, LCD_X_GAP, 0));
    ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_disp_on_off(panel, true));

    /* I2C commun + périphériques */
    I2C_master_Init();
    kh_touch_init();
    kh_expander_init();
    kh_facade_uart_init(); /* carte BSR : UART1 vers la façade ; sans effet sur la Waveshare */

    /* ── PARTIE 2 : LVGL ── */
    lv_init();
    const size_t buf_px = LCD_W * LVGL_BUF_LINES;
    lv_color_t *buf1 = heap_caps_malloc(buf_px * sizeof(lv_color_t), MALLOC_CAP_DMA);
    lv_color_t *buf2 = heap_caps_malloc(buf_px * sizeof(lv_color_t), MALLOC_CAP_DMA);
    assert(buf1 && buf2);
    lv_disp_draw_buf_init(&disp_buf, buf1, buf2, buf_px);
    lv_disp_drv_init(&disp_drv);
    disp_drv.hor_res = LCD_W;
    disp_drv.ver_res = LCD_H;
    disp_drv.flush_cb = lvgl_flush_cb;
    disp_drv.rounder_cb = lvgl_rounder_cb;
    disp_drv.monitor_cb = lvgl_monitor_cb;
    disp_drv.draw_buf = &disp_buf;
    disp_drv.user_data = panel;
    lv_disp_t *disp = lv_disp_drv_register(&disp_drv);

    const esp_timer_create_args_t tick_args = {.callback = lvgl_tick_cb, .name = "lvgl_tick"};
    esp_timer_handle_t tick;
    ESP_ERROR_CHECK(esp_timer_create(&tick_args, &tick));
    ESP_ERROR_CHECK(esp_timer_start_periodic(tick, LVGL_TICK_MS * 1000));

    static lv_indev_drv_t indev_drv;
    lv_indev_drv_init(&indev_drv);
    indev_drv.type = LV_INDEV_TYPE_POINTER;
    indev_drv.disp = disp;
    indev_drv.read_cb = lvgl_touch_cb;
    lv_indev_drv_register(&indev_drv);

    s_snap_mux = xSemaphoreCreateMutex();
    s_model_mux = xSemaphoreCreateMutex();
    kh_model_init(&s_model);
    s_model.odrv_node[0] = CONFIG_KHEPRI_ODRV_NODE_M0;
    s_model.odrv_node[1] = CONFIG_KHEPRI_ODRV_NODE_M1;

    const kh_screen_cb_t cb = {.on_bind = ui_on_bind,
                               .on_mark = ui_on_mark,
                               .on_demo = ui_on_demo,
                               .on_ack = ui_on_ack,
                               .on_brightness = ui_on_brightness,
                               .on_fire_ack = ui_on_fire_ack,
                               .on_fire_reset = ui_on_fire_reset};
    kh_screen_init(&cb);
    set_brightness(s_local.brightness_pct);
    start_task(lvgl_task, "lvgl", 12 * 1024, 5, 1, false); /* NVS (réglages) : pile interne */

    /* ── PARTIE 3 : radio, entrées, rafraîchissement ── */
    s_local.bench = MODE_BENCH;
    s_local.espnow_channel = CONFIG_KHEPRI_ESPNOW_CHANNEL;
    s_local.thrust_ref_w = CONFIG_KHEPRI_THRUST_REF_W;
    s_local.thrust_max_w = CONFIG_KHEPRI_THRUST_MAX_W;
    s_local.batt_wh = CONFIG_KHEPRI_BATT_WH;
    s_local.pv_peak_w = CONFIG_KHEPRI_PV_PEAK_W;
    s_local.level_w = CONFIG_KHEPRI_LEVEL_POWER_W;
    khepri_link_init(on_rx);
    /* ── PARTIE 4 : écran énergie (pas de Wi-Fi ici : il passe par l'écran énergie) ── */
    strlcpy(s_local.fw, esp_app_get_description()->version, sizeof s_local.fw);
    kh_peer_on_offer(on_offer);
    kh_peer_init(KHP_ROLE_ROND, NULL);
    start_task(ui_task, "ui", 12 * 1024, 4, tskNO_AFFINITY, true);
    start_task(input_task, "input", 8 * 1024, 4, tskNO_AFFINITY, true);
    start_task(link_task, "link", 6 * 1024, 2, tskNO_AFFINITY, false); /* écrit l'otadata : pile interne */
#ifdef CONFIG_KHEPRI_BOARD_BSR
    start_task(wire_task, "wire", 4 * 1024, 5, tskNO_AFFINITY, true);
#endif

    ESP_LOGI(TAG, "mémoire libre : interne %u o (plus grand bloc %u o), PSRAM %u o",
             (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL),
             (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL),
             (unsigned)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));

    ESP_LOGI(TAG, "=== KHÉPRI écran pilote prêt (simulation %s) ===", s_local.demo ? "ACTIVE" : "inactive");
}
