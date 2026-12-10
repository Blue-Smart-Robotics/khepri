/* Tests sur PC de la façade : inverseurs, mode MAINT/VOL, incendie, anneau de LED, crans, liaison filaire.
 *   make -C tests && ./tests/test_panel */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kh_facade.h"
#include "kh_fire.h"
#include "kh_haptic.h"
#include "kh_model.h"
#include "kh_panel.h"
#include "kh_ring.h"
#include "kh_thermal.h"
#include "kh_wire.h"
#include "khepri_espnow.h"

static int g_fail;
#define CHECK(c)                                                   \
    do {                                                           \
        if (!(c)) {                                                \
            printf("ÉCHEC %s:%d : %s\n", __FILE__, __LINE__, #c);  \
            g_fail++;                                              \
        }                                                          \
    } while (0)

static void send_panel(kh_model_t *m, uint8_t sw, uint8_t fire, int64_t now)
{
    kp_panel_t p = {.sw = sw, .fire = fire};
    uint8_t d[8];
    kp_panel_pack(d, &p);
    kh_model_apply_frame(m, KP_ID_PANEL, d, 8, now);
}

/* ------------------------------------------------------------------ inverseurs */
static void test_decode(void)
{
    /* table de vérité des contacts VOL / SOL : seul SOL franc donne MAINT */
    CHECK(kh_sw_decode(KP_SW_VOL | KP_SW_PROP_ON).mode == KH_MODE_VOL);
    CHECK(!kh_sw_decode(KP_SW_VOL | KP_SW_PROP_ON).mode_fault);
    CHECK(kh_sw_decode(KP_SW_SOL | KP_SW_PROP_ON).mode == KH_MODE_MAINT);
    CHECK(!kh_sw_decode(KP_SW_SOL | KP_SW_PROP_ON).mode_fault);
    CHECK(kh_sw_decode(KP_SW_PROP_ON).mode == KH_MODE_VOL);                         /* aucun contact : VOL */
    CHECK(kh_sw_decode(KP_SW_PROP_ON).mode_fault);
    CHECK(kh_sw_decode(KP_SW_VOL | KP_SW_SOL | KP_SW_PROP_ON).mode == KH_MODE_VOL); /* les deux : VOL */
    CHECK(kh_sw_decode(KP_SW_VOL | KP_SW_SOL | KP_SW_PROP_ON).mode_fault);
    /* propulsion : MARCHE seul = en marche ; tout le reste = coupée */
    CHECK(!kh_sw_decode(KP_SW_VOL | KP_SW_PROP_ON).prop_cut);
    CHECK(kh_sw_decode(KP_SW_VOL | KP_SW_PROP_CUT).prop_cut);
    CHECK(!kh_sw_decode(KP_SW_VOL | KP_SW_PROP_CUT).prop_fault);
    CHECK(kh_sw_decode(KP_SW_VOL).prop_cut && kh_sw_decode(KP_SW_VOL).prop_fault);
    CHECK(kh_sw_decode(KP_SW_VOL | KP_SW_PROP_ON | KP_SW_PROP_CUT).prop_cut);
    CHECK(kh_sw_decode(KP_SW_VOL | KP_SW_PROP_ON | KP_SW_PROP_CUT).prop_fault);
    /* tous les octets possibles : jamais MAINT sans SOL seul, jamais « en marche » sans MARCHE seul */
    for (int sw = 0; sw < 256; sw++) {
        const kh_sw_state_t s = kh_sw_decode((uint8_t)sw);
        const int sol = !!(sw & KP_SW_SOL), vol = !!(sw & KP_SW_VOL);
        CHECK((s.mode == KH_MODE_MAINT) == (sol && !vol));
        CHECK(s.prop_cut == !((sw & KP_SW_PROP_ON) && !(sw & KP_SW_PROP_CUT)));
    }
}

static void test_debounce(void)
{
    kh_sw_filter_t f = {0};
    CHECK(kh_sw_filter(&f, KP_SW_VOL, 10) == KP_SW_VOL); /* premier échantillon pris tel quel */
    CHECK(kh_sw_filter(&f, KP_SW_SOL, 10) == KP_SW_VOL); /* rebond */
    CHECK(kh_sw_filter(&f, KP_SW_VOL, 10) == KP_SW_VOL);
    CHECK(kh_sw_filter(&f, KP_SW_SOL, 10) == KP_SW_VOL);
    uint8_t out = 0;
    for (int i = 0; i < 6; i++) out = kh_sw_filter(&f, KP_SW_SOL, 10);
    CHECK(out == KP_SW_SOL); /* stable depuis 50 ms */
    /* le passage du levier par un cran sans contact (0) ne doit pas faire clignoter le mode */
    out = kh_sw_filter(&f, 0, 10);
    CHECK(out == KP_SW_SOL);
    out = kh_sw_filter(&f, KP_SW_VOL, 10);
    CHECK(out == KP_SW_SOL);
    for (int i = 0; i < 6; i++) out = kh_sw_filter(&f, KP_SW_VOL, 10);
    CHECK(out == KP_SW_VOL);
}

static void test_view(void)
{
    kh_model_t m;
    kh_panel_view_t v;
    kh_model_init(&m);

    /* jamais de trame : banc = MAINT (cartes d'essai sans maître), vol = VOL */
    kh_panel_view(&m, 1000, true, &v);
    CHECK(v.mode == KH_MODE_MAINT && v.maint && !v.known && !v.fresh);
    kh_panel_view(&m, 1000, false, &v);
    CHECK(v.mode == KH_MODE_VOL && !v.maint && !kh_touch_allowed(&v) && !kh_wifi_allowed(&v) && !kh_update_allowed(&v) && !kh_settings_allowed(&v));

    /* SOL franc → MAINT : toutes les options */
    send_panel(&m, KP_SW_SOL | KP_SW_PROP_ON, KP_FIRE_CLEAR, 2000);
    kh_panel_view(&m, 2100, false, &v);
    CHECK(v.maint && v.known && v.fresh && v.prop_known && !v.prop_cut);
    CHECK(kh_touch_allowed(&v) && kh_wifi_allowed(&v) && kh_update_allowed(&v) && kh_settings_allowed(&v));

    /* trame périmée après en avoir reçu : VOL, même sur le banc (la maintenance n'est plus confirmée) */
    kh_panel_view(&m, 2000 + KH_PANEL_STALE_MS + 1, true, &v);
    CHECK(!v.maint && !v.fresh && v.known);

    /* VOL */
    send_panel(&m, KP_SW_VOL | KP_SW_PROP_ON, KP_FIRE_CLEAR, 10000);
    kh_panel_view(&m, 10050, true, &v);
    CHECK(!v.maint && !kh_touch_allowed(&v));

    /* contacts incohérents : VOL, propulsion tenue pour coupée ; la mise en garde n'apparaît qu'après 1 s */
    send_panel(&m, KP_SW_PROP_ON, KP_FIRE_CLEAR, 20000);
    kh_panel_view(&m, 20100, false, &v);
    CHECK(!v.maint && !v.sw_fault);
    send_panel(&m, KP_SW_PROP_ON, KP_FIRE_CLEAR, 20900);
    kh_panel_view(&m, 21100, false, &v);
    CHECK(v.sw_fault && !v.maint);
    send_panel(&m, KP_SW_VOL | KP_SW_PROP_ON, KP_FIRE_CLEAR, 22000);
    kh_panel_view(&m, 22000, false, &v);
    CHECK(!v.sw_fault);
    send_panel(&m, KP_SW_VOL | KP_SW_PROP_CUT, KP_FIRE_CLEAR, 23000);
    kh_panel_view(&m, 23000, false, &v);
    CHECK(v.prop_cut && !v.sw_fault);

    /* l'incendie en cours ne s'éteint pas parce que le maître se tait */
    send_panel(&m, KP_SW_VOL | KP_SW_PROP_ON, KP_FIRE_ALARM, 30000);
    kh_panel_view(&m, 30000 + 60000, false, &v);
    CHECK(v.fire == KP_FIRE_ALARM && !v.fresh && !v.maint);
}

/* ------------------------------------------------------------------ incendie */
static void run_fire(kh_fire_t *f, bool det, int64_t from, int64_t to)
{
    for (int64_t t = from; t < to; t += 100) kh_fire_step(f, det, false, false, t);
}

static void test_fire(void)
{
    kh_fire_t f;
    kh_fire_out_t o;

    /* profil LATCH : fixe + son ; appui = son coupé ; maîtrisé = rappel lent silencieux jusqu'à la remise à zéro */
    kh_fire_init(&f, KH_FIRE_PROFILE_LATCH);
    run_fire(&f, false, 100, 1000);
    CHECK(f.state == KP_FIRE_CLEAR);
    o = kh_fire_outputs(&f, 1000);
    CHECK(!o.led && !o.buzzer && o.led_mode == KH_LED_OFF);
    kh_fire_step(&f, true, false, false, 1000);
    CHECK(f.state == KP_FIRE_ALARM);
    o = kh_fire_outputs(&f, 1100);
    CHECK(o.led && o.buzzer && o.led_mode == KH_LED_STEADY);
    kh_fire_step(&f, true, true, false, 1200);
    CHECK(f.state == KP_FIRE_ACK);
    o = kh_fire_outputs(&f, 1300);
    CHECK(o.led && !o.buzzer);
    run_fire(&f, true, 1300, 30000); /* le feu dure : l'acquittement tient */
    CHECK(f.state == KP_FIRE_ACK);
    run_fire(&f, false, 30000, 30000 + KH_FIRE_CLEAR_MS - 200);
    CHECK(f.state == KP_FIRE_ACK);
    run_fire(&f, false, 30000 + KH_FIRE_CLEAR_MS - 200, 30000 + KH_FIRE_CLEAR_MS + 500);
    CHECK(f.state == KP_FIRE_LATCHED);
    o = kh_fire_outputs(&f, 60000); /* clignotement lent, sans son */
    CHECK(o.led_mode == KH_LED_FLASH_SLOW && !o.buzzer);
    CHECK(kh_fire_outputs(&f, 60000).led != kh_fire_outputs(&f, 60000 + KH_FIRE_SLOW_MS / 2).led);
    kh_fire_step(&f, false, true, false, 70000); /* appuyer ne remet rien à zéro */
    CHECK(f.state == KP_FIRE_LATCHED);
    kh_fire_step(&f, true, false, false, 71000); /* nouveau départ de feu : alarme complète à nouveau */
    CHECK(f.state == KP_FIRE_ALARM && kh_fire_outputs(&f, 71000).buzzer);
    run_fire(&f, false, 71100, 71100 + KH_FIRE_CLEAR_MS + 200);
    CHECK(f.state == KP_FIRE_LATCHED);
    kh_fire_step(&f, false, false, true, 90000);
    CHECK(f.state == KP_FIRE_CLEAR);

    /* un détecteur qui saute (< 10 s de silence) ne fait pas croire à la fin de l'incendie */
    kh_fire_init(&f, KH_FIRE_PROFILE_LATCH);
    kh_fire_step(&f, true, false, false, 1000);
    run_fire(&f, false, 1100, 1100 + KH_FIRE_CLEAR_MS - 1000);
    kh_fire_step(&f, true, false, false, 20000);
    run_fire(&f, false, 20100, 20100 + KH_FIRE_CLEAR_MS - 1000);
    CHECK(f.state == KP_FIRE_ALARM);

    /* profil PLAIN : clignote + son ; appui : son coupé ; maîtrisé : tout s'éteint */
    kh_fire_init(&f, KH_FIRE_PROFILE_PLAIN);
    kh_fire_step(&f, true, false, false, 1000);
    o = kh_fire_outputs(&f, 1000);
    CHECK(o.led_mode == KH_LED_FLASH_FAST && o.buzzer);
    kh_fire_step(&f, true, true, false, 1100);
    o = kh_fire_outputs(&f, 1100);
    CHECK(o.led_mode == KH_LED_FLASH_FAST && !o.buzzer);
    run_fire(&f, false, 1200, 1200 + KH_FIRE_CLEAR_MS + 200);
    CHECK(f.state == KP_FIRE_CLEAR);
    o = kh_fire_outputs(&f, 20000);
    CHECK(o.led_mode == KH_LED_OFF && !o.led && !o.buzzer);
    /* l'acquittement ne s'applique qu'à une alarme en cours, jamais par anticipation */
    kh_fire_step(&f, false, true, false, 30000);
    kh_fire_step(&f, true, false, false, 30100);
    CHECK(f.state == KP_FIRE_ALARM);
    /* la remise à zéro ne coupe pas une alarme en cours */
    kh_fire_step(&f, true, false, true, 30200);
    CHECK(f.state == KP_FIRE_ALARM);
}

/* démo : l'incendie simulé traverse bien le modèle jusqu'à la vue */
static void test_demo_fire(void)
{
    kh_model_t m;
    kh_panel_view_t v;
    khn_frame_t f[KHN_MAX_FRAMES];
    kh_model_init(&m);
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    int64_t t = 1000;
    for (int i = 0; i < 5; i++, t += 100) {
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        for (int k = 0; k < n; k++) kh_model_apply_frame(&m, f[k].id, f[k].data, f[k].dlc, t);
    }
    kh_panel_view(&m, t, false, &v);
    CHECK(v.fresh && !v.maint && v.fire == KP_FIRE_CLEAR);
    kh_demo_fire_input(true);
    for (int i = 0; i < 3; i++, t += 100) {
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        for (int k = 0; k < n; k++) kh_model_apply_frame(&m, f[k].id, f[k].data, f[k].dlc, t);
    }
    kh_panel_view(&m, t, false, &v);
    CHECK(v.fire == KP_FIRE_ALARM);
    {   /* sorties de la maquette : diode fixe et buzzer pendant l'alarme */
        bool led = false, bz = false;
        int mode = -1;
        kh_demo_fire_outputs(t, &led, &bz, &mode);
        CHECK(led && bz && mode == KH_LED_STEADY);
    }
    kh_demo_fire_ack();
    for (int i = 0; i < 3; i++, t += 100) {
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        for (int k = 0; k < n; k++) kh_model_apply_frame(&m, f[k].id, f[k].data, f[k].dlc, t);
    }
    kh_panel_view(&m, t, false, &v);
    CHECK(v.fire == KP_FIRE_ACK);
    {   /* son coupé, diode toujours fixe */
        bool led = false, bz = true;
        int mode = -1;
        kh_demo_fire_outputs(t, &led, &bz, &mode);
        CHECK(!bz && mode == KH_LED_STEADY);
    }
    kh_demo_fire_input(false);
    for (int i = 0; i < 130; i++, t += 100) {
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        for (int k = 0; k < n; k++) kh_model_apply_frame(&m, f[k].id, f[k].data, f[k].dlc, t);
    }
    kh_panel_view(&m, t, false, &v);
    CHECK(v.fire == KP_FIRE_LATCHED); /* la démo utilise le profil LATCH */
    /* remise à zéro refusée en VOL, acceptée en MAINT */
    kh_demo_fire_reset();
    for (int i = 0; i < 3; i++, t += 100) {
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        for (int k = 0; k < n; k++) kh_model_apply_frame(&m, f[k].id, f[k].data, f[k].dlc, t);
    }
    kh_panel_view(&m, t, false, &v);
    CHECK(v.fire == KP_FIRE_LATCHED);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
    kh_demo_fire_reset();
    for (int i = 0; i < 3; i++, t += 100) {
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        for (int k = 0; k < n; k++) kh_model_apply_frame(&m, f[k].id, f[k].data, f[k].dlc, t);
    }
    kh_panel_view(&m, t, false, &v);
    CHECK(v.fire == KP_FIRE_CLEAR && v.maint);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
}

/* ------------------------------------------------------------------ trames */
static void test_frames(void)
{
    uint8_t d[8];
    kp_panel_t p = {.sw = 0x0A, .fire = 3, .usb = 5, .flags = 6, .usb_w = -150, .seq = 9, .rsv = 1}, q;
    kp_panel_pack(d, &p);
    kp_panel_unpack(d, &q);
    CHECK(memcmp(&p, &q, sizeof p) == 0 || (p.sw == q.sw && p.fire == q.fire && p.usb == q.usb && p.flags == q.flags && p.usb_w == q.usb_w && p.seq == q.seq && p.rsv == q.rsv));
    kp_knob_t k = {.value_pm = 1000, .force = 77, .flags = KP_KF_PRESSED | KP_KF_ENDSTOP, .vel_pm_s = -300, .seq = 4}, k2;
    kp_knob_pack(d, &k);
    kp_knob_unpack(d, &k2);
    CHECK(k2.value_pm == 1000 && k2.force == 77 && k2.flags == k.flags && k2.vel_pm_s == -300 && k2.seq == 4);
    kp_knob_cfg_t c = {.profile = KP_KNOB_THROTTLE, .fine_pm10 = 5, .solar_pm = 280, .level_pm = KP_PM_NONE, .limit_pm = 583, .strength = 160}, c2;
    kp_knob_cfg_pack(d, &c);
    kp_knob_cfg_unpack(d, &c2);
    CHECK(c2.profile == 1 && c2.fine_pm10 == 5 && c2.solar_pm == 280 && c2.level_pm == KP_PM_NONE && c2.limit_pm == 583 && c2.strength == 160);
    kp_ring_t r = {.base = KP_RING_THROTTLE, .alert = 1, .fire = 2, .bright = 200, .value_pm = 800, .power_pm = 1100, .mot = KP_MOT_MAX}, r2;
    kp_ring_pack(d, &r);
    kp_ring_unpack(d, &r2);
    CHECK(r2.base == 1 && r2.alert == 1 && r2.fire == 2 && r2.bright == 200 && r2.value_pm == 800 && r2.power_pm == 1100 && r2.mot == KP_MOT_MAX);
    r.base = KP_RING_MAINT; r.mot = KP_MOT_RUN; /* la base et la LED moteur partagent l'octet 0 sans se gêner */
    kp_ring_pack(d, &r);
    kp_ring_unpack(d, &r2);
    CHECK(r2.base == KP_RING_MAINT && r2.mot == KP_MOT_RUN);
    d[0] = KP_RING_THROTTLE; /* émetteur sans LED moteur : éteinte */
    kp_ring_unpack(d, &r2);
    CHECK(r2.base == KP_RING_THROTTLE && r2.mot == KP_MOT_OFF);
    kp_cmd_pack(d, khn_cmd(KHN_CMD_ACK_FIRE, 0));
    CHECK(khn_cmd_code(kp_cmd_unpack(d)) == KHN_CMD_ACK_FIRE);
    kp_cmd_pack(d, khn_cmd(KHN_CMD_FIRE_RESET, 0));
    CHECK(khn_cmd_code(kp_cmd_unpack(d)) == KHN_CMD_FIRE_RESET);
}

/* ------------------------------------------------------------------ anneau */
static int lit(const kh_rgb_t *o)
{
    int n = 0;
    for (int i = 0; i < KH_RING_N; i++) n += (o[i].r | o[i].g | o[i].b) != 0;
    return n;
}
static int total(const kh_rgb_t *o)
{
    int s = 0;
    for (int i = 0; i < KH_RING_N; i++) s += o[i].r + o[i].g + o[i].b;
    return s;
}

/* LED la plus rouge (tête d'un balayage) ; en cas d'égalité la première */
static int head(const kh_rgb_t *o)
{
    int h = 0;
    for (int i = 1; i < KH_RING_N; i++)
        if (o[i].r > o[h].r) h = i;
    return h;
}
/* nombre de LED à au moins la moitié de la luminosité de la tête */
static int bright_leds(const kh_rgb_t *o)
{
    int n = 0;
    const int m = o[head(o)].r;
    for (int i = 0; i < KH_RING_N; i++) n += o[i].r * 2 >= m && o[i].r > 0;
    return n;
}

/* écart angulaire d'une LED au haut de l'écran : géométrie recalculée ici, indépendamment de kh_ring.c (LED 0 à
 * 11,25° du bas, pas de 22,5°, sens horaire ; le haut de l'écran est à 180°) ; signé : négatif = à gauche du haut */
static float from_top(int i)
{
    return 11.25f + 22.5f * (float)i - 180.0f;
}

static void test_ring(void)
{
    kh_rgb_t o[KH_RING_N];
    kp_ring_t r = {.base = KP_RING_THROTTLE, .bright = 255};

    /* silence : consigne, puissance (même en zone OVERRIDE), mode sol et mise en garde n'allument plus rien tant que
     * le voyant moteur est éteint ; seuls les alarmes et le voyant moteur existent */
    const uint8_t bases[] = {KP_RING_OFF, KP_RING_THROTTLE, KP_RING_MAINT};
    for (unsigned b = 0; b < sizeof bases; b++)
        for (int pm = 0; pm <= 900; pm += 150)
            for (int alert = 0; alert <= 1; alert++) {
                r.base = bases[b];
                r.value_pm = (uint16_t)pm;
                r.power_pm = (uint16_t)pm;
                r.alert = (uint8_t)alert;
                r.mot = KP_MOT_OFF;
                kh_ring_render(&r, 0, o);
                CHECK(lit(o) == 0);
                kh_ring_render(&r, 1234, o);
                CHECK(lit(o) == 0);
            }

    /* géométrie : une seule LED, l'une des deux plus proches du haut de l'écran (le haut tombe entre deux LED),
     * à droite de la verticale */
    CHECK(from_top(KH_RING_LED_MOTOR) > 0 && fabsf(from_top(KH_RING_LED_MOTOR)) <= 11.3f);
    for (int i = 0; i < KH_RING_N; i++)
        if (i != KH_RING_LED_MOTOR && i != KH_RING_LED_MOTOR - 1) CHECK(fabsf(from_top(i)) > 11.3f);

    /* moteur en marche (≥ 1 %) : l'unique LED est VERTE, fixe, quels que soient la consigne, le mode et les mises en garde */
    kp_ring_t rn = {.base = KP_RING_THROTTLE, .bright = 255, .mot = KP_MOT_RUN, .value_pm = 700, .power_pm = 700};
    kh_ring_render(&rn, 0, o);
    CHECK(lit(o) == 1);
    CHECK(o[KH_RING_LED_MOTOR].g > 150 && o[KH_RING_LED_MOTOR].g > 2 * o[KH_RING_LED_MOTOR].r && o[KH_RING_LED_MOTOR].g > o[KH_RING_LED_MOTOR].b);
    const int trn = total(o);
    for (int pm = 0; pm <= 1000; pm += 250) { /* la consigne et la puissance du champ ne comptent pas : seul `mot` décide */
        rn.value_pm = rn.power_pm = (uint16_t)pm;
        kh_ring_render(&rn, 1111 + (uint32_t)pm, o);
        CHECK(total(o) == trn && lit(o) == 1);
    }
    rn.alert = 1; /* mise en garde : rien de plus */
    rn.base = KP_RING_MAINT;
    kh_ring_render(&rn, 0, o);
    CHECK(total(o) == trn && lit(o) == 1);

    /* puissance maximale atteinte (≥ 99 %) : c'est la MÊME LED, qui passe au rouge */
    kp_ring_t mx = {.base = KP_RING_THROTTLE, .bright = 255, .mot = KP_MOT_MAX, .value_pm = 1000, .power_pm = 1000};
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 1);
    CHECK(o[KH_RING_LED_MOTOR].r > 150 && o[KH_RING_LED_MOTOR].g < o[KH_RING_LED_MOTOR].r / 2 && o[KH_RING_LED_MOTOR].b < o[KH_RING_LED_MOTOR].r / 2); /* rouge franc */
    const int tmx = total(o);
    kh_ring_render(&mx, 777, o); /* fixe : ni respiration ni balayage */
    CHECK(total(o) == tmx && lit(o) == 1);
    kh_ring_render(&mx, 2000, o);
    CHECK(total(o) == tmx);
    mx.alert = 1; /* une mise en garde ne change rien sur l'anneau */
    kh_ring_render(&mx, 1000, o);
    CHECK(total(o) == tmx);
    mx.alert = 0;
    mx.base = KP_RING_MAINT; /* ni le mode sol : le voyant ne dépend que de `mot` */
    kh_ring_render(&mx, 0, o);
    CHECK(total(o) == tmx);
    mx.base = KP_RING_THROTTLE;
    mx.bright = 0; /* même au minimum, le voyant reste lisible de jour (plancher de luminosité), vert comme rouge */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 1 && o[KH_RING_LED_MOTOR].r >= 150);
    rn.bright = 0;
    kh_ring_render(&rn, 0, o);
    CHECK(lit(o) == 1 && o[KH_RING_LED_MOTOR].g >= 150);
    mx.bright = 255;
    mx.mot = KP_MOT_OFF; /* le moteur arrêté, la LED s'éteint */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 0);
    mx.mot = 9; /* valeur inconnue (émetteur plus récent) : éteint, pas de lumière au hasard */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 0);
    mx.mot = KP_MOT_MAX;

    /* alarme vibratoire : balayage rouge d'une seule tête, horaire, sur 360° ; le fond reste faiblement rouge.
     * Elle prime sur le voyant moteur. */
    mx.alert = 2;
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == KH_RING_N && o[head(o)].r > 100 && o[0].r > o[0].g);
    const int h0 = head(o);
    kh_ring_render(&mx, KH_RING_VIB_PERIOD_MS / 4, o); /* un quart de tour plus tard : quatre LED plus loin, sens horaire */
    CHECK(head(o) == (h0 + 4) % KH_RING_N);
    kh_ring_render(&mx, KH_RING_VIB_PERIOD_MS / 2, o);
    CHECK(head(o) == (h0 + 8) % KH_RING_N);
    CHECK(bright_leds(o) >= 2 && bright_leds(o) <= 8); /* une comète, pas un anneau plein */
    for (int i = 0; i < KH_RING_N; i++) CHECK(o[i].g <= o[i].r && o[i].b <= o[i].r); /* rouge seulement */
    mx.alert = 0;

    /* incendie : prioritaire, même éteint ou en MAINT ; balayage rapide à deux têtes opposées */
    kp_ring_t fr = {.base = KP_RING_OFF, .fire = KP_FIRE_ALARM, .bright = 10};
    kh_ring_render(&fr, 123, o);
    CHECK(lit(o) == KH_RING_N && o[head(o)].r > 100 && o[head(o)].g < o[head(o)].r); /* lisible même de nuit : plancher de luminosité */
    kh_ring_render(&fr, 0, o);
    CHECK(o[0].r == o[KH_RING_N / 2].r && o[0].r == o[head(o)].r); /* deux têtes, à l'opposé l'une de l'autre */
    const int f0 = head(o);
    kh_ring_render(&fr, KH_RING_FIRE_PERIOD_MS / 4, o);
    CHECK(head(o) == (f0 + 4) % KH_RING_N); /* plus rapide que la vibration, même sens */
    fr.fire = KP_FIRE_ACK; /* son coupé : le balayage continue */
    kh_ring_render(&fr, 123, o);
    CHECK(lit(o) == KH_RING_N && o[head(o)].r > 100);
    fr.base = KP_RING_MAINT; /* le mode sol ne masque pas l'incendie */
    kh_ring_render(&fr, 0, o);
    CHECK(o[head(o)].r > 100 && o[head(o)].b < o[head(o)].r);
    fr.base = KP_RING_OFF;
    fr.mot = KP_MOT_MAX; /* l'incendie prime aussi sur le voyant moteur */
    kh_ring_render(&fr, 0, o);
    CHECK(lit(o) == KH_RING_N);
    fr.mot = KP_MOT_OFF;
    fr.fire = KP_FIRE_LATCHED; /* rappel : un seul balayage lent, jamais plein, jamais complètement éteint */
    for (uint32_t t = 0; t < KH_RING_FIRE_LATCHED_PERIOD_MS; t += 150) {
        kh_ring_render(&fr, t, o);
        CHECK(lit(o) >= 1 && lit(o) < KH_RING_N);
    }
    kh_ring_render(&fr, 0, o);
    const int l0 = head(o);
    kh_ring_render(&fr, KH_RING_FIRE_LATCHED_PERIOD_MS / 2, o);
    CHECK(head(o) == (l0 + 8) % KH_RING_N);
    fr.alert = 2; /* l'incendie prime sur l'alarme vibratoire */
    fr.fire = KP_FIRE_ALARM;
    kh_ring_render(&fr, 0, o);
    CHECK(o[0].r == o[KH_RING_N / 2].r);

    /* luminosité : jamais plus que demandé, jamais zéro en alarme */
    kp_ring_t dim = {.base = KP_RING_THROTTLE, .bright = 0, .mot = KP_MOT_MAX, .power_pm = 1000};
    kh_ring_render(&dim, 0, o);
    const int t_dim = total(o);
    dim.bright = 255;
    kh_ring_render(&dim, 0, o);
    CHECK(t_dim <= total(o));
}

/* ------------------------------------------------------------------ LED unique « moteur » */
static void test_motled(void)
{
    kh_motled_t s = {0};
    CHECK(kh_motled_update(&s, 0, false) == KP_MOT_OFF);
    CHECK(kh_motled_update(&s, NAN, false) == KP_MOT_OFF); /* mesure absente : éteinte, jamais verte */
    CHECK(kh_motled_update(&s, 8, false) == KP_MOT_OFF); /* sous le seuil de marche (1 % de 6 kW ≈ 60 W) */
    CHECK(kh_motled_update(&s, 20, false) == KP_MOT_RUN); /* moteur en marche : verte */
    CHECK(kh_motled_update(&s, 10, false) == KP_MOT_RUN); /* hystérésis : ne retombe pas tout de suite */
    CHECK(kh_motled_update(&s, 4, false) == KP_MOT_OFF);
    CHECK(kh_motled_update(&s, 600, false) == KP_MOT_RUN);
    CHECK(kh_motled_update(&s, 985, false) == KP_MOT_RUN); /* sous le seuil de puissance maximale */
    CHECK(kh_motled_update(&s, 995, false) == KP_MOT_MAX); /* puissance maximale : la LED passe au rouge */
    CHECK(kh_motled_update(&s, 1000, false) == KP_MOT_MAX); /* pleine puissance : jamais plus de 1000 ‰ */
    CHECK(kh_motled_update(&s, 970, false) == KP_MOT_MAX); /* hystérésis : pas de scintillement autour de la limite */
    CHECK(kh_motled_update(&s, 950, false) == KP_MOT_RUN);
    CHECK(kh_motled_update(&s, 1000, true) == KP_MOT_OFF); /* coupure générale : éteinte quelle que soit la mesure */
    CHECK(kh_motled_update(&s, 600, false) == KP_MOT_RUN); /* et repart proprement après */

    /* sans scintillement : une puissance qui bruite de ±15 ‰ autour de 975 ‰ ne fait qu'un seul changement ;
     * ±3 ‰ autour de 1 % (le seuil de marche) non plus */
    kh_motled_t h = {0};
    int changes = 0, prev = kh_motled_update(&h, 600, false);
    for (int i = 0; i < 200; i++) {
        const float p = 975.0f + ((i * 37) % 31 - 15);
        const int st = kh_motled_update(&h, p, false);
        changes += st != prev;
        prev = st;
    }
    CHECK(changes <= 1);
    kh_motled_t hr = {0};
    changes = 0;
    prev = kh_motled_update(&hr, 3, false);
    for (int i = 0; i < 200; i++) {
        const float p = 8.0f + ((i * 37) % 7 - 3);
        const int st = kh_motled_update(&hr, p, false);
        changes += st != prev;
        prev = st;
    }
    CHECK(changes <= 1);

    /* de bout en bout : la demande d'anneau porte l'état, la coupure générale l'éteint */
    kh_alerts_t none = {0};
    kh_panel_view_t v = {.mode = KH_MODE_VOL, .known = true, .fresh = true, .prop_known = true};
    kh_motled_t st = {0};
    kp_ring_t rq;
    kh_facade_ring(&none, &v, 40.0f, 400, 255, &rq);
    kh_facade_motled(&st, &v, 400, &rq);
    CHECK(rq.mot == KP_MOT_RUN);
    kh_rgb_t ro[KH_RING_N];
    kh_ring_render(&rq, 0, ro);
    CHECK(lit(ro) == 1 && ro[KH_RING_LED_MOTOR].g > 150); /* moteur en marche : la LED du haut, verte */
    kh_facade_ring(&none, &v, 100.0f, 1000, 255, &rq);
    kh_facade_motled(&st, &v, 1000, &rq);
    CHECK(rq.mot == KP_MOT_MAX);
    kh_ring_render(&rq, 0, ro);
    CHECK(lit(ro) == 1 && ro[KH_RING_LED_MOTOR].r > 150 && ro[KH_RING_LED_MOTOR].g < 100); /* puissance maximale : la même LED, rouge */
    v.prop_cut = true;
    kh_facade_ring(&none, &v, 100.0f, 1000, 255, &rq);
    kh_facade_motled(&st, &v, 1000, &rq);
    CHECK(rq.mot == KP_MOT_OFF);
    kh_ring_render(&rq, 0, ro);
    CHECK(lit(ro) == 0); /* coupure générale : éteint */

    /* simulation : le « maître » simulé ne délivre plus de puissance quand l'interrupteur du haut coupe tout */
    kh_model_t m;
    kh_model_init(&m);
    kh_demo_set_throttle(80.0f);
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    float w = 0;
    int64_t t = 0;
    for (; t < 8000; t += 100) {
        khn_frame_t f[KHN_MAX_FRAMES];
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        const khn_hdr_t h = {.version = KHN_VERSION, .type = KHN_T_CAN_BATCH, .count = (uint8_t)n, .flags = KHN_HF_DEMO};
        kh_model_apply_packet(&m, &h, f, n, -50, t);
    }
    CHECK(kh_power_total(&m, t, &w) && w > 2000.0f);
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_CUT);
    for (int64_t end = t + 8000; t < end; t += 100) {
        khn_frame_t f[KHN_MAX_FRAMES];
        const int n = kh_demo_frames(t, f, KHN_MAX_FRAMES);
        const khn_hdr_t h = {.version = KHN_VERSION, .type = KHN_T_CAN_BATCH, .count = (uint8_t)n, .flags = KHN_HF_DEMO};
        kh_model_apply_packet(&m, &h, f, n, -50, t);
    }
    CHECK(kh_power_total(&m, t, &w) && w < 100.0f);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON); /* état de départ de la simulation */
    kh_demo_set_throttle(0.0f);
}


/* ------------------------------------------------------------------ alertes et demande d'anneau */
static void test_alerts(void)
{
    kh_model_t m;
    kh_panel_view_t v;
    kh_energy_t e = {.batt_ok = true, .soc_pct = 80, .level_h = 3, .solar_ok = true};
    kh_alerts_t a;
    kh_model_init(&m);
    memset(&v, 0, sizeof v);
    kh_alerts(&m, &v, &e, false, 1000, &a);
    CHECK(a.level == 0);
    /* la zone « OVERRIDE » (au-delà de 3,5 kW) n'est pas une mise en garde : kh_alerts ne reçoit même pas la puissance,
     * la couleur de la jauge et le mot OVERRIDE portent l'information (charge mentale du pilote) */
    e.soc_pct = 14;
    kh_alerts(&m, &v, &e, false, 1000, &a);
    CHECK(a.level == 1 && a.soc_low);
    e.soc_pct = 20;
    kh_alerts(&m, &v, &e, false, 1000, &a);
    CHECK(a.level == 0 && !a.soc_low);
    e.level_h = 0.4f;
    kh_alerts(&m, &v, &e, false, 1000, &a);
    CHECK(a.level == 1 && a.endurance_low);
    e.level_h = INFINITY;
    kh_alerts(&m, &v, &e, false, 1000, &a);
    CHECK(a.level == 0);
    /* liaison perdue seulement si un maître est attendu */
    kh_alerts(&m, &v, &e, true, 1000, &a);
    CHECK(a.level == 1 && a.link_lost);
    v.sw_fault = true;
    kh_alerts(&m, &v, &e, false, 1000, &a);
    CHECK(a.level == 1 && a.sw_fault);
    v.sw_fault = false;
    /* alarme vibratoire en attente = rouge, au-dessus de tout */
    m.alarm_pending = true;
    kh_alerts(&m, &v, &e, true, 1000, &a);
    CHECK(a.level == 2 && a.vib_alarm);

    /* demande d'anneau */
    kp_ring_t r;
    kh_panel_view_t vf = {.maint = false, .fire = KP_FIRE_ACK};
    kh_facade_ring(&a, &vf, 50.0f, 600, 200, &r);
    CHECK(r.base == KP_RING_THROTTLE && r.alert == 2 && r.fire == KP_FIRE_ACK && r.bright == 200 && r.value_pm == 500 && r.power_pm == 600);
    kh_panel_view_t vm = {.maint = true};
    kh_alerts_t none = {0};
    kh_facade_ring(&none, &vm, 150.0f, 9999, 255, &r); /* jamais plus de 100 % : bornées à 1000 ‰ */
    CHECK(r.base == KP_RING_MAINT && r.alert == 0 && r.value_pm == 1000 && r.power_pm == 1000);
    kh_facade_ring(&none, &vm, -5.0f, NAN, 255, &r);
    CHECK(r.value_pm == 0 && r.power_pm == 0);
}

/* ------------------------------------------------------------------ échelle de puissance */
static void test_pscale(void)
{
    kh_pscale_t s;
    kh_pscale_init(&s, 3500, 6000);
    CHECK(s.limit_pm == 583 && s.ref_w == 3500 && s.max_w == 6000);
    CHECK(fabsf(kh_pscale_pm(&s, 3500) - 583.3f) < 0.5f);
    CHECK(kh_pscale_pm(&s, 6000) == 1000.0f);
    CHECK(kh_pscale_pm(&s, 9000) == 1000.0f); /* on ne dépasse jamais 100 % : on peut tirer plus, on n'affiche pas plus */
    CHECK(kh_pscale_pm(&s, -200) == 0.0f && kh_pscale_pm(&s, NAN) == 0.0f && kh_pscale_pm(&s, 0) == 0.0f);
    kh_pscale_init(&s, 0, 0); /* réglages absents : valeurs par défaut */
    CHECK(s.ref_w == KH_POWER_REF_W_DEFAULT && s.max_w == KH_POWER_MAX_W_DEFAULT && s.limit_pm == 583);
    kh_pscale_init(&s, 5000, 4000); /* pleine puissance sous la référence : relevée, pas de zone OVERRIDE */
    CHECK(s.max_w == 5000 && s.limit_pm == 1000);
    kh_pscale_init(&s, 3500, 5900); /* 2 × 2950 W */
    CHECK(s.limit_pm == 593);

    /* de bout en bout : les ‰ restent à 1000 au plus ; l'anneau ne montre ni arc vert ni ambre (la jauge de l'écran le
     * fait) : une seule LED, verte dès que le moteur tourne (même en zone OVERRIDE), rouge à la pleine puissance */
    kh_pscale_init(&s, 3500, 6000);
    kh_alerts_t none = {0};
    kh_panel_view_t v = {.mode = KH_MODE_VOL, .known = true, .fresh = true, .prop_known = true};
    kp_ring_t rq;
    kh_rgb_t o[KH_RING_N];
    kh_motled_t ms = {0};
    kh_facade_ring(&none, &v, 50.0f, kh_pscale_pm(&s, 3000), 255, &rq); /* 3 kW : zone verte */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 3000), &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 1 && o[KH_RING_LED_MOTOR].g > 150 && rq.power_pm == 500);
    kh_facade_ring(&none, &v, 100.0f, kh_pscale_pm(&s, 5500), 255, &rq); /* 5,5 kW : OVERRIDE (ambre sur l'écran) */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 5500), &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 1 && o[KH_RING_LED_MOTOR].g > 150 && rq.power_pm == 917); /* ... toujours la LED verte : ni ambre ni rouge */
    kh_facade_ring(&none, &v, 100.0f, kh_pscale_pm(&s, 6000), 255, &rq); /* pleine puissance */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 6000), &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 1 && o[KH_RING_LED_MOTOR].r > 150 && rq.power_pm == 1000);
    kh_facade_ring(&none, &v, 100.0f, kh_pscale_pm(&s, 8000), 255, &rq); /* au-delà de la pleine puissance : bornée */
    CHECK(rq.power_pm == 1000 && rq.value_pm == 1000);
    /* l'information passe par la couleur à l'écran, pas par une alerte : aucun niveau, aucune pulsation */
    CHECK(rq.alert == 0);
}

/* ------------------------------------------------------------------ crans */
static void test_haptic(void)
{
    kh_pscale_t sc;
    kh_pscale_init(&sc, 3500, 6000);
    kh_energy_t e = {.solar_ok = true, .solar_w = 1200};
    kh_energy_cfg_t cfg = {.level_w = 2100};
    kp_knob_cfg_t c;
    kh_haptic_profile(&e, &cfg, &sc, 160, &c);
    CHECK(c.profile == KP_KNOB_THROTTLE && c.solar_pm == 200 && c.level_pm == 350 && c.limit_pm == 583 && c.strength == 160 &&
          c.fine_pm10 == KH_KNOB_FINE_PM10);

    kh_detent_t d[40];
    int n = kh_haptic_detents(&c, d, 40);
    CHECK(n >= 10 && n <= 40);
    CHECK(d[0].pm == 0 && d[0].kind == KH_DET_ZERO);
    CHECK(d[n - 1].pm == 583 && d[n - 1].kind == KH_DET_LIMIT); /* le cran dur est à la fin de la zone verte, pas à 100 % */
    int sol = 0, lev = 0;
    for (int i = 0; i < n; i++) {
        if (i) CHECK(d[i].pm > d[i - 1].pm); /* triés, sans doublon */
        CHECK(d[i].pm <= 583);               /* aucun cran dans la zone OVERRIDE */
        sol += d[i].kind == KH_DET_SOLAR && d[i].pm == 200;
        lev += d[i].kind == KH_DET_LEVEL && d[i].pm == 350;
    }
    CHECK(sol == 1 && lev == 1);

    /* soleil introuvable : pas de cran « soleil » */
    e.solar_ok = false;
    kh_haptic_profile(&e, &cfg, &sc, 160, &c);
    CHECK(c.solar_pm == KP_PM_NONE);
    n = kh_haptic_detents(&c, d, 40);
    for (int i = 0; i < n; i++) CHECK(d[i].kind != KH_DET_SOLAR);
    /* soleil au-delà de la course : pas de cran */
    e.solar_ok = true;
    e.solar_w = 9000;
    kh_haptic_profile(&e, &cfg, &sc, 160, &c);
    CHECK(c.solar_pm == KP_PM_NONE);
    /* soleil dans la zone OVERRIDE : dans la course mais pas de cran (la zone ambre n'en a pas) */
    e.solar_w = 4000;
    kh_haptic_profile(&e, &cfg, &sc, 160, &c);
    n = kh_haptic_detents(&c, d, 40);
    for (int i = 0; i < n; i++) CHECK(d[i].kind != KH_DET_SOLAR);
    /* échelle invalide : aucun cran, pas de zone OVERRIDE */
    const kh_pscale_t bad = {0};
    kh_haptic_profile(&e, &cfg, &bad, 160, &c);
    CHECK(c.solar_pm == KP_PM_NONE && c.level_pm == KP_PM_NONE && kh_haptic_limit(&c) == 1000);
    kh_haptic_profile(&e, &cfg, NULL, 160, &c); /* sans échelle : valeurs par défaut */
    CHECK(c.limit_pm == 583);

    /* force : le rappel pointe toujours vers le cran le plus proche, et s'annule sur les crans */
    e.solar_w = 1200;
    kh_haptic_profile(&e, &cfg, &sc, 255, &c);
    n = kh_haptic_detents(&c, d, 40);
    for (int i = 0; i < n; i++) CHECK(fabsf(kh_haptic_force(&c, (float)d[i].pm)) < 1e-3f);
    for (int i = 0; i + 1 < n; i++) {
        const float a = d[i].pm, b = d[i + 1].pm;
        CHECK(kh_haptic_force(&c, a + (b - a) * 0.25f) < 0.0f); /* vers le cran bas */
        CHECK(kh_haptic_force(&c, a + (b - a) * 0.75f) > 0.0f); /* vers le cran haut */
    }
    for (float pm = 0; pm <= (float)KH_KNOB_MAX_PM; pm += 1.0f) CHECK(fabsf(kh_haptic_force(&c, pm)) <= 1.0f);
    /* zone OVERRIDE : on repousse vers la limite, de plus en plus fort, et la pleine puissance est une butée */
    CHECK(kh_haptic_force(&c, 600) < 0.0f && kh_haptic_force(&c, 800) < 0.0f && kh_haptic_force(&c, 1000) <= -0.99f);
    CHECK(fabsf(kh_haptic_force(&c, 800)) > fabsf(kh_haptic_force(&c, 590)));
    CHECK(kh_haptic_override(&c, 584.0f) && !kh_haptic_override(&c, 583.0f) && !kh_haptic_override(&c, 200.0f));
    /* le cran dur de la limite est plus ferme qu'un cran fin */
    float fine = 0, hard = 0;
    for (float pm = 205; pm <= 245; pm += 0.5f) fine = fmaxf(fine, fabsf(kh_haptic_force(&c, pm)));
    for (float pm = 550; pm <= 583; pm += 0.5f) hard = fmaxf(hard, fabsf(kh_haptic_force(&c, pm)));
    CHECK(hard > fine);
    /* la force suit le réglage de puissance */
    kp_knob_cfg_t weak = c;
    weak.strength = 80;
    CHECK(fabsf(kh_haptic_force(&weak, 570)) < fabsf(kh_haptic_force(&c, 570)));
    /* profil libre ou verrouillé : le STM32 décide, aucun cran calculé */
    kp_knob_cfg_t fr = c;
    fr.profile = KP_KNOB_FREE;
    CHECK(kh_haptic_force(&fr, 123) == 0.0f && kh_haptic_detents(&fr, d, 40) == 0);
    fr.profile = KP_KNOB_LOCKED;
    CHECK(kh_haptic_force(&fr, 123) == 0.0f);

    /* étiquettes */
    CHECK(strcmp(kh_haptic_label(&c, 0), "ARRET") == 0);
    CHECK(strcmp(kh_haptic_label(&c, 205), "SOLEIL") == 0);
    CHECK(strcmp(kh_haptic_label(&c, 352), "PALIER") == 0);
    CHECK(strcmp(kh_haptic_label(&c, 583), "LIMITE") == 0);
    CHECK(kh_haptic_label(&c, 400) == NULL); /* cran fin : pas d'étiquette */
    /* soleil et palier au même endroit : un seul cran marqué */
    kp_knob_cfg_t same = c;
    same.solar_pm = same.level_pm = 400;
    n = kh_haptic_detents(&same, d, 40);
    int marked = 0;
    for (int i = 0; i < n; i++) marked += d[i].pm == 400 && d[i].kind != KH_DET_FINE;
    CHECK(marked == 1);
    /* tampon trop petit : pas de débordement */
    CHECK(kh_haptic_detents(&c, d, 3) == 3);

    /* limite à 100 % (pleine puissance = référence) : pas de zone OVERRIDE, le cran dur est en fin de course */
    kh_pscale_t one;
    kh_pscale_init(&one, 3500, 3500);
    kh_haptic_profile(&e, &cfg, &one, 255, &c);
    n = kh_haptic_detents(&c, d, 40);
    CHECK(c.limit_pm == 1000 && d[n - 1].pm == 1000 && d[n - 1].kind == KH_DET_LIMIT);
    CHECK(!kh_haptic_override(&c, 1000.0f) && kh_haptic_force(&c, 1000.0f) <= -0.99f);
    /* trame sans limite (0 ou hors échelle) : même chose, jamais de division par zéro */
    c.limit_pm = 0;
    CHECK(kh_haptic_limit(&c) == 1000);
    c.limit_pm = 4000;
    CHECK(kh_haptic_limit(&c) == 1000);
}

/* ------------------------------------------------------------------ liaison filaire */
typedef struct {
    int n;
    uint8_t last[KHN_PAYLOAD_MAX];
    size_t len;
    uint16_t seqs[200];
} sink_t;
static void on_pkt(const uint8_t *p, size_t len, void *ctx)
{
    sink_t *s = ctx;
    khn_hdr_t h;
    khn_frame_t f[KHN_MAX_FRAMES];
    if (khn_unpack(p, len, &h, f, KHN_MAX_FRAMES) >= 0 && s->n < 200) s->seqs[s->n] = h.seq;
    memcpy(s->last, p, len);
    s->len = len;
    s->n++;
}

static size_t make_pkt(uint8_t *out, uint16_t seq, int frames)
{
    khn_frame_t f[KHN_MAX_FRAMES];
    memset(f, 0, sizeof f);
    for (int i = 0; i < frames; i++) {
        f[i].id = (uint16_t)(0x680 + i);
        f[i].dlc = 8;
        for (int k = 0; k < 8; k++) f[i].data[k] = (uint8_t)(seq + i * 3 + k);
    }
    return kh_wire_encode_frames(out, KH_WIRE_MAX, seq, 0, f, (size_t)frames);
}

static void test_wire(void)
{
    /* valeur de contrôle du CRC-16/CCITT-FALSE */
    CHECK(kh_wire_crc16((const uint8_t *)"123456789", 9) == 0x29B1);

    uint8_t w[KH_WIRE_MAX];
    size_t n = make_pkt(w, 7, 20);
    CHECK(n == KHN_HDR_LEN + 20 * KHN_FRAME_MAX_LEN + KH_WIRE_OVERHEAD || n > 0);
    CHECK(n <= KH_WIRE_MAX);
    sink_t s = {0};
    kh_wire_dec_t d;
    kh_wire_init(&d);
    kh_wire_feed(&d, w, n, on_pkt, &s);
    CHECK(s.n == 1 && s.seqs[0] == 7 && d.frames == 1 && d.crc_err == 0);
    /* octet par octet */
    kh_wire_init(&d);
    s.n = 0;
    for (size_t i = 0; i < n; i++) kh_wire_feed(&d, &w[i], 1, on_pkt, &s);
    CHECK(s.n == 1);
    /* encodage hors limites */
    CHECK(kh_wire_encode(w, sizeof w, w, 0) == 0);
    CHECK(kh_wire_encode(w, 4, (const uint8_t *)"abc", 3) == 0);
    uint8_t big[KHN_PAYLOAD_MAX + 1] = {0};
    CHECK(kh_wire_encode(w, sizeof w, big, sizeof big) == 0);

    /* flux de 100 paquets, bruit entre eux, découpage aléatoire */
    uint8_t stream[100 * 260 + 4000];
    size_t sn = 0;
    srand(12345);
    for (int i = 0; i < 100; i++) {
        const int noise = rand() % 5;
        for (int k = 0; k < noise; k++) stream[sn++] = (uint8_t)rand();
        const size_t pn = make_pkt(w, (uint16_t)(1000 + i), 1 + rand() % 20);
        memcpy(stream + sn, w, pn);
        sn += pn;
    }
    kh_wire_init(&d);
    memset(&s, 0, sizeof s);
    for (size_t i = 0; i < sn;) {
        size_t chunk = 1 + (size_t)(rand() % 40);
        if (i + chunk > sn) chunk = sn - i;
        kh_wire_feed(&d, stream + i, chunk, on_pkt, &s);
        i += chunk;
    }
    /* le bruit ne contient presque jamais un faux SOF : tous les paquets doivent ressortir dans l'ordre */
    CHECK(s.n >= 98);
    for (int i = 1; i < s.n && i < 200; i++) CHECK(s.seqs[i] > s.seqs[i - 1]);

    /* un paquet abîmé ne bloque pas les suivants */
    uint8_t a[KH_WIRE_MAX], b[KH_WIRE_MAX], c[KH_WIRE_MAX], two[3 * KH_WIRE_MAX];
    const size_t na = make_pkt(a, 1, 5), nb = make_pkt(b, 2, 5), nc = make_pkt(c, 3, 5);
    b[10] ^= 0x40;
    memcpy(two, a, na);
    memcpy(two + na, b, nb);
    memcpy(two + na + nb, c, nc);
    kh_wire_init(&d);
    memset(&s, 0, sizeof s);
    kh_wire_feed(&d, two, na + nb + nc, on_pkt, &s);
    CHECK(s.n == 2 && s.seqs[0] == 1 && s.seqs[1] == 3 && d.crc_err >= 1);
    /* paquet tronqué suivi d'un bon : on retrouve le bon */
    kh_wire_init(&d);
    memset(&s, 0, sizeof s);
    kh_wire_feed(&d, a, na - 6, on_pkt, &s);
    kh_wire_feed(&d, c, nc, on_pkt, &s);
    CHECK(s.n >= 1 && s.seqs[s.n - 1] == 3);
    /* un SOF dans les données d'un paquet ne fait pas perdre le paquet */
    {
        uint8_t pl[40];
        memset(pl, 0, sizeof pl);
        pl[0] = KH_WIRE_SOF0;
        pl[1] = KH_WIRE_SOF1;
        pl[2] = 3;
        uint8_t fr[60];
        const size_t fn = kh_wire_encode(fr, sizeof fr, pl, sizeof pl);
        sink_t s2 = {0};
        kh_wire_init(&d);
        kh_wire_feed(&d, fr, fn, on_pkt, &s2);
        CHECK(s2.n == 1 && s2.len == sizeof pl && memcmp(s2.last, pl, sizeof pl) == 0);
    }
    /* poubelle pure : aucun paquet, aucune faute mémoire */
    kh_wire_init(&d);
    memset(&s, 0, sizeof s);
    for (int i = 0; i < 20000; i++) {
        uint8_t g[7];
        for (int k = 0; k < 7; k++) g[k] = (uint8_t)(rand() % 3 == 0 ? KH_WIRE_SOF0 : rand());
        kh_wire_feed(&d, g, sizeof g, on_pkt, &s);
    }
    CHECK(d.n <= KH_WIRE_MAX);
}

/* ------------------------------------------------------------------ procédure thermique */
/* banc : machine à états + un « avion » minimal (puissance qui retombe à la coupure, contacteurs qui répondent en 300 ms) */
typedef struct {
    kh_thermal_t s;
    kh_thermal_in_t in;
    int64_t t, t_batt, t_pv;
    kh_thermal_out_t out;
    int visited[8]; /* ordre des phases rencontrées */
    int nvisited;
    int max_jump;   /* plus grand saut de phase en un pas (hors emballement et retours) */
} th_rig_t;

static void rig_init(th_rig_t *r)
{
    memset(r, 0, sizeof *r);
    kh_thermal_init(&r->s, NULL);
    r->in = (kh_thermal_in_t){.t_c10 = {300, 400, 350}, .power_w = 3000.0f};
    r->t = 10000;
    r->visited[r->nvisited++] = KP_THP_OK;
}

static void rig_run(th_rig_t *r, int ms)
{
    for (int done = 0; done < ms; done += 100) {
        r->t += 100;
        const uint8_t before = r->s.phase;
        kh_thermal_step(&r->s, &r->in, r->t);
        r->out = kh_thermal_outputs(&r->s);
        if (r->s.phase != before) {
            if (r->s.phase != KP_THP_RUNAWAY && r->s.phase > before && r->s.phase - before > r->max_jump) r->max_jump = r->s.phase - before;
            if (r->nvisited < 8) r->visited[r->nvisited++] = r->s.phase;
        }
        /* l'avion obéit : la puissance retombe, les contacteurs suivent avec 300 ms de retard */
        if (r->out.cut_power) r->in.power_w *= 0.6f;
        if (r->out.open_batt) {
            if (!r->t_batt) r->t_batt = r->t;
            if (r->t - r->t_batt >= 300) r->in.batt_open = true;
        } else {
            r->t_batt = 0;
            r->in.batt_open = false;
        }
        if (r->out.open_pv) {
            if (!r->t_pv) r->t_pv = r->t;
            if (r->t - r->t_pv >= 300) r->in.pv_open = true;
        } else {
            r->t_pv = 0;
            r->in.pv_open = false;
        }
    }
}

static void test_thermal(void)
{
    /* trame : aller-retour, drapeaux dans le quartet haut de l'octet 6 */
    {
        kp_therm_t a = {.t_c10 = {-123, 678, KP_I16_INVALID}, .culprit = KP_THS_CTRL, .flags = KP_THF_BATT_OPEN | KP_THF_PV_OPEN, .phase = KP_THP_RUNAWAY};
        uint8_t d[8];
        kp_therm_pack(d, &a);
        kp_therm_t b;
        kp_therm_unpack(d, &b);
        CHECK(b.t_c10[0] == -123 && b.t_c10[1] == 678 && b.t_c10[2] == KP_I16_INVALID);
        CHECK(b.culprit == KP_THS_CTRL && b.flags == 3 && b.phase == KP_THP_RUNAWAY);
        CHECK(d[6] == 0x33 && d[7] == KP_THP_RUNAWAY);
        CHECK(KP_ID_THERM == 0x683 && KP_ID_THERM != KP_ID_PANEL && KP_ID_THERM != KP_ID_BATT && KP_ID_THERM != KP_ID_SOLAR);
    }
    kh_thermal_cfg_t cfg;
    kh_thermal_cfg_default(&cfg);
    CHECK(cfg.alarm_c10[KP_TH_BATT] == 650 && cfg.cool_hyst_c10 == 100);
    for (int i = 0; i < KP_TH_N; i++) CHECK(cfg.alarm_c10[i] < cfg.runaway_c10[i] && cfg.rise_c10[i] > 0);

    th_rig_t r;
    /* 1. rien tant que tout est sous les seuils */
    rig_init(&r);
    rig_run(&r, 60000);
    CHECK(r.s.phase == KP_THP_OK && !r.out.cut_power && !r.out.open_batt && !r.out.open_pv && !r.out.alarm);
    CHECK(!kh_thermal_active(&r.s));

    /* 2. dépassement bref (< 1 s) : pas de déclenchement ; au-delà : déclenchement, batterie fautive */
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 700;
    rig_run(&r, 800);
    CHECK(r.s.phase == KP_THP_OK);
    r.in.t_c10[KP_TH_BATT] = 600;
    rig_run(&r, 2000);
    CHECK(r.s.phase == KP_THP_OK);
    r.in.t_c10[KP_TH_BATT] = 700;
    rig_run(&r, 1200);
    CHECK(r.s.phase != KP_THP_OK && r.s.culprit == KP_THS_BATT && r.out.cut_power && r.out.alarm);
    CHECK(r.s.t_trig_c10 == 700);

    /* 3. la procédure suit l'ordre, une étape à la fois, au moins 1,5 s chacune, jamais en avance sur les contacteurs */
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 700;
    int64_t t_cut = 0;
    int phase_t[8] = {0}; /* instant d'entrée dans chaque phase */
    for (int i = 0; i < 400; i++) {
        const uint8_t before = r.s.phase;
        rig_run(&r, 100);
        if (r.s.phase != before) {
            phase_t[r.s.phase] = (int)(r.t - 10000);
            if (r.s.phase == KP_THP_CUT) t_cut = r.t;
            if (r.s.phase == KP_THP_BATT_OFF) CHECK(r.in.batt_open);
            if (r.s.phase == KP_THP_PV_OFF) CHECK(r.in.pv_open);
        }
        if (r.s.phase == KP_THP_CUT || r.s.phase == KP_THP_BATT_OFF) CHECK(r.out.cut_power);
        /* la batterie ne s'ouvre qu'une fois la puissance retombée (ou après 2 s) */
        if (r.out.open_batt) CHECK(r.in.power_w <= KH_TH_POWER_ZERO_W || r.t - t_cut >= KH_TH_CUT_WAIT_MS);
        /* le solaire ne s'ouvre qu'après la batterie */
        if (r.out.open_pv) CHECK(r.out.open_batt && r.in.batt_open);
    }
    CHECK(r.nvisited == 5);
    CHECK(r.visited[1] == KP_THP_CUT && r.visited[2] == KP_THP_BATT_OFF && r.visited[3] == KP_THP_PV_OFF && r.visited[4] == KP_THP_LAND);
    CHECK(r.max_jump == 1);
    CHECK(phase_t[KP_THP_BATT_OFF] - phase_t[KP_THP_CUT] >= KH_TH_DWELL_MS);
    CHECK(phase_t[KP_THP_PV_OFF] - phase_t[KP_THP_BATT_OFF] >= KH_TH_DWELL_MS);
    CHECK(phase_t[KP_THP_LAND] - phase_t[KP_THP_PV_OFF] >= KH_TH_DWELL_MS);
    CHECK(r.s.phase == KP_THP_LAND && r.out.cut_power && r.out.open_batt && r.out.open_pv && r.out.alarm);
    CHECK(r.in.power_w < KH_TH_POWER_ZERO_W);

    /* 4. température qui redescend : COOLING sous (seuil − 10 °C), hystérésis, retour à LAND si elle remonte */
    r.in.t_c10[KP_TH_BATT] = 600; /* sous le seuil mais pas assez */
    rig_run(&r, 5000);
    CHECK(r.s.phase == KP_THP_LAND);
    r.in.t_c10[KP_TH_BATT] = 540;
    rig_run(&r, 300);
    CHECK(r.s.phase == KP_THP_COOLING && !r.out.alarm && r.out.cut_power && r.out.open_batt && r.out.open_pv);
    r.in.t_c10[KP_TH_BATT] = 620; /* dans l'hystérésis : on reste en COOLING */
    rig_run(&r, 3000);
    CHECK(r.s.phase == KP_THP_COOLING);
    r.in.t_c10[KP_TH_BATT] = 655; /* retour au seuil : LAND */
    rig_run(&r, 300);
    CHECK(r.s.phase == KP_THP_LAND && r.out.alarm);
    r.in.t_c10[KP_TH_BATT] = 500;
    rig_run(&r, 300);
    CHECK(r.s.phase == KP_THP_COOLING);

    /* 5. remise à zéro : seulement froid, détecteur muet ; les commandes retombent */
    r.in.reset = true;
    r.in.t_c10[KP_TH_BATT] = 600;
    rig_run(&r, 200);
    CHECK(r.s.phase == KP_THP_COOLING); /* trop chaud */
    r.in.t_c10[KP_TH_BATT] = 500;
    r.in.detector = true;
    rig_run(&r, 200);
    CHECK(r.s.phase != KP_THP_OK); /* détecteur actif */
    r.in.detector = false;
    r.in.t_c10[KP_TH_MOTOR] = 1190; /* une autre source encore chaude */
    rig_run(&r, 200);
    CHECK(r.s.phase != KP_THP_OK);
    r.in.t_c10[KP_TH_MOTOR] = 400;
    rig_run(&r, 200);
    CHECK(r.s.phase == KP_THP_OK && !r.out.cut_power && !r.out.open_batt && !r.out.open_pv && !r.out.alarm && r.s.culprit == KP_THS_NONE);
    r.in.reset = false;
    rig_run(&r, 500);
    CHECK(r.s.phase == KP_THP_OK && !r.in.batt_open && !r.in.pv_open); /* les contacteurs sont relâchés */

    /* 6. emballement par la montée : elle continue après la coupure (batterie : +5 °C) */
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 700;
    rig_run(&r, 1200);
    CHECK(r.s.phase == KP_THP_CUT);
    r.in.t_c10[KP_TH_BATT] = 740; /* + 4 °C pendant le premier délai : pas encore une conclusion */
    rig_run(&r, 1000);
    CHECK(r.s.phase != KP_THP_RUNAWAY);
    r.in.t_c10[KP_TH_BATT] = 760; /* le délai d'établissement (3 s) est passé : elle continue à monter */
    rig_run(&r, 3000);
    CHECK(r.s.phase == KP_THP_RUNAWAY && r.out.cut_power && r.out.open_batt && r.out.open_pv && r.out.alarm);
    /* mémorisé : même froide, elle reste en RUNAWAY ; la remise à zéro n'est prise que froid */
    r.in.t_c10[KP_TH_BATT] = 300;
    rig_run(&r, 20000);
    CHECK(r.s.phase == KP_THP_RUNAWAY);
    r.in.reset = true;
    r.in.t_c10[KP_TH_BATT] = 560;
    rig_run(&r, 200);
    CHECK(r.s.phase == KP_THP_RUNAWAY);
    r.in.t_c10[KP_TH_BATT] = 540;
    rig_run(&r, 200);
    CHECK(r.s.phase == KP_THP_OK);

    /* 7. emballement par le seuil absolu : immédiat, même avant le délai d'établissement, et pour n'importe quelle source */
    for (int src = 0; src < KP_TH_N; src++) {
        rig_init(&r);
        r.in.t_c10[src] = (int16_t)(cfg.alarm_c10[src] + 20);
        rig_run(&r, 1200);
        CHECK(r.s.phase == KP_THP_CUT);
        r.in.t_c10[(src + 1) % KP_TH_N] = cfg.runaway_c10[(src + 1) % KP_TH_N];
        rig_run(&r, 100);
        CHECK(r.s.phase == KP_THP_RUNAWAY && r.out.open_batt && r.out.open_pv);
    }
    /* la montée est propre à chaque source : moteurs +20 °C, pas +5 */
    rig_init(&r);
    r.in.t_c10[KP_TH_MOTOR] = 1210;
    rig_run(&r, 1200);
    CHECK(r.s.culprit == KP_THS_MOTOR);
    r.in.t_c10[KP_TH_MOTOR] = 1260; /* +5 °C seulement */
    rig_run(&r, 5000);
    CHECK(r.s.phase != KP_THP_RUNAWAY);
    r.in.t_c10[KP_TH_MOTOR] = 1420; /* +21 °C */
    rig_run(&r, 300);
    CHECK(r.s.phase == KP_THP_RUNAWAY);

    /* 8. le fautif est la source la plus en dépassement */
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 800;   /* +15 °C */
    r.in.t_c10[KP_TH_MOTOR] = 1250; /* +5 °C */
    rig_run(&r, 1200);
    CHECK(r.s.culprit == KP_THS_BATT);
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 700;   /* +5 °C */
    r.in.t_c10[KP_TH_CTRL] = 1200;  /* +20 °C */
    rig_run(&r, 1200);
    CHECK(r.s.culprit == KP_THS_CTRL);

    /* 9. détecteur seul : immédiat, sans température ; le son suit le détecteur ; COOLING après 10 s de silence */
    rig_init(&r);
    r.in.detector = true;
    rig_run(&r, 100);
    CHECK(r.s.phase == KP_THP_CUT && r.s.culprit == KP_THS_DETECTOR && r.s.t_trig_c10 == KP_I16_INVALID && r.out.alarm && r.out.cut_power);
    rig_run(&r, 8000);
    CHECK(r.s.phase == KP_THP_LAND && r.out.alarm);
    r.in.detector = false;
    rig_run(&r, 100);
    CHECK(!r.out.alarm); /* kh_fire compte déjà ses 10 s de silence : pas de double attente */
    rig_run(&r, 8000);
    CHECK(r.s.phase == KP_THP_LAND);
    rig_run(&r, 2500);
    CHECK(r.s.phase == KP_THP_COOLING);
    r.in.detector = true; /* reprise de feu */
    rig_run(&r, 200);
    CHECK(r.s.phase == KP_THP_LAND && r.out.alarm);
    /* un détecteur qui s'ajoute à une température déjà au-dessus du seuil (non confirmée) désigne cette source */
    rig_init(&r);
    r.in.t_c10[KP_TH_MOTOR] = 1250;
    r.in.detector = true;
    rig_run(&r, 100);
    CHECK(r.s.phase == KP_THP_CUT && r.s.culprit == KP_THS_MOTOR);

    /* 10. capteurs absents : aucun déclenchement, pas de COOLING sans mesure du fautif, pas de remise à zéro à l'aveugle */
    rig_init(&r);
    for (int i = 0; i < KP_TH_N; i++) r.in.t_c10[i] = KP_I16_INVALID;
    rig_run(&r, 10000);
    CHECK(r.s.phase == KP_THP_OK);
    r.in.t_c10[KP_TH_CTRL] = 1100;
    rig_run(&r, 1200);
    CHECK(r.s.culprit == KP_THS_CTRL);
    r.in.t_c10[KP_TH_CTRL] = KP_I16_INVALID;
    rig_run(&r, 20000);
    CHECK(r.s.phase == KP_THP_LAND);
    r.in.reset = true;
    rig_run(&r, 300);
    CHECK(r.s.phase == KP_THP_LAND);
    r.in.t_c10[KP_TH_CTRL] = 800;
    rig_run(&r, 300);
    CHECK(r.s.phase == KP_THP_OK);

    /* 11. retour de contacteur absent : après 10 s on passe quand même à LAND (la consigne doit toujours arriver) */
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 700;
    for (int i = 0; i < 200; i++) {
        rig_run(&r, 100);
        r.in.batt_open = false; /* le contacteur ne répond jamais */
        r.in.pv_open = false;
    }
    CHECK(r.s.phase == KP_THP_LAND && r.visited[2] == KP_THP_LAND);
    CHECK(r.out.open_batt && r.out.open_pv);
    /* puissance inconnue (NAN) : la batterie s'ouvre quand même, après 2 s */
    rig_init(&r);
    r.in.t_c10[KP_TH_BATT] = 700;
    r.in.power_w = NAN;
    rig_run(&r, 1100);
    CHECK(r.s.phase == KP_THP_CUT && !r.out.open_batt);
    r.in.power_w = NAN;
    rig_run(&r, 1000);
    CHECK(!r.out.open_batt); /* 1 s après la coupure : pas encore */
    r.in.power_w = NAN;
    rig_run(&r, 1200);
    CHECK(r.out.open_batt);
}

/* page incendie : textes et règles communs aux deux écrans */
static void test_therm_ui(void)
{
    kh_panel_view_t v;
    kh_therm_ui_t u;
    memset(&v, 0, sizeof v);
    for (int i = 0; i < KP_TH_N; i++) v.th_c10[i] = KP_I16_INVALID;
    kh_therm_ui(&v, &u);
    CHECK(!u.visible);
    v.fire = KP_FIRE_LATCHED;
    kh_therm_ui(&v, &u);
    CHECK(!u.visible);
    /* maître sans procédure : repli sur l'alarme, en-tête seul, aucune consigne */
    v.fire = KP_FIRE_ALARM;
    kh_therm_ui(&v, &u);
    CHECK(u.visible && !u.amber && !strcmp(u.header, "INCENDIE") && u.n_lines == 0 && !u.land && !u.culprit[0] && !u.temp[0]);
    v.fire = KP_FIRE_ACK;
    kh_therm_ui(&v, &u);
    CHECK(u.visible);

    /* CUT : la température fautive, en rouge */
    memset(&v, 0, sizeof v);
    v.th_c10[KP_TH_BATT] = 678;
    v.th_c10[KP_TH_MOTOR] = 951;
    v.th_c10[KP_TH_CTRL] = KP_I16_INVALID;
    v.th_phase = KP_THP_CUT;
    v.th_culprit = KP_THS_BATT;
    kh_therm_ui(&v, &u);
    CHECK(u.visible && !u.amber && !strcmp(u.header, "INCENDIE") && !strcmp(u.culprit, "BATTERIE"));
    CHECK(!strcmp(u.temp, "68 \xC2\xB0" "C") && u.n_lines == 0 && !u.land);
    v.th_culprit = KP_THS_MOTOR;
    kh_therm_ui(&v, &u);
    CHECK(!strcmp(u.culprit, "MOTEURS") && !strcmp(u.temp, "95 \xC2\xB0" "C"));
    v.th_culprit = KP_THS_CTRL; /* capteur muet : jamais un faux chiffre */
    kh_therm_ui(&v, &u);
    CHECK(!strcmp(u.culprit, "CONTR\xC3\x94LEUR") && !strcmp(u.temp, "--- \xC2\xB0" "C"));
    v.th_culprit = KP_THS_DETECTOR;
    kh_therm_ui(&v, &u);
    CHECK(!strcmp(u.culprit, "D\xC3\x89TECTEUR") && !strcmp(u.temp, "FEU"));
    v.th_culprit = KP_THS_BATT;

    /* les étapes : cumulatives, et seulement pour ce qui est réellement déconnecté */
    v.th_phase = KP_THP_BATT_OFF;
    kh_therm_ui(&v, &u);
    CHECK(u.n_lines == 0); /* retour de contacteur absent : pas de fausse annonce */
    v.th_flags = KP_THF_BATT_OPEN;
    kh_therm_ui(&v, &u);
    CHECK(u.n_lines == 1 && !strcmp(u.line[0], "BATTERIE D\xC3\x89" "CONNECT\xC3\x89" "E") && !u.land);
    v.th_phase = KP_THP_PV_OFF;
    v.th_flags = KP_THF_BATT_OPEN | KP_THF_PV_OPEN;
    kh_therm_ui(&v, &u);
    CHECK(u.n_lines == 2 && !strcmp(u.line[0], "BATTERIE D\xC3\x89" "CONNECT\xC3\x89" "E") && !strcmp(u.line[1], "SOLAIRE D\xC3\x89" "CONNECT\xC3\x89") && !u.land);
    v.th_phase = KP_THP_LAND;
    kh_therm_ui(&v, &u);
    CHECK(u.n_lines == 3 && !strcmp(u.line[2], "LAND") && u.land && !u.amber && !strcmp(u.header, "INCENDIE"));
    v.th_flags = 0; /* contacteurs sans retour : LAND quand même, sans le reste */
    kh_therm_ui(&v, &u);
    CHECK(u.n_lines == 1 && !strcmp(u.line[0], "LAND") && u.land);
    v.th_flags = KP_THF_BATT_OPEN | KP_THF_PV_OPEN;

    /* COOLING : ambre, vol seulement ; RUNAWAY : rouge, toujours */
    v.th_phase = KP_THP_COOLING;
    v.maint = false;
    kh_therm_ui(&v, &u);
    CHECK(u.visible && u.amber && !strcmp(u.header, "COOLING") && !strcmp(u.temp, "68 \xC2\xB0" "C") && u.n_lines == 3);
    v.maint = true;
    kh_therm_ui(&v, &u);
    CHECK(!u.visible); /* en maintenance elle cacherait le bouton de remise à zéro */
    v.th_phase = KP_THP_RUNAWAY;
    kh_therm_ui(&v, &u);
    CHECK(u.visible && !u.amber && !strcmp(u.header, "THERMAL RUNAWAY") && u.land);
    v.maint = false;
    kh_therm_ui(&v, &u);
    CHECK(u.visible);
    /* la procédure en cours couvre l'écran dans les deux modes */
    for (uint8_t p = KP_THP_CUT; p <= KP_THP_LAND; p++) {
        v.th_phase = p;
        v.maint = false;
        kh_therm_ui(&v, &u);
        CHECK(u.visible);
        v.maint = true;
        kh_therm_ui(&v, &u);
        CHECK(u.visible);
    }
    v.th_phase = KP_THP_OK;
    v.fire = KP_FIRE_CLEAR;
    kh_therm_ui(&v, &u);
    CHECK(!u.visible);
    v.th_phase = 77; /* trame corrompue : rien d'affiché */
    kh_therm_ui(&v, &u);
    CHECK(!u.visible);

    /* trame → modèle → vue : phase gardée si le maître se tait, températures périmées → inconnues */
    kh_model_t m;
    kh_model_init(&m);
    kh_panel_view(&m, 1000, false, &v);
    CHECK(v.th_phase == KP_THP_OK && v.th_c10[0] == KP_I16_INVALID);
    kp_therm_t tf = {.t_c10 = {701, 450, 380}, .culprit = KP_THS_BATT, .flags = KP_THF_BATT_OPEN, .phase = KP_THP_BATT_OFF};
    uint8_t d[8];
    kp_therm_pack(d, &tf);
    kh_model_apply_frame(&m, KP_ID_THERM, d, 8, 5000);
    kh_panel_view(&m, 5500, false, &v);
    CHECK(v.th_phase == KP_THP_BATT_OFF && v.th_culprit == KP_THS_BATT && v.th_flags == KP_THF_BATT_OPEN);
    CHECK(v.th_c10[0] == 701 && v.th_c10[1] == 450 && v.th_c10[2] == 380);
    kh_panel_view(&m, 5000 + KH_STALE_MS + 1, false, &v);
    CHECK(v.th_phase == KP_THP_BATT_OFF && v.th_culprit == KP_THS_BATT); /* l'alerte ne s'éteint pas toute seule */
    CHECK(v.th_c10[0] == KP_I16_INVALID && v.th_c10[1] == KP_I16_INVALID);
    kh_therm_ui(&v, &u);
    CHECK(u.visible && !strcmp(u.temp, "--- \xC2\xB0" "C"));
    kh_model_apply_frame(&m, KP_ID_THERM, d, 7, 6000); /* trame trop courte : ignorée */
    CHECK(m.t_therm == 5000);
}

/* simulation de bout en bout : surchauffe de la batterie → procédure → refroidissement → remise à zéro en maintenance */
static void test_demo_thermal(void)
{
    kh_model_t m;
    kh_panel_view_t v;
    kh_therm_ui_t u;
    khn_frame_t f[KHN_MAX_FRAMES];
    kh_model_init(&m);
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    kh_demo_set_throttle(40.0f);
    int64_t t = 500000;
    int visited[8], nv = 0, last = -1;
    float p_before = 0, p_after = 0;
    float solar_before = 0, solar_after = -1;
    float i_before = 0, i_after = -1;
#define DEMO_TICK(ms)                                                                                    \
    do {                                                                                                 \
        const int n_ = kh_demo_frames(t, f, KHN_MAX_FRAMES);                                             \
        CHECK(n_ > 0 && n_ <= KHN_MAX_FRAMES);                                                           \
        for (int k_ = 0; k_ < n_; k_++) kh_model_apply_frame(&m, f[k_].id, f[k_].data, f[k_].dlc, t);    \
        kh_panel_view(&m, t, false, &v);                                                                 \
        if ((int)v.th_phase != last) {                                                                   \
            last = v.th_phase;                                                                           \
            if (nv < 8) visited[nv++] = last;                                                            \
        }                                                                                                \
        t += (ms);                                                                                       \
    } while (0)
    for (int i = 0; i < 80; i++) DEMO_TICK(100); /* 8 s de vol en croisière */
    kh_energy_t e;
    kh_energy_cfg_t cfg = {.batt_wh = 4480.0f, .pv_peak_w = 980.0f, .level_w = 2000.0f};
    kh_energy(&m, t, &cfg, &e);
    p_before = e.motor_w;
    solar_before = e.solar_w;
    i_before = e.batt_a;
    CHECK(p_before > 1000.0f && solar_before > 100.0f && v.th_phase == KP_THP_OK && !m.simulated);
    CHECK(v.th_c10[KP_TH_BATT] != KP_I16_INVALID && v.th_c10[KP_TH_BATT] < 600 && v.th_c10[KP_TH_MOTOR] < 1000);
    kh_therm_ui(&v, &u);
    CHECK(!u.visible);

    kh_demo_set_temp(KP_TH_BATT, 72.0f); /* la batterie chauffe */
    int saw_red_temp = 0;
    for (int i = 0; i < 300; i++) {
        DEMO_TICK(100);
        kh_therm_ui(&v, &u);
        if (v.th_phase == KP_THP_CUT && u.visible && !u.amber && !strcmp(u.culprit, "BATTERIE") && strstr(u.temp, "\xC2\xB0" "C") && !strstr(u.temp, "---")) saw_red_temp = 1;
    }
    CHECK(saw_red_temp);
    CHECK(nv >= 5 && visited[0] == KP_THP_OK && visited[1] == KP_THP_CUT && visited[2] == KP_THP_BATT_OFF && visited[3] == KP_THP_PV_OFF && visited[4] == KP_THP_LAND);
    CHECK(nv == 5); /* à 72 °C : ni COOLING ni emballement */
    CHECK(v.th_phase == KP_THP_LAND && v.fire == KP_FIRE_ALARM);
    kh_therm_ui(&v, &u);
    CHECK(u.visible && u.n_lines == 3 && u.land && !strcmp(u.temp, "72 \xC2\xB0" "C"));
    /* la puissance est revenue à 0 toute seule, la batterie et le solaire sont déconnectés pour de bon */
    kh_energy(&m, t, &cfg, &e);
    p_after = e.motor_w;
    solar_after = e.solar_w;
    i_after = e.batt_a;
    CHECK(p_after < 100.0f && p_before > 1000.0f);
    CHECK(solar_after == 0.0f && solar_before > 100.0f);
    CHECK(i_after == 0.0f && fabsf(i_before) > 0.01f);
    CHECK((m.solar.flags & (KP_SOL_MPPT0 | KP_SOL_MPPT1)) == 0);
    CHECK(kh_demo_batt_open() && kh_demo_pv_open() && (v.th_flags & (KP_THF_BATT_OPEN | KP_THF_PV_OPEN)) == (KP_THF_BATT_OPEN | KP_THF_PV_OPEN));
    /* la consigne de puissance est refusée tant que la procédure est active */
    kh_demo_set_throttle(100.0f);
    for (int i = 0; i < 30; i++) DEMO_TICK(100);
    kh_energy(&m, t, &cfg, &e);
    CHECK(e.motor_w < 100.0f);

    /* elle refroidit : COOLING en ambre (en vol), puis le feu est « maîtrisé » côté alarme (diode clignotante) */
    kh_demo_set_temp(KP_TH_BATT, NAN);
    int saw_cooling = 0;
    for (int i = 0; i < 400 && v.th_phase != KP_THP_COOLING; i++) DEMO_TICK(100);
    kh_therm_ui(&v, &u);
    if (v.th_phase == KP_THP_COOLING && u.visible && u.amber && !strcmp(u.header, "COOLING")) saw_cooling = 1;
    CHECK(saw_cooling);
    CHECK(v.th_c10[KP_TH_BATT] <= 550);
    for (int i = 0; i < 130; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_COOLING && v.fire == KP_FIRE_LATCHED);
    /* remise à zéro : refusée en vol, acceptée en maintenance ; puis le moteur repart */
    kh_demo_fire_reset();
    for (int i = 0; i < 5; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_COOLING && v.fire == KP_FIRE_LATCHED);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
    kh_demo_fire_reset();
    for (int i = 0; i < 5; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_OK && v.fire == KP_FIRE_CLEAR && v.maint);
    for (int i = 0; i < 60; i++) DEMO_TICK(100);
    CHECK(!kh_demo_batt_open() && !kh_demo_pv_open());
    kh_energy(&m, t, &cfg, &e);
    CHECK(e.motor_w > 1000.0f && e.solar_w > 100.0f); /* la consigne (100 %) est de nouveau suivie */

    /* emballement simulé : la température continue à monter après la coupure */
    kh_demo_set_switches(KP_SW_VOL | KP_SW_PROP_ON);
    kh_demo_set_throttle(40.0f);
    kh_demo_set_temp(KP_TH_BATT, 70.0f);
    nv = 0;
    last = -1;
    for (int i = 0; i < 80; i++) DEMO_TICK(100);
    CHECK(v.th_phase != KP_THP_OK && v.th_phase != KP_THP_RUNAWAY);
    kh_demo_set_temp(KP_TH_BATT, 110.0f);
    for (int i = 0; i < 100; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_RUNAWAY);
    kh_therm_ui(&v, &u);
    CHECK(u.visible && !u.amber && !strcmp(u.header, "THERMAL RUNAWAY"));
    /* mémorisé ; remise à zéro seulement en maintenance et refroidi */
    kh_demo_set_temp(KP_TH_BATT, NAN);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
    for (int i = 0; i < 300; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_RUNAWAY);
    kh_demo_fire_reset();
    for (int i = 0; i < 5; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_OK);

    /* retour à l'état initial pour les autres tests */
    kh_demo_set_throttle(0.0f);
    for (int i = 0; i < KP_TH_N; i++) kh_demo_set_temp(i, NAN);
    /* après la remise à zéro de la procédure, l'alarme compte encore ses 10 s de silence avant d'être « maîtrisée » :
     * une seconde remise à zéro (la diode clignote) l'efface */
    for (int i = 0; i < 130; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_OK && v.fire == KP_FIRE_LATCHED);
    kh_demo_fire_reset();
    for (int i = 0; i < 5; i++) DEMO_TICK(100);
    CHECK(v.th_phase == KP_THP_OK && v.fire == KP_FIRE_CLEAR);
    kh_demo_set_switches(KP_SW_SOL | KP_SW_PROP_ON);
#undef DEMO_TICK
}

int main(void)
{
    test_decode();
    test_debounce();
    test_view();
    test_fire();
    test_demo_fire();
    test_frames();
    test_thermal();
    test_therm_ui();
    test_demo_thermal();
    test_ring();
    test_motled();
    test_pscale();
    test_alerts();
    test_haptic();
    test_wire();
    if (g_fail) {
        printf("%d échec(s)\n", g_fail);
        return 1;
    }
    printf("test_panel : OK\n");
    return 0;
}
