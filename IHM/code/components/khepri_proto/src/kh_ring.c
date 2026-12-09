#include "kh_ring.h"

#include <math.h>

#define RED_R 244
#define RED_G 60
#define RED_B 40
#define AMB_R 251
#define AMB_G 176
#define AMB_B 64
#define GRN_R 74
#define GRN_G 222
#define GRN_B 128
#define BLU_R 30
#define BLU_G 90
#define BLU_B 255

static void fill(kh_rgb_t *o, uint8_t r, uint8_t g, uint8_t b, float k)
{
    if (k < 0) k = 0;
    if (k > 1) k = 1;
    for (int i = 0; i < KH_RING_N; i++) {
        o[i].r = (uint8_t)(r * k);
        o[i].g = (uint8_t)(g * k);
        o[i].b = (uint8_t)(b * k);
    }
}

static float tri(uint32_t t_ms, uint32_t period_ms) /* 0..1..0, respiration douce */
{
    const float x = (float)(t_ms % period_ms) / (float)period_ms;
    return 0.5f - 0.5f * cosf(6.2831853f * x);
}

/* Balayage : `heads` têtes équidistantes qui tournent dans le sens horaire (LED 0, 1, 2…), chacune suivie
 * d'une queue de `tail` LED qui s'éteint ; `floor_k` éclaire faiblement le reste de l'anneau pour qu'il ne
 * soit jamais complètement noir pendant l'alerte. k = luminosité de la tête (0..1). */
static void sweep(kh_rgb_t *o, uint32_t t_ms, uint32_t period_ms, int heads, float tail, float floor_k, float peak_k, uint8_t r,
                  uint8_t g, uint8_t b)
{
    const float pos = (float)(t_ms % period_ms) / (float)period_ms * (float)KH_RING_N; /* tête, en LED */
    const float gap = (float)KH_RING_N / (float)heads;
    for (int i = 0; i < KH_RING_N; i++) {
        float k = floor_k;
        for (int h = 0; h < heads; h++) {
            float d = fmodf(pos + gap * (float)h - (float)i, (float)KH_RING_N); /* LED derrière la tête */
            if (d < 0) d += (float)KH_RING_N;
            if (d < tail) {
                const float kk = floor_k + (peak_k - floor_k) * (1.0f - d / tail);
                if (kk > k) k = kk;
            }
        }
        if (k > 1.0f) k = 1.0f;
        o[i].r = (uint8_t)(r * k);
        o[i].g = (uint8_t)(g * k);
        o[i].b = (uint8_t)(b * k);
    }
}

/* angle de la LED i compté depuis le départ de la jauge (0 % = 0°), dans [0, 360[ */
static float led_rel_deg(int i)
{
    float a = KH_RING_LED0_DEG + KH_RING_STEP_DEG * (float)i - KH_RING_START_DEG;
    while (a < 0) a += 360.0f;
    while (a >= 360.0f) a -= 360.0f;
    return a;
}

void kh_ring_render(const kp_ring_t *in, uint16_t limit_pm, uint32_t t_ms, kh_rgb_t out[KH_RING_N])
{
    float bright = (float)in->bright / 255.0f;
    if (bright < 0.04f) bright = 0.04f; /* jamais complètement éteint la nuit : on voit encore l'alarme */
    fill(out, 0, 0, 0, 0);

    /* incendie : prioritaire, visible même en plein soleil */
    if (in->fire != KP_FIRE_CLEAR) {
        const float k = bright < 0.7f ? 0.7f : bright;
        if (in->fire == KP_FIRE_LATCHED) /* rappel : un balayage lent, sans plus */
            sweep(out, t_ms, KH_RING_FIRE_LATCHED_PERIOD_MS, 1, 8.0f, 0.0f, k * 0.6f, RED_R, RED_G, RED_B);
        else /* alarme (son coupé ou non) : balayage rapide à deux têtes */
            sweep(out, t_ms, KH_RING_FIRE_PERIOD_MS, 2, 5.0f, 0.12f * k, k, RED_R, RED_G, RED_B);
        return;
    }
    /* alarme vibratoire : balayage rouge d'une seule tête, moins pressé que l'incendie */
    if (in->alert >= 2) {
        const float k = bright < 0.6f ? 0.6f : bright;
        sweep(out, t_ms, KH_RING_VIB_PERIOD_MS, 1, 6.0f, 0.08f * k, k, RED_R, RED_G, RED_B);
        return;
    }
    /* mode sol (maintenance) : bleu fixe, lisible de loin ; une mise en garde ajoute quatre points ambre */
    if (in->base == KP_RING_MAINT) {
        const float kb = bright < 0.2f ? 0.2f : bright;
        fill(out, BLU_R, BLU_G, BLU_B, kb * 0.85f);
        if (in->alert == 1) {
            const float p = 0.35f + 0.65f * tri(t_ms, 2000);
            for (int i = 0; i < KH_RING_N; i += 4) {
                out[i].r = (uint8_t)(AMB_R * kb * p);
                out[i].g = (uint8_t)(AMB_G * kb * p);
                out[i].b = (uint8_t)(AMB_B * kb * p);
            }
        }
        return;
    }
    if (in->base != KP_RING_THROTTLE) return;

    const bool caution = in->alert == 1;
    const float pulse = caution ? 0.55f + 0.45f * tri(t_ms, 2000) : 1.0f;
    /* jamais plus de 100 % : une valeur hors échelle (trame corrompue) est ramenée à la pleine puissance */
    const float pow_pm = in->power_pm > 1000 ? 1000.0f : (float)in->power_pm;
    const float set_pm = in->value_pm > 1000 ? 1000.0f : (float)in->value_pm;
    const float theta_pow = KH_RING_DEG_PER_PM * pow_pm;
    const float theta_set = KH_RING_DEG_PER_PM * set_pm;
    /* fin de la zone verte : au-delà, les LED sont ambre (« OVERRIDE ») */
    const float green_deg = KH_RING_DEG_PER_PM * ((limit_pm == 0 || limit_pm > 1000) ? 1000.0f : (float)limit_pm);

    int set_led = -1;
    float best = 1e9f;
    if (in->value_pm > 0) {
        for (int i = 0; i < KH_RING_N; i++) {
            float d = fabsf(led_rel_deg(i) - theta_set);
            if (d > 180.0f) d = 360.0f - d;
            if (d < best) { best = d; set_led = i; }
        }
    }
    for (int i = 0; i < KH_RING_N; i++) {
        const float rel = led_rel_deg(i);
        /* couverture douce : une LED s'allume progressivement quand la puissance atteint son angle */
        float cov = (theta_pow - rel) / KH_RING_STEP_DEG + 0.5f;
        if (in->power_pm == 0) cov = 0;
        if (cov < 0) cov = 0;
        if (cov > 1) cov = 1;
        if (cov > 0) {
            const bool over = rel > green_deg;
            if (caution || over) { out[i].r = AMB_R; out[i].g = AMB_G; out[i].b = AMB_B; }
            else { out[i].r = GRN_R; out[i].g = GRN_G; out[i].b = GRN_B; }
            const float k = cov * 0.45f * pulse; /* l'anneau reste discret : la jauge ronde est l'indication principale */
            out[i].r = (uint8_t)(out[i].r * k * bright);
            out[i].g = (uint8_t)(out[i].g * k * bright);
            out[i].b = (uint8_t)(out[i].b * k * bright);
        }
        if (i == set_led) { /* consigne : point blanc, plus vif que l'arc */
            const uint8_t w = (uint8_t)(255.0f * (0.35f + 0.65f * bright));
            out[i].r = out[i].g = out[i].b = w;
        }
    }
}

/* ------------------------------------------------------------------ LED unique « moteur » */
uint8_t kh_motled_update(kh_motled_t *s, float power_pm, bool cut)
{
    if (cut || !(power_pm > 0.0f)) { /* coupure générale, moteurs arrêtés ou mesure absente : éteinte */
        s->run = s->max = false;
        return KP_MOT_OFF;
    }
    if (power_pm >= (float)KH_MOTLED_MAX_ON_PM) s->max = true;
    else if (power_pm < (float)KH_MOTLED_MAX_OFF_PM) s->max = false;
    if (power_pm >= (float)KH_MOTLED_RUN_ON_PM) s->run = true;
    else if (power_pm < (float)KH_MOTLED_RUN_OFF_PM) s->run = false;
    if (s->max) s->run = true;
    return s->max ? KP_MOT_MAX : s->run ? KP_MOT_RUN : KP_MOT_OFF;
}

kh_rgb_t kh_motled_render(uint8_t mot, uint8_t bright)
{
    const float b = (float)bright / 255.0f;
    kh_rgb_t c = {0, 0, 0};
    if (mot == KP_MOT_RUN) { /* un voyant d'état : visible de jour comme de nuit */
        const float k = b < 0.25f ? 0.25f : b;
        c.r = (uint8_t)(GRN_R * k), c.g = (uint8_t)(GRN_G * k), c.b = (uint8_t)(GRN_B * k);
    } else if (mot == KP_MOT_MAX) { /* limite atteinte : plus fort que le vert */
        const float k = b < 0.7f ? 0.7f : b;
        c.r = (uint8_t)(RED_R * k), c.g = (uint8_t)(RED_G * k), c.b = (uint8_t)(RED_B * k);
    }
    return c;
}
