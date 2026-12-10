# KHÉPRI — écrans pilote (ESP-IDF 5.5, LVGL 8.3)

Deux écrans côte à côte sur le tableau de bord, chacun avec un rôle fixe :

| Écran | Carte | Rôle | Dossier |
|---|---|---|---|
| **Rond 1,75"** | Waveshare ESP32-S3-Touch-AMOLED-1.75 (466×466) | commande et effet : jauge de régime, consigne, alertes | [`ecran_rond_1.75/`](ecran_rond_1.75/) |
| **Rectangulaire 1,64"** | Waveshare ESP32-S3-Touch-AMOLED-1.64 (280×456, portrait) | énergie : batterie, solaire, bilan | [`ecran_energie_1.64/`](ecran_energie_1.64/) |

Forme différente = nature différente : rond = moteur, rectangle = énergie. Pas de changement de
page en vol, mêmes couleurs sur les deux écrans, rien d'affiché quand tout va bien.

![Les deux écrans](docs/apercus/cote_a_cote.png)

Les deux écrans **se trouvent tout seuls au démarrage** et se parlent en ESP-NOW (filaire plus
tard, peut-être). Le rond reçoit la télémétrie du maître et la relaie à l'écran énergie. **Seul
l'écran énergie va sur le Wi-Fi** : il se met à jour depuis ce dépôt, et pousse au rond ses
mises à jour par ESP-NOW.

## Arborescence

```
ecran_rond_1.75/      projet ESP-IDF de l'écran rond (main.c, khepri_screen.c, gestes knob.c…)
ecran_energie_1.64/   projet ESP-IDF de l'écran énergie (main.c, energie_screen.c), cartes V1 / V1.1
components/           commun aux deux écrans et à la passerelle
  kh_common/          liaison avec le maître (khepri_link), entre écrans (kh_peer), Wi-Fi (kh_wifi),
                      mises à jour (kh_ota : GitHub, et rond ← énergie par ESP-NOW)
  kh_fonts/           polices Montserrat 14-64 px + thème de couleurs (kh_theme.h)
  khepri_proto/       protocole ESP-NOW, trames CAN, modèle, calcul d'autonomie, simulation (C pur)
  lvgl/, esp-now/, cmake_utilities/, esp_lcd_sh8601/, i2c_bsp/, qmi8658/
gateway_sim/          passerelle de simulation (rôle du maître) + khepri_relay à copier dans le maître
release/              binaires publiés et manifestes OTA (voir ci-dessous)
tools/                publier_maj.py, aperçus PC (tools/preview), écrans dans le navigateur (tools/navigateur)
tests/                tests PC (protocole, modèle, autonomie, gestes, interrupteurs, incendie, procédure thermique, anneau, voyant moteur, crans, liaison série)
docs/                 INTERFACE_facade_materiel_logiciel.md (fiche pour la carte façade) ; apercus/ : images des
                      deux écrans (rond/, energie/, cote_a_cote.png)
```

## Premier flash par USB (une seule fois par écran)

| Écran | Fichier à flasher à l'adresse 0x0 |
|---|---|
| Rond 1,75" | `release/ecran_rond/khepri_ecran_rond_1.75_0x0.bin` |
| 1,64" révision V1 (sérigraphie en haut) | `release/ecran_energie/khepri_ecran_energie_1.64_V1_0x0.bin` |
| 1,64" révision V1.1 (sérigraphie à droite) | `release/ecran_energie/khepri_ecran_energie_1.64_V1.1_0x0.bin` |
| Passerelle de simulation (tout ESP32-S3) | `release/passerelle/khepri_passerelle_simulation_0x0.bin` |

```
python -m esptool --chip esp32s3 -p COM11 -b 460800 write-flash 0x0 <fichier>
```

ou https://espressif.github.io/esptool-js/ (Chrome/Edge). Le flash USB écrit aussi la table de
partitions ; ensuite tout passe par le Wi-Fi de l'écran énergie.

- **Écran énergie** : le flash USB de la 1.1.0 ajoute la partition `fw_rond` (4 Mo) où il range
  l'image du rond. Un écran énergie mis à jour par Wi-Fi depuis la 1.0.0 garde l'ancienne table :
  ça marche quand même (il range alors l'image du rond dans sa partition OTA libre).
- **Écran rond** : un rond en 1.4.1 ou 1.5.0 connecté au Wi-Fi passe seul en 1.6.0 (l'ancien
  manifeste `release/version.json` reste tenu à jour). À partir de la 1.6.0, il ne va plus sur le
  Wi-Fi : ses mises à jour arrivent par l'écran énergie.

## Mises à jour OTA

Seul l'écran énergie est connecté au Wi-Fi (page RÉGLAGES → Wi-Fi). Toutes les 60 s :

1. **Lui-même** : il lit `release/ecran_energie/version.json` (champ `url_V1` ou `url_V1.1` selon
   sa carte) ; si la version diffère de la sienne, il télécharge l'image, l'écrit dans son autre
   partition et redémarre.
2. **L'écran rond** : il lit `release/ecran_rond/version.json` et compare avec la version que le
   rond lui annonce. Si elle diffère :
   - il télécharge l'image dans sa partition `fw_rond` et en vérifie le SHA-256 ;
   - il la **propose** au rond, qui n'accepte que moteurs arrêtés et sans alerte (sinon : « prête,
     arrêter les moteurs », nouvel essai toutes les 10 s) ;
   - il l'**envoie par ESP-NOW** (bibliothèque esp-now OTA, paquets acquittés et reprise des
     manquants) ; le rond l'écrit dans sa partition libre, affiche la progression en plein écran,
     puis redémarre dessus. 3 essais au plus par version.

Les deux écrans gardent le retour arrière : une version qui ne tient pas 20 s est abandonnée au
profit de l'ancienne. L'état est affiché dans RÉGLAGES (écran énergie) et en bas de SYSTÈME
(écran rond). Le CDN de GitHub garde les fichiers jusqu'à 5 min.

**Publier :**

```
# 1. augmenter set(PROJECT_VER "...") dans ecran_rond_1.75/CMakeLists.txt et/ou ecran_energie_1.64/CMakeLists.txt
python tools/publier_maj.py tout --compiler     # ou rond / energie / passerelle
git add -A release ecran_* && git commit -m "écrans : …" && git push
```

Le dépôt est public et les images ne sont pas signées ; le rond n'arme la réception par ESP-NOW
qu'après une proposition de son écran énergie, mais n'importe quel émetteur esp-now OTA proche
pourrait alors lui envoyer une image. À verrouiller (branche protégée, Secure Boot, chiffrement
ESP-NOW) avant un usage en vol.

## Liaison entre les deux écrans

Rien à faire : à la mise sous tension, chaque écran annonce son rôle ; le premier écran de l'autre
rôle entendu à moins de −75 dBm (côte à côte) devient son partenaire jusqu'au prochain démarrage
(bouton RÉAPPAIRER sur l'écran énergie pour en changer).

- **rond → énergie** : la télémétrie que le rond reçoit du maître, ou sa simulation (SIMU) ;
  l'écran énergie affiche donc la même chose, et suit la consigne réglée au roulis sur le rond.
- **énergie → rond** : état du Wi-Fi et des mises à jour (bas de la page SYSTÈME), puis les
  mises à jour elles-mêmes.

**Canal radio.** Connecté à un point d'accès, l'écran énergie passe sur le canal de ce point
d'accès. Le rond, s'il n'a pas de maître (ou est en SIMU) et n'entend plus l'écran énergie,
parcourt les canaux pour le retrouver (« recherche (canal N) » en bas de SYSTÈME). Lié à un vrai
maître, il reste sur le canal du maître : le Wi-Fi de l'écran énergie est donc pour le sol.

**Tester** : flasher les deux écrans, les poser côte à côte, allumer. Le rond démarre en SIMU :
l'écran énergie affiche SIMULATION et sa flèche de bilan bouge quand on roule le rond.

## Liaison ESP-NOW (`components/khepri_proto/include/khepri_espnow.h`)

1. **Appairage avec le maître** : LIER sur l'écran rond, à quelques centimètres du maître. Le rond
   est initiateur `espnow_ctrl` (attribut `KEY_7`) ; il retient en NVS le premier maître qui lui
   envoie de la télémétrie et ignore ensuite les autres. L'écran énergie n'a pas besoin de se
   lier au maître : le rond lui relaie tout.
2. **Télémétrie maître → écrans** (10 Hz) : trames CAN telles quelles — SYNC 0x600, chaussettes
   0x601-0x605 et 0x621-0x625, BSR Drive `Get_Encoder_Estimates` (0x009) et
   `Get_Bus_Voltage_Current` (0x017) des axes 0 et 1, **énergie 0x680 (batterie : SOC, U, I, Wh) et
   0x681 (solaire : W par aile, crête installée)** calculées par le maître à partir de l'EMUS G1 et
   des MPPT Victron.
   **Températures et procédure thermique 0x683** (maître → écrans, ≥ 1 Hz) : batterie, moteurs, contrôleurs, source
   fautive, phase (voir « Incendie et procédure thermique » ci-dessous).
3. **Commandes écran → maître** (mot de 32 bits) : `1` acquittement d'alarme, `2` REPÈRE,
   `3` enregistrement, `4` battement de cœur 1 Hz, `5` consigne de régime en ‰ de la pleine puissance, 0 à 1000 (rond seulement, essais),
   `6` couper le son de l'incendie, `7` remise à zéro après incendie (le maître ne l'accepte qu'en SOL).
4. **Façade** (carte r19 / r20) : `0x682` interrupteurs et incendie (maître → écrans, ≥ 1 Hz), `0x690` position du
   bouton moteur (STM32 → écrans, 50 Hz), `0x691` profil des crans (dont la fin de la zone verte, `limit_pm`) et `0x692` anneau de LED : alarmes et voyant moteur (rond → STM32),
   `0x6F0` commandes. Voir [`docs/INTERFACE_facade_materiel_logiciel.md`](docs/INTERFACE_facade_materiel_logiciel.md).

`gateway_sim/main/khepri_relay.c` est fait pour être copié dans le firmware du maître :
`khepri_relay_init()` après le Wi-Fi, puis `khepri_relay_push(id, data, dlc)` pour chaque trame (dont `0x682` et `0x683`).
La passerelle de simulation joue aussi les deux interrupteurs (bouton BOOT, appui court : SOL ⇄ VOL ; appui long : coupure
générale). Aucune alarme n'y part toute seule (ni incendie, ni surchauffe, ni vibrations) : en simulation, on les déclenche
exprès (sur l'écran rond : 3 appuis PWR = surchauffe batterie ; sur le site, un bouton de la maquette).

## Modes VOL / MAINT et façade

Deux interrupteurs en façade : celui du bas (trois positions, ARRÊT / SOL / VOL) donne le mode aux deux écrans :
**VOL** = fond noir, aucun tactile, ni réglages ni Wi-Fi ni mise à jour ; **MAINT** (SOL, au sol) = fond bleu,
tactile et options. Celui du haut, sous capot rouge, est la **coupure générale** (propulsion, BMS, MPPT). Ambre =
mise en garde, rouge = danger immédiat (alarme vibratoire, incendie, alarme sonore indépendante du BMS).
L'anneau de 16 LED ne sert qu'à deux choses : **les alarmes** (balayage rouge sur 360° pour l'incendie, rapide, et
l'alarme vibratoire, plus lent) et **le voyant moteur**, **une seule LED en haut** de l'anneau : verte dès que le moteur tourne (1 % de la pleine
puissance), rouge à ≥ 99 % (elle remplace la LED moteur ; voir l'écart avec la CS-22 dans la fiche d'interface). Le reste est sur les écrans : la puissance en vol
(**vert jusqu'à 3,5 kW, ambre « OVERRIDE » au-delà, jamais plus de 100 % = 6 kW**), le mode MAINT, les mises en
garde. L'anneau et le bouton moteur de la façade sont pilotés par le STM32
avec le code de `khepri_proto` (`kh_ring.c`, `kh_haptic.c`).
**Incendie et procédure thermique** : plus de renvoi au manuel de vol. Quand une température dépasse son seuil (ou que le
détecteur parle), le maître déroule la procédure et les deux écrans la montrent : la **température fautive en rouge**,
la puissance revient à 0 toute seule (bouton verrouillé), puis « BATTERIE DÉCONNECTÉE », « SOLAIRE DÉCONNECTÉ », « LAND » ;
sous le seuil de refroidissement l'affichage passe à l'**ambre** « COOLING » ; si la température continue à monter après la
coupure, « THERMAL RUNAWAY ». Machine à états `kh_thermal.c`, seuils **provisoires**, détail dans la fiche d'interface.
Tout est décrit pour la carte dans [`docs/INTERFACE_facade_materiel_logiciel.md`](docs/INTERFACE_facade_materiel_logiciel.md).
Les cartes d'essai sans maître restent en MAINT (`KHEPRI_MODE_BENCH`, à désactiver dans l'instrument).

## Tests et aperçus sur PC

```
make -C tests && ./tests/test_proto && ./tests/test_knob && ./tests/test_panel
make -C tools/preview && ./tools/preview/preview docs/apercus/rond && ./tools/preview/preview_energie docs/apercus/energie
```

## Dans le navigateur

`tools/navigateur` compile les deux écrans en WebAssembly (même code, sans ESP-IDF) : la page
« L'instrument de vol » du site KHEPRI les fait tourner sur la maquette 3D et sur une façade à
plat, tactiles, avec la bague du bouton pour la consigne. Voir [`tools/navigateur/README.md`](tools/navigateur/README.md).

```
make -C tools/navigateur SITE=<dossier du site>
```
