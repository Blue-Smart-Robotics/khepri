#include "kh_panel.h"

#include <stdio.h>

kh_sw_state_t kh_sw_decode(uint8_t sw)
{
    kh_sw_state_t s = {.mode = KH_MODE_VOL};
    const bool vol = sw & KP_SW_VOL, sol = sw & KP_SW_SOL;
    if (sol && !vol) s.mode = KH_MODE_MAINT; /* la maintenance exige un contact SOL seul, franchement fermé */
    else if (vol == sol) s.mode_fault = true; /* aucun contact ou les deux : VOL par défaut */

    const bool on = sw & KP_SW_PROP_ON, cut = sw & KP_SW_PROP_CUT;
    if (on && !cut) {
        s.prop_cut = false;
    } else {
        s.prop_cut = true; /* position sûre */
        s.prop_fault = on == cut;
    }
    return s;
}

uint8_t kh_sw_filter(kh_sw_filter_t *f, uint8_t raw, uint32_t dt_ms)
{
    if (!f->init) {
        f->init = true;
        f->stable = f->cand = raw;
        f->held_ms = 0;
        return raw;
    }
    if (raw != f->cand) {
        f->cand = raw;
        f->held_ms = 0;
    } else if (f->cand != f->stable) {
        f->held_ms += dt_ms;
        if (f->held_ms >= KH_SW_DEBOUNCE_MS) f->stable = f->cand;
    }
    return f->stable;
}

void kh_panel_view(const kh_model_t *m, int64_t now_ms, bool bench, kh_panel_view_t *v)
{
    *v = (kh_panel_view_t){.mode = KH_MODE_VOL};
    v->fresh = kh_fresh(m->t_panel, now_ms, KH_PANEL_STALE_MS);
    if (m->panel_seen) {
        v->known = true;
        v->fire = m->panel.fire;
        v->usb = m->panel.usb;
        v->usb_w = m->panel.usb_w;
        v->flags = m->panel.flags;
    }
    for (int i = 0; i < KP_TH_N; i++) v->th_c10[i] = KP_I16_INVALID;
    if (m->therm_seen) {
        v->th_phase = m->therm.phase;
        v->th_culprit = m->therm.culprit;
        v->th_flags = m->therm.flags;
        if (kh_fresh(m->t_therm, now_ms, KH_STALE_MS))
            for (int i = 0; i < KP_TH_N; i++) v->th_c10[i] = m->therm.t_c10[i];
    }
    if (v->fresh) {
        const kh_sw_state_t s = kh_sw_decode(m->panel.sw);
        v->mode = s.mode;
        v->prop_cut = s.prop_cut;
        v->prop_known = true;
        v->sw_fault = (s.mode_fault || s.prop_fault) && m->panel_fault_t && now_ms - m->panel_fault_t >= KH_SW_FAULT_SHOW_MS;
    } else if (!m->panel_seen && bench) {
        v->mode = KH_MODE_MAINT; /* carte d'essai : personne n'a encore dit qu'on vole */
    }
    /* trame périmée après en avoir reçu : VOL (la maintenance n'est plus confirmée) */
    v->maint = v->mode == KH_MODE_MAINT;
}

/* ------------------------------------------------------------------ page incendie : textes (modifiables ici) */
#define KH_TXT_FIRE "INCENDIE"
#define KH_TXT_COOLING "COOLING"
#define KH_TXT_RUNAWAY "THERMAL RUNAWAY"
#define KH_TXT_BATT_OFF "BATTERIE D\xC3\x89" "CONNECT\xC3\x89" "E"
#define KH_TXT_PV_OFF "SOLAIRE D\xC3\x89" "CONNECT\xC3\x89"
#define KH_TXT_LAND "LAND"

void kh_therm_ui(const kh_panel_view_t *v, kh_therm_ui_t *u)
{
    *u = (kh_therm_ui_t){.header = KH_TXT_FIRE, .culprit = "", .temp = ""};
    const uint8_t p = v->th_phase;
    const bool legacy = p == KP_THP_OK && (v->fire == KP_FIRE_ALARM || v->fire == KP_FIRE_ACK);
    const bool active = (p >= KP_THP_CUT && p <= KP_THP_LAND) || p == KP_THP_RUNAWAY;
    u->visible = legacy || active || (p == KP_THP_COOLING && !v->maint);
    if (!u->visible || legacy) return;

    u->amber = p == KP_THP_COOLING;
    if (p == KP_THP_COOLING) u->header = KH_TXT_COOLING;
    else if (p == KP_THP_RUNAWAY) u->header = KH_TXT_RUNAWAY;

    switch (v->th_culprit) {
    case KP_THS_BATT: u->culprit = "BATTERIE"; break;
    case KP_THS_MOTOR: u->culprit = "MOTEURS"; break;
    case KP_THS_CTRL: u->culprit = "CONTR\xC3\x94LEUR"; break;
    case KP_THS_DETECTOR: u->culprit = "D\xC3\x89TECTEUR"; break;
    default: break;
    }
    if (v->th_culprit == KP_THS_DETECTOR) {
        snprintf(u->temp, sizeof u->temp, "FEU");
    } else if (v->th_culprit >= KP_THS_BATT && v->th_culprit <= KP_THS_CTRL) {
        const int16_t t = v->th_c10[v->th_culprit - KP_THS_BATT];
        if (t == KP_I16_INVALID) snprintf(u->temp, sizeof u->temp, "--- \xC2\xB0" "C");
        else snprintf(u->temp, sizeof u->temp, "%d \xC2\xB0" "C", (t >= 0 ? t + 5 : t - 5) / 10);
    }

    if (p >= KP_THP_BATT_OFF && (v->th_flags & KP_THF_BATT_OPEN)) u->line[u->n_lines++] = KH_TXT_BATT_OFF;
    if (p >= KP_THP_PV_OFF && (v->th_flags & KP_THF_PV_OPEN)) u->line[u->n_lines++] = KH_TXT_PV_OFF;
    if (p >= KP_THP_LAND) {
        u->line[u->n_lines++] = KH_TXT_LAND;
        u->land = true;
    }
}
