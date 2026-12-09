#include "kh_wire.h"

#include <string.h>

uint16_t kh_wire_crc16(const uint8_t *d, size_t n)
{
    uint16_t crc = 0xFFFF;
    for (size_t i = 0; i < n; i++) {
        crc ^= (uint16_t)((uint16_t)d[i] << 8);
        for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
    }
    return crc;
}

size_t kh_wire_encode(uint8_t *out, size_t cap, const uint8_t *payload, size_t len)
{
    if (len < 1 || len > KHN_PAYLOAD_MAX || cap < len + KH_WIRE_OVERHEAD) return 0;
    out[0] = KH_WIRE_SOF0;
    out[1] = KH_WIRE_SOF1;
    out[2] = (uint8_t)len;
    memcpy(out + 3, payload, len);
    const uint16_t crc = kh_wire_crc16(out + 2, len + 1);
    out[3 + len] = (uint8_t)(crc >> 8);
    out[4 + len] = (uint8_t)crc;
    return len + KH_WIRE_OVERHEAD;
}

size_t kh_wire_encode_frames(uint8_t *out, size_t cap, uint16_t seq, uint8_t flags, const khn_frame_t *f, size_t n)
{
    uint8_t tmp[KHN_PAYLOAD_MAX];
    const size_t len = khn_pack(tmp, sizeof tmp, seq, flags, f, n);
    return len ? kh_wire_encode(out, cap, tmp, len) : 0;
}

void kh_wire_init(kh_wire_dec_t *d) { memset(d, 0, sizeof *d); }

static void drop(kh_wire_dec_t *d, size_t k)
{
    if (k >= d->n) { d->n = 0; return; }
    memmove(d->buf, d->buf + k, d->n - k);
    d->n -= k;
}

static void scan(kh_wire_dec_t *d, kh_wire_cb_t cb, void *ctx)
{
    while (d->n > 0) {
        if (d->buf[0] != KH_WIRE_SOF0) {
            size_t k = 1;
            while (k < d->n && d->buf[k] != KH_WIRE_SOF0) k++;
            drop(d, k);
            d->resync++;
            continue;
        }
        if (d->n >= 2 && d->buf[1] != KH_WIRE_SOF1) { drop(d, 1); d->resync++; continue; }
        if (d->n < 3) return;
        const size_t len = d->buf[2];
        if (len < 1 || len > KHN_PAYLOAD_MAX) { drop(d, 1); d->resync++; continue; }
        const size_t total = len + KH_WIRE_OVERHEAD;
        if (d->n < total) return;
        const uint16_t want = (uint16_t)((d->buf[3 + len] << 8) | d->buf[4 + len]);
        if (kh_wire_crc16(d->buf + 2, len + 1) == want) {
            d->frames++;
            if (cb) cb(d->buf + 3, len, ctx);
            drop(d, total);
        } else {
            d->crc_err++;
            drop(d, 1);
        }
    }
}

void kh_wire_feed(kh_wire_dec_t *d, const uint8_t *data, size_t len, kh_wire_cb_t cb, void *ctx)
{
    for (size_t i = 0; i < len; i++) {
        if (d->n >= sizeof d->buf) { drop(d, 1); d->resync++; } /* ne devrait pas arriver : scan() vide toujours avant */
        d->buf[d->n++] = data[i];
        scan(d, cb, ctx);
    }
}
