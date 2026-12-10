/*
 * web_rond.c — l'écran rond 1,75" dans le navigateur.
 *
 * khepri_screen.c, kh_model.c (modèle et simulation) et LVGL sont compilés tels quels ; ce fichier
 * reprend main.c de ecran_rond_1.75 sans le matériel :
 *   - lvgl_task, ui_task (20 Hz) et input_task sont appelées à tour de rôle par step(), au rythme
 *     de l'horloge de la page (pas de FreeRTOS, donc pas de verrous) ;
 *   - la dalle et le tactile : web_lv.c ;
 *   - les gestes (accéléromètre) : la page appelle knob() quand on tourne la bague du bouton,
 *     push() pour un appui (le « petit coup » d'aujourd'hui), button() pour le bouton PWR ;
 *   - la radio : aucun maître n'est joignable. La télémétrie relayée à l'écran énergie (10 Hz)
 *     est déposée dans une file que la page vide (relay_*), et la page indique quel écran énergie
 *     est « entendu » (set_peer).
 * Réglages : valeurs par défaut du Kconfig (simulation active au démarrage, comme sur la carte).
 *
 * Façade (révision r20 de l'instrument) : l'inverseur ARRÊT/SOL/VOL, la coupure propulsion et le détecteur
 * d'incendie sont simulés par kh_model.c ; la page les pilote avec sw(), fire_input(), fire_ack() et
 * fire_reset(). Aucune alarme ne part toute seule : incendie, surchauffe (therm_temp) et vibrations (vib_level)
 * sont déclenchés par la page, par un bouton. L'anneau de 16 LED (kh_ring) et les crans du bouton moteur (kh_haptic) sont calculés ici
 * avec le code de la carte : ring_ptr() donne 16 × RGB, knob_force(pm) et knob_label(pm) le ressenti du
 * bouton à la position pm (‰). En SOL (MAINT) le bouton est verrouillé, comme sur la carte.
 * Au démarrage : VOL, propulsion en marche (fond noir, pas de tactile).
 */
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "kh_facade.h"
#include "kh_haptic.h"
#include "kh_model.h"
#include "kh_panel.h"
#include "kh_ring.h"
#include "khepri_espnow.h"
#include "khepri_screen.h"
#include "web_lv.h"

#ifndef KH_FW
#define KH_FW "?"
#endif
#define THROTTLE_MAX_PCT 100.0f  /* comme main.c : jamais plus de 100 % de la pleine puissance */
#define BIND_WINDOW_MS 15000     /* comme khepri_link.c */
#define RELAY_MAX 4

static kh_model_t s_model;
static kh_local_t s_local;
static kh_peer_status_t s_peer;
static int64_t s_now, s_ui_last, s_upd_last, s_bind_deadline;
static uint16_t s_seq;

/* entrées déposées pour la « tâche LVGL » */
static int s_in_pushes, s_in_clicks;
static float s_throttle;
static int64_t s_throttle_ms;
static bool s_roll_enabled = true;

/* façade : anneau de LED, profil du bouton, sorties de l'alarme incendie */
static kp_ring_t s_ring;
static kh_motled_t s_motled;
static kh_rgb_t s_rgb[KH_RING_N];
static uint8_t s_rgb_bytes[KH_RING_N * 3];
static kp_knob_cfg_t s_kcfg;
static kh_panel_view_t s_view;
static kh_energy_t s_energy;
static bool s_led, s_buzzer;
static int s_led_mode;

/* instantané pour l'affichage */
static kh_model_t s_snap_model;
static kh_local_t s_snap_local;
static bool s_snap_new, s_have;

/* rond → énergie */
static uint8_t s_relay[RELAY_MAX][KHN_PAYLOAD_MAX];
static int s_relay_len[RELAY_MAX], s_relay_n;
static uint16_t s_relay_seq;

static void relay(const khn_frame_t *f, int n, uint8_t flags)
{
    if (!s_peer.paired || s_relay_n >= RELAY_MAX) return; /* kh_peer_send_frames : sans effet sans partenaire */
    size_t len = khn_pack(s_relay[s_relay_n], KHN_PAYLOAD_MAX, s_relay_seq++, flags, f, (size_t)n);
    if (len) s_relay_len[s_relay_n++] = (int)len;
}

/* ── rappels écran → radio ── */
static void ui_on_bind(bool bind)
{
    s_local.binding = bind; /* LIER : fenêtre de 15 s ; aucun maître ne répondra ici */
    s_bind_deadline = s_now + BIND_WINDOW_MS;
    if (!bind) {
        s_local.bound = false;
        memset(s_local.master_mac, 0, sizeof s_local.master_mac);
    }
}
static void ui_on_mark(void) {} /* REPÈRE : pas de maître, rien n'est envoyé */
static void ui_on_demo(bool en)
{
    s_local.demo = en;
    kh_model_init(&s_model);
    s_model.odrv_node[0] = 0;
    s_model.odrv_node[1] = 1;
}
static void ui_on_ack(void) { kh_model_ack_alarm(&s_model, s_now); }
static void ui_on_brightness(int pct) { s_local.brightness_pct = pct < 5 ? 5 : pct > 100 ? 100 : pct; }
static void ui_on_fire_ack(void) { kh_demo_fire_ack(); }
static void ui_on_fire_reset(void) { kh_demo_fire_reset(); } /* refusée par le simulateur hors SOL, comme le maître */

/* facade_tx de main.c : l'écran décide de l'anneau et du profil des crans ; ici on les calcule aussi (kh_ring, kh_haptic) */
static void facade_tick(int64_t t)
{
    kh_pscale_t sc;
    kh_pscale_init(&sc, s_local.thrust_ref_w, s_local.thrust_max_w);
    kh_panel_view(&s_model, t, false, &s_view);
    const kh_energy_cfg_t cfg = {.batt_wh = s_local.batt_wh, .pv_peak_w = s_local.pv_peak_w, .level_w = s_local.level_w};
    kh_energy(&s_model, t, &cfg, &s_energy);
    float w = 0;
    const bool ok = kh_power_total(&s_model, t, &w);
    const float power_pm = ok ? kh_pscale_pm(&sc, w) : 0.0f; /* ‰ de la pleine puissance, jamais plus de 1000 */
    kh_alerts_t a;
    kh_alerts(&s_model, &s_view, &s_energy, false, t, &a);
    kh_facade_ring(&a, &s_view, s_throttle, power_pm, (uint8_t)(s_local.brightness_pct * 255 / 100), &s_ring);
    kh_facade_motled(&s_motled, &s_view, power_pm, &s_ring);
    kh_haptic_profile(&s_energy, &cfg, &sc, KH_KNOB_DEFAULT_STRENGTH, &s_kcfg);
    if (s_view.maint || kh_therm_locked(&s_view)) s_kcfg.profile = KP_KNOB_LOCKED;
    kh_demo_fire_outputs(t, &s_led, &s_buzzer, &s_led_mode);
}

/* ── ui_task de main.c (20 Hz) ── */
static void ui_tick(int64_t t)
{
    if (s_local.demo) {
        khn_frame_t fr[KHN_MAX_FRAMES];
        int n = kh_demo_frames(t, fr, KHN_MAX_FRAMES);
        khn_hdr_t h = {.version = KHN_VERSION, .type = KHN_T_CAN_BATCH, .seq = s_seq++, .count = (uint8_t)n,
                       .flags = KHN_HF_DEMO};
        kh_model_apply_packet(&s_model, &h, fr, n, -40, t);
        if (s_seq & 1) relay(fr, n, KHN_HF_DEMO); /* l'écran énergie affiche la même simulation (10 Hz) */
    }
    if (s_view.maint || kh_therm_locked(&s_view)) s_throttle = 0; /* bouton verrouillé en MAINT ou pendant la procédure thermique : le STM32 tient la consigne à zéro */
    kh_demo_set_throttle(s_throttle);
    facade_tick(t);
    if (s_local.binding && t >= s_bind_deadline) s_local.binding = false;
    s_local.peer = s_peer;
    s_local.upd_rx = false;
    s_snap_model = s_model;
    s_snap_local = s_local;
    s_snap_new = true;
}

WEB_EXPORT(init) void web_init(double now_ms)
{
    web_lv_init(KH_SCR_W, KH_SCR_H, now_ms);
    s_now = s_ui_last = (int64_t)now_ms;
    kh_model_init(&s_model);
    s_model.odrv_node[0] = 0;
    s_model.odrv_node[1] = 1;
    s_local.demo = true;            /* CONFIG_KHEPRI_DEMO_DEFAULT */
    s_local.brightness_pct = 100;
    s_local.espnow_channel = 1;     /* CONFIG_KHEPRI_ESPNOW_CHANNEL */
    s_local.thrust_ref_w = 3500;    /* CONFIG_KHEPRI_THRUST_REF_W : fin de la zone verte */
    s_local.thrust_max_w = 6000;    /* CONFIG_KHEPRI_THRUST_MAX_W : 100 % */
    s_local.batt_wh = 4480;         /* CONFIG_KHEPRI_BATT_WH */
    s_local.pv_peak_w = 980;        /* CONFIG_KHEPRI_PV_PEAK_W */
    s_local.level_w = 2500;         /* CONFIG_KHEPRI_LEVEL_POWER_W */
    snprintf(s_local.fw, sizeof s_local.fw, "%s", KH_FW);
    const kh_screen_cb_t cb = {.on_bind = ui_on_bind,
                               .on_mark = ui_on_mark,
                               .on_demo = ui_on_demo,
                               .on_ack = ui_on_ack,
                               .on_brightness = ui_on_brightness,
                               .on_fire_ack = ui_on_fire_ack,
                               .on_fire_reset = ui_on_fire_reset};
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON); /* l'instrument démarre en VOL */
    kh_screen_init(&cb);
}

/* Un tour de boucle de la page : horloge, tâches dues, puis la « tâche LVGL » de main.c */
WEB_EXPORT(step) void web_step(double now_ms)
{
    web_lv_tick(now_ms);
    s_now = (int64_t)now_ms;
    while (s_now - s_ui_last >= 50) {
        s_ui_last += 50;
        ui_tick(s_ui_last);
    }
    if (s_in_pushes) kh_screen_push();
    if (s_in_clicks) kh_screen_button();
    s_in_pushes = s_in_clicks = 0;
    s_roll_enabled = kh_screen_page() == KH_PAGE_MOTORS && !kh_screen_alarm_visible() && !s_view.maint && !kh_therm_locked(&s_view);
    kh_ring_render(&s_ring, (uint32_t)s_now, s_rgb);
    for (int i = 0; i < KH_RING_N; i++) s_rgb_bytes[i * 3] = s_rgb[i].r, s_rgb_bytes[i * 3 + 1] = s_rgb[i].g, s_rgb_bytes[i * 3 + 2] = s_rgb[i].b;
    kh_screen_set_throttle(s_throttle, s_throttle_ms);
    bool fresh = s_snap_new;
    if (fresh) s_snap_new = false, s_have = true;
    if (s_have && (fresh || s_now - s_upd_last >= 250)) {
        s_upd_last = s_now;
        kh_screen_update(&s_snap_model, &s_snap_local, s_now);
    }
    lv_timer_handler();
}

/* ── entrées : bague du bouton (consigne), appui, bouton PWR ── */
WEB_EXPORT(knob) void web_knob(float dpct)
{
    if (!s_roll_enabled || dpct == 0) return; /* comme le roulis : page principale, hors alerte */
    float v = s_throttle + dpct;
    s_throttle = v < 0 ? 0 : v > THROTTLE_MAX_PCT ? THROTTLE_MAX_PCT : v;
    s_throttle_ms = s_now;
}
WEB_EXPORT(push) void web_push(void) { s_in_pushes++; }
WEB_EXPORT(button) void web_button(void) { s_in_clicks++; }

/* ── état lu par la page ── */
WEB_EXPORT(throttle) float web_throttle(void) { return s_throttle; }
WEB_EXPORT(knob_active) int web_knob_active(void) { return s_roll_enabled; }
WEB_EXPORT(page) int web_page(void) { return kh_screen_page(); }
WEB_EXPORT(alarm) int web_alarm(void) { return kh_screen_alarm_visible(); }
WEB_EXPORT(demo) int web_demo(void) { return s_local.demo; }
WEB_EXPORT(brightness) int web_brightness(void) { return s_local.brightness_pct; }
WEB_EXPORT(version) const char *web_version(void) { return s_local.fw; }

/* ── façade : inverseur, détecteur d'incendie, anneau de LED, bouton moteur ── */
/* Contacts bruts des inverseurs : KP_SW_VOL 1, KP_SW_SOL 2, KP_SW_PROP_ON 4, KP_SW_PROP_CUT 8
 * (ARRÊT = aucun contact VOL ni SOL ; deux contacts fermés ensemble = défaut inverseur) */
WEB_EXPORT(sw) void web_sw(int sw) { kh_demo_set_switches((uint8_t)sw); }
WEB_EXPORT(sw_get) int web_sw_get(void) { return kh_demo_switches(); }
WEB_EXPORT(maint) int web_maint(void) { return s_view.maint; }
WEB_EXPORT(fire_input) void web_fire_input(int detected) { kh_demo_fire_input(detected != 0); }
WEB_EXPORT(fire_ack) void web_fire_ack(void) { kh_demo_fire_ack(); }     /* appui sur la diode rouge */
WEB_EXPORT(fire_reset) void web_fire_reset(void) { kh_demo_fire_reset(); }
WEB_EXPORT(fire) int web_fire(void) { return s_view.fire; }               /* KP_FIRE_CLEAR 0, ALARM 1, ACK 2, LATCHED 3 */
WEB_EXPORT(fire_led) int web_fire_led(void) { return s_led; }             /* niveau de la diode rouge à cet instant */
WEB_EXPORT(fire_led_mode) int web_fire_led_mode(void) { return s_led_mode; } /* 0 éteinte, 1 fixe, 2 rapide, 3 lent */
WEB_EXPORT(fire_buzzer) int web_fire_buzzer(void) { return s_buzzer; }
/* Procédure thermique (kh_thermal.c, exécutée par le maître simulé) : forcer la température d'une source (0 batterie,
 * 1 moteurs, 2 contrôleurs) ; NaN la libère. Exemple : therm_temp(0, 70) → toute la procédure, therm_temp(0, 110) → emballement. */
WEB_EXPORT(therm_temp) void web_therm_temp(int src, float celsius) { kh_demo_set_temp(src, celsius); }
/* Vibrations de la chaussette node (0 ou 1) : level 0 normales, 1 avertissement, 2 alarme (page d'alerte, balayage rouge).
 * La simulation ne le fait plus toute seule : c'est la page (un bouton) qui le demande. */
WEB_EXPORT(vib_level) void web_vib_level(int node, int level) { kh_demo_set_vibration(node, level); }
WEB_EXPORT(therm_phase) int web_therm_phase(void) { return s_view.th_phase; } /* KP_THP_* : OK 0, CUT 1, BATT_OFF 2, PV_OFF 3, LAND 4, COOLING 5, RUNAWAY 6 */
WEB_EXPORT(prop_cut) int web_prop_cut(void) { return s_view.prop_known && s_view.prop_cut; }
WEB_EXPORT(sw_fault) int web_sw_fault(void) { return s_view.sw_fault; }
WEB_EXPORT(ring_n) int web_ring_n(void) { return KH_RING_N; }
WEB_EXPORT(ring_ptr) const uint8_t *web_ring_ptr(void) { return s_rgb_bytes; } /* 16 × (R, G, B), LED 0 à 11,25° du bas, sens horaire : alarmes + voyant moteur (haut : LED 8, verte en marche, rouge à la puissance maximale) */
WEB_EXPORT(motor_led) int web_motor_led(void) { return s_ring.mot; } /* voyant moteur : KP_MOT_OFF 0 (éteint), RUN 1 (LED du haut verte), MAX 2 (LED du haut rouge) */
WEB_EXPORT(limit_pm) int web_limit_pm(void) { return kh_haptic_limit(&s_kcfg); } /* fin de la zone verte, ‰ de la pleine puissance (≈ 583) */
WEB_EXPORT(knob_override) int web_knob_override(float pm) { return kh_haptic_override(&s_kcfg, pm); } /* zone ambre « OVERRIDE » */
WEB_EXPORT(knob_locked) int web_knob_locked(void) { return s_kcfg.profile == KP_KNOB_LOCKED; }
WEB_EXPORT(knob_force) float web_knob_force(float pm) { return s_kcfg.profile == KP_KNOB_LOCKED ? 0.0f : kh_haptic_force(&s_kcfg, pm); }
WEB_EXPORT(knob_label) const char *web_knob_label(float pm)
{
    const char *l = s_kcfg.profile == KP_KNOB_LOCKED ? NULL : kh_haptic_label(&s_kcfg, pm);
    return l ? l : "";
}
WEB_EXPORT(knob_detent_count) int web_knob_detent_count(void)
{
    kh_detent_t d[64];
    return kh_haptic_detents(&s_kcfg, d, 64);
}
WEB_EXPORT(knob_detent_pm) int web_knob_detent_pm(int i)
{
    kh_detent_t d[64];
    int n = kh_haptic_detents(&s_kcfg, d, 64);
    return i >= 0 && i < n ? d[i].pm : -1;
}
WEB_EXPORT(knob_detent_kind) int web_knob_detent_kind(int i) /* kh_detent_kind_t : 0 fin, 1 zéro, 2 soleil, 3 palier, 4 limite */
{
    kh_detent_t d[64];
    int n = kh_haptic_detents(&s_kcfg, d, 64);
    return i >= 0 && i < n ? (int)d[i].kind : -1;
}

/* ── liaison avec l'écran énergie ── */
WEB_EXPORT(relay_count) int web_relay_count(void) { return s_relay_n; }
WEB_EXPORT(relay_ptr) const uint8_t *web_relay_ptr(int i) { return s_relay[i]; }
WEB_EXPORT(relay_len) int web_relay_len(int i) { return s_relay_len[i]; }
WEB_EXPORT(relay_clear) void web_relay_clear(void) { s_relay_n = 0; }
/* Écran énergie entendu : fw est lu dans scratch() ; flags = KHP_F_* de son HELLO */
WEB_EXPORT(set_peer) void web_set_peer(int paired, int alive, int rssi, int flags)
{
    s_peer.paired = paired;
    s_peer.alive = alive;
    s_peer.hunting = false;
    s_peer.rssi = (int8_t)rssi;
    s_peer.channel = s_local.espnow_channel;
    static const uint8_t mac[6] = {0x02, 0x00, 0x00, 0x00, 0x01, 0x64}; /* adresse locale fictive */
    memcpy(s_peer.mac, mac, 6);
    s_peer.hello.role = KHP_ROLE_ENERGIE;
    s_peer.hello.flags = (uint8_t)flags;
    snprintf(s_peer.hello.fw, sizeof s_peer.hello.fw, "%s", web_scratch());
    s_peer.hello.upd_state = KHP_UPD_NONE;
    s_peer.hello.ssid[0] = 0;
}
