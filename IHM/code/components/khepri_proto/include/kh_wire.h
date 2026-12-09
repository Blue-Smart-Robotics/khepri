/*
 * kh_wire.h — KHÉPRI : liaison filaire série entre les cartes de l'instrument.
 *
 * Sur l'instrument, les écrans ne se parlent plus en radio : la carte façade (STM32) relaie par UART
 *   carte de contrôle (maître) ⇄ STM32 ⇄ écran rond (USART1) et écran énergie (USART3).
 * Le contenu est celui d'ESP-NOW, sans rien changer : un lot « KH » de trames CAN (khn_pack, kp_frames.h).
 * Cette couche ne fait qu'ajouter un cadrage qui résiste aux octets perdus ou parasites :
 *
 *     0xA5 0x5A | len (1 octet, 1..230) | len octets de lot khn | CRC-16/CCITT-FALSE (poids fort d'abord)
 *
 * Le CRC couvre len et les données. Le décodeur se resynchronise tout seul : une trame au CRC faux
 * est abandonnée et la recherche reprend à l'octet suivant son premier 0xA5.
 * Débit conseillé : 921 600 bauds 8N1 (un lot complet de 20 trames dure 3 ms).
 */
#pragma once

#include <stddef.h>
#include <stdint.h>

#include "khepri_espnow.h"

#ifdef __cplusplus
extern "C" {
#endif

#define KH_WIRE_SOF0 0xA5
#define KH_WIRE_SOF1 0x5A
#define KH_WIRE_OVERHEAD 5
#define KH_WIRE_MAX (KHN_PAYLOAD_MAX + KH_WIRE_OVERHEAD)

uint16_t kh_wire_crc16(const uint8_t *d, size_t n);
/* Encadre un lot déjà formé ; retourne la taille écrite, 0 si cap est trop petit ou len hors 1..230 */
size_t kh_wire_encode(uint8_t *out, size_t cap, const uint8_t *payload, size_t len);
/* Forme le lot khn puis l'encadre */
size_t kh_wire_encode_frames(uint8_t *out, size_t cap, uint16_t seq, uint8_t flags, const khn_frame_t *f, size_t n);

typedef struct {
    uint8_t buf[KH_WIRE_MAX];
    size_t n;
    uint32_t frames, crc_err, resync; /* compteurs de diagnostic */
} kh_wire_dec_t;
typedef void (*kh_wire_cb_t)(const uint8_t *payload, size_t len, void *ctx);

void kh_wire_init(kh_wire_dec_t *d);
/* Alimente le décodeur avec des octets reçus (n'importe quel découpage) ; cb est appelée pour chaque lot valide */
void kh_wire_feed(kh_wire_dec_t *d, const uint8_t *data, size_t len, kh_wire_cb_t cb, void *ctx);

#ifdef __cplusplus
}
#endif
