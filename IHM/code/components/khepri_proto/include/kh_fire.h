/*
 * kh_fire.h — KHÉPRI : alarme incendie, indépendante du BMS (détecteur propre).
 *
 * Remarques de D. Colin : diode rouge séparée en partie haute de l'instrument, alarme sonore pour
 * un incendie grave ; l'alarme sonore se coupe en appuyant sur la diode (qui reste allumée : elle ne
 * doit pas être un facteur de stress permanent) ; panachage possible : alarme sonore et diode fixe,
 * puis, l'incendie maîtrisé, diode qui clignote sans son pour rappeler que le système a brûlé et
 * n'est plus utilisable.
 *
 * Deux profils, un seul changement de constante :
 *   KH_FIRE_PROFILE_PLAIN  — incendie : diode clignote + son ; appui : son coupé, la diode continue ;
 *                            incendie maîtrisé : tout s'éteint ;
 *   KH_FIRE_PROFILE_LATCH  — incendie : diode fixe + son ; appui : son coupé ; incendie maîtrisé : la
 *                            diode clignote lentement, sans son, jusqu'à une remise à zéro volontaire
 *                            en maintenance (par défaut : un pack qui a brûlé ne se réutilise pas).
 *
 * Machine à états pure (aucune dépendance matérielle) pour le maître et le STM32 de la façade, qui
 * pilotent la diode et le buzzer. Les écrans ne font qu'afficher l'état (trame KP_ID_PANEL).
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "kp_frames.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_FIRE_CLEAR_MS 10000   /* détecteur muet pendant 10 s avant de déclarer l'incendie maîtrisé */
#define KH_FIRE_FAST_MS 250      /* clignotement rapide : période 250 ms (4 Hz) */
#define KH_FIRE_SLOW_MS 1000     /* clignotement lent de rappel : période 1 s */

typedef enum { KH_FIRE_PROFILE_PLAIN = 0, KH_FIRE_PROFILE_LATCH = 1 } kh_fire_profile_t;

typedef struct {
    kh_fire_profile_t profile;
    uint8_t state;       /* KP_FIRE_* */
    int64_t t_quiet;     /* depuis quand le détecteur est muet, 0 = actif */
    bool det_prev;
} kh_fire_t;

typedef enum { KH_LED_OFF = 0, KH_LED_STEADY, KH_LED_FLASH_FAST, KH_LED_FLASH_SLOW } kh_led_mode_t;
typedef struct {
    kh_led_mode_t led_mode;
    bool led;     /* niveau de la diode à cet instant */
    bool buzzer;
} kh_fire_out_t;

void kh_fire_init(kh_fire_t *f, kh_fire_profile_t profile);
/* `detected` : détecteur d'incendie ; `ack` : front d'appui sur la diode (ou KHN_CMD_ACK_FIRE) ;
 * `reset` : remise à zéro (l'appelant a vérifié le mode SOL). */
void kh_fire_step(kh_fire_t *f, bool detected, bool ack, bool reset, int64_t now_ms);
kh_fire_out_t kh_fire_outputs(const kh_fire_t *f, int64_t now_ms);

#ifdef __cplusplus
}
#endif
