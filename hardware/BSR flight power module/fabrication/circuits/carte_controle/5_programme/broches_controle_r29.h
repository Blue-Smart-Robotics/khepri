// broches_controle_r29.h : broches de l'ESP32 et adresses I2C de la carte de contrôle KHEPRI r29.
// Tiré du schéma r29 (U6, U5, U42). Mêmes broches que la carte de la r28, sauf IO2 (nouveau) et IO32 (libre, sur TP7).
#pragma once
#include <cstdint>

namespace controle_r29 {

// --- ESP32-WROOM-32UE (U6), numéros de GPIO
constexpr int IO_INT_I2C      = 36;  // entrée, active à 0 : U35, U38, U40, U41, U42 et carte de charge
constexpr int IO_VENT_TACHY   = 39;  // entrée, tachymètre du ventilateur
constexpr int IO_FACADE_RX1   = 34;
constexpr int IO_FACADE_RX2   = 35;
constexpr int IO_LIBRE_TP7    = 32;  // libre, sur le point d'essai TP7
constexpr int IO_BUS_ADC      = 33;  // ADC1, tension du bus / 22,70
constexpr int IO_IMU_MISO     = 25;
constexpr int IO_IMU_CS       = 26;
constexpr int IO_IMU_INT      = 27;
constexpr int IO_FACADE_BOOT0 = 14;
constexpr int IO_CHARGE_PMP   = 12;  // carte de charge (J24.6). Doit être à 0 au démarrage : broche de configuration de l'ESP32
constexpr int IO_FACADE_OFF   = 13;  // 1 = coupe le 5 V de la façade
constexpr int IO_VENT_PWM     = 15;  // 1 = ralentit (transistor inverseur) ; ventilateur à fond si la broche est à 0
constexpr int IO_I2C_RESET    = 2;   // NOUVEAU : 1 pendant 1 ms = remise à zéro du multiplexeur U5
constexpr int IO_I2C_SCL      = 4;
constexpr int IO_I2C_SDA      = 5;
constexpr int IO_CAN_RX       = 16;
constexpr int IO_CAN_TX       = 17;
constexpr int IO_FACADE_TX1   = 18;
constexpr int IO_FACADE_TX2   = 19;
constexpr int IO_FACADE_NRST  = 21;
constexpr int IO_IMU_SCLK     = 22;
constexpr int IO_IMU_MOSI     = 23;

// --- I2C : multiplexeur U5, puis ce qui est derrière chaque canal
constexpr uint8_t AD_MUX = 0x70;
enum Canal : uint8_t { PMP = 0, ENERGIE = 1, PRESSION = 2, ENVIRONNEMENT = 3, EXTENSEUR = 4 };
constexpr uint8_t AD_JAUGE = 0x36;        // MAX17205, canal ENERGIE
constexpr uint8_t AD_CHARGEUR[2] = {0x6A, 0x6B};  // BQ25887 : la fiche TI donne les deux, essayer l'une puis l'autre
constexpr uint8_t AD_BARO_STATIQUE = 0x76, AD_BARO_TE = 0x77, AD_PITOT = 0x28;   // canal PRESSION
constexpr uint8_t AD_COURANT = 0x40, AD_TEMPERATURE = 0x48;                       // canal ENVIRONNEMENT
constexpr uint8_t AD_EXTENSEUR = 0x20;                                            // PCA9555, canal EXTENSEUR

// --- extenseur U42 : bit 0 à 15
enum Bit : uint8_t {
  CHAUSSETTES_MARCHE = 0,   // sortie : 1 = demande le 24 V des chaussettes
  CHAUSSETTES_ARRET  = 1,   // sortie : 1 = coupe, prioritaire
  BOUCLE_J27         = 2,   // entrée : 1 = J27 fermé ; lit 0 tant que CHAUSSETTES_ARRET est à 1
  CHAUSSETTES_OK     = 3,   // entrée : 1 = 24 V des chaussettes présent
  INV_VOL = 4, INV_SOL = 5, INV_PROP_MARCHE = 6, INV_PROP_COUPURE = 7,   // entrées, actives à 0
  ALIM_24V_OK        = 8,   // NOUVEAU, entrée : 1 = 24 V principal présent, 0 = la carte vit sur ses cellules
  LIBRE_TP8 = 9, LIBRE_TP9 = 10   // sur TP8 (P11) et TP9 (P12) ; 11 à 15 non reliés
};
constexpr uint16_t SORTIES = 0b1111100000000011;   // bits 0, 1 et 11 à 15 en sortie (une entrée en l'air consomme et bascule)

// --- facteurs de mesure
constexpr float RAPPORT_BUS   = 22.70f;    // (51k + 51k + 4,7k) / 4,7k
constexpr float SHUNT_VSYS    = 0.020f;    // R70, U41
constexpr float SHUNT_CELLULE = 0.010f;    // R71, U38

}  // namespace controle_r29
