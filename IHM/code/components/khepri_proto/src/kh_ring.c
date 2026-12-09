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

/* angle de la LED i compté depuis le départ de la jauge (0 % = 0°), dans [0, 360[ */
static float led_rel_deg(int i)
{
    float a = KH_RING_LED0_DEG + KH_RING_STEP_DEG * (float)i - KH_RING_START_DEG;
    while (a < 0) a += 360.0f;
    while (a >= 360.0f) a -= 360.0f;
    return a;
}

void kh_ring_render(const kp_ring_t *in, uint32_t t_ms, kh_rgb_t out[KH_RING_N])
{
    float bright = (float)in->bright / 255.0f;
    if (bright < 0.04f) bright = 0.04f; /* jamais complètement éteint la nuit : on voit encore l'alarme */
    fill(out, 0, 0, 0, 0);

    /* incendie : prioritaire, visible même en plein soleil */
    if (in->fire != KP_FIRE_CLEAR) {
        const float k = bright < 0.7f ? 0.7f : bright;
        if (in->fire == KP_FIRE_LATCHED) fill(out, RED_R, RED_G, RED_B, ((t_ms % 1000u) < 500u) ? k * 0.6f : 0.0f);
        else fill(out, RED_R, RED_G, RED_B, k);
        return;
    }
    if (in->alert >= 2) {
        fill(out, RED_R, RED_G, RED_B, ((t_ms % 250u) < 125u) ? (bright < 0.6f ? 0.6f : bright) : 0.0f);
        return;
    }
    if (in->alert == 0 && in->base == KP_RING_MAINT) {
        fill(out, BLU_R, BLU_G, BLU_B, bright * (0.35f + 0.65f * tri(t_ms, 4000)));
        return;
    }
    if (in->base != KP_RING_THROTTLE) return;

    const bool caution = in->alert == 1;
    const float pulse = caution ? 0.55f + 0.45f * tri(t_ms, 2000) : 1.0f;
    const float theta_pow = KH_RING_DEG_PER_PM * (float)in->power_pm;
    const float theta_set = KH_RING_DEG_PER_PM * (float)in->value_pm;
    const float full_deg = KH_RING_DEG_PER_PM * 1000.0f;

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
            const bool over = rel > full_deg;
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
