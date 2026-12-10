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
    r.mot = KP_MOT_PERF; /* le vert tient dans les 4 bits : 3 */
    kp_ring_pack(d, &r);
    kp_ring_unpack(d, &r2);
    CHECK(r2.mot == KP_MOT_PERF && KP_MOT_RUN == 1 && KP_MOT_MAX == 2); /* RUN et MAX gardent leur numéro */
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

    /* silence : consigne, puissance (même en zone OVERRIDE), mode sol et mise en garde n'allument plus rien ;
     * seuls les alarmes et les deux voyants (performances annoncées, limite) existent */
    const uint8_t bases[] = {KP_RING_OFF, KP_RING_THROTTLE, KP_RING_MAINT};
    for (unsigned b = 0; b < sizeof bases; b++)
        for (int pm = 0; pm <= 900; pm += 150)
            for (int alert = 0; alert <= 1; alert++) {
                r.base = bases[b];
                r.value_pm = (uint16_t)pm;
                r.power_pm = (uint16_t)pm;
                r.alert = (uint8_t)alert;
                r.mot = pm ? KP_MOT_RUN : KP_MOT_OFF; /* moteur en marche : aucune lumière */
                kh_ring_render(&r, 0, o);
                CHECK(lit(o) == 0);
                kh_ring_render(&r, 1234, o);
                CHECK(lit(o) == 0);
            }
    /* géométrie : une seule LED par voyant, les deux plus proches du haut de l'écran, de part et d'autre de la
     * verticale (le haut tombe entre deux LED) : vert à gauche, rouge à droite */
    CHECK(from_top(KH_RING_LED_PERF) < 0 && from_top(KH_RING_LED_MAX) > 0);
    CHECK(fabsf(from_top(KH_RING_LED_PERF)) <= 11.3f && fabsf(from_top(KH_RING_LED_MAX)) <= 11.3f);
    for (int i = 0; i < KH_RING_N; i++)
        if (i != KH_RING_LED_PERF && i != KH_RING_LED_MAX) CHECK(fabsf(from_top(i)) > 11.3f);

    /* voyant vert « puissance des performances annoncées atteinte » : une seule LED, fixe */
    kp_ring_t pf = {.base = KP_RING_THROTTLE, .bright = 255, .mot = KP_MOT_PERF, .value_pm = 700, .power_pm = 700};
    kh_ring_render(&pf, 0, o);
    CHECK(lit(o) == 1);
    CHECK(o[KH_RING_LED_PERF].g > 150 && o[KH_RING_LED_PERF].g > 2 * o[KH_RING_LED_PERF].r && o[KH_RING_LED_PERF].g > o[KH_RING_LED_PERF].b);
    const int tpf = total(o);
    kh_ring_render(&pf, 1111, o);
    CHECK(total(o) == tpf && lit(o) == 1);

    /* voyant rouge « limite atteinte » (pleine puissance) : une seule LED rouge, et le vert reste allumé : ils
     * se tiennent côte à côte, ce sont les deux seules LED allumées */
    kp_ring_t mx = {.base = KP_RING_THROTTLE, .bright = 255, .mot = KP_MOT_MAX, .value_pm = 1000, .power_pm = 1000};
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 2);
    CHECK(o[KH_RING_LED_MAX].r > 150 && o[KH_RING_LED_MAX].g < o[KH_RING_LED_MAX].r / 2 && o[KH_RING_LED_MAX].b < o[KH_RING_LED_MAX].r / 2); /* rouge franc */
    CHECK(o[KH_RING_LED_PERF].g > 150 && o[KH_RING_LED_PERF].g > 2 * o[KH_RING_LED_PERF].r); /* vert */
    for (int i = 0; i < KH_RING_N; i++)
        if (i != KH_RING_LED_PERF && i != KH_RING_LED_MAX) CHECK((o[i].r | o[i].g | o[i].b) == 0); /* le reste de l'anneau est éteint */
    const int tmx = total(o);
    kh_ring_render(&mx, 777, o); /* fixes : ni respiration ni balayage */
    CHECK(total(o) == tmx);
    kh_ring_render(&mx, 2000, o);
    CHECK(total(o) == tmx);
    mx.alert = 1; /* une mise en garde ne change rien sur l'anneau */
    kh_ring_render(&mx, 1000, o);
    CHECK(total(o) == tmx);
    mx.alert = 0;
    mx.base = KP_RING_MAINT; /* ni le mode sol : les voyants ne dépendent que de `mot` */
    kh_ring_render(&mx, 0, o);
    CHECK(total(o) == tmx);
    mx.base = KP_RING_THROTTLE;
    mx.bright = 0; /* même au minimum, les voyants restent lisibles de jour (plancher de luminosité) */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 2 && o[KH_RING_LED_MAX].r >= 150 && o[KH_RING_LED_PERF].g >= 150);
    mx.bright = 255;
    mx.mot = KP_MOT_OFF; /* la puissance retombée, tout s'éteint */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 0);
    mx.mot = KP_MOT_RUN; /* en marche : aucune lumière */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 0);
    mx.mot = 9; /* valeur inconnue (émetteur plus récent) : éteint, pas de lumière au hasard */
    kh_ring_render(&mx, 0, o);
    CHECK(lit(o) == 0);
    mx.mot = KP_MOT_MAX;

    /* alarme vibratoire : balayage rouge d'une seule tête, horaire, sur 360° ; le fond reste faiblement rouge.
     * Elle prime sur les voyants de puissance. */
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
    fr.mot = KP_MOT_MAX; /* l'incendie prime aussi sur les voyants de puissance */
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
    const float PERF = 583.0f; /* 3,5 kW sur 6 kW : limite de la zone verte */
    kh_motled_t s = {0};
    CHECK(kh_motled_update(&s, 0, PERF, false) == KP_MOT_OFF);
    CHECK(kh_motled_update(&s, NAN, PERF, false) == KP_MOT_OFF); /* mesure absente : éteinte, jamais verte */
    CHECK(kh_motled_update(&s, 8, PERF, false) == KP_MOT_OFF); /* sous le seuil de marche (1 % de 6 kW ≈ 60 W) */
    CHECK(kh_motled_update(&s, 20, PERF, false) == KP_MOT_RUN); /* moteur en marche : aucune lumière */
    CHECK(kh_motled_update(&s, 10, PERF, false) == KP_MOT_RUN); /* hystérésis : ne retombe pas tout de suite */
    CHECK(kh_motled_update(&s, 4, PERF, false) == KP_MOT_OFF);
    CHECK(kh_motled_update(&s, 300, PERF, false) == KP_MOT_RUN);
    CHECK(kh_motled_update(&s, 575, PERF, false) == KP_MOT_RUN); /* sous la puissance de référence : pas de vert */
    CHECK(kh_motled_update(&s, 590, PERF, false) == KP_MOT_PERF); /* puissance des performances annoncées : vert */
    CHECK(kh_motled_update(&s, 570, PERF, false) == KP_MOT_PERF); /* hystérésis : le vert ne tombe pas tout de suite */
    CHECK(kh_motled_update(&s, 550, PERF, false) == KP_MOT_RUN);
    CHECK(kh_motled_update(&s, 800, PERF, false) == KP_MOT_PERF); /* le vert reste en zone OVERRIDE */
    CHECK(kh_motled_update(&s, 985, PERF, false) == KP_MOT_PERF); /* sous le seuil de puissance maximale */
    CHECK(kh_motled_update(&s, 995, PERF, false) == KP_MOT_MAX); /* puissance maximale : rouge (et vert) */
    CHECK(kh_motled_update(&s, 1000, PERF, false) == KP_MOT_MAX); /* pleine puissance : jamais plus de 1000 ‰ */
    CHECK(kh_motled_update(&s, 970, PERF, false) == KP_MOT_MAX); /* hystérésis : pas de scintillement autour de la limite */
    CHECK(kh_motled_update(&s, 950, PERF, false) == KP_MOT_PERF);
    CHECK(kh_motled_update(&s, 1000, PERF, true) == KP_MOT_OFF); /* coupure générale : éteinte quelle que soit la mesure */
    CHECK(kh_motled_update(&s, 600, PERF, false) == KP_MOT_PERF); /* et repart proprement après */

    /* réglage de la puissance de référence : sans zone OVERRIDE (1000 ‰), absent ou aberrant, le vert ne passe jamais
     * après le rouge : il s'allume au plus tard avec lui */
    const float odd[] = {1000.0f, NAN, 0.0f, -5.0f, 5.0f};
    for (unsigned k = 0; k < sizeof odd / sizeof odd[0]; k++) {
        kh_motled_t o = {0};
        CHECK(kh_motled_update(&o, 500, odd[k], false) == KP_MOT_RUN);
        CHECK(kh_motled_update(&o, 985, odd[k], false) == KP_MOT_RUN);
        CHECK(kh_motled_update(&o, 995, odd[k], false) == KP_MOT_MAX);
    }
    kh_motled_t lo = {0}; /* référence très basse (20 ‰ = 120 W) : le vert suit la référence, après la marche */
    CHECK(kh_motled_update(&lo, 15, 20.0f, false) == KP_MOT_RUN);
    CHECK(kh_motled_update(&lo, 25, 20.0f, false) == KP_MOT_PERF);

    /* sans scintillement : une puissance qui bruite de ±15 ‰ autour de 975 ‰ ne fait qu'un seul changement ; ±10 ‰
     * autour de la puissance de référence non plus */
    kh_motled_t h = {0};
    int changes = 0, prev = kh_motled_update(&h, 600, PERF, false);
    for (int i = 0; i < 200; i++) {
        const float p = 975.0f + ((i * 37) % 31 - 15);
        const int st = kh_motled_update(&h, p, PERF, false);
        changes += st != prev;
        prev = st;
    }
    CHECK(changes <= 1);
    kh_motled_t hp = {0};
    changes = 0;
    prev = kh_motled_update(&hp, 300, PERF, false);
    for (int i = 0; i < 200; i++) {
        const float p = 583.0f + ((i * 37) % 21 - 10);
        const int st = kh_motled_update(&hp, p, PERF, false);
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
    kh_facade_motled(&st, &v, 400, PERF, &rq);
    CHECK(rq.mot == KP_MOT_RUN);
    kh_rgb_t ro[KH_RING_N];
    kh_ring_render(&rq, 0, ro);
    CHECK(lit(ro) == 0); /* moteur en marche : l'anneau reste éteint (l'écran suffit) */
    kh_facade_ring(&none, &v, 70.0f, 700, 255, &rq);
    kh_facade_motled(&st, &v, 700, PERF, &rq);
    CHECK(rq.mot == KP_MOT_PERF);
    kh_ring_render(&rq, 0, ro);
    CHECK(lit(ro) == 1 && ro[KH_RING_LED_PERF].g > 150); /* performances annoncées : une LED verte en haut */
    kh_facade_ring(&none, &v, 100.0f, 1000, 255, &rq);
    kh_facade_motled(&st, &v, 1000, PERF, &rq);
    CHECK(rq.mot == KP_MOT_MAX);
    kh_ring_render(&rq, 0, ro);
    CHECK(lit(ro) == 2 && ro[KH_RING_LED_MAX].r > 150 && ro[KH_RING_LED_PERF].g > 150); /* limite : la LED rouge s'ajoute à la verte */
    v.prop_cut = true;
    kh_facade_ring(&none, &v, 100.0f, 1000, 255, &rq);
    kh_facade_motled(&st, &v, 1000, PERF, &rq);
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
     * fait) : seulement la LED verte du haut dès la puissance de référence (3,5 kW), et la rouge à la pleine puissance */
    kh_pscale_init(&s, 3500, 6000);
    kh_alerts_t none = {0};
    kh_panel_view_t v = {.mode = KH_MODE_VOL, .known = true, .fresh = true, .prop_known = true};
    kp_ring_t rq;
    kh_rgb_t o[KH_RING_N];
    kh_motled_t ms = {0};
    kh_facade_ring(&none, &v, 50.0f, kh_pscale_pm(&s, 3000), 255, &rq); /* 3 kW : zone verte, sous la référence */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 3000), (float)s.limit_pm, &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 0 && rq.power_pm == 500);
    kh_facade_ring(&none, &v, 60.0f, kh_pscale_pm(&s, 3600), 255, &rq); /* 3,6 kW : la référence est atteinte */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 3600), (float)s.limit_pm, &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 1 && o[KH_RING_LED_PERF].g > 150 && rq.power_pm == 600);
    kh_facade_ring(&none, &v, 100.0f, kh_pscale_pm(&s, 5500), 255, &rq); /* 5,5 kW : OVERRIDE (ambre sur l'écran) */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 5500), (float)s.limit_pm, &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 1 && rq.power_pm == 917); /* ... toujours la seule LED verte, pas d'ambre ni de rouge */
    kh_facade_ring(&none, &v, 100.0f, kh_pscale_pm(&s, 6000), 255, &rq); /* pleine puissance */
    kh_facade_motled(&ms, &v, kh_pscale_pm(&s, 6000), (float)s.limit_pm, &rq);
    kh_ring_render(&rq, 0, o);
    CHECK(lit(o) == 2 && o[KH_RING_LED_MAX].r > 150 && rq.power_pm == 1000);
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

int main(void)
{
    test_decode();
    test_debounce();
    test_view();
    test_fire();
    test_demo_fire();
    test_frames();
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
