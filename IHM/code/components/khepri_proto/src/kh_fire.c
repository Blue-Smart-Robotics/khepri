#include "kh_fire.h"

void kh_fire_init(kh_fire_t *f, kh_fire_profile_t profile)
{
    *f = (kh_fire_t){.profile = profile, .state = KP_FIRE_CLEAR};
}

void kh_fire_step(kh_fire_t *f, bool detected, bool ack, bool reset, int64_t now_ms)
{
    switch (f->state) {
    case KP_FIRE_CLEAR:
        if (detected) {
            f->state = KP_FIRE_ALARM;
            f->t_quiet = 0;
        }
        break;
    case KP_FIRE_ALARM:
    case KP_FIRE_ACK:
        if (f->state == KP_FIRE_ALARM && ack) f->state = KP_FIRE_ACK; /* le son se coupe, la diode reste */
        if (detected) {
            f->t_quiet = 0;
        } else {
            if (!f->t_quiet) f->t_quiet = now_ms ? now_ms : 1;
            if (now_ms - f->t_quiet >= KH_FIRE_CLEAR_MS) { /* maîtrisé */
                f->state = f->profile == KH_FIRE_PROFILE_LATCH ? KP_FIRE_LATCHED : KP_FIRE_CLEAR;
                f->t_quiet = 0;
            }
        }
        break;
    case KP_FIRE_LATCHED:
        if (detected) f->state = KP_FIRE_ALARM; /* nouveau départ de feu */
        else if (reset) f->state = KP_FIRE_CLEAR;
        break;
    default:
        f->state = KP_FIRE_CLEAR;
        break;
    }
    f->det_prev = detected;
}

static bool flash(int64_t now_ms, int period_ms) { return (now_ms % period_ms) < period_ms / 2; }

kh_fire_out_t kh_fire_outputs(const kh_fire_t *f, int64_t now_ms)
{
    kh_fire_out_t o = {.led_mode = KH_LED_OFF};
    const bool latch = f->profile == KH_FIRE_PROFILE_LATCH;
    switch (f->state) {
    case KP_FIRE_ALARM:
        o.led_mode = latch ? KH_LED_STEADY : KH_LED_FLASH_FAST;
        o.buzzer = true;
        break;
    case KP_FIRE_ACK:
        o.led_mode = latch ? KH_LED_STEADY : KH_LED_FLASH_FAST;
        break;
    case KP_FIRE_LATCHED:
        o.led_mode = KH_LED_FLASH_SLOW;
        break;
    default:
        break;
    }
    switch (o.led_mode) {
    case KH_LED_STEADY: o.led = true; break;
    case KH_LED_FLASH_FAST: o.led = flash(now_ms, KH_FIRE_FAST_MS); break;
    case KH_LED_FLASH_SLOW: o.led = flash(now_ms, KH_FIRE_SLOW_MS); break;
    default: o.led = false; break;
    }
    return o;
}
