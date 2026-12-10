#include "kh_thermal.h"

#include <math.h>
#include <string.h>

void kh_thermal_cfg_default(kh_thermal_cfg_t *c)
{
    *c = (kh_thermal_cfg_t){
        .alarm_c10 = {650, 1200, 1000},
        .rise_c10 = {50, 200, 200},
        .runaway_c10 = {1000, 1800, 1500},
        .cool_hyst_c10 = 100,
    };
}

void kh_thermal_init(kh_thermal_t *s, const kh_thermal_cfg_t *cfg)
{
    memset(s, 0, sizeof *s);
    if (cfg) s->cfg = *cfg;
    else kh_thermal_cfg_default(&s->cfg);
    s->t_trig_c10 = KP_I16_INVALID;
}

static bool valid(int16_t t) { return t != KP_I16_INVALID; }

static void go(kh_thermal_t *s, uint8_t phase, int64_t now)
{
    s->phase = phase;
    s->t_phase = now ? now : 1;
}

/* toutes les températures connues sont sous (seuil − hystérésis), et celle du fautif est connue */
static bool all_cool(const kh_thermal_t *s, const kh_thermal_in_t *in)
{
    for (int i = 0; i < KP_TH_N; i++)
        if (valid(in->t_c10[i]) && in->t_c10[i] > s->cfg.alarm_c10[i] - s->cfg.cool_hyst_c10) return false;
    const int ci = s->culprit >= KP_THS_BATT && s->culprit <= KP_THS_CTRL ? (int)s->culprit - KP_THS_BATT : -1;
    return ci < 0 || valid(in->t_c10[ci]);
}

void kh_thermal_step(kh_thermal_t *s, const kh_thermal_in_t *in, int64_t now)
{
    s->batt_open = in->batt_open;
    s->pv_open = in->pv_open;
    s->detector = in->detector;

    if (s->phase == KP_THP_OK) {
        int src = -1, over = 0;
        for (int i = 0; i < KP_TH_N; i++) {
            if (!valid(in->t_c10[i]) || in->t_c10[i] < s->cfg.alarm_c10[i]) continue;
            const int ov = in->t_c10[i] - s->cfg.alarm_c10[i];
            if (src < 0 || ov > over) {
                src = i;
                over = ov;
            }
        }
        if (src >= 0) {
            if (!s->t_hot) s->t_hot = now ? now : 1;
        } else {
            s->t_hot = 0;
        }
        const bool hot = src >= 0 && now - s->t_hot >= KH_TH_CONFIRM_MS;
        if (!in->detector && !hot) return;
        s->culprit = src >= 0 ? (uint8_t)(KP_THS_BATT + src) : (uint8_t)KP_THS_DETECTOR;
        s->t_trig_c10 = src >= 0 ? in->t_c10[src] : (int16_t)KP_I16_INVALID;
        s->t_cut = now ? now : 1;
        s->t_quiet = 0;
        s->open_batt = false;
        go(s, KP_THP_CUT, now);
        return;
    }

    /* indice de la source fautive ; −1 : détecteur seul */
    const int ci = s->culprit >= KP_THS_BATT && s->culprit <= KP_THS_CTRL ? (int)s->culprit - KP_THS_BATT : -1;
    const int16_t tc = ci >= 0 ? in->t_c10[ci] : (int16_t)KP_I16_INVALID;
    const int64_t in_phase = now - s->t_phase;

    /* remise à zéro : froid, détecteur muet, fautif mesuré */
    if (in->reset && !in->detector && all_cool(s, in)) {
        const kh_thermal_cfg_t cfg = s->cfg;
        kh_thermal_init(s, &cfg);
        s->batt_open = in->batt_open;
        s->pv_open = in->pv_open;
        s->detector = in->detector;
        return;
    }

    /* l'ouverture de la batterie attend que la puissance soit retombée (ou 2 s) */
    if (!s->open_batt && ((in->power_w == in->power_w && in->power_w <= KH_TH_POWER_ZERO_W) || now - s->t_cut >= KH_TH_CUT_WAIT_MS))
        s->open_batt = true;

    /* détecteur seul : durée de silence */
    if (in->detector) s->t_quiet = 0;
    else if (!s->t_quiet) s->t_quiet = now ? now : 1;

    if (s->phase != KP_THP_RUNAWAY) {
        bool runaway = false;
        for (int i = 0; i < KP_TH_N; i++)
            if (valid(in->t_c10[i]) && in->t_c10[i] >= s->cfg.runaway_c10[i]) runaway = true;
        if (!runaway && now - s->t_cut >= KH_TH_SETTLE_MS && ci >= 0 && valid(tc) && valid(s->t_trig_c10) &&
            tc >= s->t_trig_c10 + s->cfg.rise_c10[ci])
            runaway = true; /* elle continue à monter alors que tout est coupé */
        if (runaway) {
            s->open_batt = true;
            go(s, KP_THP_RUNAWAY, now);
            return;
        }
    }

    switch (s->phase) {
    case KP_THP_CUT:
        if (in_phase >= KH_TH_DWELL_MS && in->batt_open) go(s, KP_THP_BATT_OFF, now);
        else if (in_phase >= KH_TH_STEP_TIMEOUT_MS) go(s, KP_THP_LAND, now);
        break;
    case KP_THP_BATT_OFF:
        if (in_phase >= KH_TH_DWELL_MS && in->pv_open) go(s, KP_THP_PV_OFF, now);
        else if (in_phase >= KH_TH_STEP_TIMEOUT_MS) go(s, KP_THP_LAND, now);
        break;
    case KP_THP_PV_OFF:
        if (in_phase >= KH_TH_DWELL_MS) go(s, KP_THP_LAND, now);
        break;
    case KP_THP_LAND: {
        const bool cooled = !in->detector && (ci >= 0 ? valid(tc) && tc <= s->cfg.alarm_c10[ci] - s->cfg.cool_hyst_c10
                                                       : s->t_quiet && now - s->t_quiet >= KH_TH_QUIET_MS);
        if (cooled) go(s, KP_THP_COOLING, now);
        break;
    }
    case KP_THP_COOLING: {
        const bool heated = in->detector || (ci >= 0 && valid(tc) && tc >= s->cfg.alarm_c10[ci]);
        if (heated) go(s, KP_THP_LAND, now);
        break;
    }
    default: /* RUNAWAY : mémorisé */
        break;
    }
}

kh_thermal_out_t kh_thermal_outputs(const kh_thermal_t *s)
{
    kh_thermal_out_t o = {.phase = s->phase, .culprit = s->culprit};
    const bool active = s->phase != KP_THP_OK;
    o.cut_power = active;
    o.open_batt = active && (s->open_batt || s->phase == KP_THP_RUNAWAY);
    o.open_pv = s->phase >= KP_THP_BATT_OFF; /* après la batterie (ou aussitôt en cas d'emballement) */
    o.alarm = active && s->phase != KP_THP_COOLING && (s->culprit != KP_THS_DETECTOR || s->detector);
    return o;
}

void kh_thermal_frame(const kh_thermal_t *s, const kh_thermal_in_t *in, kp_therm_t *out)
{
    for (int i = 0; i < KP_TH_N; i++) out->t_c10[i] = in->t_c10[i];
    out->culprit = s->culprit;
    out->phase = s->phase;
    out->flags = (uint8_t)((in->batt_open ? KP_THF_BATT_OPEN : 0) | (in->pv_open ? KP_THF_PV_OPEN : 0));
}
