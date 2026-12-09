/*
 * kh_panel.h — KHÉPRI : commandes de la façade vues par le logiciel (inverseurs, mode, coupure
 * propulsion) et règles qui en découlent pour les écrans.
 *
 * Matériel (carte façade r19, carte de contrôle) : deux interrupteurs.
 *   - interrupteur du bas, à trois positions verrouillées : ARRÊT en bas, SOL au milieu, VOL en haut. ARRÊT
 *     coupe l'alimentation : le logiciel ne voit donc que deux états, VOL et SOL (maintenance). Le maître lit
 *     deux contacts (SW_VOL, SW_SOL) et les envoie bruts dans la trame KP_ID_PANEL ;
 *   - interrupteur du haut, sous capot rouge : COUPURE GÉNÉRALE (propulsion, BMS et MPPT), deux contacts
 *     (MARCHE, COUPURE). Les noms `prop_cut` / KP_SW_PROP_* viennent de la première version, où il ne coupait
 *     que la propulsion.
 *
 * Règles de sûreté (suite aux remarques de D. Colin) :
 *   - l'état de repos du logiciel est VOL : la maintenance n'est active que si le maître la signale
 *     positivement, par une trame récente dont les deux contacts sont cohérents ;
 *   - deux contacts ouverts ou fermés ensemble = fil coupé ou inverseur défaillant : VOL et la
 *     propulsion est tenue pour coupée (position sûre), avec une mise en garde ambre ;
 *   - en VOL : plus de tactile, pas de page de réglages, pas de Wi-Fi, pas de mise à jour ;
 *   - en SOL (affiché « MAINT », fond bleu) : tactile et options disponibles.
 *
 * Sans dépendance ESP-IDF : le maître, le STM32 du bouton et les écrans peuvent réutiliser ce fichier.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "kh_model.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_MODE_NAME "MAINT" /* nom du mode SOL à l'écran (une seule définition : voir la sérigraphie de la façade) */
#define KH_PANEL_STALE_MS 3500
#define KH_KNOB_STALE_MS 500
#define KH_SW_DEBOUNCE_MS 50
#define KH_SW_FAULT_SHOW_MS 1000 /* un défaut d'inverseur n'est affiché qu'au bout de 1 s (le lever passe par un cran sans contact) */

typedef enum { KH_MODE_VOL = 0, KH_MODE_MAINT = 1 } kh_mode_t;

/* ------------------------------------------------------------------ décodage des contacts */
typedef struct {
    kh_mode_t mode;
    bool mode_fault; /* contacts VOL / SOL incohérents */
    bool prop_cut;   /* coupure générale (ou contacts incohérents) */
    bool prop_fault;
} kh_sw_state_t;
kh_sw_state_t kh_sw_decode(uint8_t sw);

/* Antirebond des contacts : un changement n'est pris qu'après KH_SW_DEBOUNCE_MS de stabilité */
typedef struct {
    uint8_t stable, cand;
    uint32_t held_ms;
    bool init;
} kh_sw_filter_t;
uint8_t kh_sw_filter(kh_sw_filter_t *f, uint8_t raw, uint32_t dt_ms);

/* ------------------------------------------------------------------ vue des écrans */
typedef struct {
    kh_mode_t mode;   /* mode effectif */
    bool known;       /* le maître (ou la simulation) a déjà donné le mode depuis le démarrage */
    bool fresh;       /* trame récente */
    bool maint;       /* mode == KH_MODE_MAINT */
    bool prop_cut;    /* coupure générale : propulsion, BMS et MPPT coupés */
    bool prop_known;
    bool sw_fault;    /* inverseur en défaut depuis plus de KH_SW_FAULT_SHOW_MS */
    uint8_t fire;     /* KP_FIRE_* (garde le dernier état si le maître se tait : l'alerte ne s'éteint pas toute seule) */
    uint8_t usb;      /* KP_USB_* */
    int16_t usb_w;
    uint8_t flags;    /* KP_PF_* */
} kh_panel_view_t;

/* `bench` : carte d'essai sans maître, le mode est alors SOL tant qu'aucune trame n'a jamais été reçue
 * (sinon VOL : tactile coupé, rien de modifiable). Dans l'instrument définitif : false. */
void kh_panel_view(const kh_model_t *m, int64_t now_ms, bool bench, kh_panel_view_t *v);

/* Règles */
static inline bool kh_touch_allowed(const kh_panel_view_t *v) { return v->maint; }
static inline bool kh_wifi_allowed(const kh_panel_view_t *v) { return v->maint; }
static inline bool kh_update_allowed(const kh_panel_view_t *v) { return v->maint; }
static inline bool kh_settings_allowed(const kh_panel_view_t *v) { return v->maint; }

/* Fond de l'écran : noir (pixel AMOLED éteint) en VOL, bleu en MAINT */
#define KH_COL_MAINT_BG_HEX 0x0A2A66

#ifdef __cplusplus
}
#endif
