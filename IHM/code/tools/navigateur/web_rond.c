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
 */
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "kh_model.h"
#include "khepri_espnow.h"
#include "khepri_screen.h"
#include "web_lv.h"

#ifndef KH_FW
#define KH_FW "?"
#endif
#define THROTTLE_MAX_PCT 122.0f  /* comme main.c */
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
    kh_demo_set_throttle(s_throttle);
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
    s_local.thrust_ref_w = 3500;    /* CONFIG_KHEPRI_THRUST_REF_W */
    s_local.batt_wh = 4480;         /* CONFIG_KHEPRI_BATT_WH */
    s_local.pv_peak_w = 980;        /* CONFIG_KHEPRI_PV_PEAK_W */
    s_local.level_w = 2500;         /* CONFIG_KHEPRI_LEVEL_POWER_W */
    snprintf(s_local.fw, sizeof s_local.fw, "%s", KH_FW);
    const kh_screen_cb_t cb = {.on_bind = ui_on_bind,
                               .on_mark = ui_on_mark,
                               .on_demo = ui_on_demo,
                               .on_ack = ui_on_ack,
                               .on_brightness = ui_on_brightness};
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
    s_roll_enabled = kh_screen_page() == KH_PAGE_MOTORS && !kh_screen_alarm_visible();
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
