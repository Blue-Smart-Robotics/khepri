#include "kh_haptic.h"

#include <math.h>
#include <stdlib.h>

#define MAX_DET 40

static uint16_t to_pm(float w, float max_w)
{
    if (!(max_w > 0) || !isfinite(w) || w < 0) return KP_PM_NONE;
    /* arrondi au centième de la pleine puissance : le cran « soleil » ne doit pas trembler avec le nuage qui passe */
    const float pm = floorf(w / max_w * 100.0f + 0.5f) * 10.0f;
    if (pm > (float)KH_KNOB_MAX_PM) return KP_PM_NONE; /* hors course : pas de cran */
    return (uint16_t)pm;
}

void kh_haptic_profile(const kh_energy_t *e, const kh_energy_cfg_t *cfg, const kh_pscale_t *sc, uint8_t strength, kp_knob_cfg_t *out)
{
    kh_pscale_t def;
    if (!sc) {
        kh_pscale_init(&def, 0, 0);
        sc = &def;
    }
    out->profile = KP_KNOB_THROTTLE;
    out->fine_pm10 = KH_KNOB_FINE_PM10;
    out->strength = strength;
    out->limit_pm = sc->limit_pm;
    out->solar_pm = (e && e->solar_ok) ? to_pm(e->solar_w, sc->max_w) : KP_PM_NONE;
    out->level_pm = (cfg && cfg->level_w > 0) ? to_pm(cfg->level_w, sc->max_w) : KP_PM_NONE;
}

uint16_t kh_haptic_limit(const kp_knob_cfg_t *c)
{
    const uint16_t l = c->limit_pm;
    return (l == 0 || l > KH_KNOB_MAX_PM) ? (uint16_t)KH_KNOB_MAX_PM : l;
}

static void add(kh_detent_t *o, int *n, int max, uint16_t pm, kh_detent_kind_t k)
{
    if (*n >= max) return;
    /* tri par insertion */
    int i = *n;
    while (i > 0 && o[i - 1].pm > pm) { o[i] = o[i - 1]; i--; }
    o[i].pm = pm;
    o[i].kind = k;
    (*n)++;
}

int kh_haptic_detents(const kp_knob_cfg_t *c, kh_detent_t *out, int max)
{
    int n = 0;
    if (c->profile != KP_KNOB_THROTTLE) return 0;
    const int lim = kh_haptic_limit(c);
    add(out, &n, max, 0, KH_DET_ZERO);
    add(out, &n, max, (uint16_t)lim, KH_DET_LIMIT);
    const bool has_s = c->solar_pm != KP_PM_NONE && c->solar_pm > 0 && c->solar_pm < lim;
    const bool has_l = c->level_pm != KP_PM_NONE && c->level_pm > 0 && c->level_pm < lim && !(has_s && c->level_pm == c->solar_pm);
    if (has_s) add(out, &n, max, c->solar_pm, KH_DET_SOLAR);
    if (has_l) add(out, &n, max, c->level_pm, KH_DET_LEVEL);
    const int step = c->fine_pm10 * 10;
    if (step >= 20) {
        for (int p = step; p < lim; p += step) {
            /* pas de cran fin collé à un cran marqué : il serait inatteignable */
            if (has_s && abs(p - (int)c->solar_pm) < step / 2 + 1) continue;
            if (has_l && abs(p - (int)c->level_pm) < step / 2 + 1) continue;
            if (abs(p - lim) < step / 2 + 1) continue;
            add(out, &n, max, (uint16_t)p, KH_DET_FINE);
        }
    }
    return n;
}

static float weight(kh_detent_kind_t k)
{
    switch (k) {
    case KH_DET_ZERO:
    case KH_DET_LIMIT: return 1.0f;
    case KH_DET_SOLAR:
    case KH_DET_LEVEL: return 0.7f;
    default: return 0.35f;
    }
}

float kh_haptic_force(const kp_knob_cfg_t *c, float pm)
{
    if (c->profile != KP_KNOB_THROTTLE) return 0.0f;
    const float s = (float)c->strength / 255.0f;
    const float lim = (float)kh_haptic_limit(c);
    if (pm <= 0.0f) return (pm < -1.0f ? 1.0f : -pm) * s; /* butée basse : rappel vers 0 */
    if (pm >= (float)KH_KNOB_MAX_PM) return -s;             /* butée haute : pleine puissance */
    if (pm > lim) {                                         /* zone « OVERRIDE » : ressort doux vers la limite */
        const float x = (pm - lim) / 40.0f;
        return -(x > 1.0f ? 1.0f : x) * 0.8f * s;
    }
    kh_detent_t d[MAX_DET];
    const int n = kh_haptic_detents(c, d, MAX_DET);
    if (n < 2) return 0.0f;
    for (int i = 0; i + 1 < n; i++) {
        if (pm >= (float)d[i].pm && pm <= (float)d[i + 1].pm) {
            const float a = (float)d[i].pm, b = (float)d[i + 1].pm;
            const float t = (pm - a) / (b - a);
            const float w = weight(t < 0.5f ? d[i].kind : d[i + 1].kind);
            return -sinf(6.2831853f * t) * w * s;
        }
    }
    return 0.0f;
}

const char *kh_haptic_label(const kp_knob_cfg_t *c, float pm)
{
    kh_detent_t d[MAX_DET];
    const int n = kh_haptic_detents(c, d, MAX_DET);
    const float tol = 12.0f; /* ‰ : environ un quart de cran fin */
    for (int i = 0; i < n; i++) {
        if (fabsf(pm - (float)d[i].pm) > tol) continue;
        switch (d[i].kind) {
        case KH_DET_ZERO: return "ARRET";
        case KH_DET_SOLAR: return "SOLEIL";
        case KH_DET_LEVEL: return "PALIER";
        case KH_DET_LIMIT: return "LIMITE";
        default: return NULL;
        }
    }
    return NULL;
}

bool kh_haptic_override(const kp_knob_cfg_t *c, float pm)
{
    return pm > (float)kh_haptic_limit(c);
}
