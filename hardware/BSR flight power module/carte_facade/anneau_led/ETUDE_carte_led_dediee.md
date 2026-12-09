# Étude r20 : carte LED dédiée, à la hauteur du tableau de bord

Statut : **étude**. Rien n'est modifié dans les cartes, le capot ni l'assemblage SolidWorks. Mesures faites sur l'export 3D de
l'instrument (assemblage r19, [`../../../models 3d/instrument/r16/`](../../../models%203d/instrument/r16/)), repère de l'assemblage :
axe du bouton à l'origine, z 0 = dessus de la carte façade, face = z 12.

Idée étudiée : sortir les 8 SK6812 latérales de la carte façade (celle du moteur) et les mettre sur un circuit à part, à la
hauteur du tableau, LED tournées vers l'extérieur en cercle autour de la bague.

## Réponse courte

**Faisable, plus simple que le guide en L de la r18b, mais pas en cercle complet** : à la hauteur du tableau il ne reste que
**deux arcs de 76,5°** (haut et bas). Le gain : 10 LED qui éclairent vraiment le liseré (aujourd'hui au plus 4 sur 8), un chemin
optique de 3 mm au lieu d'environ 18 mm, un guide plat qui affleure la face, et une carte façade qui perd 8 LED et 8 condensateurs.

## Pourquoi pas un cercle complet

| Limite | Valeur mesurée | Conséquence |
|---|---|---|
| Bague | r 27,0 au-dessus de la face (z 12,4) ; le liseré visible est à r 27,3 à 28,8 | La lumière doit sortir en dehors de la bague |
| Tableau carbone | 3 mm (z 9 à 12) ; l'axe du bouton est à **22,5 mm** du bord de l'ouverture à 180° | À gauche, tout ce qui est au-delà de r 22,5 est sous le carbone (pas de trou dans le carbone, décision du 8 déc.) |
| Écran 1,64" | x ≥ 25,3, y de −21,3 à 20,3, z 9,1 à 12, avec sa poche dans le capot | À droite, jusqu'à ±32,5° avec 1 mm de paroi autour de la poche (31° avec 0,6 mm, 34,5° avec 1,5 mm) |
| Disque de façade du capot | Ø79,6 centré sur l'instrument | Le bord extérieur de l'arc est à 1,25 mm du bord du disque à 110,5° |

Secteurs libres (r 22,8 à 28,9, sur toute la hauteur z 9 à 12, 1 mm de paroi) : **de 32,5° à 112° en haut, et le symétrique en
bas**. La r18b se limitait à 52° à 112° parce que le pied du guide, posé sur la carte façade, heurtait le SOIC-16 et un 0402 sous
l'écran ; à z 9 à 12 ce problème disparaît.

## Solution proposée

Vues : [`plan à z = 10,5`](../doc/etude_led_r20/etude_led_plan_z10p5.png) et
[`coupe radiale actuel / proposé`](../doc/etude_led_r20/etude_led_coupe_radiale.png).

| Élément | Définition |
|---|---|
| Fente dans la plaque avant du capot | r 22,8 à 28,9, de z 9 à 12 (la plaque fait justement 3 mm, du dessous du tableau à la face), deux arcs de 34° à 110,5° et leurs symétriques. Jeux relevés : 1,42 mm au carbone, 1,34 mm à la dalle de l'écran (z 11,8) et 1,68 mm à sa poche dans le capot, 1,25 mm au bord du disque, 3,96 mm aux vis ; aucune interférence à z 9,2 / 10 / 10,5 / 11 / 11,8 |
| Circuit imprimé (un par arc) | FR4 de 1,0 mm, 2 couches, r 23,0 à 27,2, dessous à z 9,0 (au niveau du dessous du tableau), 35 mm de long au rayon des LED |
| LED | SK6812 latérales (celles de la carte actuelle), **5 par arc**, centrées à r 26,4, fenêtre d'émission à r 27,2 tournée vers l'extérieur, dessus à z 12 (LED de 2,0 mm de haut sur un circuit de 1,0 mm), pas de 7,3 mm. Un 100 nF par LED côté intérieur |
| Guide | PMMA opale (ou résine / PETG blanc translucide), r 27,3 à 28,8, z 9 à 12, affleure la face, 0,1 mm devant la fenêtre des LED, 0,3 mm de jeu avec la bague : même liseré de 1,5 mm que la r18b |
| Capot | L'ancienne fente de la r18 (r 27,2 à 28,9, z 3,4 à 12,5, paroi restante de 0,6 mm) est rebouchée ; la fente neuve est dans la plaque. Le circuit s'insère par l'arrière du capot, avant la pose de la carte façade |
| Liaison | Les fils descendent dans la cavité sous la plaque (entre le MountBase, r ≤ 21,5, et la paroi, r 27,2) jusqu'à la carte façade, à r 23 à 27 où il n'y a plus de composant une fois les LED parties |

## Comparaison

| | Actuel (r18b) | Proposé |
|---|---|---|
| LED qui éclairent le liseré | au plus 4 sur 8 (LED à 67,6° et 112,6° sur la carte) | 10 sur 10 |
| Longueur éclairée (r 28) | 2 × 29 mm (arcs de 60°) | 2 × 37 mm (arcs de 76,5°) |
| Chemin optique | environ 18 mm : 3 mm dans le MountBase, pied de 5,7 mm, coude à 90°, branche de 9,5 mm | 0,1 mm d'air puis 3 mm |
| Pièce translucide | L de 1,5 mm d'épaisseur sur 11,7 mm de haut | barre de 1,5 × 3,0 mm |
| Capot | fente de 1,7 mm sur 9,1 mm de profondeur, paroi de 0,6 mm | fente de 6,1 mm sur 3 mm dans la plaque, paroi extérieure pleine (rebouchée) |
| MountBase | doit être translucide (les LED sont dans sa paroi) | peut être opaque |
| Carte façade | 8 LED + 8 condensateurs sur le cercle r 17 à 18 | cercle libre ; reste U105 et C149 (face arrière) |
| Circuits | 0 | 2 petits circuits + 4 à 6 fils |

## Électrique

- Les nets actuels : `LED_DATA_3V3` → U105 (SN74LV1T34, 5 V) → `LED_D0` → 8 LED en chaîne (`LED_D1` à `LED_D7`). VCC = 5 V IHM.
- **Deux chaînes de 5 LED, une par arc** (recommandé : pas de fil de données entre les arcs) : `LED_D0` pour l'arc du haut et
  `LED_D1` pour l'arc du bas, ce qui demande un second étage de niveau SN74LV1T34 (SOT-23-5). Variante : une seule chaîne
  et un fil de 2 cm dans la cavité entre la sortie de l'arc du haut et l'entrée de l'arc du bas.
- Liaison carte façade → circuits : VCC, GND, `LED_D0`, `LED_D1` (4 conducteurs, AWG30, connecteur 4 broches à 1 mm côté carte façade,
  pastilles soudées côté arcs ; ou une queue FPC ; à choisir).
- Courant : SK6812SIDE-A à 12 ou 20 mA par canal selon la version (fiche OPSCO) ; 10 LED font au plus 0,36 à 0,6 A à pleine
  luminosité blanche, très en dessous en usage normal (luminosité réglée par le VEML7700).

## Optique

- Fenêtre des LED 4,0 × 2,0 mm (angle annoncé de 120°), plaquée devant la face intérieure du guide : la hauteur de la
  fenêtre (2 mm) est couverte par la hauteur du guide (3 mm), sans coude.
- Le liseré visible reste de 1,5 mm de large : il faut que le guide diffuse (opale) pour que la lumière arrivée par le côté
  ressorte par le dessus. Pas de 7,3 mm à 5 LED : à valider par un essai d'impression ; **6 LED par arc (pas de 5,85 mm)** si l'on voit des points.
- Le dessus des LED (z 12) est sous la bague (surplomb de 0,4 mm) : invisible de face, un peu de lumière sort par le jeu.

## Variantes écartées

- **Cercle complet** : impossible sans détourer le carbone (22,5 mm à gauche) et sans déplacer l'écran.
- **Circuit sous la plaque (z < 9) avec un guide en L court de 3 mm** : plaque presque intacte (fente de 1,7 mm), mais le coude à 90°
  et le circuit en porte-à-faux dans la cavité ; repli possible si la fente de 6,1 mm gênait la rigidité de la plaque (rien ne
  l'indique : la plaque reste reliée au reste par les secteurs gauche et droit).
- **Halo sous la bague** (LED r 17 à 22, lumière dans le jeu de 0,4 mm) : visibilité très faible, et à gauche la lumière s'arrête à
  r 22,5 (carbone).
- **LED à émission par le dessus** (SK6812 mini, 2020) : demande au moins 3 mm de mélange sous un diffuseur, sinon points ; et ce
  n'est plus « vers l'extérieur ».

## À vérifier avant de décider

1. **Dimensions de la LED** : la fiche donne 4,0 × 2,0 × 1,6 mm sans dire quelle cote est la hauteur ; le modèle de la carte la met à
   2,0 de haut et 1,6 de profondeur. Si la hauteur est de 1,6, circuit de 1,2 mm (dessus à z 10,2, LED jusqu'à 11,8) et guide inchangé.
2. **Version de la LED** (12 ou 20 mA) et marge sur le 5 V IHM.
3. **Place du connecteur sur la carte façade** à r 23 à 27, entre 90° et 110° : le fichier PCB n'y a, face avant, que les trous H101 et
   H102 (r 29,8) ; la face arrière porte R146, C137, C138, R134, C139 et J103 vers r 23 à 30 (un connecteur face avant au-dessus d'eux
   est possible, à placer dans KiCad).
4. **Essai d'impression** du guide (homogénéité, planéité à la face), colle ou ergots pour tenir circuit et guide dans la fente.
5. **VEML7700** (U106 à r 32,4 et 112°, corps de 7 × 3 mm à z 0 à 2,2) : à environ 1 mm en plan de l'extrémité gauche de l'arc du
   haut, 7 mm plus bas ; garder la plaque pleine entre les deux (la lumière des LED ne doit pas fausser la mesure) et prévoir sa fenêtre.

## Si tu valides : travail de la r20

- KiCad : nouveau projet `carte_led` (2 arcs en panneau) ; carte façade : retirer D110 à D117 et C150 à C157, ajouter le connecteur
  de liaison et, si deux chaînes, le second niveau ; DRC et vues.
- SolidWorks : reboucher la fente r18, ouvrir la fente dans la plaque, `Carte_LED_arc` et `Guide_LED_arc`, retirer `Anneau_LED_C`,
  interférences, vues, réexport STEP / GLB.
- Liste de Halil : D110 à D117 et C150 à C157 retirés de la carte façade, connecteur LED ajouté, second étage de niveau.

## Reproduire

`python outils/etude_led_r20/etude_led_r20.py` (numpy, trimesh, shapely, matplotlib) relit le GLB, refait les coupes, les jeux
([`resultats.json`](../doc/etude_led_r20/resultats.json)) et les deux vues.
