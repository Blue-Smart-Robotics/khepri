/*
 * kh_model.h — KHÉPRI : état de l'avion vu par l'écran pilote, reconstruit à partir des trames CAN
 * relayées par ESP-NOW. Sans dépendance ESP-IDF (utilisé aussi pour les aperçus sur PC).
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "khepri_espnow.h"
#include "kp_frames.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_STALE_MS 3000      /* au-delà, une donnée est affichée « --- » */
#define KH_LINK_LOST_MS 2000  /* au-delà, la liaison radio est déclarée perdue */
#define KH_ALARM_MUTE_MS 30000 /* après acquittement, même chaussette muette pendant 30 s */

/* Seuils vibratoires par défaut (paramètres warn_mg / alarm_mg des chaussettes, provisoires) */
#define KH_VIB_WARN_MG 3000
#define KH_VIB_ALARM_MG 6000

typedef struct {
    int64_t t_status, t_rms, t_order, t_pv, t_alarm; /* ms de la dernière réception, 0 = jamais */
    kp_status_t status;
    kp_vib_rms_t rms;
    kp_vib_order_t order;
    kp_pv_t pv;
    kp_alarm_t alarm;
    int64_t mute_until;
} kh_node_t;

typedef struct {
    kh_node_t node[KP_MAX_NODES];

    /* Régime des moteurs (BSR Drive, Get_Encoder_Estimates) */
    uint8_t odrv_node[2]; /* nœuds CANSimple des axes M0 / M1 (0 et 1 par défaut) */
    int64_t t_motor[2];
    float rpm[2];
    /* Puissance électrique des axes (Get_Bus_Voltage_Current) */
    int64_t t_power[2];
    float vbus[2], ibus[2];

    /* Énergie (synthèse du maître) */
    int64_t t_batt, t_solar;
    kp_batt_t batt;
    kp_solar_t solar;

    /* Températures et procédure thermique du maître (trame 0x683) */
    int64_t t_therm;
    bool therm_seen;
    kp_therm_t therm;

    /* Façade : inverseurs, incendie, USB-C (trame 0x682) et bouton (0x690) */
    int64_t t_panel, t_knob, panel_fault_t; /* panel_fault_t : début du défaut d'inverseur en cours, 0 = aucun */
    bool panel_seen;
    kp_panel_t panel;
    kp_knob_t knob;

    /* Heure commune du maître */
    int64_t t_sync;
    kp_sync_t sync;

    /* Radio */
    int64_t t_rx;
    uint32_t rx_pkts, lost_pkts;
    uint16_t last_seq;
    bool seq_valid;
    int8_t rssi;
    bool simulated; /* le dernier paquet portait KHN_HF_DEMO */

    /* Alarme vibratoire en attente d'acquittement par le pilote */
    bool alarm_pending;
    uint8_t alarm_node;
    kp_alarm_t alarm_last;
    int64_t alarm_t;
} kh_model_t;

void kh_model_init(kh_model_t *m);
/* Une trame CAN reçue (directement ou relayée) */
void kh_model_apply_frame(kh_model_t *m, uint16_t id, const uint8_t *d, uint8_t dlc, int64_t now_ms);
/* Un paquet ESP-NOW reçu : statistiques radio, puis chacune de ses trames */
void kh_model_apply_packet(kh_model_t *m, const khn_hdr_t *h, const khn_frame_t *f, int n, int8_t rssi, int64_t now_ms);
/* Le pilote a vu l'alarme */
void kh_model_ack_alarm(kh_model_t *m, int64_t now_ms);

static inline bool kh_fresh(int64_t t, int64_t now_ms, int64_t max_ms) { return t > 0 && now_ms - t <= max_ms; }
static inline bool kh_link_ok(const kh_model_t *m, int64_t now_ms) { return kh_fresh(m->t_rx, now_ms, KH_LINK_LOST_MS); }
/* RMS vectoriel (mg) d'une chaussette */
float kh_vib_vec_mg(const kp_vib_rms_t *r);
/* 0 normal, 1 avertissement, 2 alarme, −1 inconnu */
int kh_vib_level(const kh_node_t *n, int64_t now_ms);
/* Puissance électrique totale des deux axes [W] ; false si aucun axe n'a de mesure récente.
 * Un axe sans mesure récente compte pour 0. */
bool kh_power_total(const kh_model_t *m, int64_t now_ms, float *w);

/* ------------------------------------------------------------------ échelle de puissance
 * Une seule échelle pour toute l'interface (jauge ronde, anneau de LED, bouton, LED moteur, trames) :
 *   0 à 1000 ‰ de la PLEINE PUISSANCE (les deux moteurs au maximum, ≈ 6 kW). On n'affiche jamais plus de 100 %.
 *   Zone verte jusqu'à la puissance de référence (3,5 kW, puissance continue) = `limit_pm` (≈ 583 ‰).
 *   Au-delà : zone ambre « OVERRIDE ». Techniquement c'est la même puissance ; seule la présentation change,
 *   pour ne pas surcharger le pilote (D. Colin). */
#define KH_POWER_REF_W_DEFAULT 3500.0f /* limite de la zone verte (2 × 1750 W) */
#define KH_POWER_MAX_W_DEFAULT 6000.0f /* pleine puissance (≈ 2 × 2950 W) */
typedef struct {
    float ref_w;       /* limite de la zone verte [W] */
    float max_w;       /* pleine puissance = 100 % [W] */
    uint16_t limit_pm; /* limite de la zone verte en ‰ de la pleine puissance (≤ 1000) */
} kh_pscale_t;
/* Réglages invalides (≤ 0) → valeurs par défaut ; une pleine puissance inférieure à la référence est relevée
 * à la référence (pas de zone « OVERRIDE ») */
void kh_pscale_init(kh_pscale_t *s, float ref_w, float max_w);
/* Watts → ‰ de la pleine puissance, bornés à 0..1000 ; NAN, négatif (régénération) → 0 */
float kh_pscale_pm(const kh_pscale_t *s, float w);

/* Autonomie : réglages de l'avion et résultat */
typedef struct {
    float batt_wh;      /* énergie utile de la batterie pleine */
    float pv_peak_w;    /* puissance solaire crête installée (si le maître ne la donne pas) */
    float level_w;      /* puissance électrique nécessaire au vol en palier */
} kh_energy_cfg_t;
typedef struct {
    bool batt_ok, solar_ok;
    float soc_pct;      /* état de charge */
    float solar_w;      /* puissance produite */
    float solar_pct;    /* production / puissance installée */
    float level_h;      /* heures de palier restantes ; INFINITY si le soleil suffit au palier */
    float full_h;       /* heures pour une recharge complète au rythme actuel ; 0 si pleine, NAN si pas de production */
    bool net_ok;
    float net_w;        /* bilan de la batterie [W] : + = elle se charge, − = elle se vide */
    float batt_v, batt_a, batt_wh, batt_ah; /* tension, courant (+ = charge), énergie et charge restantes */
    float motor_w;      /* puissance électrique des moteurs (NAN si inconnue) */
} kh_energy_t;
void kh_energy(const kh_model_t *m, int64_t now_ms, const kh_energy_cfg_t *cfg, kh_energy_t *out);
static inline float kh_power_axis(const kh_model_t *m, int k) { return m->vbus[k] * m->ibus[k]; }
/* Pourcentage de paquets perdus depuis le démarrage */
float kh_loss_pct(const kh_model_t *m);

/* ------------------------------------------------------------------ simulation
 * Génère un jeu complet de trames plausibles pour l'instant now_ms (vol au moteur, soleil).
 * Aucune alarme n'est déclenchée toute seule : incendie, surchauffe et vibrations ne viennent que
 * de kh_demo_fire_input, kh_demo_set_temp et kh_demo_set_vibration (sur le site : un bouton).
 * Utilisé par le mode démo de l'écran, par la passerelle de simulation et par les aperçus.
 * Retourne le nombre de trames.
 */
int kh_demo_frames(int64_t now_ms, khn_frame_t *out, int max);
/* Façade simulée : contacts des inverseurs (KP_SW_*), détecteur d'incendie, appui sur la diode rouge,
 * remise à zéro après incendie (mode SOL seulement). Par défaut : VOL (SOL sur une carte d'essai), propulsion en marche. */
void kh_demo_set_switches(uint8_t sw);
uint8_t kh_demo_switches(void);
void kh_demo_fire_input(bool detected);
void kh_demo_fire_ack(void);
void kh_demo_fire_reset(void);
/* Sorties de l'alarme incendie simulée (diode rouge et buzzer) à l'instant now_ms ; led_mode : kh_led_mode_t */
void kh_demo_fire_outputs(int64_t now_ms, bool *led, bool *buzzer, int *led_mode);
/* Consigne de régime simulée [% de la pleine puissance, 6 kW] : la puissance simulée la suit avec un retard */
void kh_demo_set_throttle(float pct);
/* Température simulée forcée [°C] d'une source (KP_TH_BATT, KP_TH_MOTOR, KP_TH_CTRL) ; NAN : retour à la température normale.
 * Elle y monte et en redescend avec une constante de temps de quelques secondes. */
void kh_demo_set_temp(int src, float celsius);
/* Vibrations simulées de la chaussette node (0 ou 1) : level 0 normales, 1 avertissement (l'écran se colore),
 * 2 alarme (trame d'alarme, page d'alerte et balayage rouge de l'anneau). Le niveau reste tant qu'on ne le change pas. */
void kh_demo_set_vibration(int node, int level);
/* Procédure thermique simulée (kh_thermal.c) : phase KP_THP_* en cours */
uint8_t kh_demo_therm_phase(void);
/* Le maître simulé a-t-il ouvert la batterie / le solaire ? (retour de contacteur simulé) */
bool kh_demo_batt_open(void);
bool kh_demo_pv_open(void);

#ifdef __cplusplus
}
#endif
