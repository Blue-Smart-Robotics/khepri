/*
 * web_lv.h — affichage et tactile LVGL dans le navigateur (WebAssembly), communs aux deux écrans.
 *
 * Remplace la PARTIE 1 (dalle AMOLED en QSPI) et le tactile de main.c : LVGL dessine dans une
 * image RGBA que la page web recopie dans un <canvas>, et la souris (ou le doigt) de la page tient
 * lieu de dalle tactile. Rien d'autre n'est simulé ici.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "lvgl.h"

#define WEB_EXPORT(name) __attribute__((export_name(#name)))

/* lv_init(), affichage w × h (tampon plein écran) et pointeur tactile ; now_ms : horloge de la page */
lv_disp_t *web_lv_init(int w, int h, double now_ms);
/* Avance l'horloge de LVGL jusqu'à now_ms (lv_tick_inc) */
void web_lv_tick(double now_ms);
/* 256 octets où la page dépose une chaîne (terminée par un zéro) */
char *web_scratch(void);
