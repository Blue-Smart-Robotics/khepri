#include "kh_facade.h"

#include <math.h>

void kh_alerts(const kh_model_t *m, const kh_panel_view_t *v, const kh_energy_t *e, bool link_expected, int64_t now_ms,
               kh_alerts_t *out)
{
    *out = (kh_alerts_t){0};
    if (e && e->batt_ok) {
        out->soc_low = e->soc_pct < KH_SOC_CAUTION_PCT;
        out->endurance_low = e->level_h < KH_ENDURANCE_CAUTION_H;
    }
    out->link_lost = link_expected && !kh_link_ok(m, now_ms);
    out->sw_fault = v->sw_fault;
    for (int k = 0; k < KP_MAX_NODES; k++) {
        const int lvl = kh_vib_level(&m->node[k], now_ms);
        out->vib_warn |= lvl == 1;
        out->vib_alarm |= lvl == 2;
    }
    out->vib_alarm |= m->alarm_pending;
    out->level = out->vib_alarm ? 2
                 : (out->soc_low || out->endurance_low || out->link_lost || out->sw_fault || out->vib_warn) ? 1
                                                                                                          : 0;
}

void kh_facade_ring(const kh_alerts_t *a, const kh_panel_view_t *v, float thr_pct, float power_pm, uint8_t bright, kp_ring_t *out)
{
    /* jamais plus de 100 % de la pleine puissance, ni pour la consigne ni pour la puissance */
    float t = thr_pct * 10.0f;
    if (!(t > 0)) t = 0;
    if (t > 1000.0f) t = 1000.0f;
    float p = power_pm;
    if (!(p > 0)) p = 0;
    if (p > 1000.0f) p = 1000.0f;
    out->base = v->maint ? KP_RING_MAINT : KP_RING_THROTTLE;
    out->alert = (uint8_t)a->level;
    out->fire = v->fire;
    out->bright = bright;
    out->value_pm = (uint16_t)lroundf(t);
    out->power_pm = (uint16_t)lroundf(p);
    out->mot = KP_MOT_OFF;
}

void kh_facade_motled(kh_motled_t *s, const kh_panel_view_t *v, float power_pm, float perf_pm, kp_ring_t *out)
{
    out->mot = kh_motled_update(s, power_pm, perf_pm, v->prop_known && v->prop_cut);
}
