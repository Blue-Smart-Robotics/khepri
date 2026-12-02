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
