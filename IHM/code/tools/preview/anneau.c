/*
 * Aperçu PC de l'anneau de LED et de la LED unique « moteur » : appelle kh_ring_render / kh_motled_render
 * (le code du STM32) pour chaque situation à plusieurs instants et écrit un CSV
 *   situation ; t_ms ; mot ; r_mot g_mot b_mot ; 16 × (r g b)
 * que anneau_png.py dessine. Sans LVGL ni ESP-IDF :  make anneau && ./anneau > anneau.csv
 */
#include <stdio.h>

#include "kh_ring.h"

#define LIMIT_PM 583 /* fin de la zone verte : 3,5 kW sur 6 kW */

typedef struct {
    const char *name;
    kp_ring_t r;
} scene_t;

int main(void)
{
    const scene_t sc[] = {
        {"VOL : repos (rien à dire)", {.base = KP_RING_THROTTLE, .bright = 230}},
        {"VOL : consigne 40 %, moteur en marche (LED verte)", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 400, .power_pm = 380, .mot = KP_MOT_RUN}},
        {"VOL : OVERRIDE 80 % (4,8 kW) : vert puis ambre", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 800, .power_pm = 800, .mot = KP_MOT_RUN}},
        {"VOL : 100 % pleine puissance (LED rouge)", {.base = KP_RING_THROTTLE, .bright = 230, .value_pm = 1000, .power_pm = 1000, .mot = KP_MOT_MAX}},
        {"VOL : mise en garde (ambre)", {.base = KP_RING_THROTTLE, .alert = 1, .bright = 230, .value_pm = 400, .power_pm = 380, .mot = KP_MOT_RUN}},
        {"SOL (MAINT) : bleu fixe", {.base = KP_RING_MAINT, .bright = 230}},
        {"SOL (MAINT) : mise en garde", {.base = KP_RING_MAINT, .alert = 1, .bright = 230}},
        {"ALARME VIBRATION : balayage rouge, 1 tête", {.base = KP_RING_THROTTLE, .alert = 2, .bright = 230, .value_pm = 400, .power_pm = 380, .mot = KP_MOT_RUN}},
        {"INCENDIE : balayage rouge rapide, 2 têtes", {.base = KP_RING_THROTTLE, .fire = KP_FIRE_ALARM, .bright = 230}},
        {"INCENDIE maîtrisé (LATCH) : rappel lent", {.base = KP_RING_THROTTLE, .fire = KP_FIRE_LATCHED, .bright = 230}},
    };
    const unsigned times[] = {0, 150, 300, 450, 600};
    for (unsigned s = 0; s < sizeof sc / sizeof sc[0]; s++)
        for (unsigned k = 0; k < sizeof times / sizeof times[0]; k++) {
            kh_rgb_t o[KH_RING_N];
            kh_ring_render(&sc[s].r, LIMIT_PM, times[k], o);
            const kh_rgb_t m = kh_motled_render(sc[s].r.mot, sc[s].r.bright);
            printf("%s;%u;%d;%d %d %d;", sc[s].name, times[k], sc[s].r.mot, m.r, m.g, m.b);
            for (int i = 0; i < KH_RING_N; i++) printf("%d %d %d%s", o[i].r, o[i].g, o[i].b, i + 1 < KH_RING_N ? "," : "\n");
        }
    return 0;
}
