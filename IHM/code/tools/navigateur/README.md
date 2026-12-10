# Les deux écrans dans le navigateur

Le code des écrans (`khepri_screen.c`, `energie_screen.c`, le modèle et la simulation de
`khepri_proto`, les polices et LVGL 8.3) compilé tel quel en WebAssembly. La page « L'instrument de
vol » du site KHEPRI les fait tourner sur la maquette 3D et sur une façade à plat.

Seul ce qui touche au matériel est remplacé, dans trois petits fichiers :

| Fichier | Remplace |
|---|---|
| `web_lv.c` | la dalle AMOLED en QSPI et le tactile (image RGBA lue par la page, doigt = souris) |
| `web_rond.c` | `main.c` de l'écran rond : tâches `lvgl`, `ui` (20 Hz) et `input`, sans FreeRTOS ; la bague du bouton remplace les gestes à l'accéléromètre |
| `web_energie.c` | `main.c` de l'écran énergie : tâches `lvgl` et `ui` (10 Hz) |

La page fait passer à l'écran énergie, à 10 Hz, les paquets que le rond lui relaierait en
ESP-NOW (`khn_pack` → `khn_unpack`). Pas de maître : la simulation de l'écran rond est active au
démarrage, comme sur la carte (`CONFIG_KHEPRI_DEMO_DEFAULT`). Le Wi-Fi et les mises à jour ne sont
pas simulés (un balayage ne trouve aucun réseau).

## Compiler

Il faut `clang` avec la cible `wasm32-wasi`, `wasm-ld` et `wasi-libc` :

```
sudo apt install clang lld wasi-libc libclang-rt-dev-wasm32     # Ubuntu ou WSL
make                                  # build/ecran_rond.wasm, build/ecran_energie.wasm
make SITE="/mnt/d/projets-ecole-air/Claude outputs/khepri-site"  # et copie dans le site
```

Sous Windows ou macOS sans WSL : [wasi-sdk](https://github.com/WebAssembly/wasi-sdk), puis
`make CC=<wasi-sdk>/bin/clang`.

`make SITE=…` copie les deux `.wasm` dans `assets/instrument/ecrans/` et écrit `ecrans.json`
(versions des écrans, version du dépôt) : il suffit ensuite de redéployer le site. À refaire à
chaque nouvelle version des écrans.

## Ce que la page appelle

Les deux modules exportent `init(ms)`, `step(ms)` (horloge de la page, en millisecondes),
`touch(x, y, appui)`, `fb()` / `fb_take_dirty()` / `fb_rect()` (image et zone redessinée),
`brightness()`, `demo()`, `page()`, `version()` et `set_peer(…)`.
L'écran rond ajoute `knob(Δ%)`, `push()`, `button()`, `throttle()` et la file `relay_*` ;
l'écran énergie ajoute `rx_buf()` / `rx(longueur)` et `events()` (RÉAPPAIRER).

**Façade (interrupteurs, incendie, anneau de LED, bouton moteur)** — écran rond, la page de la maquette les pilote
et les lit (l'écran énergie suit par le relais, il n'ajoute que `maint()`) :

| Export | Rôle |
|---|---|
| `sw(bits)`, `sw_get()` | contacts bruts : VOL 1, SOL 2 (interrupteur du bas), PROP_ON 4, PROP_CUT 8 (interrupteur du haut, coupure générale) ; démarrage : VOL + PROP_ON |
| `maint()`, `prop_cut()`, `sw_fault()` | mode et états déduits par `kh_panel.c` |
| `fire_input(0/1)`, `fire_ack()`, `fire_reset()` | détecteur d'incendie, appui sur la diode, remise à zéro (SOL seulement) |
| `therm_temp(src, °C)`, `therm_phase()` | procédure thermique simulée : forcer la température d'une source (0 batterie, 1 moteurs, 2 contrôleurs ; `NaN` = la libérer ; 70 °C → toute la procédure, puis 110 °C → emballement) ; phase en cours (`KP_THP_*`, 0 à 6) |
| `vib_level(chaussette, niveau)` | vibrations de la chaussette 0 ou 1 : 0 normales, 1 avertissement, 2 alarme (page d'alerte, balayage rouge de l'anneau) ; **la simulation ne déclenche plus aucune alarme toute seule** (ni vibrations, ni incendie, ni surchauffe) : la page les demande, par un bouton |
| `fire()`, `fire_led()`, `fire_led_mode()`, `fire_buzzer()` | état de l'incendie (0 à 3), diode rouge et buzzer à afficher |
| `ring_n()`, `ring_ptr()` | anneau : 16 × RGB calculés par `kh_ring.c` (LED 0 à 11,25° du bas, sens horaire) ; **seulement** les balayages rouges pour l'incendie et la vibration (360°) et le voyant moteur (haut de l'anneau : une seule LED, la 8, verte en marche, rouge à la puissance maximale) ; éteint le reste du temps |
| `motor_led()` | voyant moteur : 0 éteint, 1 moteur en marche (LED 8 verte), 2 puissance maximale (la même LED, rouge) ; il n'y a plus de LED moteur séparée |
| `knob_force(pm)`, `knob_label(pm)`, `knob_locked()` | ressenti du bouton moteur à la position `pm` (‰ de la pleine puissance, 0 à 1000) |
| `limit_pm()`, `knob_override(pm)` | fin de la zone verte (≈ 583 ‰ = 3,5 kW sur 6 kW) et zone ambre « OVERRIDE » au-delà : la page peut dessiner la frontière vert / ambre |
| `knob_detent_count()`, `knob_detent_pm(i)`, `knob_detent_kind(i)` | crans du profil courant (0 fin, 1 zéro, 2 soleil, 3 palier, 4 limite) |

En MAINT le bouton est verrouillé : `knob_active()` renvoie 0 et la consigne retombe à zéro, comme sur la carte.
**Non compilé ici en WebAssembly** (pas de sysroot wasi sur la machine de développement) : syntaxe vérifiée avec
clang natif seulement ; la page « L'instrument de vol » du site n'utilise pas encore ces exports.
