/*
 * kh_facade.h — KHÉPRI : ce que l'écran rond déduit du modèle pour la façade (anneau de LED, crans du
 * bouton) et niveau d'alerte global. Fonctions pures : les écrans, la passerelle de simulation, les
 * aperçus et la maquette du site s'appuient sur le même calcul.
 *
 * Niveaux d'alerte (vocabulaire aéronautique, D. Colin) :
 *   0 rien : l'anneau et l'écran restent calmes ;
 *   1 mise en garde (ambre, « Caution ») : à surveiller, aucune action immédiate (batterie basse,
 *     autonomie courte, liaison perdue, inverseur douteux, vibration à surveiller) ;
 *   2 alarme (rouge, « Warning ») : danger immédiat, une procédure du manuel de vol s'applique
 *     (alarme vibratoire). L'incendie a sa propre chaîne (kh_fire) et prime sur tout.
 * Le rouge ne sert qu'au niveau 2.
 *
 * Puissance : on ne dépasse jamais 100 % (échelle kh_pscale_t, pleine puissance = 100 %). Utiliser plus que la
 * puissance de référence (3,5 kW) n'est PAS une mise en garde : la jauge, l'anneau et le nombre passent de
 * vert à ambre avec la mention « OVERRIDE » (charge mentale du pilote, D. Colin). Aucun niveau d'alerte.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "kh_model.h"
#include "kh_panel.h"
#include "kh_ring.h"
#include "kp_frames.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_SOC_CAUTION_PCT 15.0f   /* sous ce seuil : mise en garde (le texte passe à l'ambre dès 30 %) */
#define KH_SOC_DIM_PCT 30.0f
#define KH_ENDURANCE_CAUTION_H 0.5f

typedef struct {
    int level; /* 0, 1 ou 2 */
    bool soc_low, endurance_low, link_lost, sw_fault, vib_warn, vib_alarm;
} kh_alerts_t;

/* link_expected : un maître est attendu (appairé, hors simulation locale) */
void kh_alerts(const kh_model_t *m, const kh_panel_view_t *v, const kh_energy_t *e, bool link_expected, int64_t now_ms,
               kh_alerts_t *out);

/* Demande d'anneau (trame KP_ID_RING) : bright 0..255, alarmes (fire, alert), plus thr_pct (consigne en % de la
 * pleine puissance, 0..100) et power_pm (puissance réelle en ‰ de la pleine puissance, 0..1000 ; kh_pscale_pm),
 * bornées à 100 %, transmises pour information : l'anneau ne montre que les alarmes et les deux voyants de puissance. */
void kh_facade_ring(const kh_alerts_t *a, const kh_panel_view_t *v, float thr_pct, float power_pm, uint8_t bright, kp_ring_t *out);

/* Voyants « moteur » de la CS-22 (annexe I, § 3) : KP_MOT_PERF quand la puissance des performances annoncées est
 * atteinte (`perf_pm` : la limite de la zone verte, kh_pscale_t.limit_pm), qui allume la LED verte du haut de l'anneau ;
 * KP_MOT_MAX à ≥ 99 % de la pleine puissance, qui allume en plus la LED rouge ; KP_MOT_RUN = moteur en marche, sans
 * lumière. À appeler juste après kh_facade_ring, avec le même `power_pm` ; `s` garde l'hystérésis d'un appel à
 * l'autre. Remplit out->mot. La coupure générale (interrupteur du haut) l'éteint. */
void kh_facade_motled(kh_motled_t *s, const kh_panel_view_t *v, float power_pm, float perf_pm, kp_ring_t *out);

#ifdef __cplusplus
}
#endif
