/*
 * web_lv.c — voir web_lv.h. Exporte vers la page :
 *   fb()                adresse de l'image RGBA (w × h × 4 octets)
 *   fb_w(), fb_h()      dimensions
 *   fb_take_dirty()     1 si LVGL a redessiné depuis le dernier appel ; la zone est dans fb_rect()
 *   fb_rect()           adresse de 4 entiers : x1, y1, x2, y2 (inclus)
 *   touch(x, y, appui)  état du doigt, en pixels de l'écran
 *   scratch()           256 octets pour passer une chaîne de la page au C
 */
#include "web_lv.h"

#include <stdlib.h>
#include <string.h>

static lv_disp_draw_buf_t s_db;
static lv_disp_drv_t s_dd;
static lv_indev_drv_t s_id;
static uint32_t *s_fb;
static int s_w, s_h;
static int s_rect[4];
static bool s_dirty;
static int s_tx, s_ty;
static bool s_tp;
static double s_tick_last, s_tick_frac;
static char s_scratch[256];

/* LVGL → image RGBA (octets R, G, B, A en mémoire) */
static void flush_cb(lv_disp_drv_t *d, const lv_area_t *a, lv_color_t *c)
{
    for (int y = a->y1; y <= a->y2; y++) {
        uint32_t *o = s_fb + y * s_w + a->x1;
        for (int x = a->x1; x <= a->x2; x++) {
            lv_color_t p = *c++;
            uint32_t r = p.ch.red, g = p.ch.green, b = p.ch.blue;
            r = (r << 3) | (r >> 2), g = (g << 2) | (g >> 4), b = (b << 3) | (b >> 2);
            *o++ = 0xFF000000u | (b << 16) | (g << 8) | r;
        }
    }
    if (!s_dirty) {
        s_rect[0] = a->x1, s_rect[1] = a->y1, s_rect[2] = a->x2, s_rect[3] = a->y2;
        s_dirty = true;
    } else {
        if (a->x1 < s_rect[0]) s_rect[0] = a->x1;
        if (a->y1 < s_rect[1]) s_rect[1] = a->y1;
        if (a->x2 > s_rect[2]) s_rect[2] = a->x2;
        if (a->y2 > s_rect[3]) s_rect[3] = a->y2;
    }
    lv_disp_flush_ready(d);
}

/* Comme sur les cartes : zones de largeur et de hauteur paires (contrôleurs CO5300 / SH8601) */
static void rounder_cb(lv_disp_drv_t *drv, lv_area_t *a)
{
    a->x1 = (a->x1 >> 1) << 1;
    a->y1 = (a->y1 >> 1) << 1;
    a->x2 = ((a->x2 >> 1) << 1) + 1;
    a->y2 = ((a->y2 >> 1) << 1) + 1;
}

static void touch_cb(lv_indev_drv_t *drv, lv_indev_data_t *data)
{
    data->point.x = s_tx;
    data->point.y = s_ty;
    data->state = s_tp ? LV_INDEV_STATE_PRESSED : LV_INDEV_STATE_RELEASED;
}

lv_disp_t *web_lv_init(int w, int h, double now_ms)
{
    s_w = w, s_h = h;
    s_fb = calloc((size_t)w * h, 4);
    for (int i = 0; i < w * h; i++) s_fb[i] = 0xFF000000u; /* AMOLED éteint */
    lv_init();
    lv_color_t *buf = malloc((size_t)w * h * sizeof(lv_color_t));
    lv_disp_draw_buf_init(&s_db, buf, NULL, (uint32_t)(w * h));
    lv_disp_drv_init(&s_dd);
    s_dd.hor_res = w;
    s_dd.ver_res = h;
    s_dd.flush_cb = flush_cb;
    s_dd.rounder_cb = rounder_cb;
    s_dd.draw_buf = &s_db;
    lv_disp_t *disp = lv_disp_drv_register(&s_dd);
    lv_indev_drv_init(&s_id);
    s_id.type = LV_INDEV_TYPE_POINTER;
    s_id.disp = disp;
    s_id.read_cb = touch_cb;
    lv_indev_drv_register(&s_id);
    s_tick_last = now_ms;
    return disp;
}

void web_lv_tick(double now_ms)
{
    double d = now_ms - s_tick_last + s_tick_frac;
    s_tick_last = now_ms;
    if (d < 0) d = 0;
    uint32_t n = (uint32_t)d;
    s_tick_frac = d - n;
    if (n) lv_tick_inc(n);
}

WEB_EXPORT(fb) uint32_t *web_fb(void) { return s_fb; }
WEB_EXPORT(fb_w) int web_fb_w(void) { return s_w; }
WEB_EXPORT(fb_h) int web_fb_h(void) { return s_h; }
WEB_EXPORT(fb_rect) int *web_fb_rect(void) { return s_rect; }
WEB_EXPORT(fb_take_dirty) int web_fb_take_dirty(void)
{
    bool d = s_dirty;
    s_dirty = false;
    return d;
}
WEB_EXPORT(touch) void web_touch(int x, int y, int pressed)
{
    s_tx = x < 0 ? 0 : x >= s_w ? s_w - 1 : x;
    s_ty = y < 0 ? 0 : y >= s_h ? s_h - 1 : y;
    s_tp = pressed != 0;
}
WEB_EXPORT(scratch) char *web_scratch(void) { return s_scratch; }
