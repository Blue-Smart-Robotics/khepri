/*
 * kh_haptic.h — KHÉPRI : crans du bouton moteur (BLDC piloté en FOC par le STM32 de la façade, MT6701,
 * jauges d'appui). L'écran rond calcule le profil à partir de l'énergie (trame KP_ID_KNOB_CFG) ; le STM32
 * l'applique. Le calcul de la force est ici, en C pur, pour que le STM32, les tests et la maquette du
 * site s'appuient sur le même modèle.
 *
 * Le bouton est absolu : sa position EST la consigne de régime (‰ de la puissance de référence,
 * 0 à 1220 ‰). Les crans marquent ce qui compte :
 *   - 0 ‰ : arrêt (cran dur) ;
 *   - un cran fin tous les 5 % (réglable) ;
 *   - « SOLEIL » : la puissance du soleil (suivi du soleil, bilan de la batterie nul) ;
 *   - « PALIER » : la puissance du vol en palier ;
 *   - 1000 ‰ : 100 %, cran dur ; au-delà, zone ambre (montée), frottement ajouté par le STM32.
 * Les crans « soleil » et « palier » se déplacent avec l'énergie disponible : à gauche de la zone
 * de la consigne on est sous le soleil, à droite on tire sur la batterie.
 *
 * Profil proposé, à régler sur le vrai bouton : seuls des essais sur le matériel diront les bonnes
 * forces. Le régénératif (cran à gauche de 0) n'est pas encore défini dans le protocole.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "kh_model.h"
#include "kp_frames.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_KNOB_MAX_PM 1220
#define KH_KNOB_LIMIT_PM 1000
#define KH_KNOB_DEFAULT_STRENGTH 160
#define KH_KNOB_FINE_PM10 5 /* un cran fin tous les 5 % */

typedef enum { KH_DET_FINE = 0, KH_DET_ZERO, KH_DET_SOLAR, KH_DET_LEVEL, KH_DET_LIMIT } kh_detent_kind_t;
typedef struct {
    uint16_t pm;
    kh_detent_kind_t kind;
} kh_detent_t;

/* Profil à partir de l'énergie : positions des crans « soleil » et « palier » */
void kh_haptic_profile(const kh_energy_t *e, const kh_energy_cfg_t *cfg, float ref_w, uint8_t strength, kp_knob_cfg_t *out);
/* Crans du profil, du plus bas au plus haut ; retourne le nombre écrit */
int kh_haptic_detents(const kp_knob_cfg_t *c, kh_detent_t *out, int max);
/* Force de rappel normalisée (−1 à +1, + = vers les valeurs croissantes) ressentie à la position pm */
float kh_haptic_force(const kp_knob_cfg_t *c, float pm);
/* Cran le plus proche (dans sa zone d'attraction), NULL si on est entre deux crans fins */
const char *kh_haptic_label(const kp_knob_cfg_t *c, float pm);
static inline bool kh_haptic_overflow(float pm) { return pm > (float)KH_KNOB_LIMIT_PM; }

#ifdef __cplusplus
}
#endif
