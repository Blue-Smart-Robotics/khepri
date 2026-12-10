# Reprise du routage après r05 (pour Halil)

La révision r05 **déplace 25 composants** hors des zones de vissage de la Drive. **Le routage d'origine n'a pas été
modifié** : les pistes et les vias sont à leur place de r04, et le chevelu (ratsnest) relie les pistes aux nouvelles
positions des pastilles. Il reste **27 liaisons non connectées** à refaire.

## Repérage dans KiCad

- Couche **User.Comments**, groupe **`r05_deplacements`** : pour chaque composant déplacé, le **contour de ses anciennes
  pastilles**, une **flèche** de l'ancienne vers la nouvelle position et une étiquette (`C85 r05 : 2,0 mm`). Il suffit
  d'afficher User.Comments et de suivre les flèches. Pour tout effacer à la fin, sélectionner le groupe et le supprimer.
- Vue d'ensemble : [`doc/r05_deplacements.png`](doc/r05_deplacements.png). Les pointillés rouges marquent l'ancienne
  position, le vert la nouvelle.
- Les zones d'exclusion (rule areas « pas d'empreinte ») ajoutées en r04 sont toujours là :
  - côté F : r 4,0 mm autour de H2 à H12 (rondelle isolante M3×7×1) ;
  - côté B : r 3,25 mm (tête de vis M3).

## Règles utilisées pour les déplacements

Script : [`outils/deplacements2.py`](outils/deplacements2.py). Il prend la géométrie exportée par
[`outils/r05_export.py`](outils/r05_export.py) et cherche le plus petit déplacement, éventuellement avec une rotation de
90°, qui respecte toutes ces conditions :

- le corps du composant sort de toutes les exclusions ;
- ses pastilles ne touchent, à 0,2 mm près, aucun cuivre d'un autre net (pistes, vias, pastilles, remplissages) ;
- il ne touche aucun autre composant ;
- il reste dans la carte.

Quand c'était impossible, la recherche a relâché ces contraintes. Les cas concernés sont signalés dans le tableau :

- exclusion réduite au strict minimum : rondelle + 0,2 mm ;
- pastille posée sur une piste d'un autre net, à reprendre ;
- voisin poussé dans la même direction.

**Les remplissages d'origine n'ont pas été recalculés.** Un remplissage complet casse la connectivité des plans
importés d'Altium. Seuls trois remplissages ont été dégagés localement, autour des pastilles d'un autre net qu'ils
recouvraient : SH_C_3 et SH_C_2 sur Top Layer, VCC sur Layer Power.

## Composants déplacés (dx / dy en mm, repère KiCad)

| Réf. | Valeur | Face | Trou | dx / dy | Nets | Remarque |
|---|---|---|---|---|---|---|
| C13 | 100uF | B | H9 | -0,00 / +1,00 | DCBUS, PGND | — |
| C18 | 100uF | B | H3 | +0,00 / +1,10 | DCBUS, PGND | — |
| C21 | 4,7uF | B | H2 | -0,80 / -0,06 | AGND, AVCC | — |
| C26 | 4,7uF | B | H2 | +0,40 / +0,03 | DCBUS, PGND | — |
| C60 | 4,7uF | B | H9 | +1,77 / -1,91 / rot 90 | DCBUS, GND | — |
| FID4 | FIDUCIAL | B | H9 | +0,37 / -0,34 |  | — |
| J1 | UJ20-C-H-G-SMT-4-P16-TR | B | — | +0,00 / +2,50 | GND, NetJ1_A5, NetJ1_B5, USB1_1_N, USB1_1_P | recouvre des pistes : GND, NetJ1_A5, NetJ1_B5, USB1_1_N, USB1_1_P |
| L2 | 22u | B | H9 | -0,19 / -0,07 | 5V, NetC28_1 | exclusion minimale (rondelle/tête + 0,2) |
| C55 | 4,7uF | F | H12 | -2,15 / -0,82 | DCBUS, PGND | recouvre des pistes : CAN_L_1, DCBUS |
| C79 | 10uF | F | H9 | +12,35 / +4,30 / rot 180 | DCBUS, PGND | pose sur la languette (cote F) a l'entree du bus DC |
| C82 | 10uF | F | H12 | +0,00 / -0,40 | DCBUS, PGND | — |
| C85 | 1nF | F | H5 | +1,09 / -1,68 | NetC85_1, SH_A_2 | exclusion minimale (rondelle/tête + 0,2) |
| C87 | 1nF | F | H6 | -1,10 / +1,02 | NetC87_1, SH_C_2 | — |
| C92 | 1nF | F | H7 | +0,99 / -1,39 | NetC92_1, SH_A_3 | exclusion minimale (rondelle/tête + 0,2) |
| C94 | 1nF | F | — | +1,50 / +0,00 | NetC94_1, SH_C_3 | poussé par R71 |
| C97 | 1nF | F | H8 | -0,99 / -1,38 / rot 90 | NetC97_1, SL_C_3 | — |
| FID3 | FIDUCIAL | F | H9 | +1,05 / +0,33 |  | — |
| R60 | 3,3k | F | H3 | +0,30 / +0,02 | AUX_L_1, GND | — |
| R62 | 10K | F | H2 | +1,12 / -1,28 | M0_TEMP_1, VCC | recouvre des pistes : M0_CH_1, M0_CL_1 |
| R63 | 10R | F | H5 | +1,60 / +0,00 | DCBUS, NetC85_1 | — |
| R65 | 10R | F | H6 | -0,03 / +0,10 | DCBUS, NetC87_1 | — |
| R68 | 10R | F | H6 | +5,49 / -0,34 | NetC91_1, SH_C_2 | — |
| R69 | 10R | F | H7 | +1,60 / +0,00 | DCBUS, NetC92_1 | — |
| R71 | 10R | F | H8 | +3,20 / +0,00 | DCBUS, NetC94_1 | exclusion minimale (rondelle/tête + 0,2); recouvre des pistes : NetC94_1 |
| R74 | 10R | F | H8 | +1,30 / +0,11 | NetC97_1, SH_C_3 | — |

## Points d'attention pour le routage

- **C79** (10 µF, PGND/DCBUS) n'avait aucune place dans la rangée C76 à C79, trop serrée contre H9. Il est posé
  **sur la languette, côté F**, à cheval sur la séparation PGND/DCBUS, à l'entrée du bus DC. Il est déjà connecté par
  les zones de la languette. Les anciennes pistes de C79 restent en l'air.
- **Courts-circuits créés exprès**, à router en priorité (le DRC les liste dans `shorting_items`) :
  - C55 recouvre une piste CAN_L_1 et une piste DCBUS ;
  - R62 recouvre M0_CH_1 et M0_CL_1 ;
  - R71 recouvre sa propre ancienne piste NetC94_1 ;
  - J1 recouvre ses propres anciennes pistes USB.
- **J1 (USB-C)** est décalé de **+2,5 mm en Y**, en glissant le long du bord, pour laisser de la place au surmoulage de
  la fiche à côté de la vis H10.
  - Les pistes USB D+/D−, CC et GND sont à refaire.
  - **Les pastilles VBUS (A4/B9) et A8/B8 n'ont pas de net** dans le fichier de Halil : à vérifier dans le schéma.
- Les violations héritées de l'import Altium (isolement 0,2 mm contre zone à 0,5 mm, etc.) ne changent pas.
  - Total r04 : 1671 violations (toutes sévérités).
  - Total r05 : 1721. La différence vient des courts-circuits ci-dessus, des pistes en l'air et du masque de J1.

## Suite : routage r17 (10 décembre 2026)

Les liaisons de ce guide ont été refaites en r17 (voir le README, « Routage r17 ») : **26 des 27** connexions de r05 et les 6 de J29
sont routées ; il ne reste que **R62.1 (VCC)**, qui recouvre toujours M0_CH_1 et M0_CL_1 et demande un déplacement de R62. Les
courts-circuits de C55, de R71 et de J1 sont supprimés. Le groupe `r05_deplacements` de User.Comments est conservé.

