/*
 * kh_ring.h — KHÉPRI : anneau de 16 LED SK6812 autour du bouton (carte LED, révision r20), vu par le
 * pilote comme un liseré lumineux. Fonction pure : l'écran rond décide de l'état (kp_ring_t, trame
 * 0x692), le STM32 de la façade (ou la maquette du site) appelle kh_ring_render() à chaque image.
 *
 * Mêmes règles que les écrans :
 *   - silence quand tout va bien : consigne et puissance nulles = anneau éteint ;
 *   - vert = la propulsion délivre sa puissance (l'arc suit la puissance réelle, comme la jauge ronde),
 *     ambre au-delà de 100 % ; un point blanc marque la consigne du bouton ;
 *   - bleu respirant = mode SOL (maintenance) ;
 *   - ambre = mise en garde (arc ambre qui respire) ; rouge clignotant = alarme ;
 *   - incendie : rouge fixe pendant l'alarme, clignotement lent de rappel ensuite ; prioritaire sur tout.
 *
 * Même géométrie que la jauge ronde : angles comptés dans le sens horaire depuis le bas de l'écran,
 * 0 % à 20°, 100 % à 315°, 1220 ‰ à 360° (retour au départ).
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "kp_frames.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_RING_N 16
#define KH_RING_STEP_DEG 22.5f
/* angle de la LED 0, sens horaire depuis le bas de l'écran : à vérifier sur la carte (README carte façade, r20) */
#define KH_RING_LED0_DEG 11.25f
#define KH_RING_START_DEG 20.0f
#define KH_RING_DEG_PER_PM 0.295f

typedef struct {
    uint8_t r, g, b;
} kh_rgb_t;

void kh_ring_render(const kp_ring_t *in, uint32_t t_ms, kh_rgb_t out[KH_RING_N]);

#ifdef __cplusplus
}
#endif
