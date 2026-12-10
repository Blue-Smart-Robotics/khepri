/*
 * kp_frames.h — KHÉPRI : sous-ensemble du protocole CAN des chaussettes utile à l'écran pilote.
 *
 * Copie conforme des trames définies dans khepri_proto/include/kp_can.h (firmware chaussette et
 * maître, protocole v1 avec plages par chaussette). Même encodage octet pour octet : si kp_can.h
 * évolue, mettre à jour ce fichier. Aucune dépendance ESP-IDF (testable sur PC).
 *
 * Plages d'identifiants (trames standard 11 bits, petit-boutiste) :
 *   0x600            SYNC, commune, émise par le maître
 *   0x601 à 0x61F    chaussette 0
 *   0x621 à 0x63F    chaussette 1          → id = 0x600 + 32 × chaussette + décalage
 *   0x000 à 0x03F    axes du BSR Drive (CANSimple, nœud × 32 + commande)
 *   0x680, 0x681     synthèse énergie émise par le maître (batterie, solaire)
 *   0x683            températures et procédure thermique émises par le maître (voir plus bas)
 *
 * Les trames d'énergie sont propres à KHEPRI : le maître les calcule à partir du BMS (EMUS G1) et
 * des deux MPPT Victron (VE.Can), dont les protocoles restent internes au maître. L'écran n'a ainsi
 * pas à connaître ces protocoles, et un changement de BMS ou de MPPT ne le touche pas.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#ifdef __cplusplus
extern "C" {
#endif

/* ------------------------------------------------------------------ BSR Drive (ODrive CANSimple) */
#define KP_ODRV_CMD_HEARTBEAT   0x001u
#define KP_ODRV_CMD_ENCODER_EST 0x009u /* float pos [tr], float vel [tr/s] */
#define KP_ODRV_CMD_BUS_VI      0x017u /* float tension de bus [V], float courant de bus [A] (ODrive ≥ 0.6) */
#define KP_ODRV_ID(node, cmd)   ((uint32_t)(((node) << 5) | (cmd)))
#define KP_ODRV_NODE(id)        ((uint8_t)((id) >> 5))
#define KP_ODRV_CMD(id)         ((uint8_t)((id) & 0x1Fu))

/* ------------------------------------------------------------------ chaussettes */
#define KP_ID_BASE   0x600u
#define KP_ID_SYNC   KP_ID_BASE
#define KP_ID_LAST   (KP_ID_BASE + 4u * 32u - 1u)
#define KP_MAX_NODES 2

enum {
    KP_O_VIB_RMS = 0x1,   /* RMS X/Y/Z + crête (int16, mg)                    10 Hz        */
    KP_O_VIB_ORDER = 0x2, /* amplitudes 1P M0/M1, fréquence du pic            10 Hz        */
    KP_O_PV = 0x3,        /* Isc, G, Tc, Tair                                 5 Hz         */
    KP_O_STATUS = 0x4,    /* état, défauts, pertes, durée                     1 Hz         */
    KP_O_ALARM = 0x5,     /* alarme vibratoire                                événement    */
};

static inline uint32_t kp_id(uint8_t node, uint8_t off) { return KP_ID_BASE + 32u * node + off; }
/* chaussette émettrice de la trame, −1 si ce n'est pas une trame de chaussette */
static inline int kp_node_of(uint32_t id)
{
    if (id <= KP_ID_SYNC || id > KP_ID_LAST || (id & 0x1Fu) == 0) return -1;
    return (int)((id - KP_ID_BASE) >> 5);
}
static inline uint8_t kp_off_of(uint32_t id) { return (uint8_t)(id & 0x1Fu); }

/* ------------------------------------------------------------------ énergie (maître) */
#define KP_ID_BATT  0x680u /* kp_batt_t, 1 Hz  */
#define KP_ID_SOLAR 0x681u /* kp_solar_t, 1 Hz */

/* ------------------------------------------------------------------ petit-boutiste */
static inline void kp_put_u16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); }
static inline void kp_put_u32(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24);
}
static inline void kp_put_u64(uint8_t *p, uint64_t v) { kp_put_u32(p, (uint32_t)v); kp_put_u32(p + 4, (uint32_t)(v >> 32)); }
static inline uint16_t kp_get_u16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }
static inline uint32_t kp_get_u32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}
static inline uint64_t kp_get_u64(const uint8_t *p) { return (uint64_t)kp_get_u32(p) | ((uint64_t)kp_get_u32(p + 4) << 32); }
static inline void kp_put_f32(uint8_t *p, float f) { uint32_t u; memcpy(&u, &f, 4); kp_put_u32(p, u); }
static inline float kp_get_f32(const uint8_t *p) { uint32_t u = kp_get_u32(p); float f; memcpy(&f, &u, 4); return f; }

/* ------------------------------------------------------------------ façade : commandes, incendie, bouton, anneau
 *
 * Trames propres à KHEPRI, au même format que les autres (id 11 bits, 8 octets) : elles passent donc
 * telles quelles par ESP-NOW (essais) et par l'UART du STM32 du bouton (instrument définitif).
 *
 *   0x682  PANEL     maître → écrans : inverseurs, incendie, USB-C        1 Hz, 10 Hz si changement ou feu
 *   0x683  THERM     maître → écrans : températures, procédure thermique  1 Hz, 10 Hz pendant la procédure
 *   0x690  KNOB      bouton (STM32) → écrans : position et appui          50 Hz
 *   0x691  KNOB_CFG  écran rond → bouton : profil des crans               à chaque changement + 2 Hz
 *   0x692  RING      écran rond → bouton : état de l'anneau de LED        10 Hz
 *   0x6F0  CMD       écran → maître (par le STM32) : mot de commande KHN_CMD_*
 */
#define KP_ID_PANEL    0x682u
#define KP_ID_THERM    0x683u
#define KP_ID_KNOB     0x690u
#define KP_ID_KNOB_CFG 0x691u
#define KP_ID_RING     0x692u
#define KP_ID_CMD      0x6F0u

/* Contacts des deux interrupteurs de la façade lus par le maître (PCA9555 U42), 1 = contact fermé.
 *   - interrupteur du bas (C&K 7211, trois positions verrouillées) : ARRÊT / SOL / VOL. Il alimente l'instrument
 *     en SOL et en VOL ; il ne reste que le contact VOL et le contact SOL.
 *   - interrupteur du haut, sous capot rouge : COUPURE GÉNÉRALE (propulsion, BMS et MPPT). Les noms PROP_* sont
 *     ceux de la première version, où il ne coupait que la propulsion ; les contacts n'ont pas changé. */
enum {
    KP_SW_VOL = 1u << 0,      /* interrupteur du bas en haut : VOL */
    KP_SW_SOL = 1u << 1,      /* interrupteur du bas au milieu : SOL (maintenance) */
    KP_SW_PROP_ON = 1u << 2,  /* interrupteur du haut, levier en haut = MARCHE (tout est alimenté) */
    KP_SW_PROP_CUT = 1u << 3, /* levier en bas = COUPURE GÉNÉRALE */
};
/* Incendie : l'alarme est indépendante du BMS (détecteur propre) ; la machine à états est kh_fire */
enum { KP_FIRE_CLEAR = 0, KP_FIRE_ALARM, KP_FIRE_ACK, KP_FIRE_LATCHED };
enum { KP_USB_VBUS = 1u << 0, KP_USB_CHARGING = 1u << 1, KP_USB_DATA = 1u << 2, KP_USB_OUT = 1u << 3 };
enum {
    KP_PF_BACKUP = 1u << 0,         /* l'instrument vit sur sa batterie de secours */
    KP_PF_PROP_CUT_SENT = 1u << 1,  /* la coupure générale a bien été transmise au BMS et aux MPPT */
    KP_PF_FIRE_SENSOR_FAULT = 1u << 2, /* détecteur d'incendie en défaut */
};
typedef struct {
    uint8_t sw;      /* KP_SW_* (contacts bruts : le décodage est kh_sw_decode, identique partout) */
    uint8_t fire;    /* KP_FIRE_* */
    uint8_t usb;     /* KP_USB_* */
    uint8_t flags;   /* KP_PF_* */
    int16_t usb_w;   /* puissance de la prise USB-C [W], + = vers le planeur, − = vers un téléphone */
    uint8_t seq;
    uint8_t rsv;
} kp_panel_t;
static inline void kp_panel_pack(uint8_t d[8], const kp_panel_t *p)
{
    d[0] = p->sw; d[1] = p->fire; d[2] = p->usb; d[3] = p->flags; kp_put_u16(d + 4, (uint16_t)p->usb_w); d[6] = p->seq; d[7] = p->rsv;
}
static inline void kp_panel_unpack(const uint8_t d[8], kp_panel_t *p)
{
    p->sw = d[0]; p->fire = d[1]; p->usb = d[2]; p->flags = d[3]; p->usb_w = (int16_t)kp_get_u16(d + 4); p->seq = d[6]; p->rsv = d[7];
}

/* Bouton : position dans le domaine de la consigne (‰ de la PLEINE puissance, 0 à 1000 : jamais plus de 100 %) et appui */
enum { KP_KF_PRESSED = 1u << 0, KP_KF_FAULT = 1u << 1, KP_KF_ENDSTOP = 1u << 2 };
typedef struct { uint16_t value_pm; uint8_t force; uint8_t flags; int16_t vel_pm_s; uint8_t seq; uint8_t rsv; } kp_knob_t;
static inline void kp_knob_pack(uint8_t d[8], const kp_knob_t *k)
{
    kp_put_u16(d, k->value_pm); d[2] = k->force; d[3] = k->flags; kp_put_u16(d + 4, (uint16_t)k->vel_pm_s); d[6] = k->seq; d[7] = k->rsv;
}
static inline void kp_knob_unpack(const uint8_t d[8], kp_knob_t *k)
{
    k->value_pm = kp_get_u16(d); k->force = d[2]; k->flags = d[3]; k->vel_pm_s = (int16_t)kp_get_u16(d + 4); k->seq = d[6]; k->rsv = d[7];
}

/* Profil des crans du bouton (le STM32 l'applique ; le calcul de référence est kh_haptic).
 * Tous les ‰ sont ceux de la pleine puissance. `limit_pm` : fin de la zone verte (puissance de référence,
 * 3,5 kW) ; au-delà, zone ambre « OVERRIDE » jusqu'à 1000 ‰. Octet 0 : profil (bits 0-3) et pas des crans
 * fins en % (bits 4-7, 0 à 15). */
enum { KP_KNOB_FREE = 0, KP_KNOB_THROTTLE = 1, KP_KNOB_LOCKED = 2 };
#define KP_PM_NONE 0xFFFFu
typedef struct { uint8_t profile; uint8_t fine_pm10; uint16_t solar_pm; uint16_t level_pm; uint16_t limit_pm; uint8_t strength; } kp_knob_cfg_t;
static inline void kp_knob_cfg_pack(uint8_t d[8], const kp_knob_cfg_t *c)
{
    d[0] = (uint8_t)((c->profile & 0x0Fu) | ((c->fine_pm10 & 0x0Fu) << 4)); d[1] = c->strength;
    kp_put_u16(d + 2, c->solar_pm); kp_put_u16(d + 4, c->level_pm); kp_put_u16(d + 6, c->limit_pm);
}
static inline void kp_knob_cfg_unpack(const uint8_t d[8], kp_knob_cfg_t *c)
{
    c->profile = d[0] & 0x0Fu; c->fine_pm10 = d[0] >> 4; c->strength = d[1];
    c->solar_pm = kp_get_u16(d + 2); c->level_pm = kp_get_u16(d + 4); c->limit_pm = kp_get_u16(d + 6);
}

/* Anneau de LED : ce que l'écran rond demande d'afficher (le STM32 dessine, kh_ring).
 * L'anneau ne montre que les alarmes (`fire`, `alert` = 2, sur 360°) et le voyant moteur de la CS-22 (annexe I, § 3,
 * CS 22.1305) : UNE SEULE LED, en haut de l'anneau (elle remplace la LED moteur), VERTE dès que le moteur donne de
 * la puissance (≥ 1 %), ROUGE à la puissance maximale (≥ 99 % de la pleine puissance).
 * `mot` : état du voyant moteur : KP_MOT_OFF = moteurs arrêtés ou coupure générale (LED éteinte), KP_MOT_RUN = moteur
 *   en marche (LED verte), KP_MOT_MAX = puissance maximale atteinte (LED rouge).
 * `base`, `value_pm` (consigne du bouton) et `power_pm` (puissance réelle, ‰ de la pleine puissance, 0 à 1000) ne
 * sont plus utilisés par kh_ring_render : ils restent dans la trame, pour information et pour ne pas changer le format. */
enum { KP_RING_OFF = 0, KP_RING_THROTTLE = 1, KP_RING_MAINT = 2 };
enum { KP_MOT_OFF = 0, KP_MOT_RUN = 1, KP_MOT_MAX = 2 };
typedef struct { uint8_t base; uint8_t alert; uint8_t fire; uint8_t bright; uint16_t value_pm; uint16_t power_pm; uint8_t mot; } kp_ring_t;
static inline void kp_ring_pack(uint8_t d[8], const kp_ring_t *r)
{
    d[0] = (uint8_t)((r->base & 0x0Fu) | ((r->mot & 0x0Fu) << 4)); /* octet 0 : base (bits 0-3), LED moteur (bits 4-7) */
    d[1] = r->alert; d[2] = r->fire; d[3] = r->bright; kp_put_u16(d + 4, r->value_pm); kp_put_u16(d + 6, r->power_pm);
}
static inline void kp_ring_unpack(const uint8_t d[8], kp_ring_t *r)
{
    r->base = d[0] & 0x0Fu; r->mot = d[0] >> 4;
    r->alert = d[1]; r->fire = d[2]; r->bright = d[3]; r->value_pm = kp_get_u16(d + 4); r->power_pm = kp_get_u16(d + 6);
}

/* Commande écran → maître : le mot de 32 bits de khepri_espnow.h (khn_cmd) */
static inline void kp_cmd_pack(uint8_t d[8], uint32_t word) { kp_put_u32(d, word); kp_put_u32(d + 4, 0); }
static inline uint32_t kp_cmd_unpack(const uint8_t d[8]) { return kp_get_u32(d); }

/* ------------------------------------------------------------------ bits d'état / défauts */
enum {
    KP_ST_LOGGING = 1u << 0,
    KP_ST_STORAGE_OK = 1u << 1,
    KP_ST_TIME_SYNC = 1u << 2,
    KP_ST_BURST = 1u << 3,
    KP_ST_TRANSFER = 1u << 4,
    KP_ST_ACC_OK = 1u << 5,
    KP_ST_UTC = 1u << 6,
    KP_ST_WIFI = 1u << 7,
};
enum {
    KP_F_ACC = 1u << 0,
    KP_F_RTD_A = 1u << 1,
    KP_F_RTD_B = 1u << 2,
    KP_F_INA = 1u << 3,
    KP_F_STORAGE = 1u << 4,
    KP_F_CAN = 1u << 5,
    KP_F_OVERFLOW = 1u << 6,
    KP_F_LOG_DROP = 1u << 7,
};
enum { KP_SYNC_UTC = 1u << 0, KP_SYNC_PPS = 1u << 1 };
#define KP_SYNC_US_MASK 0x00FFFFFFFFFFFFFFull
#define KP_I16_INVALID  INT16_MAX

/* ------------------------------------------------------------------ trames typées */
typedef struct { uint64_t us; uint8_t flags; } kp_sync_t;
static inline void kp_sync_pack(uint8_t d[8], const kp_sync_t *s)
{
    kp_put_u64(d, (s->us & KP_SYNC_US_MASK) | ((uint64_t)s->flags << 56));
}
static inline void kp_sync_unpack(const uint8_t d[8], kp_sync_t *s)
{
    uint64_t w = kp_get_u64(d);
    s->us = w & KP_SYNC_US_MASK;
    s->flags = (uint8_t)(w >> 56);
}

typedef struct { int16_t rms_mg[3]; int16_t peak_mg; } kp_vib_rms_t;
static inline void kp_vib_rms_pack(uint8_t d[8], const kp_vib_rms_t *v)
{
    for (int i = 0; i < 3; i++) kp_put_u16(d + 2 * i, (uint16_t)v->rms_mg[i]);
    kp_put_u16(d + 6, (uint16_t)v->peak_mg);
}
static inline void kp_vib_rms_unpack(const uint8_t d[8], kp_vib_rms_t *v)
{
    for (int i = 0; i < 3; i++) v->rms_mg[i] = (int16_t)kp_get_u16(d + 2 * i);
    v->peak_mg = (int16_t)kp_get_u16(d + 6);
}

enum { KP_VO_RPM0 = 1u << 0, KP_VO_RPM1 = 1u << 1, KP_VO_WARN = 1u << 2, KP_VO_ALARM = 1u << 3 };
typedef struct { uint16_t amp1p_mg[2]; uint16_t peak_dhz; uint8_t flags; uint8_t seq; } kp_vib_order_t;
static inline void kp_vib_order_pack(uint8_t d[8], const kp_vib_order_t *v)
{
    kp_put_u16(d, v->amp1p_mg[0]); kp_put_u16(d + 2, v->amp1p_mg[1]); kp_put_u16(d + 4, v->peak_dhz);
    d[6] = v->flags; d[7] = v->seq;
}
static inline void kp_vib_order_unpack(const uint8_t d[8], kp_vib_order_t *v)
{
    v->amp1p_mg[0] = kp_get_u16(d); v->amp1p_mg[1] = kp_get_u16(d + 2); v->peak_dhz = kp_get_u16(d + 4);
    v->flags = d[6]; v->seq = d[7];
}

typedef struct { int16_t isc_ma; uint16_t g_wm2; int16_t tc_c100; int16_t tair_c100; } kp_pv_t;
static inline void kp_pv_pack(uint8_t d[8], const kp_pv_t *v)
{
    kp_put_u16(d, (uint16_t)v->isc_ma); kp_put_u16(d + 2, v->g_wm2);
    kp_put_u16(d + 4, (uint16_t)v->tc_c100); kp_put_u16(d + 6, (uint16_t)v->tair_c100);
}
static inline void kp_pv_unpack(const uint8_t d[8], kp_pv_t *v)
{
    v->isc_ma = (int16_t)kp_get_u16(d); v->g_wm2 = kp_get_u16(d + 2);
    v->tc_c100 = (int16_t)kp_get_u16(d + 4); v->tair_c100 = (int16_t)kp_get_u16(d + 6);
}

typedef struct { uint8_t state; uint8_t faults; uint16_t dropped; uint32_t uptime_s; } kp_status_t;
static inline void kp_status_pack(uint8_t d[8], const kp_status_t *s)
{
    d[0] = s->state; d[1] = s->faults; kp_put_u16(d + 2, s->dropped); kp_put_u32(d + 4, s->uptime_s);
}
static inline void kp_status_unpack(const uint8_t d[8], kp_status_t *s)
{
    s->state = d[0]; s->faults = d[1]; s->dropped = kp_get_u16(d + 2); s->uptime_s = kp_get_u32(d + 4);
}

enum { KP_AX_X = 0, KP_AX_Y = 1, KP_AX_Z = 2, KP_AX_VEC = 3 };
typedef struct { uint8_t level; uint8_t axis; uint16_t rms_mg; uint16_t rpm[2]; } kp_alarm_t;
static inline void kp_alarm_pack(uint8_t d[8], const kp_alarm_t *a)
{
    d[0] = a->level; d[1] = a->axis; kp_put_u16(d + 2, a->rms_mg); kp_put_u16(d + 4, a->rpm[0]); kp_put_u16(d + 6, a->rpm[1]);
}
static inline void kp_alarm_unpack(const uint8_t d[8], kp_alarm_t *a)
{
    a->level = d[0]; a->axis = d[1]; a->rms_mg = kp_get_u16(d + 2); a->rpm[0] = kp_get_u16(d + 4); a->rpm[1] = kp_get_u16(d + 6);
}

/* Thermique : trame 0x683 du maître. Trois températures (°C × 10, KP_I16_INVALID si inconnue) : batterie (cellule la plus
 * chaude, BMS), moteurs (le plus chaud), contrôleurs BSR Drive (le plus chaud) ; `culprit` : ce qui a déclenché la
 * procédure ; `phase` : où elle en est ; `flags` : état réel des contacteurs vu par le maître (les écrans n'affichent
 * « déconnecté » que si c'est vrai). Le déroulement est exécuté par le maître (kh_thermal.c) : les écrans ne font que
 * l'afficher. Phases :
 *   OK        rien ;
 *   CUT       température fautive en rouge ; la puissance est ramenée à 0 d'office ;
 *   BATT_OFF  « BATTERIE DÉCONNECTÉE » ;   PV_OFF   « SOLAIRE DÉCONNECTÉ » ;   LAND   « LAND » ;
 *   COOLING   la température est redescendue sous le seuil : ambre, « COOLING » ;
 *   RUNAWAY   elle continue à monter après la coupure : « THERMAL RUNAWAY » (mémorisé jusqu'à la remise à zéro). */
enum { KP_TH_BATT = 0, KP_TH_MOTOR = 1, KP_TH_CTRL = 2, KP_TH_N = 3 };
enum { KP_THS_NONE = 0, KP_THS_BATT = 1, KP_THS_MOTOR = 2, KP_THS_CTRL = 3, KP_THS_DETECTOR = 4 };
enum { KP_THP_OK = 0, KP_THP_CUT, KP_THP_BATT_OFF, KP_THP_PV_OFF, KP_THP_LAND, KP_THP_COOLING, KP_THP_RUNAWAY };
enum { KP_THF_BATT_OPEN = 0x1, KP_THF_PV_OPEN = 0x2 }; /* batterie / solaire réellement déconnectés */
typedef struct { int16_t t_c10[KP_TH_N]; uint8_t culprit; uint8_t flags; uint8_t phase; } kp_therm_t;
/* octet 6 : culprit (poids faible) | flags << 4 ; octet 7 : phase */
static inline void kp_therm_pack(uint8_t d[8], const kp_therm_t *t)
{
    for (int i = 0; i < KP_TH_N; i++) kp_put_u16(d + 2 * i, (uint16_t)t->t_c10[i]);
    d[6] = (uint8_t)((t->culprit & 0x0Fu) | ((t->flags & 0x0Fu) << 4)); d[7] = t->phase;
}
static inline void kp_therm_unpack(const uint8_t d[8], kp_therm_t *t)
{
    for (int i = 0; i < KP_TH_N; i++) t->t_c10[i] = (int16_t)kp_get_u16(d + 2 * i);
    t->culprit = d[6] & 0x0Fu; t->flags = d[6] >> 4; t->phase = d[7];
}

/* Batterie (BMS) : état de charge, tension, courant (+ = charge), énergie restante */
typedef struct { uint16_t soc_pm; uint16_t v_cv; int16_t i_da; uint16_t e_wh; } kp_batt_t;
static inline void kp_batt_pack(uint8_t d[8], const kp_batt_t *b)
{
    kp_put_u16(d, b->soc_pm); kp_put_u16(d + 2, b->v_cv); kp_put_u16(d + 4, (uint16_t)b->i_da); kp_put_u16(d + 6, b->e_wh);
}
static inline void kp_batt_unpack(const uint8_t d[8], kp_batt_t *b)
{
    b->soc_pm = kp_get_u16(d); b->v_cv = kp_get_u16(d + 2); b->i_da = (int16_t)kp_get_u16(d + 4); b->e_wh = kp_get_u16(d + 6);
}

/* Solaire (MPPT) : puissance de chaque aile, puissance crête installée (0 = inconnue), MPPT en ligne */
enum { KP_SOL_MPPT0 = 1u << 0, KP_SOL_MPPT1 = 1u << 1 };
typedef struct { uint16_t p_w[2]; uint16_t installed_w; uint8_t flags; uint8_t rsv; } kp_solar_t;
static inline void kp_solar_pack(uint8_t d[8], const kp_solar_t *s)
{
    kp_put_u16(d, s->p_w[0]); kp_put_u16(d + 2, s->p_w[1]); kp_put_u16(d + 4, s->installed_w); d[6] = s->flags; d[7] = s->rsv;
}
static inline void kp_solar_unpack(const uint8_t d[8], kp_solar_t *s)
{
    s->p_w[0] = kp_get_u16(d); s->p_w[1] = kp_get_u16(d + 2); s->installed_w = kp_get_u16(d + 4); s->flags = d[6]; s->rsv = d[7];
}

#ifdef __cplusplus
}
#endif
