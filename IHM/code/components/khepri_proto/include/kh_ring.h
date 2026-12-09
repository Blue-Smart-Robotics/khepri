/*
 * kh_ring.h — KHÉPRI : anneau de 16 LED SK6812 autour du bouton (carte LED, révision r20) et LED unique
 * « moteur », vus par le pilote comme un liseré lumineux. Fonctions pures : l'écran rond décide de l'état
 * (kp_ring_t, trame 0x692), le STM32 de la façade (ou la maquette du site) appelle kh_ring_render() à
 * chaque image.
 *
 * L'anneau porte l'information, par ordre de priorité :
 *   1. INCENDIE : balayage rouge rapide, deux têtes opposées (un tour en 0,8 s), fond rouge faible. Il
 *      continue une fois le son coupé ; quand l'incendie est maîtrisé (profil LATCH), balayage lent d'une
 *      seule tête (un tour en 3 s) pour rappeler que le système a brûlé ;
 *   2. ALARME VIBRATOIRE (niveau 2) : balayage rouge d'une seule tête (un tour en 1,4 s) ;
 *   3. MAINT (inverseur sur SOL) : bleu fixe sur tout l'anneau ; une mise en garde y ajoute quatre points
 *      ambre qui respirent ;
 *   4. VOL : silence quand tout va bien (consigne et puissance nulles = anneau éteint) ; sinon l'arc suit la
 *      puissance réelle comme la jauge ronde : VERT jusqu'à la puissance de référence (`limit_pm`, 3,5 kW),
 *      AMBRE au-delà (zone « OVERRIDE », jusqu'à 100 % = pleine puissance, jamais plus) ; toutes les LED
 *      ambre qui pulsent en mise en garde. Un point blanc marque la consigne du bouton.
 * Les balayages tournent dans le sens horaire (LED 0, 1, 2…), comme la jauge ronde.
 *
 * LED unique « moteur » (une seule diode, pas deux) : éteinte = moteurs arrêtés ou coupure générale,
 * verte = moteur en marche, rouge = puissance maximale atteinte. kh_motled_update() la décide avec une
 * hystérésis, kh_motled_render() donne sa couleur.
 *
 * Même géométrie que la jauge ronde : angles comptés dans le sens horaire depuis le bas de l'écran,
 * 0 % à 20°, 100 % (pleine puissance) à 315° ; la zone verte s'arrête à `limit_pm` × 0,295°.
 * `power_pm`, `value_pm` et `limit_pm` sont en ‰ de la pleine puissance (échelle kh_pscale_t).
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

/* balayages (périodes d'un tour, en ms) */
#define KH_RING_FIRE_PERIOD_MS 800u
#define KH_RING_FIRE_LATCHED_PERIOD_MS 3000u
#define KH_RING_VIB_PERIOD_MS 1400u

/* LED unique « moteur » : seuils en ‰ de la pleine puissance (6 kW : 1 % = 60 W) */
#define KH_MOTLED_RUN_ON_PM 10  /* moteur en marche au-dessus de 1 % (≈ 60 W) */
#define KH_MOTLED_RUN_OFF_PM 5
#define KH_MOTLED_MAX_ON_PM 990 /* puissance maximale atteinte à 99 % */
#define KH_MOTLED_MAX_OFF_PM 960

typedef struct {
    uint8_t r, g, b;
} kh_rgb_t;

/* `limit_pm` : fin de la zone verte, en ‰ de la pleine puissance (kp_knob_cfg_t.limit_pm, trame 0x691) ;
 * 0 ou plus de 1000 → pas de zone « OVERRIDE » (tout l'arc reste vert) */
void kh_ring_render(const kp_ring_t *in, uint16_t limit_pm, uint32_t t_ms, kh_rgb_t out[KH_RING_N]);

typedef struct {
    bool run, max;
} kh_motled_t;

/* État de la LED moteur (KP_MOT_*) pour la puissance électrique `power_pm` ; `cut` : coupure générale */
uint8_t kh_motled_update(kh_motled_t *s, float power_pm, bool cut);
/* Couleur de la LED pour un état KP_MOT_* et la luminosité demandée (0..255), avec un plancher de lisibilité */
kh_rgb_t kh_motled_render(uint8_t mot, uint8_t bright);

#ifdef __cplusplus
}
#endif
