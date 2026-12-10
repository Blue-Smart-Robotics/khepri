#include "kh_ring.h"

#include <math.h>
#include <stdbool.h>

#define RED_R 244
#define RED_G 60
#define RED_B 40
#define GRN_R 74
#define GRN_G 222
#define GRN_B 128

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

void kh_ring_render(const kp_ring_t *in, uint32_t t_ms, kh_rgb_t out[KH_RING_N])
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
    /* les deux voyants de la CS-22 (ils remplacent la LED moteur) : une LED chacune, en haut de l'anneau. Vert :
     * puissance des performances annoncées atteinte (PERF, puis MAX qui la dépasse) ; rouge : limite atteinte (MAX).
     * Le reste de l'anneau reste éteint. Rien d'autre : ni arc de puissance, ni consigne, ni mode sol, ni mise en
     * garde (les écrans les montrent). */
    const float k = bright < 0.7f ? 0.7f : bright; /* plus fort que n'importe quel reflet : on les voit de jour */
    if (in->mot == KP_MOT_PERF || in->mot == KP_MOT_MAX) {
        out[KH_RING_LED_PERF].r = (uint8_t)(GRN_R * k);
        out[KH_RING_LED_PERF].g = (uint8_t)(GRN_G * k);
        out[KH_RING_LED_PERF].b = (uint8_t)(GRN_B * k);
    }
    if (in->mot == KP_MOT_MAX) {
        out[KH_RING_LED_MAX].r = (uint8_t)(RED_R * k);
        out[KH_RING_LED_MAX].g = (uint8_t)(RED_G * k);
        out[KH_RING_LED_MAX].b = (uint8_t)(RED_B * k);
    }
}

/* ------------------------------------------------------------------ état du voyant « moteur » */
uint8_t kh_motled_update(kh_motled_t *s, float power_pm, float perf_pm, bool cut)
{
    if (cut || !(power_pm > 0.0f)) { /* coupure générale, moteurs arrêtés ou mesure absente : éteinte */
        s->run = s->perf = s->max = false;
        return KP_MOT_OFF;
    }
    /* puissance des performances annoncées : jamais au-delà du seuil du rouge (le vert doit précéder ou accompagner
     * le rouge), jamais en dessous du seuil de marche ; réglage invalide (NAN, ≤ 0) : on retombe sur le seuil du rouge */
    float on = perf_pm;
    if (!(on > (float)KH_MOTLED_RUN_ON_PM) || on > (float)KH_MOTLED_MAX_ON_PM) on = (float)KH_MOTLED_MAX_ON_PM;
    if (power_pm >= (float)KH_MOTLED_MAX_ON_PM) s->max = true;
    else if (power_pm < (float)KH_MOTLED_MAX_OFF_PM) s->max = false;
    if (power_pm >= on) s->perf = true;
    else if (power_pm < on - (float)KH_MOTLED_PERF_HYST_PM) s->perf = false;
    if (power_pm >= (float)KH_MOTLED_RUN_ON_PM) s->run = true;
    else if (power_pm < (float)KH_MOTLED_RUN_OFF_PM) s->run = false;
    if (s->max) s->perf = true;
    if (s->perf) s->run = true;
    return s->max ? KP_MOT_MAX : s->perf ? KP_MOT_PERF : s->run ? KP_MOT_RUN : KP_MOT_OFF;
}
