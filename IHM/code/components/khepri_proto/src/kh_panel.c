#include "kh_panel.h"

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
