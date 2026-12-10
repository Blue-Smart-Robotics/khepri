/*
 * kh_ring.h — KHÉPRI : anneau de 16 LED SK6812 autour du bouton (carte LED, révision r20), vu par le pilote
 * comme un liseré lumineux. Fonctions pures : l'écran rond décide de l'état (kp_ring_t, trame 0x692), le STM32
 * de la façade (ou la maquette du site) appelle kh_ring_render() à chaque image.
 *
 * L'anneau ne sert qu'à deux choses (décision d'Antoine, 10 déc.) ; le reste est sur les écrans, il reste éteint :
 *   1. ALARMES, sur tout l'anneau (360°), par ordre de priorité :
 *      - INCENDIE : balayage rouge rapide, deux têtes opposées (un tour en 0,8 s), fond rouge faible. Il
 *        continue une fois le son coupé ; quand l'incendie est maîtrisé (profil LATCH), balayage lent d'une
 *        seule tête (un tour en 3 s) pour rappeler que le système a brûlé ;
 *      - ALARME VIBRATOIRE (niveau 2) : balayage rouge d'une seule tête (un tour en 1,4 s) ;
 *   2. LE VOYANT MOTEUR DE LA CS-22 (annexe I, § 3, CS 22.1305 : « simple indication, p. ex. un voyant vert, que le
 *      moteur donne la puissance… » et « p. ex. un voyant rouge, que la limite est atteinte »). Il remplace la LED
 *      moteur, qui n'existe plus ; UNE SEULE LED, KH_RING_LED_MOTOR, en haut de l'anneau (le haut de l'écran tombe
 *      entre deux LED : on prend celle de droite) :
 *      - VERTE dès que le moteur donne de la puissance (1 % de la pleine puissance, kh_motled_update) ;
 *      - ROUGE à la puissance maximale (99 % de la pleine puissance, avec hystérésis) : c'est la même LED.
 * Plus d'arc de puissance, de point de consigne, de bleu en mode sol ni de mise en garde sur l'anneau.
 * Les balayages tournent dans le sens horaire (LED 0, 1, 2…).
 *
 * Géométrie : angles comptés dans le sens horaire depuis le bas de l'écran ; la LED 0 est à 11,25° du bas, pas
 * de 22,5° ; le haut de l'écran est à 180°, entre les LED 7 (168,75°) et 8 (191,25°).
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
/* le voyant moteur : une seule LED, l'une des deux qui encadrent le haut de l'écran (LED 7 à 168,75° et LED 8 à
 * 191,25° avec la LED 0 à 11,25° : le haut tombe entre les deux). On prend la 8 : à droite de la verticale. */
#define KH_RING_LED_MOTOR 8

/* balayages (périodes d'un tour, en ms) */
#define KH_RING_FIRE_PERIOD_MS 800u
#define KH_RING_FIRE_LATCHED_PERIOD_MS 3000u
#define KH_RING_VIB_PERIOD_MS 1400u

/* Voyant « moteur » : seuils en ‰ de la pleine puissance (6 kW : 1 % = 60 W). KP_MOT_RUN (moteur en marche) allume la
 * LED en vert, KP_MOT_MAX (puissance maximale atteinte) la fait passer au rouge. */
#define KH_MOTLED_RUN_ON_PM 10  /* moteur en marche au-dessus de 1 % (≈ 60 W) */
#define KH_MOTLED_RUN_OFF_PM 5
#define KH_MOTLED_MAX_ON_PM 990 /* puissance maximale atteinte à 99 % */
#define KH_MOTLED_MAX_OFF_PM 960

typedef struct {
    uint8_t r, g, b;
} kh_rgb_t;

void kh_ring_render(const kp_ring_t *in, uint32_t t_ms, kh_rgb_t out[KH_RING_N]);

typedef struct {
    bool run, max;
} kh_motled_t;

/* État du voyant moteur (KP_MOT_*) pour la puissance électrique `power_pm` (‰ de la pleine puissance) ; `cut` : coupure générale */
uint8_t kh_motled_update(kh_motled_t *s, float power_pm, bool cut);

#ifdef __cplusplus
}
#endif
