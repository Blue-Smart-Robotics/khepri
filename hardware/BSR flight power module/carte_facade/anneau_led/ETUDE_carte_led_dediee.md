# Étude r20 : anneau LED autour du rotor, bande transparente fixe sous le bouton

Statut : **réalisé dans SolidWorks le 9 décembre (r20)** : plaque du capot, bague, spacer et assemblage modifiés, `Carte_LED_anneau` et
`Bande_LED` créées, ancien anneau en C retiré (voir [Réalisé dans SolidWorks](#réalisé-dans-solidworks-r20-9-déc)). **Les cartes
KiCad ne sont pas modifiées** (en attente de validation de l'étude, voir « Travail de la r20 »). Mesures de l'étude faites sur
l'export 3D de l'instrument avant modification (assemblage r19, `models 3d/instrument/r16/`, retiré le 29 décembre 2026, historique au commit `4b8c5c5`),
repère de l'assemblage : axe du bouton à l'origine, z 0 = dessus de la carte façade, face du tableau = z 12.

Idée étudiée (Antoine, 9 déc.) : le bouton s'arrête un peu plus haut ; une **bande immobile et transparente** est posée au-dessus du
tableau, juste sous le bouton, et **éclairée de l'intérieur** par une carte LED qui entoure le rotor moteur, au-dessus de la face,
LED tournées vers l'extérieur.

## Réponse courte

**Faisable, en cercle complet : 16 LED, une seule chaîne.** La contrainte n'est plus le carbone ni l'écran (la bande est au-dessus de
la face), ce sont les **5 bras tournants du spacer**, qui balaient tout le cercle autour du rotor : la carte fixe doit passer sous eux.
Le prix :

- le bas de la **bague et du spacer (bras et manchon) remonte de 2,1 mm** (z 12,4 → 14,5) : le bouton « s'arrête plus haut » de 2,1 mm ;
- une **gorge de 1 mm** dans la plaque du capot pour que la carte affleure la face ;
- un **trou de 2 mm** dans la plaque (pas dans le carbone) pour les 3 fils.

Le gain : cercle complet (360°), chemin optique de 6,3 mm au lieu d'environ 18 mm, plus de fente ni de guide en L dans le capot, MountBase
qui peut rester opaque, carte façade qui perd 8 LED et 8 condensateurs, **pas de second étage de niveau** (une chaîne, 3 fils).

Vues : [`plan de dessus`](../doc/etude_led_r20/etude_led_b_plan.png) et
[`3 coupes radiales`](../doc/etude_led_r20/etude_led_b_coupes.png) (36° entre deux bras, 0° sur un bras avec l'écran, 180° au bord du carbone).

## Ce qu'il y a autour du rotor, au-dessus de la face (relevé)

| Pièce | Rayons (mm) | Hauteurs (mm) | Remarque |
|---|---|---|---|
| Rotor | ≤ 16,0 | jusqu'à 18,7 | poche du capot à r 16,43 |
| Manchon du spacer (tournant) | 16,1 à 17,6 | 12,4 à 20,25 | disque de 18,8 à 20,25 en haut |
| **5 bras du spacer (tournants)** | 17,6 à 22,5 | 12,4 à 20,25 (pleine hauteur) | 1,5 mm de large, à 0°, 72°, 144°, 216°, 288° ; pattes de fixation à la bague jusqu'à r 20,9 |
| Bague | peau de 22,5 à 27,0 | 12,4 à 22, puis plus mince jusqu'à 35 | |
| Entre le manchon (17,6) et la bague (22,5) | | | **vide, sauf les 5 bras** |
| Plaque du capot | pleine de r 16,43 jusqu'au carbone | 9 à 12 | à gauche le carbone commence à r 22,6 ; à droite la plaque va jusqu'à r 25,1 puis la poche de l'écran |
| Objets fixes au-dessus de la face, r < 31 | aucun | | têtes de vis M4 à r ≥ 31,1 (z ≤ 14,2), capot rouge de l'inverseur à r ≥ 34 |
| Écran 1,64" | à partir de x 25,3 | dalle à z 12 (affleure) | **zone active à partir de x 27,75** (bordure noire de 2,45 mm) |

## Solution proposée

| Élément | Définition |
|---|---|
| Gorge dans la plaque du capot | r 17,2 à 21,6, profondeur 1,0 (z 11 à 12) : il reste 2,0 mm de plaque dessous, 0,77 mm de paroi vers la poche du rotor, 1,0 mm au bord du carbone à 180° |
| Circuit imprimé | FR4 de 1,0 mm, 2 couches, **annulaire r 17,4 à 21,4**, affleure la face (dessus à z 12) ; coins des LED à 0,11 mm du bord |
| LED | **16 SK6812 latérales** (celles de la carte actuelle), à 11,25° + 22,5° × i ; face émettrice à r 21,2 (centres à r 20,4), tournée vers l'extérieur ; dessus à z 14 ; pas de 8,0 mm, 4,0 mm entre boîtiers ; un 100 nF 0402 par LED côté intérieur (r 18,6) |
| Bande transparente fixe | PMMA (clair givré ou opale peu dense), **r 21,6 à 27,5, z 12,2 à 14,2**, 0,4 mm devant la face des LED, pied de 0,6 mm (r 21,6 à 22,2) collé sur la plaque ; pied à 0,4 mm du bord du carbone à 180° |
| Bague et spacer | bas remonté de **z 12,4 à 14,5** : bague raccourcie, manchon et bras raccourcis (bras de 7,85 à 5,75 mm de haut) ; le disque du haut du spacer ne change pas |
| Capot | gorge, trou de passage Ø 2 à **67,5°, r 18,6** (entre deux LED) ; l'ancienne fente de la r18 (r 27,2 à 28,9, z 3,4 à 12,5) est rebouchée. Aucun trou dans le carbone |
| Carte façade | retirer D110 à D117 et C150 à C157, ajouter **3 points (5 V, GND, `LED_D0`)** à 67,5°, r 18,6, juste sous le trou (à côté de l'ancien D115 / C155, à 61,6° et 56,3° : la référence D111 / C151 de la première version de cette étude était fausse, ces deux-là sont à l'opposé) : les fils descendent droit ; U105 et C149 restent |
| MountBase | peut être opaque ; `Anneau_LED_C` supprimé |

Jeux relevés ([`resultats_b.json`](../doc/etude_led_r20/resultats_b.json)) :

| Jeu | Valeur |
|---|---|
| Dessus des LED (z 14) sous les bras et la bague (z 14,5) | 0,5 mm |
| Dessus de la bande (z 14,2) sous la bague | 0,3 mm |
| Bande sur la face (carbone, dalle de l'écran, plaque) | 0,2 mm |
| Face des LED / coins des LED à la bande | 0,4 mm / 0,31 mm |
| Bande aux têtes de vis M4 | 3,6 mm |
| Bande à la zone active de l'écran (x 27,75) | 0,25 mm (la bande surplombe la bordure noire, comme la bague) |
| Gorge au bord du carbone (r 22,6 à 180°) | 1,0 mm |
| Paroi entre la poche du rotor et la gorge | 0,77 mm |
| Sous le trou de 67,5° (z 3 à 9) et dehors r 21,6 à 27 | libre (le MountBase a sa fenêtre à cet endroit) |

## Comparaison

| | Actuel (r18b) | Arcs dans la plaque (écartée) | **Anneau autour du rotor (proposé)** |
|---|---|---|---|
| LED qui éclairent le liseré | au plus 4 sur 8 | 10 sur 10 | **16 sur 16** |
| Angle éclairé | 2 × 60° | 2 × 76,5° | **360°** |
| Chemin optique | environ 18 mm | 3 mm | **6,3 mm (dont 0,4 mm d'air)** |
| Bouton (bague, spacer) | inchangé | inchangé | **remonte de 2,1 mm** |
| Capot | fente de 1,7 mm sur 9,1 mm, paroi de 0,6 mm | fente de 6,1 mm dans la plaque | **gorge de 1 mm + trou de 2 mm, fente r18 rebouchée** |
| MountBase | translucide | opaque | **opaque** |
| Carte façade | 8 LED + 8 condensateurs | retirés, connecteur 4 broches, second étage de niveau | **retirés, 3 points, pas de second étage** |
| Circuits / fils | 0 / 0 | 2 arcs / 4 à 6 | **1 anneau / 3** |

## Électrique

- Nets actuels : `LED_DATA_3V3` → U105 (SN74LV1T34, 5 V) → `LED_D0` → 8 LED en chaîne. Après : `LED_D0` entre dans le premier SK6812 de
  l'anneau, les 16 LED sont chaînées (sortie → entrée) sur l'anneau, la dernière sortie reste libre. VCC = 5 V IHM comme aujourd'hui.
  Rafraîchissement : 16 × 24 bits à 800 kHz, environ 0,5 ms.
- Liaison : 3 fils AWG30 d'environ 2 cm de l'anneau à la carte façade (pastilles soudées des deux côtés, ou petit connecteur 3 broches à 1 mm côté carte).
- Courant à pleine luminosité blanche, SK6812SIDE-A à 12 ou 20 mA par canal selon la version : 12 LED 0,43 / 0,72 A ; **16 LED 0,58 / 0,96 A** ;
  20 LED 0,72 / 1,2 A ; 24 LED 0,86 / 1,44 A (les 8 LED actuelles : 0,29 / 0,48 A). Limiter la luminosité au firmware (quelques dizaines de %).

## Optique

- LED annoncée à 120° : avec un demi-angle de 60°, les faisceaux de deux LED voisines (pas de 8,0 mm) se recouvrent dès 2,3 mm, et la
  paroi extérieure est à 6,3 mm : pas de points visibles attendus, même en PMMA clair givré (**estimation à valider par un essai**).
- Visible : la paroi latérale de la bande (2,0 mm de haut sur 173 mm de tour), de côté ; vu exactement de dessus, la bague la cache,
  il ne reste que le liseré de 0,5 mm (r 27,0 à 27,5). On ne peut pas aller plus loin que r 27,7 sans passer sur la zone active de l'écran.
- La lumière qui sort par le dessus de la bande passe par le jeu de 0,3 mm sous la bague : fin halo. Peindre dessus et dessous de la
  bande en blanc pour garder la lumière, ou en noir pour supprimer le halo.

## Variantes écartées

- **Deux arcs dans la plaque du capot, à la hauteur du tableau** (étude précédente : arcs de 34° à 110,5°, 5 LED par arc, fente de
  r 22,8 à 28,9) : écartée par Antoine le 9 déc., ce n'était pas l'idée. Limites : carbone à 22,5 à 22,6 mm à gauche, écran à droite.
  Figures conservées : [`plan à z = 10,5`](../doc/etude_led_r20/etude_led_plan_z10p5.png), [`coupe radiale`](../doc/etude_led_r20/etude_led_coupe_radiale.png).
- **Carte posée sur la face, sans gorge** : le bouton remonte de 3,1 mm au lieu de 2,1 ; repli si la gorge gênait la plaque.
- **Bande jusqu'à r 28,8** (ancien liseré) : recouvre 1 mm de zone active de l'écran à droite ; limite à r 27,7.
- **Garder le bouton à z 12,4** : il ne reste que 0,4 mm au-dessus de la face, la carte et les LED (2 mm) passent dans les bras.
- **Anneau flexible** (polyimide) au lieu du FR4 : possible, la queue serait intégrée ; plus cher, à garder en réserve.

## À vérifier avant de décider

1. **Aspect du bouton** : 2,1 mm de moins en bas (bague de 20,5 mm de haut au lieu de 22,6).
2. **Tenue du spacer** : prise du manchon sur le rotor 6,3 → 4,2 mm, bras de 7,85 → 5,75 mm de haut. Le disque du haut (z 18,8 à 20,25)
   et ses vis restent ; à confirmer comment le spacer est fixé au rotor et que le couple passe par les 5 bras plus courts.
3. **Bague et spacer sont des pièces SolidWorks** (`Bague_Rotative_175_TDB`, `RotorSpacer_TDB`) : les raccourcir (pattes comprises) est à faire dans les pièces.
4. **Dimensions de la LED** : la fiche donne 4,0 × 2,0 × 1,6 mm sans dire quelle cote est la hauteur ; le modèle la met à 2,0 de haut et
   1,6 de profondeur. Si la hauteur est de 1,6, la remontée tombe à 1,7 mm.
5. **Version de la LED** (12 ou 20 mA) et marge sur le 5 V IHM.
6. **Course axiale du bouton** : rien dans le dépôt n'en indique ; s'il y en a une (appui, traction), les jeux de 0,3 à 0,5 mm sous la bague sont à revoir.
7. **VEML7700** (U106 à r 32,4, 112°) : la bande est à 4,9 mm, la lumière diffusée peut fausser la mesure. Lire l'éclairement entre deux
   trames (LED éteintes quelques ms) ou rendre la bande opaque sur le secteur 100° à 125°.
8. **Fixation de la bande** : pied collé sur la plaque (surface de colle d'environ 80 mm²) ; sinon 3 ergots dans la plaque. Pas de pièce fixe plus proche que 0,4 mm du carbone à 180°.
9. **Essai** de la bande (impression résine claire poncée, ou PMMA usiné) et de la carte de 1,0 mm dans sa gorge.

## Réalisé dans SolidWorks (r20, 9 déc.)

Pièces dans `V4_Carte_facade\02_reconstruction\` (modifiées, sauvegardes `*_avant_r20`) et `V4_Carte_facade\15_anneau_led_r20\` (neuves).
Toutes dessinées dans le repère de l'assemblage (axe du bouton = Z, face du tableau à z 12).

| Pièce | Modification | Volume avant → après |
|---|---|---|
| `Capot_Facade_Octo` | ancienne fente r18 rebouchée (`Logement_anneau_LED_r18` supprimée, +763,4 mm³) ; `Gorge_carte_LED_r20` : r 17,2 à 21,6, de z 11 à 12 (−536,3 mm³) ; `Trou_fils_LED_r20` : Ø 2 à 67,5°, r 18,6, de z 8 à 12 (−6,3 mm³, traverse les 2 mm de plaque sous la gorge) | 17 080,7 → 17 301,5 mm³ |
| `Bague_Rotative_175_TDB` | `Remontee_bas_r20` : tout ce qui est sous z 14,5 est enlevé (peau, pattes de fixation des bras), bas de z 12,4 à z 14,5 | 11 358,8 → 9 853,0 mm³ |
| `RotorSpacer_TDB` | idem : manchon et 5 bras raccourcis, bas à z 14,5 ; le disque du haut (z 18,8 à 20,25) est inchangé | 2 432,7 → 2 022,1 mm³ |
| **`Carte_LED_anneau`** (neuve) | FR4 1,0 mm r 17,4 à 21,4 (z 11 à 12), trou Ø 1,6 pour les fils ; 16 LED SK6812 4,0 × 1,6 × 2,0 mm (z 12 à 14) tous les 22,5° à partir de 11,25°, face émettrice à r 21,2 ; 16 condensateurs 100 nF (0402) à r 18,6, z 12 à 12,5. 33 corps séparés (carte, LED, condensateurs), couleurs vert / blanc / brun | 694,4 mm³ |
| **`Bande_LED`** (neuve) | PMMA r 21,6 à 27,5, z 12,2 à 14,2 (1 820,2 mm³) et pied de collage r 21,6 à 22,2, z 12,0 à 12,2 (16,5 mm³) ; un seul corps, apparence opale (transparence 35 %) | 1 836,7 mm³ |

Assemblage `SmartKnob_KHEPRI_175_TDB.SLDASM` (sauvegarde `_avant_r20`) : `Anneau_LED_C-1` retiré, `Carte_LED_anneau-1` et `Bande_LED-1` posées
(transformation identité, fixes). Boîtes vérifiées dans l'assemblage : ensemble bague z 14,5 à 35 ; carte LED z 11 à 14 (r ≤ 21,4) ;
bande z 12 à 14,2 (r ≤ 27,5). `MountBase` était déjà opaque (transparence 0), rien à changer.

**Interférences** (détection SolidWorks, coïncidences non comptées) : aucune entre la carte LED, la bande, le capot, la bague, le spacer,
le rotor, `MountBase` et le bouton. La détection signale 596 interférences dans l'ensemble de l'assemblage (visserie, cartes, composants
importés) : hors du périmètre de cette modification, non analysées.

**Carte façade dans SolidWorks** : le sous-ensemble `Carte_facade_octo_r19b` garde encore ses 8 LED latérales D110 à D117 et leurs condensateurs
C150 à C157 (sans effet sur les nouvelles pièces : z −1,6 à 2) ; ils partiront avec la modification KiCad si l'étude est validée.

**Mesuré sur l'export 3D d'après la r20** (`instrument_KHEPRI_r16.glb`, [`resultats_r20_realise.json`](../doc/etude_led_r20/resultats_r20_realise.json)) :
l'ancien anneau en C a disparu, les boîtes et rayons sont ceux du tableau ci-dessus (carte r 17,4 à 21,4 et z 11 à 14 ; bande r 21,6 à 27,5 et z 12 à 14,2 ;
bague et spacer à z 14,5). Jeux, mesurés sur la surface des maillages (valeurs un peu plus faibles que les cotes à cause du facettage des cercles) :

| Jeu | Prévu | Mesuré sur l'export |
|---|---|---|
| Dessus des LED sous le spacer / sous la bague | 0,5 mm | 0,5 / 0,5 mm |
| Bande sous la bague / sous le spacer | 0,3 mm | 0,3 / 0,3 mm |
| Bande au carbone du tableau | 0,2 mm | 0,2 mm |
| Bande sur le capot (pied collé) | contact | 0 |
| Carte dans sa gorge (affleurement) | contact | 0,001 mm |
| Carte à la bande | 0,2 mm (bord de carte à bande) | 0,163 mm |
| Carte au rotor | n.c. | 1,36 mm |
| Carte à `MountBase` | n.c. | 5,54 mm |

Figures : [`coupes radiales`](../doc/etude_led_r20/r20_realise_coupes.png) (11,25° sur l'axe d'une LED, 0° sur un bras du spacer, 180° au bord du carbone) et
[`coupe à z = 13`](../doc/etude_led_r20/r20_realise_plan.png) (16 LED dans la bande).

Scripts : `outils/sw_r20.py` (b : sauvegardes et pièces vides ; m : macros ; c, pf : couleurs ; a : assemblage ; i : interférences ; v : vues),
`outils/gen_macros_r20.py` (écrit les macros VBA dans `outils/macros_r20/`). Piège rencontré : la coupe d'extrusion de SolidWorks part **vers −Z**
depuis le plan de face (le décalage de départ est le **haut** de la coupe), contrairement à l'extrusion, qui part vers +Z.

## Travail de la r20 : KiCad fait le 9 décembre 2026

- **Carte anneau** : nouveau projet [`carte_led_anneau`](../../carte_led_anneau/README.md) (16 LED, 16 condensateurs, trou et 3 pastilles de fils à 67,5°, r 18,6, FR4 de 1,0 mm) ;
  DRC 0 violation, 0 non connecté, 0 écart schéma/PCB ; ERC 0 erreur (2 avertissements `PWR_FLAG` sans effet).
- **Carte façade** : D110 à D117 et C150 à C157 retirés, pastilles de fils **J108** ajoutées (VCC, `LED_D0`, GND, en (139,788 ; 82,816)), U105 et C149 conservés ;
  ERC 0 erreur, 0 avertissement ; DRC sans violation nouvelle (95 violations contre 120 avant, toutes préexistantes ; détail dans le README de la carte façade, § J108).
- **Sens de la chaîne** : conséquence non prévue par l'étude. Le SK6812-SIDE-A, tourné vers l'extérieur, a sa sortie du côté trigonométrique : la chaîne tourne
  dans le sens trigonométrique vu du pilote, sans croisement ni via. La numérotation du firmware et de la maquette 3D est horaire : **LED `i` = pixel `15 − i`** de la chaîne
  (à faire dans `kh_ring.c`, dans l'autre conversation ; la maquette 3D ne change pas).
- **Liste de Halil** : D110 à D117 et C150 à C157 retirés, J108 (3 pastilles) ajouté, U105 et C149 conservés, nouvelle carte anneau à fabriquer (16 LED, 16 condensateurs).

## Ce qui reste

- **SolidWorks** : le sous-ensemble `Carte_facade_octo_r19b` et `doc/carte_facade.step` portent encore les 8 LED ; à réexporter depuis la carte de la r20. Trajet des 3 fils (anneau → trou du capot → J108) non contrôlé en 3D.
- **Non fait** : revue à la main dans KiCad, fichiers de fabrication (Gerber) des deux cartes.
- **À vérifier** : les 9 points de la section « À vérifier avant de décider » ci-dessus restent ouverts (tenue du spacer, dimension de la LED, VEML7700, essai de la bande).

## Reproduire

`python outils/etude_led_r20/etude_led_r20b.py` (numpy, trimesh, shapely, matplotlib) relit le GLB **d'avant la r20**, refait les coupes, les jeux
([`resultats_b.json`](../doc/etude_led_r20/resultats_b.json)) et les deux vues. L'étude précédente (arcs dans la plaque) :
`python outils/etude_led_r20/etude_led_r20.py`. Vérification du modèle construit, sur l'export d'après la r20 :
`python outils/etude_led_r20/verif_r20_realise.py [instrument_KHEPRI_r16.glb]` (sans argument, lit le GLB du dépôt, à reprendre dans l'historique au commit `4b8c5c5`) écrit `doc/etude_led_r20/resultats_r20_realise.json`
et les deux figures `r20_realise_coupes.png` et `r20_realise_plan.png` ; lancé le 9 décembre sur l'export d'après la r20 (numpy, scipy, trimesh, shapely, matplotlib).
