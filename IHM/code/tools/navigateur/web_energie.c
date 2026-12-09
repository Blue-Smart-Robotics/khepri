/*
 * web_energie.c — l'écran énergie 1,64" dans le navigateur.
 *
 * energie_screen.c, kh_model.c et LVGL sont compilés tels quels ; ce fichier reprend main.c de
 * ecran_energie_1.64 sans le matériel :
 *   - lvgl_task et ui_task (10 Hz) sont appelées par step(), au rythme de l'horloge de la page ;
 *   - la dalle et le tactile : web_lv.c ;
 *   - la télémétrie relayée par l'écran rond arrive par rx() (la page fait passer les paquets d'un
 *     écran à l'autre, à la place d'ESP-NOW) ; la page indique quel écran rond est entendu
 *     (set_peer) et traite RÉAPPAIRER (events()) ;
 *   - le Wi-Fi et les mises à jour ne sont pas simulés : un balayage ne trouve aucun réseau.
 * Réglages : valeurs par défaut du Kconfig (pas de simulation locale : il affiche ce que relaie le rond).
 */
#include <stdio.h>
#include <string.h>

#include "energie_screen.h"
#include "kh_model.h"
#include "khepri_espnow.h"
#include "web_lv.h"

#ifndef KH_FW
#define KH_FW "?"
#endif
#define EV_REPAIR 1

static kh_model_t s_model;
static ke_local_t s_local;
static kh_peer_status_t s_peer;
static int64_t s_now, s_ui_last, s_upd_last, s_scan_end, s_connect_end;
static uint16_t s_seq;
static int s_events;

static kh_model_t s_snap_model;
static ke_local_t s_snap_local;
static bool s_snap_new, s_have;

static void model_reset(void)
{
    kh_model_init(&s_model);
    s_model.odrv_node[0] = 0;
    s_model.odrv_node[1] = 1;
}

/* ── rappels écran → radio ── */
static void ui_on_repair(void) { s_events |= EV_REPAIR; }
static void ui_on_demo(bool en)
{
    s_local.demo = en;
    model_reset();
}
static void ui_on_brightness(int pct) { s_local.brightness_pct = pct < 5 ? 5 : pct > 100 ? 100 : pct; }
static void ui_on_wifi_scan(void)
{
    s_local.wifi.scanning = true;
    s_scan_end = s_now + 1500;
}
static void ui_on_wifi_connect(const char *ssid, const char *password)
{
    (void)password; /* jamais conservé */
    snprintf(s_local.wifi.ssid, sizeof s_local.wifi.ssid, "%s", ssid ? ssid : "");
    s_local.wifi.state = KH_WIFI_CONNECTING;
    s_connect_end = s_now + 4000;
}
static void ui_on_wifi_forget(void)
{
    s_local.wifi.state = KH_WIFI_IDLE;
    s_local.wifi.saved = false;
    s_local.wifi.ssid[0] = 0;
}
static void ui_on_ota_check(void) {}

/* Simulation autonome de main.c : moteur arrêté, suivi du soleil, croisière, montée (cycle de 2 min) */
static float demo_throttle(int64_t t)
{
    int s = (int)((t / 1000) % 120);
    return s < 30 ? 0.0f : s < 60 ? 22.0f : s < 95 ? 70.0f : 105.0f;
}

/* ── ui_task de main.c (10 Hz) ── */
static void ui_tick(int64_t t)
{
    if (s_local.demo) {
        kh_demo_set_throttle(demo_throttle(t));
        khn_frame_t fr[KHN_MAX_FRAMES];
        int n = kh_demo_frames(t, fr, KHN_MAX_FRAMES);
        khn_hdr_t h = {.version = KHN_VERSION, .type = KHN_T_CAN_BATCH, .seq = s_seq++, .count = (uint8_t)n,
                       .flags = KHN_HF_DEMO};
        kh_model_apply_packet(&s_model, &h, fr, n, -40, t);
    }
    /* Wi-Fi : pas de réseau dans le navigateur */
    if (s_local.wifi.scanning && t >= s_scan_end) {
        s_local.wifi.scanning = false;
        s_local.wifi.ap_count = 0;
        s_local.wifi.scan_err = 0;
        s_local.wifi.scan_gen++;
    }
    if (s_local.wifi.state == KH_WIFI_CONNECTING && t >= s_connect_end) s_local.wifi.state = KH_WIFI_FAILED;
    s_local.peer = s_peer;
    s_snap_model = s_model;
    s_snap_local = s_local;
    s_snap_new = true;
}

WEB_EXPORT(init) void web_init(double now_ms)
{
    web_lv_init(KE_SCR_W, KE_SCR_H, now_ms);
    s_now = s_ui_last = (int64_t)now_ms;
    s_local.demo = false;          /* CONFIG_KHEPRI_DEMO_DEFAULT (n) */
    s_local.brightness_pct = 100;
    model_reset();
    s_local.espnow_channel = 1;
    s_local.thrust_ref_w = 3500;
    s_local.thrust_max_w = 6000;
    s_local.batt_wh = 4480;
    s_local.pv_peak_w = 980;
    s_local.level_w = 2500;
    snprintf(s_local.board, sizeof s_local.board, "%s", "V1"); /* CONFIG_KHEPRI_BOARD_REV */
    snprintf(s_local.ota.running, sizeof s_local.ota.running, "%s", KH_FW);
    s_local.ota.state = KH_OTA_IDLE;
    const ke_cb_t cb = {.on_repair = ui_on_repair,
                        .on_demo = ui_on_demo,
                        .on_brightness = ui_on_brightness,
                        .on_wifi_scan = ui_on_wifi_scan,
                        .on_wifi_connect = ui_on_wifi_connect,
                        .on_wifi_forget = ui_on_wifi_forget,
                        .on_ota_check = ui_on_ota_check};
    ke_screen_init(&cb);
}

WEB_EXPORT(step) void web_step(double now_ms)
{
    web_lv_tick(now_ms);
    s_now = (int64_t)now_ms;
    while (s_now - s_ui_last >= 100) {
        s_ui_last += 100;
        ui_tick(s_ui_last);
    }
    bool fresh = s_snap_new;
    if (fresh) s_snap_new = false, s_have = true;
    if (s_have && (fresh || s_now - s_upd_last >= 250)) {
        s_upd_last = s_now;
        ke_screen_update(&s_snap_model, &s_snap_local, s_now);
    }
    lv_timer_handler();
}

/* Paquet relayé par l'écran rond (on_rx de main.c) : len octets déposés à l'adresse buf */
WEB_EXPORT(rx_buf) uint8_t *web_rx_buf(void)
{
    static uint8_t buf[KHN_PAYLOAD_MAX];
    return buf;
}
WEB_EXPORT(rx) void web_rx(int len)
{
    if (s_local.demo) return; /* la simulation locale a la main */
    khn_hdr_t h;
    khn_frame_t f[KHN_MAX_FRAMES];
    int n = khn_unpack(web_rx_buf(), (size_t)len, &h, f, KHN_MAX_FRAMES);
    if (n >= 0) kh_model_apply_packet(&s_model, &h, f, n, s_peer.rssi, s_now);
}

/* Écran rond entendu : fw est lu dans scratch() ; flags = KHP_F_* de son HELLO */
WEB_EXPORT(set_peer) void web_set_peer(int paired, int alive, int rssi, int flags)
{
    s_peer.paired = paired;
    s_peer.alive = alive;
    s_peer.hunting = false;
    s_peer.rssi = (int8_t)rssi;
    s_peer.channel = s_local.espnow_channel;
    static const uint8_t mac[6] = {0x02, 0x00, 0x00, 0x00, 0x01, 0x75}; /* adresse locale fictive */
    memcpy(s_peer.mac, mac, 6);
    s_peer.hello.role = KHP_ROLE_ROND;
    s_peer.hello.flags = (uint8_t)flags;
    snprintf(s_peer.hello.fw, sizeof s_peer.hello.fw, "%s", web_scratch());
    s_peer.hello.upd_state = KHP_UPD_NONE;
    s_peer.hello.ssid[0] = 0;
}
WEB_EXPORT(events) int web_events(void)
{
    int e = s_events;
    s_events = 0;
    return e;
}

WEB_EXPORT(page) int web_page(void) { return ke_screen_page(); }
WEB_EXPORT(maint) int web_maint(void) { return ke_screen_maint(); } /* mode donné par la trame façade relayée par le rond */
WEB_EXPORT(demo) int web_demo(void) { return s_local.demo; }
WEB_EXPORT(brightness) int web_brightness(void) { return s_local.brightness_pct; }
WEB_EXPORT(version) const char *web_version(void) { return s_local.ota.running; }
