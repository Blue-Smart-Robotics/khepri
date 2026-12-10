/*
 * Aperçu PC de l'anneau de LED : appelle kh_ring_render (le code du STM32) pour chaque situation à plusieurs
 * instants et écrit un CSV
 *   situation ; t_ms ; mot ; 16 × (r g b)
 * que anneau_png.py dessine. Sans LVGL ni ESP-IDF :  make anneau && ./anneau > anneau.csv
 */
#include <stdio.h>

#include "kh_ring.h"

typedef struct {
    const char *name;
    kp_ring_t r;
} scene_t;

int main(void)
{
    const scene_t sc[] = {
        {"VOL : 40 % (2,4 kW) : rien", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 400, .power_pm = 400, .mot = KP_MOT_RUN}},
        {"VOL : 60 % (3,6 kW), perf. annoncées : vert", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 600, .power_pm = 600, .mot = KP_MOT_PERF}},
        {"VOL : OVERRIDE 80 % (4,8 kW) : vert seul", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 800, .power_pm = 800, .mot = KP_MOT_PERF}},
        {"VOL : 100 % pleine puissance : vert + rouge", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 1000, .power_pm = 1000, .mot = KP_MOT_MAX}},
        {"SOL (MAINT) ou mise en garde : rien", {.base = KP_RING_MAINT, .alert = 1, .bright = 230}},
        {"ALARME VIBRATION : balayage rouge, 1 tête, 360°", {.base = KP_RING_THROTTLE, .alert = 2, .bright = 230, .value_pm = 400, .power_pm = 380, .mot = KP_MOT_RUN}},
        {"INCENDIE : balayage rouge rapide, 2 têtes", {.base = KP_RING_THROTTLE, .fire = KP_FIRE_ALARM, .bright = 230}},
        {"INCENDIE maîtrisé (LATCH) : rappel lent", {.base = KP_RING_THROTTLE, .fire = KP_FIRE_LATCHED, .bright = 230}},
    };
    const unsigned times[] = {0, 150, 300, 450, 600};
    for (unsigned s = 0; s < sizeof sc / sizeof sc[0]; s++)
        for (unsigned k = 0; k < sizeof times / sizeof times[0]; k++) {
            kh_rgb_t o[KH_RING_N];
            kh_ring_render(&sc[s].r, times[k], o);
            printf("%s;%u;%d;", sc[s].name, times[k], sc[s].r.mot);
            for (int i = 0; i < KH_RING_N; i++) printf("%d %d %d%s", o[i].r, o[i].g, o[i].b, i + 1 < KH_RING_N ? "," : "\n");
        }
    return 0;
}
