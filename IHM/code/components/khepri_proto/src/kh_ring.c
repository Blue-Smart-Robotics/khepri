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
    /* le voyant moteur de la CS-22 (il remplace la LED moteur) : une seule LED, en haut de l'anneau, verte dès que le
     * moteur donne de la puissance (RUN), rouge à la puissance maximale (MAX). Le reste de l'anneau reste éteint.
     * Rien d'autre : ni arc de puissance, ni consigne, ni mode sol, ni mise en garde (les écrans les montrent). */
    if (in->mot == KP_MOT_RUN || in->mot == KP_MOT_MAX) {
        const float k = bright < 0.7f ? 0.7f : bright; /* plus fort que n'importe quel reflet : on le voit de jour */
        const bool max = in->mot == KP_MOT_MAX;
        out[KH_RING_LED_MOTOR].r = (uint8_t)((max ? RED_R : GRN_R) * k);
        out[KH_RING_LED_MOTOR].g = (uint8_t)((max ? RED_G : GRN_G) * k);
        out[KH_RING_LED_MOTOR].b = (uint8_t)((max ? RED_B : GRN_B) * k);
    }
}

/* ------------------------------------------------------------------ état du voyant « moteur » */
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
