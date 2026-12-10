/*
 * Aperçus sur PC de l'écran pilote : compile khepri_screen.c avec LVGL en natif, alimente le
 * modèle avec la simulation (même chemin que la radio) et écrit une image PNG par page.
 *   make -C tools/preview && ./tools/preview/preview <dossier>
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kh_model.h"
#include "khepri_screen.h"
#include "lvgl.h"
#include <string.h>

#define W KH_SCR_W
#define H KH_SCR_H
static lv_color_t fb[W * H];

static void flush(lv_disp_drv_t *d, const lv_area_t *a, lv_color_t *c)
{
    for (int y = a->y1; y <= a->y2; y++)
        for (int x = a->x1; x <= a->x2; x++) fb[y * W + x] = *c++;
    lv_disp_flush_ready(d);
}

static void dump(const char *dir, const char *name)
{
    lv_obj_invalidate(lv_scr_act());
    lv_refr_now(NULL);
    char p[512];
    snprintf(p, sizeof p, "%s/%s.ppm", dir, name);
    FILE *f = fopen(p, "wb");
    fprintf(f, "P6 %d %d 255\n", W, H);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            int dx = x - W / 2, dy = y - H / 2;
            bool in = dx * dx + dy * dy <= (W / 2) * (W / 2); /* masque de la dalle ronde */
            uint16_t px = fb[y * W + x].full;
            unsigned char r = in ? (unsigned char)((px >> 11) << 3) : 40, g = in ? (unsigned char)(((px >> 5) & 63) << 2) : 40,
                          b = in ? (unsigned char)((px & 31) << 3) : 40;
            fputc(r, f); fputc(g, f); fputc(b, f);
        }
    fclose(f);
}

static void step(kh_model_t *m, int64_t *t, int ms, const kh_local_t *loc, const void *k)
{
    for (int i = 0; i < ms / 100; i++) {
        *t += 100;
        /* Scénario des aperçus : avertissement de la chaussette 1 de 55 à 68 s, alarme de 60 à 64 s. La simulation ne le fait
         * plus toute seule : ici on le rejoue exprès pour produire les images. */
        const float cyc = fmodf((float)*t / 1000.0f, 90.0f);
        kh_demo_set_vibration(1, cyc > 60.0f && cyc < 64.0f ? 2 : cyc > 55.0f && cyc < 68.0f ? 1 : 0);
        khn_frame_t fr[KHN_MAX_FRAMES];
        int n = kh_demo_frames(*t, fr, KHN_MAX_FRAMES);
        uint8_t buf[KHN_PAYLOAD_MAX];
        size_t len = khn_pack(buf, sizeof buf, (uint16_t)(*t / 100), KHN_HF_DEMO, fr, (size_t)n);
        khn_hdr_t h;
        khn_frame_t g[KHN_MAX_FRAMES];
        n = khn_unpack(buf, len, &h, g, KHN_MAX_FRAMES);
        kh_model_apply_packet(m, &h, g, n, -58, *t);
        lv_tick_inc(100);
        (void)k;
        kh_screen_update(m, loc, *t);
        lv_timer_handler();
    }
}

/* avance jusqu'à ce que le maître simulé atteigne cette phase de la procédure thermique (au plus 120 s) */
static void until_phase(kh_model_t *m, int64_t *t, int phase, const kh_local_t *loc, const void *k)
{
    for (int i = 0; i < 1200 && kh_demo_therm_phase() != phase; i++) step(m, t, 100, loc, k);
}

int main(int argc, char **argv)
{
    const char *dir = argc > 1 ? argv[1] : ".";
    lv_init();
    static lv_disp_draw_buf_t db;
    static lv_color_t buf[W * H];
    lv_disp_draw_buf_init(&db, buf, NULL, W * H);
    static lv_disp_drv_t dd;
    lv_disp_drv_init(&dd);
    dd.hor_res = W;
    dd.ver_res = H;
    dd.flush_cb = flush;
    dd.draw_buf = &db;
    lv_disp_drv_register(&dd);

    kh_screen_init(NULL);
    kh_model_t m;
    kh_model_init(&m);
    kh_local_t loc = {.thrust_ref_w = 3500, .thrust_max_w = 6000, .batt_wh = 4480, .pv_peak_w = 980, .level_w = 2500, .bound = true, .brightness_pct = 100, .master_mac = {0x24, 0x58, 0x7C, 0x1A, 0x2B, 0x3C}};
    const void *knob = NULL;
    int64_t t = 0;
#define CRUISE_PCT (2800.0f / 6000.0f * 100.0f) /* croisière : 2,8 kW = 46,7 % de la pleine puissance, zone verte */
    kh_screen_set_throttle(CRUISE_PCT, 0);
    kh_demo_set_throttle(CRUISE_PCT);
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON); /* les pages de vol : fond noir, pas de tactile */

    step(&m, &t, 20000, &loc, &knob);
    const char *names[KH_PAGE_COUNT] = {"1_moteurs", "3_vibrations", "4_systeme"}; /* 4_systeme : voir 11_maint_systeme ; plus de page autonomie sur le rond */
    /* écran énergie voisin, connecté au Wi-Fi, rond à jour */
    loc.espnow_channel = 1;
    strcpy(loc.fw, "1.6.0");
    loc.peer.paired = loc.peer.alive = true;
    loc.peer.rssi = -38;
    loc.peer.channel = 1;
    strcpy(loc.peer.hello.fw, "1.1.0");
    strcpy(loc.peer.hello.ssid, "Atelier-KHEPRI");
    loc.peer.hello.upd_state = KHP_UPD_UP_TO_DATE;
    strcpy(loc.peer.hello.upd_ver, "1.6.0");
    for (int p = 0; p < KH_PAGE_SYSTEM; p++) { /* en vol, pas de page SYSTÈME (voir 11_maint_systeme) */
        kh_screen_show_page((kh_page_t)p, false);
        step(&m, &t, 500, &loc, &knob);
        dump(dir, names[p]);
    }
    /* avertissement puis alarme vibratoire de la chaussette 1 */
    kh_screen_show_page(KH_PAGE_VIB, false);
    step(&m, &t, 57500 - (int)t, &loc, &knob);
    dump(dir, "5_vibrations_avertissement");
    step(&m, &t, 61500 - (int)t, &loc, &knob);
    dump(dir, "6_alerte");
    /* mise à jour reçue de l'écran énergie */
    kh_model_ack_alarm(&m, t);
    loc.upd_rx = true;
    loc.upd_rx_pct = 45;
    strcpy(loc.peer.hello.upd_ver, "1.7.0");
    step(&m, &t, 200, &loc, NULL);
    dump(dir, "8_mise_a_jour");
    loc.upd_rx = false;
    strcpy(loc.peer.hello.upd_ver, "1.6.0");
    /* régime réduit au roulis : consigne 45 %, affichée pendant le réglage */
    kh_screen_show_page(KH_PAGE_MOTORS, false);
    step(&m, &t, 64500 - (int)t, &loc, &knob);
    kh_screen_set_throttle(45, 0);
    kh_demo_set_throttle(45);
    step(&m, &t, 4000, &loc, &knob);
    kh_screen_set_throttle(45, t);
    kh_model_ack_alarm(&m, t);
    step(&m, &t, 200, &loc, &knob);
    dump(dir, "1b_moteurs_croisiere");
    /* OVERRIDE : consigne 80 % de la pleine puissance (4,8 kW), au-delà des 3,5 kW de la zone verte */
    kh_screen_set_throttle(80, 0);
    kh_demo_set_throttle(80);
    step(&m, &t, 5000, &loc, &knob);
    dump(dir, "1c_moteurs_override");
    /* pleine puissance : 100 %, jamais plus */
    kh_screen_set_throttle(100, 0);
    kh_demo_set_throttle(100);
    step(&m, &t, 5000, &loc, &knob);
    dump(dir, "1d_moteurs_pleine_puissance");
    kh_screen_set_throttle(CRUISE_PCT, 0);
    kh_demo_set_throttle(CRUISE_PCT);
    /* liaison perdue */
    kh_model_ack_alarm(&m, t);
    kh_screen_show_page(KH_PAGE_MOTORS, false);
    t += 5000;
    lv_tick_inc(5000);
    kh_screen_update(&m, &loc, t);
    lv_timer_handler();
    dump(dir, "7_liaison_perdue");

    /* ---- façade : mode SOL (MAINT), coupure générale, incendie ---- */
    loc.bound = true;
    for (int i = 0; i < 3; i++) step(&m, &t, 1000, &loc, &knob); /* la liaison revient */
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_CUT);
    kh_screen_show_page(KH_PAGE_MOTORS, false);
    step(&m, &t, 4000, &loc, &knob); /* le temps que les moteurs retombent à zéro */
    dump(dir, "9_coupure_generale");
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
    step(&m, &t, 4000, &loc, &knob);
    dump(dir, "10_maint_moteurs");
    kh_screen_show_page(KH_PAGE_SYSTEM, false);
    step(&m, &t, 600, &loc, &knob);
    dump(dir, "11_maint_systeme");
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    step(&m, &t, 600, &loc, &knob); /* retour en VOL : la page SYSTÈME disparaît */
    dump(dir, "12_retour_vol");
    /* ---- procédure incendie / thermique : la batterie chauffe, tout se déroule seul ---- */
    kh_demo_set_temp(KP_TH_BATT, 72.0f);
    until_phase(&m, &t, KP_THP_CUT, &loc, &knob);
    step(&m, &t, 400, &loc, &knob);
    dump(dir, "13_incendie_temperature");
    until_phase(&m, &t, KP_THP_BATT_OFF, &loc, &knob);
    step(&m, &t, 400, &loc, &knob);
    dump(dir, "14_incendie_batterie_deconnectee");
    until_phase(&m, &t, KP_THP_PV_OFF, &loc, &knob);
    step(&m, &t, 400, &loc, &knob);
    dump(dir, "15_incendie_solaire_deconnecte");
    until_phase(&m, &t, KP_THP_LAND, &loc, &knob);
    step(&m, &t, 400, &loc, &knob);
    dump(dir, "16_incendie_land");
    kh_demo_fire_ack(); /* son coupé : le cadre reste fixe, rien ne change au texte */
    step(&m, &t, 400, &loc, &knob);
    kh_demo_set_temp(KP_TH_BATT, NAN); /* elle redescend */
    until_phase(&m, &t, KP_THP_COOLING, &loc, &knob);
    step(&m, &t, 400, &loc, &knob);
    dump(dir, "17_cooling");
    step(&m, &t, 11000, &loc, &knob); /* l'alarme est « maîtrisée » : seul le mot INCENDIE reste en haut */
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
    step(&m, &t, 600, &loc, &knob); /* en maintenance la page COOLING s'efface : le bouton de remise à zéro est accessible */
    kh_screen_show_page(KH_PAGE_SYSTEM, false);
    step(&m, &t, 600, &loc, &knob);
    dump(dir, "18_incendie_memorise_maint");
    kh_demo_fire_reset();
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    step(&m, &t, 1000, &loc, &knob);
    /* elle continue à monter après la coupure : emballement */
    kh_demo_set_temp(KP_TH_BATT, 70.0f);
    until_phase(&m, &t, KP_THP_CUT, &loc, &knob);
    kh_demo_set_temp(KP_TH_BATT, 110.0f);
    until_phase(&m, &t, KP_THP_RUNAWAY, &loc, &knob);
    step(&m, &t, 400, &loc, &knob);
    dump(dir, "19_thermal_runaway");
    kh_demo_set_temp(KP_TH_BATT, NAN);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
    step(&m, &t, 40000, &loc, &knob);
    kh_demo_fire_reset(); /* le pack refroidi : remise à zéro de la procédure */
    step(&m, &t, 12000, &loc, &knob);
    kh_demo_fire_reset(); /* puis de l'alarme */
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    step(&m, &t, 1000, &loc, &knob);
    /* détecteur d'incendie seul : pas de température */
    kh_demo_fire_input(true);
    step(&m, &t, 1000, &loc, &knob);
    dump(dir, "20_incendie_detecteur");
    return 0;
}
