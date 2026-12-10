/*
 * kh_thermal.h — KHÉPRI : procédure thermique automatique (incendie, surchauffe, emballement thermique).
 *
 * Au lieu de renvoyer le pilote au manuel de vol, le MAÎTRE déroule la procédure tout seul et les écrans
 * la montrent (trame KP_ID_THERM, 0x683). Déclenchement : une température dépasse son seuil d'alarme
 * (confirmée 1 s) ou le détecteur d'incendie indépendant s'est déclenché (immédiat). Puis, dans l'ordre :
 *
 *   CUT       la température fautive s'affiche en ROUGE ; la puissance est ramenée à 0 d'office (le bouton est
 *             verrouillé) ;
 *   BATT_OFF  « BATTERIE DÉCONNECTÉE » (contacteur de batterie ouvert, retour confirmé) ;
 *   PV_OFF    « SOLAIRE DÉCONNECTÉ » (MPPT / contacteur solaire ouvert, retour confirmé) ;
 *   LAND      « LAND » ;
 *   COOLING   la température fautive est redescendue sous (seuil − hystérésis) : l'affichage passe en AMBRE,
 *             « COOLING » ; si elle remonte au seuil, retour à LAND ;
 *   RUNAWAY   elle continue à monter après la coupure (ou franchit le seuil absolu d'emballement) :
 *             « THERMAL RUNAWAY », mémorisé jusqu'à la remise à zéro.
 *
 * Chaque étape reste affichée au moins KH_TH_DWELL_MS (le pilote doit pouvoir lire) et n'avance jamais plus vite
 * que la réalité : « déconnecté » n'est annoncé que sur retour des contacteurs. Si un retour manque pendant
 * KH_TH_STEP_TIMEOUT_MS, on passe tout de même à LAND (le pilote doit toujours avoir la consigne) ; les écrans
 * n'écrivent alors « déconnecté » que pour ce qui l'est vraiment (drapeaux de la trame).
 *
 * Après le déclenchement la puissance reste à 0 et les contacteurs restent ouverts jusqu'à la remise à zéro
 * (mode MAINT seulement, températures redescendues sous le seuil de refroidissement, détecteur muet).
 *
 * Machine à états pure, sans matériel : le maître l'exécute (comme kh_fire) et fournit les mesures ; la
 * simulation (kh_model.c) l'exécute aussi. LES SEUILS PAR DÉFAUT SONT PROVISOIRES : ils doivent venir du dossier de
 * qualification de la batterie (BMS), des moteurs et des contrôleurs.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "kp_frames.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_TH_CONFIRM_MS 1000       /* une température doit rester au-dessus du seuil 1 s avant de déclencher */
#define KH_TH_DWELL_MS 1500         /* durée minimale d'affichage de chaque étape */
#define KH_TH_CUT_WAIT_MS 2000      /* ouverture de la batterie : puissance retombée, ou 2 s après la coupure */
#define KH_TH_POWER_ZERO_W 100.0f   /* « puissance nulle » */
#define KH_TH_SETTLE_MS 3000        /* avant ce délai, seul le seuil absolu peut déclarer l'emballement */
#define KH_TH_STEP_TIMEOUT_MS 10000 /* retour de contacteur absent : on passe quand même à LAND */
#define KH_TH_QUIET_MS 10000        /* détecteur seul : muet 10 s avant COOLING */

typedef struct {
    int16_t alarm_c10[KP_TH_N];    /* seuil d'alarme [°C × 10] : batterie, moteurs, contrôleurs */
    int16_t rise_c10[KP_TH_N];     /* montée après la coupure qui déclare l'emballement */
    int16_t runaway_c10[KP_TH_N];  /* seuil absolu d'emballement */
    int16_t cool_hyst_c10;         /* COOLING sous (alarme − hystérésis) */
} kh_thermal_cfg_t;

/* Valeurs provisoires : batterie 65 °C / +5 °C / 100 °C, moteurs 120 / +20 / 180, contrôleurs 100 / +20 / 150, hystérésis 10 °C */
void kh_thermal_cfg_default(kh_thermal_cfg_t *c);

typedef struct {
    kh_thermal_cfg_t cfg;
    uint8_t phase;            /* KP_THP_* */
    uint8_t culprit;          /* KP_THS_* */
    int16_t t_trig_c10;       /* température fautive au déclenchement (KP_I16_INVALID : détecteur seul) */
    int64_t t_hot;            /* depuis quand une température dépasse son seuil, 0 = non */
    int64_t t_phase, t_cut;   /* début de l'étape, début de la coupure */
    int64_t t_quiet;          /* détecteur muet depuis, 0 = actif */
    bool open_batt, batt_open, pv_open;
    bool detector;            /* dernier état du détecteur */
} kh_thermal_t;

typedef struct {
    int16_t t_c10[KP_TH_N];   /* KP_I16_INVALID : température inconnue */
    bool detector;            /* détecteur d'incendie indépendant */
    float power_w;            /* puissance électrique des moteurs ; NAN si inconnue */
    bool batt_open, pv_open;  /* retour des contacteurs : batterie / solaire déconnectés */
    bool reset;               /* remise à zéro demandée (l'appelant a vérifié le mode MAINT) */
} kh_thermal_in_t;

typedef struct {
    bool cut_power;   /* ramener la puissance à 0 et refuser toute consigne */
    bool open_batt;   /* ouvrir le contacteur de batterie */
    bool open_pv;     /* ouvrir le solaire */
    bool alarm;       /* à ajouter au détecteur pour kh_fire (son, diode) : vrai pendant la procédure, faux en COOLING ;
                       * si le détecteur seul est en cause, c'est le détecteur lui-même (kh_fire compte déjà ses 10 s de silence) */
    uint8_t phase, culprit;
} kh_thermal_out_t;

void kh_thermal_init(kh_thermal_t *s, const kh_thermal_cfg_t *cfg); /* cfg NULL : valeurs par défaut */
void kh_thermal_step(kh_thermal_t *s, const kh_thermal_in_t *in, int64_t now_ms);
kh_thermal_out_t kh_thermal_outputs(const kh_thermal_t *s);
/* Trame KP_ID_THERM à émettre (températures de `in`, état de `s`) */
void kh_thermal_frame(const kh_thermal_t *s, const kh_thermal_in_t *in, kp_therm_t *out);
/* Procédure en cours (puissance tenue à 0 : bouton verrouillé) */
static inline bool kh_thermal_active(const kh_thermal_t *s) { return s->phase != KP_THP_OK; }

#ifdef __cplusplus
}
#endif
