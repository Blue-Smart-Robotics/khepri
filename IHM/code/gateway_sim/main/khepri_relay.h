/*
 * khepri_relay.h — côté maître de la liaison ESP-NOW vers l'écran pilote.
 *
 * À intégrer tel quel dans le firmware du maître (khepri-chaussette-fw/master) :
 *
 *   khepri_relay_init();                       // après esp_wifi_start(), sur le canal de l'écran
 *   khepri_relay_push(id, data, dlc);          // pour CHAQUE trame CAN reçue (mcan.c, tâche RX)
 *   khepri_relay_push(KP_ID_SYNC, sync, 8);    // et pour la trame SYNC émise par le maître
 *
 * Le relais ne garde que les trames utiles à l'écran (SYNC, trames des chaussettes 0x601-0x63F
 * hors transfert de fichiers, Get_Encoder_Estimates et Get_Bus_Voltage_Current des deux axes du
 * BSR Drive — à activer en émission cyclique sur le BSR Drive), conserve la
 * dernière valeur de chaque identifiant et les envoie à 10 Hz, en un seul paquet ESP-NOW, à
 * chaque écran appairé. Les alarmes vibratoires ne sont jamais fusionnées.
 *
 * Façade : le maître pousse aussi la trame KP_ID_PANEL (0x682, kp_panel_t : contacts de l'inverseur
 * ARRÊT/SOL/VOL et de la coupure propulsion, état de l'alarme incendie) au moins une fois par seconde,
 * à chaque changement. Les écrans en déduisent le mode (VOL ou MAINT) avec kh_panel.c ; sans trame
 * fraîche (3,5 s) ils retombent en VOL. Les commandes KHN_CMD_ACK_FIRE et KHN_CMD_FIRE_RESET
 * arrivent par on_cmd : le maître applique la remise à zéro seulement en mode SOL.
 *
 * Procédure thermique : le maître exécute kh_thermal.c (déclenchement par seuils de température ou détecteur,
 * puissance à 0, ouverture de la batterie puis du solaire, retours de contacteurs) et pousse la trame
 * KP_ID_THERM (0x683, kp_therm_t) au moins une fois par seconde, à chaque changement de phase et à 10 Hz tant qu'elle
 * n'est pas à l'état OK. Les écrans ne font que l'afficher.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "esp_err.h"
#include "khepri_espnow.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef void (*khepri_relay_cmd_cb_t)(uint8_t code, uint32_t arg);

typedef struct {
    uint8_t odrv_node_m0, odrv_node_m1; /* nœuds CANSimple des axes du BSR Drive */
    int8_t bind_rssi;                   /* LIER accepté seulement si l'écran est tout près */
    uint32_t period_ms;                 /* cadence d'envoi */
    uint8_t flags;                      /* KHN_HF_* (KHN_HF_DEMO pour la passerelle de simulation) */
    khepri_relay_cmd_cb_t on_cmd;       /* commandes de l'écran (REPÈRE, acquittement...) */
} khepri_relay_cfg_t;

#define KHEPRI_RELAY_CFG_DEFAULT() \
    { .odrv_node_m0 = 0, .odrv_node_m1 = 1, .bind_rssi = -55, .period_ms = 100, .flags = 0, .on_cmd = NULL }

/* ESP-NOW doit être initialisé (espnow_init) avant l'appel */
esp_err_t khepri_relay_init(const khepri_relay_cfg_t *cfg);
/* Thread-safe ; ne bloque pas */
void khepri_relay_push(uint32_t id, const uint8_t *data, uint8_t dlc);
/* Nombre d'écrans appairés, paquets envoyés */
int khepri_relay_displays(void);
uint32_t khepri_relay_sent(void);

#ifdef __cplusplus
}
#endif
