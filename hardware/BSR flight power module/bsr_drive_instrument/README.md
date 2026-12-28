# BSR Drive — variante instrument KHEPRI (KiCad)

> ## État r28 (28 décembre 2026) — prévaut sur tout le reste
>
> **Fichiers à fabriquer : [`../fabrication/circuits/bsr_drive_instrument/`](../fabrication/circuits/bsr_drive_instrument/LISEZMOI.md).** La r27 ne doit pas être fabriquée : les bornes du bus n'entrent pas dans leurs trous, le processeur reste en reset, les condensateurs de bus reçoivent trois fois leur courant admissible.
>
> - Carte **redessinée** : même contour, mêmes trous, bornes, `J4` et `J8` au même endroit. **6 couches**, 2,0 mm, cuivre de 70 µm partout (PCBWay, empilage n° 60).
> - Elle a un **schéma KiCad** (`bsr_drive_instrument.kicad_sch`) et ses bibliothèques (`BSR_Drive.pretty`, `BSR_Drive.kicad_sym`). Contrôle KiCad 9.0.8 et 10.0.8 : 0 erreur, 0 liaison manquante, schéma et carte identiques.
> - Courant continu calculé, par phase, sur les deux moteurs : 55 A efficaces à 25 °C d'air, 50 A à 30 °C, 40 A à 40 °C ; 61 A en montée seulement. Premiers essais à 50 A.
> - Dans l'instrument : **pâte thermique** à la place des deux grandes mousses, précharge du planeur prévue pour **1 200 µF**, `SW1` à régler avant de visser la carte.
> - `J1` et `J29` peuvent rester branchés ensemble : un aiguillage donne la priorité à `J1`.
> - **Chien de garde obligatoire**, comme avant.
> - Modèles 3D de la r28 : [circuit nu et encombrement](../fabrication/circuits/bsr_drive_instrument/3_schema/), [instrument complet](../fabrication/maquette/LISEZMOI.md).
> - Les scripts de `outils/` datent de la r02 à la r27 : pour mémoire. Les STEP et documents de ces révisions ont été retirés le 29 décembre 2026 ; ils restent dans l'historique, au commit `4b8c5c5`.

> ## État r23 à r27 (25 décembre 2026) — remplacé par la r28
>
> Le texte plus bas est l'historique ; s'il contredit cet encadré, c'est cet encadré qui est juste pour la r27.
>
> - Carte **entièrement routée** : 0 erreur de règles, 0 liaison manquante. Pas de schéma KiCad : le contrôle porte sur la liste de connexions reprise d'Altium.
> - **2,0 mm d'épaisseur, cuivre de 70 µm sur les 4 couches.** Isolements repris à 0,2 mm (0,17 au minimum) pour ce cuivre épais ; 26 vias percés dans les trous des bornes retirés.
> - Condensateurs de bus `C11` à `C18` : **EEHZC1J560P** (56 µF, 63 V, 10 × 10,2 mm). Ceux d'origine (12,5 × 13,5 mm) auraient touché la carte de contrôle.
> - Barrettes de phase redessinées en r23 : trois formes (rouge, noire, orange), 2 mm plus haut, sur entretoises à épaulement de 8,9 mm, avec un écrou M6 à collet. 1,5 mm d'air au moins entre deux phases.
> - **Bornes de phase (r23) : Würth REDCUBE 7466005R, M5, 70 A** (Ø 9, hauteur 5, 2,2 N·m au maximum), pas porté de 9,5 à **10,8 mm** : `J18` (102,2), `J17` (113,0), `J16` (123,8), `J13` (180,7), `J12` (191,5), `J11` (202,3), toutes à y = 124,6. Empreinte `KHEPRI:REDCUBE_7466005R_M5_D9`. Trou **métallisé** de 6,2 mm fini, alors que Würth recommande un trou non métallisé : la phase arrive par la face Top, il faut ce passage. À confirmer avec l'assembleur (remontée de soudure).
> - `J14` et `J19` (borniers d'origine, déjà non montés) retirés, `C94` descendu de 1,4 mm. Bus DC inchangé : 3 bornes M4 par pôle.
> - À 3 kW par moteur il passe environ 61 A efficaces pour 70 A annoncés : premiers essais à 50 A, puis monter par paliers en mesurant l'échauffement.
> - **Chien de garde obligatoire** (`enable_watchdog`, `watchdog_timeout` de chaque axe) : sur ARRÊT, la carte de contrôle s'éteint mais la Drive reste alimentée par le bus. Sans chien de garde, elle peut continuer à faire tourner les moteurs.
> - Barrettes DC : simple C à 2 plis (`Barrette_DC_Plus_r21`, `Barrette_DC_Moins_r21`), coins coupés pour garder **2 mm d'air** vers les phases, les entretoises et le condensateur `C13`. Le premier dessin passait à 0,01 mm de la barrette orange arrière. La carte de contrôle est alimentée par deux fils à cosses (W19, W20).
> - `J3` : embase JST EH 5 sur les trous 1 à 5 (bus CAN, W06). `J2` non montée : elle toucherait le dissipateur.
> - Aucun cuivre sous les têtes de vis ni sous les entretoises : une piste du bus DC passait sous `H9`.
> - Ordre de montage : celui de la [notice](../fabrication/montage/NOTICE_DE_MONTAGE.md), étapes 5 à 9, remplace ceux donnés plus bas.
> - **Ne jamais brancher en même temps** `J1` (USB) et le câble de `J29`.

Variante **KiCad 9** de la BSR Drive, modifiée pour l'instrument de vol. La carte de base
est dans le sous-module [`../bsr-drive/`](../bsr-drive/) (v3.8.1,
`hardware/bsr-drive-v3.8.1/`), qu'on **ne modifie pas** ici.

## Origine

- Routage Altium du **3 novembre 2026** (Halil), dépôt mod-drive, commit `a53723c`
  (historique du dépôt).
- Importé avec l'importeur Altium de KiCad 9.0.6 ([`outils/import_altium.py`](outils/import_altium.py)) :
  302 composants, 4 couches, 189 nets, 4 343 pistes et vias, 30 zones, **0 connexion manquante**.
- Les corps 3D Altium ne sont pas convertis : [`outils/assign_models.py`](outils/assign_models.py) pose des
  modèles de la bibliothèque KiCad (passifs, CI, condensateurs 10 × 10,5, en-têtes, XT60 approché).
  Modèles d'encombrement, pas de rendu fidèle.
- **Pas encore importé : le schéma.** KiCad 9 ne l'importe que depuis l'interface (Fichier → Importer un
  projet non-KiCad → Altium, `two_ax_PCB.PrjPcb`). Tant qu'il manque, les modifications se font sur le
  PCB seul.
- Contrôle DRC après import ([`outils/drc_import_r00.json`](outils/drc_import_r00.json)) : 822 violations
  (506 isolements, 199 ponts de vernis, 47 isolements de trous, 41 bords de carte, 15 courts-circuits
  signalés, 14 largeurs de pistes). Les règles Altium ne sont pas reprises ; à régler avant toute
  fabrication.

## Boucle de modification

Chaque révision `rNN` : modification KiCad (script dans `outils/`), puis
[`outils/boucle_step.ps1`](outils/boucle_step.ps1) `-Rev rNN` (STEP dans le repère Altium : origine au coin
bas-gauche du PCB, `--user-origin 78.2511x130.0036mm`, composants DNP exclus), puis
[`outils/sw_drive_iter.py`](outils/sw_drive_iter.py) `rNN a|b|c` sur le PC SolidWorks (import du STEP,
pose à la place de la Drive dans l'instrument avec +1,99 mm en y, car KiCad met la face du dessus à
z = épaisseur et Altium à z = 0, puis contrôle d'interférence).

| Rév. | Modification | Contrôle dans l'instrument |
|---|---|---|
| r00 | import brut | modèles 3D manquants |
| r01 | modèles 3D de la bibliothèque KiCad | en-tête J3 mal orienté |
| r28 | **Fichier actuel** : carte redessinée après l'audit de la r27, avec schéma, 6 couches. Voir l'encadré du haut. | 265 pièces placées par calcul, 0 interférence ; pas encore d'essai dans SolidWorks |
| r17 | r16 + **routage refait** après r05, r07 et r16 (pistes et vias seulement, aucun composant déplacé) : J1 USB-C, J29 (USB1_1_P / N, GND), C55, C60, C85, C87, C91 (R68), C92, C94, C97, R63, R69, R71 ; restes de J9 retirés. Modèle géométrique du PCB entier : **33 → 1 connexion manquante** (R62.1), 24 courts-circuits en moins, 0 défaut d'isolement nouveau hors remplissages. **Pas de DRC KiCad** (PC hors ligne). Liste des modifications [`outils/routage_r17_modifs.json`](outils/routage_r17_modifs.json). | voir « Routage r17 » |
| r16 | r07 + **J29**, JST GH 4 vertical face B en (100,9 ; 101,0) : USB du F405 (USB1_1_P / N, côté prise de J1) vers J30 de la carte de contrôle, pour l'USB de façade. Zones non remplies. DRC : 6 non connectés de plus (pastilles de J29, à router), sérigraphie. Script [`outils/drive_usb_r16.py`](outils/drive_usb_r16.py). | voir « Pile r16 » |
| r07 | **Pile tournée de 180° (base du fichier actuel)** : repart de r05. J9 (XT60 2+4) retirée avec ses 11 segments de pistes (CAN et GND vers les broches 1 à 3) ; **pas de J30** (la r06 est abandonnée). Le **CAN monte par J3** (barrette mâle 1 × 20 existante, broches 1 à 5 : VCC non repris, GND, CAN_H, CAN_L, GND) ; **la puissance de la carte de contrôle et de la PMP monte par l'épine du bus DC** (coudes en cuivre vissés, voir « Pile r07 »). DRC par rapport à r05 : aucun nouveau court-circuit, mêmes 27 non connectés ; seuls ajouts : 2 pistes et 1 via GND orphelins de l'ancienne J9 (à supprimer ou garder pour le plan). STEP `bsr_drive_instrument_r07.step` (historique) (origine utilisateur 78,2511 × 130,0036 mm comme les précédents). Scripts [`outils/r07_pile.py`](outils/r07_pile.py), [`outils/pile_r07.ps1`](outils/pile_r07.ps1). | voir « Pile r07 » |
| r06 | *(abandonnée au profit de r07)* **Liaison de pile sans XT60** : J9 (XT60 2+4) retirée ; **J30, barrette mâle 2 × 10 au pas de 2,54** au même endroit (face B, X 80,7 / 83,2, Y 103,5 → 126,4) : 8 broches PGND (côté USB-C), 8 DCBUS, une rangée CAN_L / CAN_H, une rangée GND. Puissance et CAN de la carte de contrôle passent par là ; la Drive est alimentée par les barrettes du bus DC. Pistes CAN de l'ancienne J9 supprimées : **CAN_H / CAN_L à router jusqu'à J30**. DRC : pas de nouveau court-circuit, 31 non connectés (27 de r05 + CAN). [`outils/r06_pile.py`](outils/r06_pile.py), [`outils/r06_pile_fill.py`](outils/r06_pile_fill.py). | voir « Pile r06 » |
| r05 | **25 composants déplacés hors des zones de vissage** (rondelles côté F, têtes de vis côté B), dont J1 USB-C (+2,5 mm le long du bord) et C79 (posé sur la languette). **Routage d'origine conservé**, repères sur User.Comments, liste dans `REPRISE_ROUTAGE_r05.md` (historique). **Bus DC : languette de 16 mm, 6 bornes CMS REDCUBE 746600430 (M4, 50 A), 3 par polarité en triangle** (150 A par polarité), pastille Ø8 avec trou métallisé Ø4,5 au centre, 111 vias de couture. DRC : 27 non connectés (à router), courts-circuits volontaires listés. Scripts [`outils/r05.py`](outils/r05.py), [`outils/deplacements2.py`](outils/deplacements2.py). | voir « État r05 » |
| r04 | **Languette bus DC de 14 mm** au bout opposé au XT90 (Edge.Cuts prolongé, carte X 78,25 → 232,78), zones PGND / DCBUS sur F, B et couches internes ; **4 bornes REDCUBE WP-SMBU 7466005** (M5, Ø9, h 5, 70 A) côté pile : JDC1-JDC2 PGND, JDC3-JDC4 DCBUS (2 × 70 A par polarité). **20 zones keep-out** (pas de composant) autour des trous H2-H12 : Ø8 côté F (rondelle Ø7), Ø6,5 côté B (tête de vis). DRC : 808 violations (héritées), 0 non connecté. Script [`outils/r04c.py`](outils/r04c.py), analyse [`outils/analyse_r04.py`](outils/analyse_r04.py). | voir « État r04 » |
| r03 | **Bornes de phase J11-J13, J16-J18 → Würth REDCUBE WP-SMBU 746600430** (M4, Ø7, h 3, 50 A), sur B.Cu (côté pile), décalées de 1 mm vers l'intérieur (y Altium 5,5) ; pastille Ø8 à trou métallisé Ø4,5 (empreinte provisoire, à caler sur le dessin Würth). DRC : 0 non connecté, aucune violation sur les nouvelles bornes. Placement SolidWorks : face F (MOSFET) à y −0,5 sur rondelles isolantes M3×7×1. | voir « État r03 » |
| r02 | **J14, J19, J23 (borniers à vis 7,62 mm, côté MOSFET, au bord) en DNP** : ils tomberaient contre le dissipateur ; phases et DC passent par les pastilles à cosse M3. Orientation du modèle de J3 corrigée. | voir ci-dessous |

### Routage r17 : reprise du routage après r05, r07 et r16 (10 décembre 2026)

Le routage était resté celui de r04 alors que r05 avait déplacé 25 composants, r07 retiré J9 et r16 ajouté J29. Cette révision
refait **les pistes et les vias seulement** : le reste du fichier est identique octet pour octet (62 blocs de pistes/vias
retirés, 106 pistes et 5 vias ajoutés). Aucun composant ne bouge, les zones ne sont pas recalculées.

| Zone | Ce qui a été refait |
|---|---|
| Liaisons simples | C94, C92, C87, C85, C97 : leurs anciennes pistes retirées, liaison de pastille à pastille ; R63.1, R69.1, R71.1 (DCBUS) et C87.2 (SH_C_2) reliées au bus voisin. |
| **J1 (USB-C, décalée de 2,5 mm)** | Face B, **sans via** : GND (B12/A1, A12/B1, blindage), lignes CC (A5 et B5) vers R84 et R85, D+ / D− par deux boucles de 1 mm de part et d'autre de la fiche (D+ est à l'ouest de la fiche, D− à l'est, alors que U7 / L1 les attendent dans l'autre ordre : les deux pistes se croisent), puis jonction avec les anciennes pistes côté U7. |
| **J29 (JST GH 4)** | **D+ (broche 2)** : B.Cu, avec **un saut de 4 mm sur In2.Cu** (piste de 0,2 mm, vias en (96,0 ; 95,3) et (95,4 ; 91,45)) pour croiser D− ; **D− (broche 3)** : B.Cu jusqu'à (91,05 ; 92,60) ; **GND** : broche 4 vers C56.1, broche 1 par-dessous les pastilles, pattes de fixation MP1 (via GND en (95,2 ; 100,0)) et MP2. **Le via de M1_TEMP_1 est déplacé de 0,2 mm** (de (100,75 ; 95,80) à (100,55 ; 95,70)) pour élargir à 1,1 mm le passage entre ce via et C56.1. |
| C55 | Le bus DC contourne C55 par l'ouest (piste F.Cu de 0,5 mm en x = 86,45) au lieu de passer sous sa pastille PGND ; PGND relié par une liaison de 1,7 mm vers la piste existante. |
| R68 / C91 | Piste F.Cu de 0,5 mm de (170,05 ; 121,90) à (175,54 ; 120,96). Elle traverse le remplissage SH_C_2 d'Altium (isolement 0,14 mm contre le remplissage, qui est de toute façon à recalculer). |
| C60 | Via DCBUS en (218,0 ; 96,3), piste B.Cu de 0,5 mm vers C60.2, piste F.Cu vers le via DCBUS voisin en (214,85 ; 104,1). |
| Restes de J9 | Les deux diagonales CAN_H_1 / CAN_L_1 sans pastille (de (86,45 ; 90,08) vers (95,08 ; 81,46) et de (86,86 ; 95,30) vers (93,55 ; 88,60)) sont retirées : le CAN reste connecté (vérifié). Le via GND orphelin en (81,05 ; 100,80) est **gardé** (couture des plans). |

**Contrôle.** Fait : modèle géométrique du PCB entier (cuivre, vias, pastilles, clearance 0,2 mm, remplissages à 0,5 mm), relu
sur le fichier réécrit : 33 → **1** connexion manquante, 24 courts-circuits en moins (C55, J1, R71…), **aucune nouvelle violation
d'isolement hors remplissages**. **Pas fait** : DRC KiCad ni ERC (le PC SolidWorks/KiCad était hors ligne), aucun contrôle 3D, aucun
contrôle électrique du saut D+ sur In2.Cu. Compter environ 17 violations de plus « piste / via contre remplissage » : les remplissages
sont ceux d'Altium et ne sont pas recalculés ; elles disparaissent au prochain remplissage (B) dans KiCad.

**Reste à décider : R62.** Ses pastilles sont posées sur les pistes M0_CH_1 (y = 97,50) et M0_CL_1 (y = 97,91), serrées entre les
pistes M0_BL_1 (y = 96,82) et M0_TEMP_1 (y = 98,31) au pas de 0,4 mm : pas de place pour un détour ni pour des vias de saut.
R62.1 (VCC) reste donc non connectée et R62 court-circuite CH / CL. Il faut **déplacer R62** (ou refaire le faisceau M0_xx) ; ce n'est pas
un choix de routage.

### Pile r16 : USB de données par la prise de façade (6 décembre 2026, nuit)

Un PC branché sur la prise USB-C de façade atteint les cinq microcontrôleurs de l'instrument : ESP32-S3 de l'écran 1,64"
et STM32G431 du bouton (carte façade), ESP32-S3 de l'écran rond, ESP32 de la carte de contrôle (par son CP2102N) et
STM32F405 de cette carte. Chaîne : prise → ESD → **isolateur USB** (la masse de la prise reste celle de la PMP) → **hub
4 ports** sur la façade → port 4 par J101 / J20 → **second hub** sur la carte de contrôle → port 1 par **J30 → J29** ici.
Principe, composants, programmation de chaque cible : [`../carte_facade/README.md`](../carte_facade/README.md),
§ « USB de données par la prise de façade » ([`schéma de principe`](../carte_facade/doc/usb_r16_architecture.png)).

| Carte | Modification r16 (placée, **à router**) | Contrôles |
|---|---|---|
| Façade | feuille 9 `usb.kicad_sch` (U201 ISOUSB111 / ADuM3160, U202 TPS7A1633, U203 CH334R, U204 USBLC6-2P6, Y201) et feuille 10 `commandes.kicad_sch` ; J101 GH 12 → GH 14, J102 PH 4 → PH 6, J106 3 × 2 → 2 × 2 ; îlot GND_USB | ERC 0 / 0 ; DRC sans nouvelle violation d'isolement ni de courtyard |
| Carte de contrôle | J20 GH 12 → GH 14 ; hub U45 CH334R ; ponts JP2 à JP4 (CP2102N sur le hub ou sur J14) ; reset auto Q20 ; **J30** GH 4 à entrée latérale ; schéma remis en parité avec le PCB (0 écart, J3C → J31) | DRC sans nouvelle violation d'isolement ; ERC 0 erreur |
| Écran rond | TP5 / TP6 (USB_P / USB_N) à côté de J2 | ERC 0 ; DRC : sérigraphie seulement |
| PMP | R17 / R19 non montés (D+ / D− ne viennent plus sur la PMP), faisceau à 4 fils | — |
| BSR Drive | **J29** GH 4 (ci-dessous) | voir ci-dessous |

**J29** (JST GH 4 vertical CMS, `BM04B-GHS-TBT`, face B = côté carte de contrôle, en **(100,9 ; 101,0)**, hors des
zones d'exclusion des têtes de vis H12), script [`outils/drive_usb_r16.py`](outils/drive_usb_r16.py) :

| J29 | Position | Net |
|---|---|---|
| 1 | (99,03 ; 99,05) | GND |
| 2 | (100,28 ; 99,05) | USB1_1_P (D+) |
| 3 | (101,53 ; 99,05) | USB1_1_N (D−) |
| 4 | (102,78 ; 99,05) | GND |
| ergots | (97,17 / 104,62 ; 102,4) | GND |

- J29 est sur les nets côté prise de J1 (avant l'ESD U7 et la self de mode commun L1) : il profite des mêmes protections
  que J1. **À router** : deux pistes d'environ 15 mm vers J1 / U7, et les GND de J29 vers le plan (vias). **Ne pas
  brancher J1 et le câble de J29 en même temps.**
- Câble **GH 4 1:1** vers **J30 de la carte de contrôle** (face B, entrée latérale, en (128,5 ; 54,10) dans le repère de
  la carte de contrôle, ouverture tournée vers J29). Correspondance de repère actuelle (depuis r08) : x_carte = 38,9714 +
  y_drive ; y_carte = x_drive − 46,8011 : J29 se projette en (139,97 ; 54,10), broches à la même hauteur que celles de
  J30. Les deux faces B se regardent à 14 mm (Drive y 1,4, carte de contrôle y 15,4) : la fiche verticale de J29 monte
  d'environ 7 mm (plan JST), le câble se couche et entre à plat dans J30, ≈ 2 mm sous la carte de contrôle. Montage :
  câble sur J29, puis sur J30 (carte de contrôle en main), poser la carte de contrôle. (r16b avait calé J30 sur la
  correspondance de r07, périmée : 16,45 mm à côté ; corrigé en r16c.)
- **Zones non remplies** par le script : un remplissage par pcbnew change les remplissages issus d'Altium (essai : 1 719
  → 1 210 violations, 27 → 46 non connectés). Les remplissages d'origine sont gardés ; remplir dans KiCad au routage.
- DRC ([`outils/drc_drive_r16.json`](outils/drc_drive_r16.json) contre
  [`outils/drc_drive_avant_r16.json`](outils/drc_drive_avant_r16.json)) : 1 723 violations (1 719 avant) = 3 de
  sérigraphie (J29, repère de C56) et un isolement de zone de plus, signalé autrement (le fichier ne diffère que par
  J29 et aucune violation ne touche le cuivre de J29) ; 33 non connectés (27 avant) = les 6 pastilles de J29.
- Firmware de la Drive (ODrive) : `odrivetool` par l'USB natif du F405, mises à jour par `odrivetool dfu`.
- **SolidWorks (r16)** : cartes façade, contrôle et Drive remplacées par leurs STEP r16 (mêmes transformations que
  r14 / r12 / r07), câble GH 4 modélisé en encombrement (`Cable_GH4_USB_Drive`, dans le repère de la carte de contrôle :
  fiches hors des embases, nappe de 4 fils de 3,6 × 1 mm en L, fiche de J29 prise à 7,3 mm de haut). Chaîne
  [`outils/r16_tout.ps1`](outils/r16_tout.ps1) → [`outils/sw_usb_r16.py`](outils/sw_usb_r16.py) (a, d, m, b, v) →
  [`outils/sw_interf_r16.py`](outils/sw_interf_r16.py). Interférences
  ([`outils/interferences_r16_coudees.txt`](outils/interferences_r16_coudees.txt),
  [`outils/interferences_r16_droites.txt`](outils/interferences_r16_droites.txt)) : 90 paires dans chaque configuration =
  les 86 de r15b + 4 contacts du câble avec ses deux embases ; **rien d'autre ne touche le câble, J29 ou J30**.
  STEP : `bsr_drive_instrument_r16.step` (historique),
  [`step/Cable_GH4_USB_Drive.step`](step/Cable_GH4_USB_Drive.step) ; vues
  [`V5q_cable_J30_J29_iso.png`](../carte_facade/doc/mecanique_V5/V5q_cable_J30_J29_iso.png) (carte de contrôle masquée :
  face B de la Drive, J29, sa fiche et la nappe ; le bloc du haut, à droite, est la fiche de J30),
  [`V5q_cable_J30_J29_cote.png`](../carte_facade/doc/mecanique_V5/V5q_cable_J30_J29_cote.png) (les deux cartes de profil),
  [`V5q_pile_r16_iso.png`](../carte_facade/doc/mecanique_V5/V5q_pile_r16_iso.png).
  Hauteur accouplée de la fiche de J29 : 7,3 mm pris sur le plan JST, pas retrouvé dans le catalogue eGH (qui ne donne que
  les empreintes) ; ce n'est pas bloquant : la nappe reste à 1,6 mm sous la carte de contrôle et le dessus de la fiche
  à 6,7 mm, il faudrait une fiche de plus de 11 mm pour toucher la carte. À mesurer sur une fiche GHR-04V-S montée.

### Pile r15 / r15b : nappe de la dalle 1,64" jusqu'à la carte façade (6 décembre 2026)

La carte 1,64" est fusionnée dans la carte façade depuis la v0.1 (ESP32-S3, 3,3 V, programmation, connecteur de nappe
J9) et la carte du module Waveshare a disparu de la maquette en V4. Restait la nappe : dans la maquette, elle était
encore repliée comme sur le module Waveshare, sa fiche 8,35 mm au-dessus de J9.

- **r15b (retenu)**, d'après la vraie dalle examinée par Antoine : la partie de la nappe qui porte les composants reste
  **collée au dos de la dalle** ; seule la **queue d'environ 32 mm** (raidisseur et fiche A4S) part **en Z** jusqu'à
  **J9, qui ne bouge pas** (même place que sur le module 1,64" seul, où le Z est très serré). Pièce `Nappe_Dalle_164`
  (queue en Z, [`../carte_facade/outils/nappe_164_r15b.py`](../carte_facade/outils/nappe_164_r15b.py)) ; dalle : seule
  la queue d'origine est retirée. Détail : [`../carte_facade/README.md`](../carte_facade/README.md)
  (§ « Nappe de la dalle 1,64" »), [`../carte_facade/doc/coupe_nappe_164.png`](../carte_facade/doc/coupe_nappe_164.png).
- r15 (abandonné) dépliait toute la nappe sous l'écran avec une cale mousse et une fente dans le capot : la fonction de
  la dalle et la fente du capot sont **supprimées** en r15b (le capot revient à son état r14).
- **Carte façade** : zone de la queue tracée en F.Fab ; DRC inchangé (105 / 61).
- **Interférences** ([`outils/sw_interf_r15b.py`](outils/sw_interf_r15b.py)) : 86 paires dans chaque configuration =
  les 85 de r14 + 1 contact de 0,027 mm³ entre la dalle et la queue, à l'endroit où la queue quitte la partie collée
  (c'est la même nappe). Rien ne touche la carte, le capot, les inverseurs ou le faisceau USB-C.

Vues : [`V5p_nappe_164_profil.png`](../carte_facade/doc/mecanique_V5/V5p_nappe_164_profil.png),
[`V5p_nappe_164_iso.png`](../carte_facade/doc/mecanique_V5/V5p_nappe_164_iso.png),
[`V5p_nappe_164_arriere.png`](../carte_facade/doc/mecanique_V5/V5p_nappe_164_arriere.png),
[`V5p_nappe_164_capot_profil.png`](../carte_facade/doc/mecanique_V5/V5p_nappe_164_capot_profil.png).
Chaîne : [`outils/r15b_tout.ps1`](outils/r15b_tout.ps1), [`outils/sw_nappe_r15b.py`](outils/sw_nappe_r15b.py).

### Pile r14 : commandes physiques en façade (5 décembre 2026, soir)

Demande : inverseurs à levier verrouillé (« pull-to-unlock », il faut tirer le levier pour le basculer), fonctions
critiques sous capot à relever (rouge pour les coupures majeures, jaune zébré noir pour les actions lourdes), au minimum
a) marche / arrêt de l'instrument, b) VOL / SOL, c) coupure de la propulsion sous capot rouge. Implantation choisie par
Antoine : MARCHE / ARRÊT et VOL / SOL en bas à droite, coupure en haut un peu à droite, USB-C en bas décalée, de la place
pour les doigts autour de l'écran ; seuls le canon et le levier sortent de la face (dans le disque de 79,6), le corps et
l'écrou peuvent rester sous le capot, hors du disque mais dans le carré.

- **Inverseurs** : C&K série 7000, **7101** (unipolaire, 2 positions verrouillées), **levier verrouillable K12**, bornes
  PC verticales **AV2**. SW101 MARCHE / ARRÊT (24,9 ; −30,4), SW102 VOL / SOL (35,65 ; −30,4), SW103 COUPURE PROPULSION
  (29,63 ; 32). Encombrement estimé (corps 6,9 × 13 × 8,9, canon 1/4-40 de 7,1 mm, levier de 18,6 mm incliné de 18°) :
  **à caler sur le plan C&K**. Détail, brochage et logique :
  [`../carte_facade/README.md`](../carte_facade/README.md) (§ SW101 à SW103).
- **Coupure propulsion** : ne coupe pas la Drive ; l'ESP32 de la carte de contrôle envoie une trame CAN au BMS et au MPPT,
  l'instrument reste alimenté (secours) pour surveiller. **MARCHE / ARRÊT** coupe tout l'instrument (bus et secours).
- **Façade** ([`../carte_facade/outils/facade_inter_r14.py`](../carte_facade/outils/facade_inter_r14.py), `_r14b`, `_r14c`) :
  SW101 à SW103, **J107** (GH 6 vertical, arrière) vers J29 de la carte de contrôle ; USB-C **J105 en (13 ; −34,8)**, D118
  à côté, pastilles **J106 au-dessus de SW102** ; **J101 décalé de 5 mm vers la gauche** ; **U102 (TMC6300) et 7
  condensateurs** déplacés sous l'écran 1,64". DRC : aucune nouvelle violation d'isolement, de courtyard ou de trou ;
  105 violations / 61 non connectés (avant : 82 / 21), le reste étant des pistes en l'air et des liaisons à refaire.
- **Carte de contrôle** ([`../carte_controle/outils_pile/ctrl_r14_a.py`](../carte_controle/outils_pile/ctrl_r14_a.py)) :
  **J29** (GH 6 vertical) en (161,5 ; 64) : GND, SW_SEC (en parallèle de J23), SW_VOL, SW_SOL, SW_PROP_MARCHE,
  SW_PROP_COUPE ; **U42 IO0_4 à IO0_7** lisent les quatre derniers. DRC : aucune violation nouvelle, 5 non connectés de
  plus. Au schéma : J29, et l'EN de U2 piloté par SW_SEC.
- **Capot** (repris depuis son état d'avant r13, [`../carte_facade/outils/inverseurs_r14.py`](../carte_facade/outils/inverseurs_r14.py)) :
  prise USB-C à sa nouvelle place (bossage, lèvre de 0,7 mm percée 10 × 4, logement du surmoulage, logement du corps hors
  allègement) ; logements des corps des inverseurs (z 3,4 → 9, jeu 0,2) et trous des canons Ø6,6 dans les 3 mm de
  plateau restants (hors du disque, les logements de SW102 et SW103 traversent la semelle de 1,8 mm du capot, derrière
  le tableau) ; **vis de tôle du dessus (avant) déplacée de x 33 à x 38** (ancien logement d'insert rebouché).
  Pas d'écrou caché (il laisserait moins de 1 mm de plateau) : le dessus du corps arrive à 0,1 mm sous le plateau,
  l'écrou avant (fourni avec l'inverseur) le serre contre le plateau ; il est facultatif, sauf sur SW103 (capot rouge).
- **Plaque de fond** (reprise depuis son état d'avant r13) : ouverture de J101 décalée de 5 mm (arrêtée avant le plot de
  H102) et prolongée jusqu'à la fiche de J107 ; fentes sous les bornes des inverseurs ; passage des fils de J106 (6,3 ×
  8,8).
- **Tôle du haut** : trou fraisé de la vis avant du dessus déplacé de x 33 à x 38 (vis et insert déplacés dans
  l'assemblage) ; les vis du cadre du ventilateur et du fond restent à x 33. Développés DXF et STEP des deux tôles refaits
  ([`../carte_facade/doc/archives/toles/`](../carte_facade/doc/archives/toles/)) : ceux du dépôt dataient du 2 décembre, ils rattrapent
  aussi les trois trous des vis du dissipateur déplacés depuis.
- **Capot rouge** `Capot_Rouge_SW103` (encombrement ; **remplacé en r21** par une embase, un couvercle et un axe, charnière à droite, voir [`../fabrication/`](../fabrication/README.md)) : embase serrée sur le canon de SW103 par l'écrou avant, charnière en
  haut, capot fermé de 12,6 × 15 × 24 ; il ne se ferme que levier en bas (MARCHE) et l'y ramène. Son coin haut droit
  dépasse d'environ 3 mm le disque de 79,6 : il se monte une fois l'instrument dans le tableau. Pièce à dessiner pour de
  bon (impression) ou à acheter (capot pour canon 1/4-40).
- **Faisceau USB-C** régénéré : sortie à la nouvelle place de J106, descente derrière la plaque jusqu'à y −29,7, puis même
  trajet qu'en r13.
- **Assemblage** : la carte façade est remplacée par le STEP KiCad r14 (`Carte_facade_octo_r14`, inverseurs et prise
  USB-C compris, la prise GCT posée à part en r13 est retirée) ; capot rouge posé sur SW103.
- **Interférences** ([`outils/sw_interf_r14.py`](outils/sw_interf_r14.py)) : 85 paires dans chaque configuration, **liste
  identique à r13** ; rien sur les inverseurs, le capot rouge, le capot et la plaque repris, la carte façade r14 ou le
  faisceau (un premier passage trouvait 4 contacts de volume nul entre le faisceau et les coins du passage de la plaque :
  faisceau rétréci de 0,2 mm).

Vues : [`V5n_facade_inverseurs.png`](../carte_facade/doc/mecanique_V5/V5n_facade_inverseurs.png),
[`V5n_facade_inverseurs_iso.png`](../carte_facade/doc/mecanique_V5/V5n_facade_inverseurs_iso.png),
[`V5n_inverseurs_sous_capot_iso.png`](../carte_facade/doc/mecanique_V5/V5n_inverseurs_sous_capot_iso.png),
[`V5n_capot_avant.png`](../carte_facade/doc/mecanique_V5/V5n_capot_avant.png),
[`V5n_carte_facade_avant.png`](../carte_facade/doc/mecanique_V5/V5n_carte_facade_avant.png),
[`V5n_carte_facade_arriere.png`](../carte_facade/doc/mecanique_V5/V5n_carte_facade_arriere.png),
[`V5n_plaque_fond_arriere.png`](../carte_facade/doc/mecanique_V5/V5n_plaque_fond_arriere.png),
[`V5n_faisceau_arriere.png`](../carte_facade/doc/mecanique_V5/V5n_faisceau_arriere.png),
[`V5n_tole_dessus_vis_avant.png`](../carte_facade/doc/mecanique_V5/V5n_tole_dessus_vis_avant.png).
Chaîne : [`outils/r14_tout.ps1`](outils/r14_tout.ps1), [`outils/sw_inter_r14.py`](outils/sw_inter_r14.py) (m pièces et
reprises, f carte façade, r assemblage, v et w vues).

**Ouvert** : plan C&K (corps, canon, levier, sens levier / borne) ; capot rouge définitif ; bout du levier de SW102 en bas
à 2 mm hors du disque en projection (introduire l'instrument levier en haut) ; logiciel (lecture PCA9555, trame CAN de
coupure) ; la coupure dépend du logiciel alors que CS 22.1353 / annexe A § 5 recommandent une coupure directe (option :
7201 bipolaire, second contact sur une ligne câblée vers le BMS).

### Pile r13 : USB-C de la PMP en façade (5 décembre 2026)

L'USB-C J1 de la PMP n'est plus atteignable une fois l'instrument fermé : **prise USB-C sur la carte façade** (J105, GCT
USB4725 verticale IP67, 240 W) et **faisceau de 6 fils** jusqu'à la PMP (2 × AWG20 VBUS / GND pour 5 A sous 48 V,
4 × AWG26 CC1, CC2, D+, D-), avec un **Nano-Fit 2 × 3** fil à fil pour séparer la façade. Détail, choix et trajet :
[`../carte_facade/usb_c/README.md`](../carte_facade/usb_c/README.md).

- **Façade** ([`../carte_facade/outils/facade_usbc_r13.py`](../carte_facade/outils/facade_usbc_r13.py), `facade_usbc_r13b.py`) :
  J105 en (166,67 ; 127) côté avant, **empreinte provisoire sans pastilles** (plan GCT incomplet) ; TVS D118 (SOD-123F) en
  (167 ; 120,5) ; pastilles J106 (trous 1,2 pour VBUS / GND, 0,8 pour les signaux) entre J105, D103 et les pistes RXD / TXD
  de J3 ; masse **GND_USB** séparée de la GND façade (pas de boucle par J101). Une via GND de couture retirée.
  DRC : 82 violations comme avant, 2 non connectés de plus (D118 ↔ J106, à router avec l'empreinte GCT).
- **PMP** ([`../carte_pmp/outils/pmp_r13_a.py`](../carte_pmp/outils/pmp_r13_a.py)) : pastilles **J10** au coin avant droit,
  dans la bande avant libre (Y 17 → 24) ; **J1 non monté** (DNP, hors BOM). DRC : une `lib_footprint_issues` de plus (J10,
  bibliothèque KHEPRI absente comme pour les autres), 5 non connectés de plus (J10 → C3-C5 / L1, U2, R17 / R19, à router).
- **Capot** repris : bossage sous le plateau autour de la prise, lèvre de 0,7 mm percée 10 × 4 (le joint IP67 de la prise
  appuie dessous), logement de 12,8 × 7 pour le surmoulage de la fiche. **Plaque de fond** : passage des fils 10,6 × 5,7.
- **Trajet** : derrière la plaque de fond, entre les bossages de vis du pan bas droit et du flanc droit, plongée dans le
  haut du coin bas droit (entre le crochet du cadre et la vis du flanc), remontée du flanc droit dans la fente de 11 mm
  entre ventilateur et dissipateur (Nano-Fit en y −1 → 22, accessible tôle du haut retirée), puis sous le coin avant
  droit de la PMP jusqu'à J10.
- **Interférences** ([`outils/sw_interf_r13.py`](outils/sw_interf_r13.py)) : 85 paires dans chaque configuration, **liste
  identique à r12** ; rien sur la prise, le capot, la plaque, le Nano-Fit ou le faisceau.

Vues : [`V5m_prise_usbc_facade.png`](../carte_facade/doc/mecanique_V5/V5m_prise_usbc_facade.png),
[`V5m_prise_usbc_sous_capot_iso.png`](../carte_facade/doc/mecanique_V5/V5m_prise_usbc_sous_capot_iso.png),
[`V5m_faisceau_iso_sans_toles.png`](../carte_facade/doc/mecanique_V5/V5m_faisceau_iso_sans_toles.png),
[`V5m_faisceau_droite_sans_toles.png`](../carte_facade/doc/mecanique_V5/V5m_faisceau_droite_sans_toles.png),
[`V5m_faisceau_dessus_sans_toles.png`](../carte_facade/doc/mecanique_V5/V5m_faisceau_dessus_sans_toles.png),
[`V5m_faisceau_coin_arriere_facade.png`](../carte_facade/doc/mecanique_V5/V5m_faisceau_coin_arriere_facade.png) (vue de
l'arrière, le faisceau longe le flanc droit, à gauche sur l'image).
Chaîne : [`outils/r13_tout.ps1`](outils/r13_tout.ps1), [`outils/sw_usbc_r13.py`](outils/sw_usbc_r13.py) (m pièces et
reprises — les reprises du capot et de la plaque ne s'exécutent qu'une fois —, r assemblage, v vues).

### Pile r12 : pneumatique — traversées du fond, cloches des MS5611, modèle 3D du HSC (4 décembre 2026, nuit)

**Diamètres.** Dehors, les lignes du planeur sont en tuyau d'instrument de **5 mm intérieur** (PVC 5 × 8 Winter 9001,
silicone 5 × 8 ; les raccords du commerce sont en 3/16" ou 5 mm). Dedans, tout est en **silicone 1/16" (1,6 × 3,2 mm)** :
Honeywell conseille 1,68 mm intérieur pour ses embouts radiaux Ø1,93 (note TN 008283), et toutes les cannelures
intérieures (traversées, cloches) sont au même Ø1,93 que celles du HSC. Pièces : [`../carte_facade/outils/pneumatique_r12.py`](../carte_facade/outils/pneumatique_r12.py).

**Trois traversées de cloison** au lieu des deux raccords M5 sans embout intérieur (`Raccord_Pression_M5`, retirés, trous
des côtés rebouchés) : **Pt (x 3), TE (x 13), Ps (x 23)**, en haut du fond (y 36), au-dessus des embases DC ; vu de l'arrière, de gauche à droite : Ps, TE, Pt. Laiton
décolleté : embout Ø5,6 / Ø4,6 à deux crans sur 10 mm dehors, collerette six pans 7 sur plats, joint plat nitrile
Ø7,4 × Ø4,2 × 0,8, filetage M4 à travers le fond (perçage Ø4,3, 6,1 mm), écrou M4 mince (DIN 439) dedans, épaulement,
embout Ø1,93 dedans ; perçage Ø2,5 puis Ø0,8. Les six pans et les écrous (7 mm de haut) tiennent entre les embases DC
(y 32) et la tôle du haut (y 40).

**Cloches des MS5611** (`Cloche_MS5611_Statique`, `Cloche_MS5611_TE`), à imprimer en résine (SLA) et à **coller au
Sikaflex** sur le vernis, dans les zones `CAPOT_STATIQUE` / `CAPOT_TE` (11 × 12, sans vias) : pied de collage
8,6 × 10,9 × 0,6 avec **gorge à colle** 0,6 × 0,4 sous le pied (0,5 mm de portée côté chambre pour que la colle
n'atteigne pas le capteur), logement 3,7 × 5,7 × 1,3 (capteur 3 × 5 × 1,0 maxi), toit 0,6, bossage d'embouts à
l'avant. Embouts Ø1,93 vers le bord avant de la carte (axe à 2,3 mm du circuit) : statique **2 embouts** (entrée depuis la
traversée Ps, sortie vers le port P-stat du HSC : la cloche sert de raccord en T), TE 1 embout.
La hauteur est imposée par la PMP au-dessus : son condensateur PCR 100 µF descend à **2,19 mm** du circuit et le
CP 10 × 10,5 à 4,5 mm. Cloche à 1,9 mm (jeu **0,29 mm** sous le PCR), bossage à 3,5 mm (jeu 1,0 mm sous le CP).
C'est serré : si Halil peut déplacer ces deux condensateurs de la PMP, on gagne de la marge.

**HSC** (`HSC_SMT_RR_Honeywell`, devenu le modèle 3D de U26 : `Bibliotheque_kicad/edolly_3D/Honeywell_HSC_SMT_RR.step`) :
corps 10 × 10, hauteur 6,99, axe des ports à 4,80, **embouts 2 × Ø1,93**, saillie 4,6 ; l'ancien bloc d'encombrement
(ports carrés, 8 mm de saillie au-delà du bord de la carte) est remplacé. Entraxe 4,0 et saillie 4,6 lus sur le plan
Honeywell « SMT RR » sans légende : **à vérifier sur le plan** avant de figer l'empreinte (toujours PROVISOIRE).

**Passage des tuyaux** (non modélisés) : les embouts des cloches et du HSC sortent vers l'avant, au-delà du bord de la
carte de contrôle ; chaque tuyau remonte dans la fente de 4,5 mm entre le bord avant de la PMP (z −46,4) et le
ventilateur (z −41,9), file vers l'arrière au-dessus de la PMP (4,5 mm libres sous la tôle du haut) et redescend sur
la traversée. Pt → P-tot du HSC, TE → cloche TE, Ps → cloche statique (entrée), cloche statique (sortie) → P-stat du HSC
en boucle devant la carte (z ≈ −50).

**Contrôle d'interférences r12** ([`outils/sw_interf_r12.py`](outils/sw_interf_r12.py)) : 85 paires dans chaque
configuration, comme en r11 ; aucune ne touche les traversées, joints, écrous, cloches ou le HSC.
DRC de la carte de contrôle inchangée hors un doublon de rapport (369 / 38).

Vues : [`V5l_fond_traversees_arriere.png`](../carte_facade/doc/mecanique_V5/V5l_fond_traversees_arriere.png),
[`V5l_traversees_interieur_iso.png`](../carte_facade/doc/mecanique_V5/V5l_traversees_interieur_iso.png),
[`V5l_capteurs_pression_iso.png`](../carte_facade/doc/mecanique_V5/V5l_capteurs_pression_iso.png),
[`V5l_capteurs_pression_dessus.png`](../carte_facade/doc/mecanique_V5/V5l_capteurs_pression_dessus.png),
[`V5l_capteurs_pression_zoom_iso.png`](../carte_facade/doc/mecanique_V5/V5l_capteurs_pression_zoom_iso.png),
[`V5l_cloches_sous_PMP_gauche.png`](../carte_facade/doc/mecanique_V5/V5l_cloches_sous_PMP_gauche.png) ; pièces seules et STEP
dans [`../carte_facade/pneumatique/`](../carte_facade/pneumatique/).
Chaîne : [`outils/r12_tout.ps1`](outils/r12_tout.ps1), [`outils/sw_pneu_r12.py`](outils/sw_pneu_r12.py) (m pièces, f fond,
a import, r assemblage, v vues).

### Pile r11 : carte de contrôle encochée, embases SurLok 3,6 mm élargies, tôle en L intégrée à la tôle du bas (4 décembre 2026, soir)

**Carte de contrôle encochée** ([`../carte_controle/outils_pile/ctrl_r11_a.py`](../carte_controle/outils_pile/ctrl_r11_a.py)).
Les vis JDC6 (X 158,25) et JDC3 (X 129,75) de la Drive, à Y 174,95, sont sous la carte de contrôle (point bloquant
depuis r09). Deux **encoches R 4,25** (Ø8,5) dans le bord arrière, ouvertes sur Y 178,85 : la vis passe dans l'encoche
(tête Ø7,6) et se serre à la clé mâle par le trou d'accès Ø4,5 de la barrette. **C3, C4, C23** (+36V), **C13, C11**
(+24V) déplacés hors des encoches ; **10 pistes coupées** (+24V B.Cu, +3,3V In1.Cu Y 174,26, +36V F.Cu autour de
(155,6 ; 171), CANL In1.Cu Y 170,06) : à re-router, liste transmise à Halil. DRC 366 violations / 38 non connectés
(r10 : 353 / 27) ; les nouveaux non connectés sont les condensateurs déplacés et les pistes coupées.
STEP avec corps PCB renommé `e_dolly_PCB_r11` (même piège qu'en r10).

**Embases SurLok 3,6 mm : platine 21 × 21, trous à ± 7,5** (« ce qui est logique » en l'absence de réponse
d'Amphenol ; à confirmer sur le plan). Les têtes M3 (Ø5,7) tombaient sur le corps avant Ø14 de l'embase et sous la tête
de la fiche. Avec les trous à 10,6 mm de l'axe, les têtes sont à l'extérieur du corps avant ; les **fiches démarrent
0,5 mm au-dessus des têtes de vis** : 3,6 mm Z0 4,65 (2,5 platine + 1,65 tête + 0,5), 8 mm Z0 5,7 (3,0 + 2,2 + 0,5).
Nouvelles pièces `SLPHIRMTPS<c><k>_r11` et `Fiche_*_r11` ([`connecteurs_surlok.py`](../carte_facade/outils/connecteurs_surlok.py),
[`fiches_surlok.py`](../carte_facade/outils/fiches_surlok.py), [`fiches_r10.py`](../carte_facade/outils/fiches_r10.py)) ;
les 12 vis M3×8 sont reposées à (x ± 7,5 ; z ± 7,5) ; avant-trous du dissipateur déplacés (Usinage_4c3), perçages Ø3,4
de l'aile de la tôle du bas au même endroit.

**Tôle en L intégrée à la tôle du bas** : la pièce `Tole_Encoche_Phases_L` est retirée de l'assemblage ; paroi, aile
sous le dissipateur et deux joues sont des bords tombés de `Tole_Demi_Octo_Bas` (coins des joues coupés suivant le pan
à 45°, perçages de l'aile Ø13,2 + Ø3,4). Le dissipateur est encoché jusqu'à x 1,53 (Usinage_4e) : la paroi traversait
une ailette (3 166 mm³ ; la première reprise Usinage_4d était fausse et a été supprimée).

**Contrôle d'interférences r11** ([`outils/sw_interf_r11.py`](outils/sw_interf_r11.py)) : « Fiches coudées » 85 paires,
« Fiches droites » 85 paires (r10 : 117 chacune), **plus aucune fiche contre une tête de vis** (20,9 / 14,2 mm³ en r10), plus de tête M3
dans le corps des embases, tôle du bas / dissipateur libres. Restent les filetages modélisés au diamètre de perçage (vis
M3×8 dans le dissipateur 9,7 mm³, vis de pile dans les REDCUBE et les barrettes, entretoises), les inserts M2,5 et les
barrettes mâles 1×06 de la Drive contre le dissipateur (inchangé).

Vues : [`V5k_ctrl_encoches_dessus.png`](../carte_facade/doc/mecanique_V5/V5k_ctrl_encoches_dessus.png),
[`V5k_pile_r11_iso.png`](../carte_facade/doc/mecanique_V5/V5k_pile_r11_iso.png),
[`V5k_embases_phases_dessous.png`](../carte_facade/doc/mecanique_V5/V5k_embases_phases_dessous.png),
[`V5k_tole_bas_bord_tombe.png`](../carte_facade/doc/mecanique_V5/V5k_tole_bas_bord_tombe.png),
[`V5k_fiches_coudees_iso.png`](../carte_facade/doc/mecanique_V5/V5k_fiches_coudees_iso.png),
[`V5k_fiches_droites_iso.png`](../carte_facade/doc/mecanique_V5/V5k_fiches_droites_iso.png),
[`V5k_fiches_phases_droites_dessous.png`](../carte_facade/doc/mecanique_V5/V5k_fiches_phases_droites_dessous.png).
Chaîne : [`outils/r11_tout.ps1`](outils/r11_tout.ps1) (KiCad → STEP → SolidWorks a / m / r / k × 5 → interférences →
vues), pièces : [`outils/sw_usinages_r11.py`](outils/sw_usinages_r11.py), [`outils/sw_tole_fix_r11.py`](outils/sw_tole_fix_r11.py),
dissipateur [`outils/sw_diss_r11c.py`](outils/sw_diss_r11c.py) / [`r11e`](outils/sw_diss_r11e.py), reprise
[`outils/r11_suite.ps1`](outils/r11_suite.ps1).

### Pile r10 : barrettes fendues en deux, fiches SurLok droites ou coudées au choix (4 décembre 2026)

**Barrettes DC fendues** ([`../carte_facade/outils/bus_dc_r10.py`](../carte_facade/outils/bus_dc_r10.py)). Chaque
barrette reste d'une pièce depuis les bornes de la Drive et le goujon M8 jusqu'à la partie haute, puis se **fend en deux
dans sa largeur** (fente 0,5 mm, trou de décharge Ø1,6 au fond) :
- **demi-barrette PMP** : reste en haut (dessus y 32,0), pastille de la PMP vissée dessus (taraudage M4) ;
- **demi-barrette carte de contrôle** : descend en **L** (descente puis pied vers l'**avant**, dessous y 20,0) sur la
  borne REDCUBE de la carte de contrôle. Il n'y a plus de U : au-dessus de la vis du pied il n'y a que la PMP.

| Barrette | x commun | Demi PMP (x) | Demi carte (x) | Descente (face avant) | Vis du pied | Vis PMP |
|---|---|---|---|---|---|---|
| + (DCBUS) | −7,17 → 13,33 | −7,17 → 2,83 | 3,33 → 13,33 | Y 147 (z −176,55) | JB1 (153 ; 141) | JB3 (163,5 ; 152) |
| − (PGND) | 19,83 → 41,83 | 19,83 → 28,83 | 29,33 → 41,83 | Y 166 (z −195,55) | JB2 (127,5 ; 160) | JB4 (137 ; 160) |

JB1 et JB3 étaient au même x : **JB1 déplacé de (158 ; 146) à (153 ; 141)** sur la carte de contrôle (ses défauts
d'isolement avec les zones GND / +VSYS disparaissent ; une connexion +36V à refaire),
**JB3 de (157,5 ; 156) à (163,5 ; 152)** sur la PMP. **H3 / H6 retirés de la carte de contrôle** (plus d'entretoise
depuis r09, H6 gênait JB1). La barrette − est élargie de 1,5 mm vers le + (x 19,83) pour que JB4 ait sa demi-barrette ;
6,5 mm entre les deux barrettes. Toutes les pastilles sont à ≥ 2,25 mm d'un bord. Polarités recontrôlées : inchangées.
DRC carte de contrôle 353 violations (370 en r08), 27 non connectés (26) ; PMP 1837 / 11.

**Montage** : Drive + entretoises M-F → carte de contrôle → barrettes glissées par l'arrière (avant le fond) → vis
des pieds (rien au-dessus) → PMP sur HM1 / HM2 et les demi-barrettes PMP → fond et écrous M8. Les trous dans la PMP
proposés au-dessus des vis de pied ne sont donc pas nécessaires (celui du − tomberait sur le bord de la PMP).
**Reste bloquant** (inchangé depuis r09) : les vis JDC6 / JDC3 de la Drive (z −204,5) sont sous la carte de contrôle et
sous C3 / C4 / C23 (+36V) et C13 / C11 : à décider (déplacer ces deux bornes de la Drive, ou trous dans la carte de
contrôle en déplaçant ces condensateurs).

**Fiches SurLok droites et coudées, au choix par configuration**
([`../carte_facade/outils/fiches_r10.py`](../carte_facade/outils/fiches_r10.py), modèles d'encombrement estimés en
attendant les STEP Amphenol).

| Embase | Fiche coudée | Fiche droite |
|---|---|---|
| Phases 3,6 mm `SLPHIRMTPS<couleur><clavette>` | `SLPHPM10BS<couleur><clavette>` (10 mm², sortie vers la gauche) | `SLPHIPM10BS<couleur><clavette>` (vers le bas) |
| Batterie + 8 mm `SLPIRBTPSR0` | `SLPPB35BSR0` (35 mm², sortie latérale vers l'extérieur) | `SLPIPB35BSR0` (vers l'arrière) |
| Batterie − 8 mm `SLPIRBTPSB1` | `SLPPB35BSB1` | `SLPIPB35BSB1` |

Codification Amphenol : `HP` / `P` = coudée, `HIP` / `IP` = droite ; `M` = 3,6 mm, `B` = 8 mm ; `10` / `35` = section
du câble ; `B` = avec capots ; `S` = IP67 ; couleur `O` / `B` / `R` ; dernier chiffre = clavette, identique à l'embase
(phases 1 = 20°, 2 = 30° ; DC 0 = 90°, 1 = 180°). À vérifier sur le catalogue avant commande (le câble 35 mm² peut
passer à 50 mm² : `50` au lieu de `35`).

Configurations de l'assemblage `SmartKnob_KHEPRI_175_TDB` (gestionnaire de configurations) : **« Fiches coudées »**,
**« Fiches droites »**, **« Phases droites, DC coudées »**, **« Phases coudées, DC droites »** ; la configuration
d'origine reste en fiches coudées. Les nouvelles pièces ajoutées plus tard apparaissent dans toutes les configurations.

**Corrections faites en r10** :
- **Cartes périmées dans SolidWorks** : le corps du circuit imprimé des STEP KiCad s'appelle toujours `<carte>_PCB` ;
  SolidWorks réutilisait en mémoire celui d'une révision précédente du même nom. Dans l'assemblage, les PCB r09 et r10
  avaient encore H3 / H6 / HP3 / HP6 et JB1 / JB3 à l'ancienne place. Les STEP r10b ont un PCB renommé `*_PCB_r10`
  (`r10_suite2.ps1`), les anciennes cartes supprimées gardées comme repères (r05, r07) sont retirées de l'assemblage ;
  vérifié par lecture des trous dans SolidWorks ([`outils/sw_diag2_r10.py`](outils/sw_diag2_r10.py)).
- **Vis M3×6 des entretoises F-F** : la tête était encore dans les cartes (le second positionnement par l'API n'était
  pas enregistré) ; reposées en un seul positionnement : tête sous la carte de contrôle (y 13,75 → 15,4), sur la PMP
  (33,51 → 35,16).
- **Fiches DC coudées** : vers le bas elles traversaient les DTM04 du fond (4 400 mm³) ; sortie latérale vers
  l'extérieur (rouge vers la gauche, noire vers la droite).

**Contrôle d'interférences r10** ([`outils/sw_interf_r10.py`](outils/sw_interf_r10.py), configurations « Fiches
coudées » et « Fiches droites », 117 paires chacune) : barrettes, cartes, vis et fiches sans collision, sauf
- les filetages modélisés au diamètre de perçage (vis dans les bornes REDCUBE, la barrette, le dissipateur, les
  entretoises) ;
- **les têtes de fiche sur les têtes de vis des platines** : 20,9 mm³ par vis M3 (phases), 14,2 mm³ par vis M4 (DC),
  en droites comme en coudées : les fiches estimées démarrent à 0,5 mm de la platine. À reprendre avec les plans
  Amphenol (cote réelle entre platine et fiche, perçage 3,6 mm à 24 mm) ;
- inchangé : barrettes mâles 1×06 de la Drive contre le dissipateur.

Vues : [`V5j_barrettes_r10_iso.png`](../carte_facade/doc/mecanique_V5/V5j_barrettes_r10_iso.png),
[`V5j_barrettes_r10_seules_gauche.png`](../carte_facade/doc/mecanique_V5/V5j_barrettes_r10_seules_gauche.png),
[`V5j_fiches_coudees_iso.png`](../carte_facade/doc/mecanique_V5/V5j_fiches_coudees_iso.png),
[`V5j_fiches_droites_iso.png`](../carte_facade/doc/mecanique_V5/V5j_fiches_droites_iso.png),
[`V5j_fiches_DC_coudees_arriere.png`](../carte_facade/doc/mecanique_V5/V5j_fiches_DC_coudees_arriere.png),
[`V5j_fiches_DC_droites_arriere.png`](../carte_facade/doc/mecanique_V5/V5j_fiches_DC_droites_arriere.png),
[`V5j_fiches_phases_droites_dessous.png`](../carte_facade/doc/mecanique_V5/V5j_fiches_phases_droites_dessous.png).
Chaîne : [`outils/r10_tout.ps1`](outils/r10_tout.ps1) puis reprises `r10_suite*.ps1` ;
[`outils/sw_pile_r10.py`](outils/sw_pile_r10.py) (a / a2 import, d démontage, m pièces, b pose, r / r2 cartes r10b,
k configurations, v vues).

### Pile r09 : barrettes DC d'une seule pièce, fixation des embases SurLok (3 décembre 2026, nuit)

**Barrettes DC : une seule pièce par polarité, pleine largeur** ([`../carte_facade/outils/bus_dc_r09.py`](../carte_facade/outils/bus_dc_r09.py)).
La barrette r05 (bornes de la Drive → goujon M8) et la barrette en boucle r08 (qui la recouvrait) sont remplacées par
**une pièce unique** en cuivre de 3 mm, rayon intérieur de pliage 2, **20,5 mm de large pour + et −** (la + r08 n'en
faisait que 11). Profil vu de côté : bornes REDCUBE de la Drive (dessous y 4,4) → jambe verticale contre l'épaulement
du goujon M8 de l'embase SurLok (z −222,1 → −219,1) → partie haute sous la PMP (dessus y 32,0) → descente entre les
deux cartes → pied qui revient vers l'arrière sur la borne REDCUBE de la carte de contrôle (dessous y 20,0).

| Barrette | x assemblage | Descente (face avant) | Pied jusqu'à | Borne carte de contrôle | Pastille PMP |
|---|---|---|---|---|---|
| + (DCBUS, SurLok rouge) | −7,17 → 13,33 | Y 137,5 (z −167,05) | Y 150,5 | JB1 +36V (158 ; 146) | JB3 BAT (157,5 ; 156) |
| − (PGND, SurLok noir) | 21,33 → 41,83 | Y 151 (z −180,55) | Y 166 | JB2 GND (127,5 ; 160) | JB4 GND (137 ; 160) |

Perçages (tous à au moins 1,75 mm d'un bord) : 3 trous Ø4,5 pour les vis M4 de la Drive et, au-dessus dans la partie
haute, 3 trous **Ø4,5 d'accès pour la clé mâle de 2,5** (la vis est présentée par le côté : 21,6 mm entre les deux
niveaux) ; trou Ø8,5 du goujon M8 ; trou Ø4,5 du pied et accès Ø8,2 au-dessus (passage de la tête Ø7,6) ; taraudage M4
(Ø3,3) pour la vis de la PMP. Barrette − : dégagement 5,7 × 2,3 mm au coin avant extérieur de la partie basse pour
l'entretoise six pans de HD4 (elle mordait de 1,75 mm dans l'ancienne barrette r05, 21 mm³ : le filtre de noms du
contrôle r08 ne l'affichait pas). Descente + avancée de 1 mm (tête de la vis du pied hors du pli ; L16 à 0,3 mm) ;
pied + limité à Y 150,5 par le condensateur CP_Elec 10 × 10,5 de la carte de contrôle. Vis M4×6 ISO 7380 posées au
pied (dans la borne REDCUBE) et sur la PMP (dans le taraudage de la barrette).

**Conséquences sur la PMP** ([`../carte_pmp/outils/pmp_r09_a.py`](../carte_pmp/outils/pmp_r09_a.py)) : avec la barrette +
pleine largeur, les trous HP3 / H3 et HP6 / H6 tombaient dessus → **HP3 et HP6 retirés de la PMP**, entretoises F-F de
H3 / H6 supprimées. La PMP repose sur HM1, HM2 (entretoises F-F 15 mm) et sur les deux barrettes vissées à JB3 / JB4.
Trois bouts de piste GND en l'air de la couche du dessous (héritage de l'import Altium, sans pastille ni via au bout)
passaient sous la barrette + : supprimés, le quatrième raccourci à Y 134,5. DRC PMP : 1837 violations (1841 en r08),
11 non connectés (inchangé). Les trous H3 / H6 de la carte de contrôle restent (inutilisés, sous la partie haute).
Polarités recontrôlées (`polarite.py`) : inchangées.

**Vis M3×6 des entretoises F-F** : en r08 elles étaient posées avec la tête dans l'épaisseur des cartes (15 mm³ par
vis). En r09 chaque vis et chaque insert est recalé d'après sa boîte réelle : tête sous la carte de contrôle (y 13,75 →
15,4), tête sur la PMP (33,51 → 35,16).

**Embases SurLok : fixation complète.**
- **Phases (6 × 3,6 mm)** : les avant-trous M3 du dissipateur sous les platines étaient **sur la mauvaise diagonale**
  (le dissipateur est tourné de 180° autour de x dans l'assemblage, le script ne retournait pas z) : ils tombaient sous la
  matière de la platine, d'où l'impression qu'il n'y avait pas de taraudage. Corrigé dans la pièce
  ([`outils/sw_usinages_r09.py`](outils/sw_usinages_r09.py) : `Usinage_4c` supprimé, `Usinage_4c2` = 12 avant-trous
  Ø2,5 × 6,5, taraudage M3 sur 6) et dans [`../carte_facade/outils/dissipateur.py`](../carte_facade/outils/dissipateur.py).
  Empilage : platine (Ø3,2) → tôle en L (Ø3,4) → dissipateur taraudé M3. **12 vis M3×8 ISO 7380**, tête sous la platine.
- **DC (2 × 8 mm, fond arrière plastique)** : platine 30 × 30, 4 trous à 21 × 21 (données Amphenol). Le fond avait les
  trous Ø4,5 mais rien pour visser : **8 inserts laiton à chaud M4 (Ø5,6 × 5)** dans des logements Ø5,6 × 5,1 depuis la
  face arrière, sous la platine (`Logements_inserts_M4_SurLok_DC`, aussi dans
  [`../carte_facade/outils/parts_h.py`](../carte_facade/outils/parts_h.py)), et **8 vis M4×8 ISO 7380** par l'extérieur.
- **Limite du modèle simplifié des embases 3,6 mm** (en attendant les STEP demandés à Amphenol) : ses 2 trous M3 en
  diagonale à 9,19 mm de l'axe sont trop près du corps avant estimé (Ø14) : les têtes de vis M3 le mordent de 0,66 mm
  (2,3 mm³ par vis), et la tête des fiches coudées estimées (Ø21,2, à 0,5 mm de la platine) recouvre les têtes de vis
  (20,9 mm³ par vis). Ce perçage estimé n'est donc pas réaliste. La fiche technique SurLok Plus donne pour le 3,6 mm un
  perçage de panneau **« A 24, ØC 12,9, vis M4 »**, soit 2 trous M4 à 24 mm (12 mm de l'axe, les têtes dégagent le
  corps). Mais avec ce perçage les 6 embases au pas de 22,5 mm ne se fixent pas : quelle que soit l'orientation de
  la platine, soit les têtes de deux embases voisines se touchent, soit un trou tombe à moins de 1,5 mm d'un
  taraudage M2,5 des flancs du dissipateur (z −85,25 / −186,25), soit l'embase d'extrémité sort de l'encoche.
  **Il faudra réespacer la rangée des phases (pas d'au moins 26 mm environ) quand le plan Amphenol sera confirmé.**

**Montage (pièce unique)** : la barrette passe à la fois sous la carte de contrôle (partie basse, vis de la Drive) et
au-dessus (pied sur JB1 / JB2). Ordre possible : Drive + entretoises M-F → carte de contrôle → barrette glissée par
l'arrière (avant la pose du fond ; le pied passe à 0 mm au-dessus des bornes REDCUBE, rien d'autre de plus de 3 mm
sur le trajet) → vis de pied → fond (goujon dans la jambe) et écrou M8. **Point bloquant** : les vis JDC6 / JDC3 de la
Drive (z −204,5) sont sous la carte de contrôle (bord à z −208,4) et au-dessus il y a C3 et C13 : elles ne sont plus
accessibles une fois la carte posée. Il faut soit percer la carte de contrôle au droit de ces vis (Ø8, déplacer C3 / C13),
soit déplacer ces deux bornes de la Drive derrière z −212 : à décider.

**Contrôle d'interférences complet r09** ([`outils/sw_interf_r09.py`](outils/sw_interf_r09.py), toutes les paires, sans
filtre de noms ; résultat `_tmp/interferences_r09.txt`, 110 paires) :
- barrettes r09 : aucune collision avec les cartes, les entretoises, les écrous de phase ni la Drive ; seuls restent les
  filetages modélisés au diamètre de perçage (vis de PMP dans le taraudage Ø3,3, 12 mm³) et 0,003 mm³ entre la tête de la
  vis de pied + et le pli ;
- vis et inserts DC : aucune interférence ;
- filetages voulus : vis M3×8 dans les avant-trous du dissipateur (9,7 mm³), vis M3×6 dans les entretoises F-F
  (9,5 mm³), vis de pied dans le pavé d'encombrement plein de la borne REDCUBE (37,6 mm³) ;
- **embases de phase** : têtes de vis contre le corps avant estimé (2,3 mm³) et contre la tête des fiches estimées
  (20,9 mm³), voir ci-dessus ;
- **déjà présents avant r09, à traiter à part** : la barrette − r05 mordait l'entretoise de HD4 (corrigé), les têtes des
  vis M3×6 étaient dans les cartes (corrigé) ; restent les 6 barrettes mâles PinHeader 1×06 de la Drive qui touchent le
  dissipateur (1,66 mm³ chacune) et les contacts normaux (inserts M2,5 pressés, vis à former du tableau, bornes
  REDCUBE et entretoises sur le PCB de la Drive : 0,04 à 0,05 mm³).
Le rapport r08 « rien d'autre que le recouvrement voulu » était faux : le script r08 n'affichait que les paires dont un
nom contenait « _r08 », « Tole », « SLPH » ou « Fiche ».

Vues : [`V5i_barrettes_r09_iso.png`](../carte_facade/doc/mecanique_V5/V5i_barrettes_r09_iso.png), [`V5i_barrettes_r09_seules_gauche.png`](../carte_facade/doc/mecanique_V5/V5i_barrettes_r09_seules_gauche.png), [`V5i_pile_r09_gauche.png`](../carte_facade/doc/mecanique_V5/V5i_pile_r09_gauche.png), [`V5i_embases_phases_dessous_vis.png`](../carte_facade/doc/mecanique_V5/V5i_embases_phases_dessous_vis.png), [`V5i_embases_DC_arriere_vis.png`](../carte_facade/doc/mecanique_V5/V5i_embases_DC_arriere_vis.png). Chaîne : [`outils/r09_tout.ps1`](outils/r09_tout.ps1) (KiCad PMP → STEP → SolidWorks), reprise [`outils/r09_suite.ps1`](outils/r09_suite.ps1) ; [`outils/sw_pile_r09.py`](outils/sw_pile_r09.py) (a import, d démontage, m pièces, b pose avec recalage des vis sur leur boîte, v vues).

### Pile r08 : pile reculée, PMP retournée, barrettes en boucle, tôle en L (3 décembre 2026)

**Pile reculée de 16,45 mm vers les connecteurs batterie** (bord arrière des cartes à z −208,4, 0,5 mm devant le bout
des goujons M8 des SurLok ; à 19 mm la carte de contrôle les touchait). Repère KiCad des cartes inchangé ;
dans l'assemblage z = −29,55 − Y, x = 161,33 − X.
- **CAN** : la femelle J3B ne tombe plus en face de J3 (elle serait sous L10) → **câble court** : femelle 1×5 2,54 sur
  J3 broches 1-5 de la Drive (VCC non câblé, GND, CAN_H, CAN_L, GND) → **J3C** (renommé **J31** en r16), JST PH 4 voies CMS sur le dessus de la
  carte de contrôle (126 ; 73,5) : 1 GND, 2 CANH, 3 CANL, 4 GND.
- **Trous vers la Drive** : HD2 (139,87 ; 124,95), HD4 (121,47 ; 169,45), HD7 (163,47 ; 86,45) (trous H2, H4, H7 de la
  Drive). À reprendre : via et pistes +24V sous HD2, via et pistes +3,3V sous HD4, IHM_RX1 (In1) sous HD7.

**PMP retournée** (composants dessous, face à la carte de contrôle), [`../carte_pmp/outils/pmp_r08_a.py`](../carte_pmp/outils/pmp_r08_a.py) :
tout le PCB est retourné autour de X = 144 (F↔B, In1↔In2, miroir gauche-droite) puis décalé de +18 mm ; contour réduit
à X 123,2 → 173 (50 mm) pour tenir dans l'octogone. Dessous de la PMP à y 32,0 (entretoises de 15 mm : HP3/H3,
HP6/H6, HPAV/HCAV à l'avant) ; dessus à 33,51. Les condensateurs de 12,8 mm pendent jusqu'à y 18,7, au-dessus de
composants bas de la carte de contrôle (contrôlé par recoupement des positions, la PMP n'a pas de modèles 3D).
J8 déplacé en (136,5 ; 145) entre les deux barrettes (pistes I²C à refaire).

**Barrettes en boucle (une pièce par polarité, Cu 3 mm, r int 2)**, [`../carte_facade/outils/bus_dc_r08b.py`](../carte_facade/outils/bus_dc_r08b.py) :
jambe r05 prolongée vers le haut → retour vers l'avant juste sous la PMP (dessus à y 32,0 : JB3 / JB4 de la PMP vissés
dessus, vis M4 taraudée) → descente entre les deux cartes → pied qui revient vers l'arrière sur une borne CMS
**REDCUBE 746600430 (M4, h 3)** de la carte de contrôle (dessous du pied à y 20,0). Un trou Ø9 dans la partie haute,
au-dessus de chaque vis de pied, laisse passer vis et tournevis (à serrer avant de poser la PMP).

| Barrette | x assemblage | Descente | Borne carte de contrôle | Pastille PMP |
|---|---|---|---|---|
| + (DCBUS, SurLok rouge) | −1,67 → 9,33 | Y 138,5 | JB1 +36V (158 ; 146) | JB3 BAT (157,5 ; 172) |
| − (PGND, SurLok noir) | 30,33 → 41,83 | Y 151 | JB2 GND (127,5 ; 160), CMS Ø8 | JB4 GND (129 ; 172) |

**Polarités vérifiées** ([`outils/polarite.py`](outils/polarite.py), lu dans les fichiers KiCad, pas dans le modèle) :
retourner la PMP ne change aucun net (les pastilles sont posées après le retournement, avec leur net), et chaque
pastille tombe sur la bonne barrette :
- carte de contrôle : JB1 = +36V (U2, Q18, C3, C22, C23, C24…) → barrette + ; JB2 = GND → barrette − ;
- PMP : JB3 = BAT (R33, R36, C60, C64…, ancienne broche P de la XT60 J7) → barrette + ; JB4 = GND → barrette − ;
- Drive : barrette + = bornes JDC4-6 DCBUS et SurLok rouge, barrette − = JDC1-3 PGND et SurLok noir.
Le câble CAN (J3 Drive → J3C) doit être câblé broche à broche selon le tableau ci-dessus.

**Entretoises hexagonales (mise à jour du 3 décembre, soir).** Les vis M3×8 de la Drive aux trous alignés avec la
carte de contrôle (H2, H4, H7 de la Drive = HD2, HD4, HD7 de la carte) sont remplacées par des entretoises :

| Étage | Pièce | Nb | Montage |
|---|---|---|---|
| Drive → carte de contrôle (en H7, six pans tourné de 9° : un plat face à la barrette de phase SO1) | Würth **971140321**, M3 mâle-femelle, corps 14 mm, goujon 6 mm, six pans 5,5, acier zingué | 3 | goujon à travers la Drive et sa rondelle isolante, vissé dans le taraudage du bossage du dissipateur ; carte de contrôle vissée dessus |
| Carte de contrôle → PMP | Würth **970150321**, M3 femelle-femelle, corps 15 mm, six pans 5,5 | 4 | trous H3, H6, HM1 (136,5 ; 143,5), HM2 (156 ; 124,5) des deux cartes |
| Vis | M3×6 ISO 7380 | 8 | 4 sous la carte de contrôle, 4 sur la PMP |

Les autres trous de la Drive gardent leurs vis M3×8. **Point serré en H7** : le bord de la barrette de phase en biais
SO1 passe à 2,79 mm de l'axe du trou (au-dessus de la Drive, y 4,4 → 6,4) ; l'entretoise est tournée de 9° pour lui
présenter un plat (2,75 mm) : 0,04 mm de jeu seulement. Prévoir une encoche de 0,5 mm dans la barrette SO1 à cet
endroit, ou une entretoise de 5 mm sur plats pour ce trou. Hauteurs (14 mm et 15 mm sont des longueurs standard, la pile
monte de 0,46 mm) : carte de contrôle face B y 15,4, dessus 17,0 ; PMP face B (composants) y 32,0, dessus 33,51 ;
barrettes : dessus de la partie haute y 32,0, dessous du pied y 20,0 (sur REDCUBE h 3).

**PMP avancée de 12 mm (avec les vrais modèles 3D).** Le contrôle d'interférences avec les modèles STEP de la PMP a
montré que trois condensateurs PCR1J101 (12,8 mm) touchaient L16 (XAL1510), l'ESP32 et J3C de la carte de contrôle.
Recherche de position : en avançant la PMP de 12 mm (tout le fichier KiCad décalé de −12 mm en Y, repère toujours
commun) il n'y a plus aucun contact. Conséquences : HCAV / HPAV supprimés (l'avant de la PMP est plein de composants,
aucune place pour une entretoise sur 70 mm) ; entretoises sur H3, H6 et deux nouveaux trous HM1 (136,5 ; 143,5), HM2 (156 ; 124,5), choisis avec les boîtes
3D réelles des composants des deux cartes ; J3C déplacé en (126 ; 73,5) (il touchait un condensateur de la PMP) ;
JB3 en (157,5 ; 156), JB4 en (137 ; 160) ; barrette − élargie à toute la jambe (X 119,5 → 140). L'avant de la PMP
(≈ 90 mm) est en porte-à-faux : à surveiller en vibration (cale ou équerre sur le cadre du ventilateur si besoin).
Polarités recontrôlées après le décalage (`polarite.py`) : inchangées.

**Modèles 3D des cartes** ([`outils/modeles_r08.py`](outils/modeles_r08.py)) : la PMP n'avait plus aucun modèle
(import Altium) : les 29 modèles STEP embarqués dans le PcbDoc PMP41115 ont été extraits
([`../carte_pmp/ALTIUM_EMBEDDED_MODELS/`](../carte_pmp/ALTIUM_EMBEDDED_MODELS/)) et les empreintes génériques
(0201 à 1206, condensateurs radiaux, barrettes) ont reçu le modèle KiCad équivalent. Carte de contrôle : les modèles
absents de la bibliothèque KiCad installée sont remplacés par l'équivalent le plus proche ; **encombrements
simplifiés (pavés)** pour le Micro-Fit J26, le capteur Honeywell HSC (U26), les inductances 7,1 × 6,6 (L1, L2) et les
bornes REDCUBE (JB1, JB2) — à remplacer par les modèles fabricant si besoin d'un rendu exact.

**3e tôle : `Tole_Encoche_Phases_L`** (1 mm), ferme l'encoche des 6 embases de phase : aile horizontale entre le dessous
de la semelle du dissipateur (y −12,5) et les platines des embases (trous Ø13,2 + 2 × M3 par embase, serrée par les
platines ; embases et fiches descendues de 1 mm), aile verticale contre la paroi de l'encoche (x −0,57), **joues avant
et arrière découpées à 45° comme l'octogone** (0,5 mm de jeu). Le dissipateur n'est plus accessible depuis l'extérieur.

**Contrôle d'interférences SolidWorks final r08 — inexact, voir r09** (`tout_r08.ps1`, tôles, entretoises, vis et modèles 3D réels des deux
cartes compris, corps cachés inclus) : rien d'autre que le recouvrement voulu entre les barrettes r05 et les barrettes
en boucle (même pièce à fabriquer). L'entretoise H7 ne touche plus la barrette SO1, HM2 ne touche plus le shunt WSL2512. Vues : `../carte_facade/doc/mecanique_V5/V5h_*.png`.

### Pile r07 : cartes de contrôle et PMP tournées de 180°, puissance par l'épine du bus DC (3 décembre 2026)

**Principe.** La carte de contrôle et la PMP sont retournées de 180° autour de l'axe vertical au-dessus de la Drive
(le repère KiCad local des deux cartes ne change pas). Seules les données passent par des barrettes noires au pas de
2,54 ; la puissance arrive par le cuivre du bus DC.

| Liaison | Côté Drive | Côté carte de contrôle | Côté PMP |
|---|---|---|---|
| CAN | J3 existant (mâle 1 × 20), broches 1-5 | **J3B** femelle 1 × 5 **haute (11 mm)**, face B, (120,27 ; 60,70 → 70,86) : 1 NC, 2 GND, 3 CANH, 4 CANL, 5 GND | — |
| +36 V / BAT | languette DCBUS + 3 REDCUBE | **JB1** +36V (158,0 ; 146,0) | **JB3** BAT (168,0 ; 146,0) |
| GND | languette PGND + 3 REDCUBE | **JB2** GND (115,5 ; 143,0) | **JB4** GND (135,0 ; 173,5) |
| I²C / INT | — | J24 (inchangé, les deux cartes tournent ensemble) | J8 |

**Correspondance de repère (cartes tournées)** : x_carte = 38,9714 + Y_drive ; y_carte = X_drive − 30,3489.
Dans l'assemblage : x = 161,33 − x_carte ; z = −13,1 − y_carte.

**Entrées de puissance JB1 à JB4** : trou métallisé Ø4,5, pastille Ø9 sur toutes les couches, pour vis M4.
Emplacements cherchés par script : aucun composant à moins de 4,8 mm, aucune piste ni via d'un autre net sur les
4 couches (JB1, JB3, JB4) ; JB2 est le seul point GND libre sur les 4 couches de la carte de contrôle, à 4 mm hors de la
bande PGND de l'épine (le coude fait un petit décrochement).

**Épine et coudes (modélisés dans SolidWorks, [`../carte_facade/outils/bus_dc_r07.py`](../carte_facade/outils/bus_dc_r07.py)).**
- **Épine** : la branche verticale de chaque barrette r05 est rallongée de y 26 à y 30,05 puis **pliée vers l'avant en
  semelle horizontale** (Cu 3 mm, rayon intérieur 3, y 27,05 → 30,05, jusqu'à z −207). À fabriquer en une seule pièce
  avec la barrette r05 (le modèle `Epine_DC_*_r07` recouvre le haut de la jambe de y 21,5 à 26, au-dessus du goujon M8).
  Semelle + : x −11,17 → 13,33 ; semelle − : x 21,33 → 49,83. On ne pouvait pas visser sur la face avant de l'épine :
  les écrous M8 des SurLok l'occupent jusqu'à y 23,5, et derrière il y a le corps des connecteurs.
- **Coudes vers la carte de contrôle** (`Coude_Ctrl_*_r07`, Cu 2 mm, rayon intérieur 2) : posés sur la semelle
  (y 30,05 → 32,05), ils descendent devant les écrous M8 (z −205 → −203) puis passent **sous** la carte de contrôle
  (y 12,94 → 14,94) jusqu'à JB1 (x −1,67 → 8,33) et JB2 (x 33,83 → 49,83, 16 mm de large pour rattraper le décalage
  de JB2). Jeu sous le coude : ≈ 0,95 mm au-dessus des électrolytiques de la Drive.
- **Coudes vers la PMP** (`Coude_PMP_*_r07`, Cu 2 mm) : **barres plates** posées sur la semelle et sur le dessus de la
  PMP (y 30,05 → 32,05) jusqu'à JB3 (x −11,17 → −2,17) et JB4 (x 21,33 → 31,33). Aucun pli.
- **Visserie** : sur la semelle, vis M4 verticales par le dessus, taraudées dans les 3 mm de la semelle (≈ 4 filets).
  JB3 / JB4 : vis M4 par le dessus du coude et écrou sous la PMP (les composants de la carte de contrôle en dessous
  sont bas). JB1 / JB2 : vis M4 par le dessus de la carte de contrôle, taraudée dans les 2 mm du coude (≈ 3 filets,
  pas de place pour un écrou dessous) : serrer modérément ou prendre un coude en laiton.
- JB3 et JB4 ont été décalés (au lieu d'être à la verticale de JB1 / JB2) pour que chaque coude ait sa propre place
  sur la semelle. Sections : 2 × 8 à 16 mm² de cuivre pour ≈ 6,5 A (carte de contrôle) et ≈ 7 A (PMP).
- **Contrôle d'interférences SolidWorks** (cartes, épines, coudes, Drive r07) : rien d'autre que les contacts voulus
  (barrette femelle J3B enfichée sur J3, vis dans leurs trous, épine sur la barrette r05). Vues :
  [`../carte_facade/doc/mecanique_V5/`](../carte_facade/doc/mecanique_V5/) (`V5g_pile_r07_*.png`).

**Hauteurs.** Drive face B y 1,4 → carte de contrôle face B y 14,94 (J3 standard + femelle 11 mm, entretoises
13,54 mm) → face haute 16,54 → **entretoises 12 mm** → PMP face B y 28,54 (dessus 30,05). Plus hauts composants
du dessus de la carte de contrôle : C24 10,5, L16 ≈ 10 → 27,0, soit 1,5 mm sous la PMP.

**Trous.** Carte de contrôle : H5 retiré (il tombait sur J3B) ; **H2 (139,88 ; 141,40), H7 (163,48 ; 102,90),
H8 (163,48 ; 60,40)** ajoutés en face des entretoises de la Drive ; H3, H4, H6 gardés pour les entretoises vers la PMP
(H15, H12, H14 de la PMP). H11 de la PMP n'a plus de vis-à-vis.

**Ce qui reste à router** (détail dans les README des cartes) : piste +24V F.Cu coupée par H2 ; 3 pistes internes
sous J3B (I2C_PMP_SDA et BAT_P en In1, BAT_MID en In2) ; CANH/CANL de J3B ; BAT de la PMP jusqu'à JB3 ;
ESTOP_BSR n'a plus de broche (il n'était câblé à rien côté Drive : J9 broche 4 sans net).

**SolidWorks (fait)** : Drive r07, carte de contrôle et PMP r07 posées tournées dans
`SmartKnob_KHEPRI_175_TDB.SLDASM` ([`outils/sw_pile_r07.py`](outils/sw_pile_r07.py)), épines et coudes posés
([`outils/v5_busdc_r07.py`](outils/v5_busdc_r07.py)). Les STEP r07 des cartes ne sont pas versionnés ici (fichiers
lourds générés : release ou drive, voir le handbook) ; ils sont sur le PC dans `BSR_Drive_KiCad\step_r07`.

**⚠ Problème de hauteur qui reste (PMP dans l'octogone).** Le contour intérieur de la tôle impose
|x − 17,33| + y ≤ 67,18 et y ≤ 40. Avec la PMP à y 28,54 → 30,05 :
- ses 4 condensateurs polymère **PCR1J101MCL1GS (12,8 mm)**, C48, C51, C55, C57, monteraient à y ≈ 42,9 : au-dessus
  du plafond (40) et en plein dans les pans coupés (ils sont au bord, |x − 17,33| ≈ 30 à 36) ; L2 (CMLB135T) aussi ;
- J8 (JST PH, 7,6 mm) au bord opposé dépasse de ≈ 7,5 mm dans le pan coupé ;
- les coins de la PMP (80 mm de large) touchent les pans coupés de ≈ 2,9 mm : il faudrait la réduire à
  x 107 → 181 (repère KiCad).
L'ancienne pile (PMP à y 36) avait le même défaut, masqué parce que les tôles sont cachées dans l'assemblage (donc
ignorées par le contrôle d'interférences). Pistes : condensateurs plus bas (≤ 8 mm, ou céramiques), PMP retournée
avec ses gros composants dessous si la carte de contrôle a la place en face, ou PMP sortie de la pile.


### Pile r06 : BSR Drive ↔ carte de contrôle sans XT60 (3 décembre 2026)

- **Pourquoi pas J3 pour le CAN :** sur la carte de contrôle, les broches 1 à 5 de J3 (VCC, GND, CAN_H, CAN_L, GND)
  tombent exactement sous le convertisseur 24 V du faisceau (U43, L16 XAL1510, Q18, C76/C77). Une barrette
  traversante y est impossible sans déplacer ce bloc. Le CAN passe donc par le même connecteur que la puissance, là où il
  arrivait déjà sur les deux cartes (anciennes broches 1/2 de la XT60).
- **Connecteur :** une seule famille au pas de 2,54 mm. Mâle 2 × 10 standard sur la Drive (isolant 2,54, broche 6 mm) ;
  femelle 2 × 10 **haute (corps 11 mm)** sur la carte de contrôle, soit **13,5 mm entre cartes au lieu de 22,1 mm**
  avec la XT60. Le plus haut composant de la Drive côté pile est un électrolytique 10 × 10,5 (dessus à 10,5 mm) ;
  il reste environ 1,4 mm sous les pattes traversantes de la carte de contrôle (≈ 1,6 mm).
- **Courant :** 8 broches par polarité, 3 A par broche au catalogue courant → 24 A nominaux, environ 12 A en déclassant de
  moitié pour 8 broches voisines chargées. Besoin de la carte de contrôle : environ 6,5 A au pire (24 V / 10 A du
  faisceau à 44 V et le reste).
- **Carte de contrôle :** J17 XT60 2+4 remplacée par une barrette femelle 2 × 10 à la position miroir
  ([`../carte_controle/outils_pile/`](../carte_controle/outils_pile/), repère vérifié sur les 4 trous communs :
  x_ctrl = 249,03 − Y_drive, y_ctrl = 238,05 − X_drive). Le routage d'origine passait entre les broches de la
  XT60 : 14 courts-circuits avec des pistes (+24V, CANH, FAN_TACH, +3.3V, ESTOP_BSR) et R121 sont à reprendre. Le
  signal ESTOP_BSR (ancienne broche 4) n'a plus de broche : il n'était de toute façon câblé à rien côté Drive.
- **Carte PMP :** sa XT60 J7, à la même position, n'a plus de vis-à-vis. Il faudra la même barrette, ou une barrette
  « stacking » sur la carte de contrôle si la PMP doit prendre le bus à travers elle.

### Import de la r05 dans SolidWorks (3 décembre 2026)

Cette fois, l'import du STEP r05 a réussi (26 s). L'assemblage avait d'abord été enregistré et fermé
([`carte_facade/outils/sw_fermer_tout.py`](../carte_facade/outils/sw_fermer_tout.py)), puis le STEP a été importé seul
([`outils/sw_drive_iter.py`](outils/sw_drive_iter.py) r05 a/b/c).

- La carte r05 remplace la r02b dans l'assemblage. La languette simplifiée a été retirée, puisque la vraie carte la porte.
- **Interférences de la Drive : plus que des contacts de surface (0,03 à 0,05 mm³)**, bornes REDCUBE et vis M3 contre
  le PCB. Les contacts rondelles/passifs, vis M3/passifs et J2/C1210 contre le relief du dissipateur ont disparu. Aucune
  interférence entre la carte et le dissipateur : pas de perçage ni de poche supplémentaire nécessaire.
- Dissipateur : les 10 bossages sont maintenant de vrais taraudages M3 (zone filetée Ø3 sur 6 mm et avant-trou Ø2,5
  jusqu'à 8,5 mm, [`dissip_taraudages.py`](../carte_facade/outils/dissip_taraudages.py)). Le générateur `dissipateur.py`
  fait la même chose.
- Liste d'achats de la visserie de tout l'instrument :
  [`carte_facade/doc/Achats_visserie_instrument_KHEPRI.docx`](../carte_facade/doc/Achats_visserie_instrument_KHEPRI.docx).

### Visserie (2 décembre 2026)

Modélisée dans SolidWorks ([`carte_facade/outils/visserie.py`](../carte_facade/outils/visserie.py),
[`v5_visserie.py`](../carte_facade/outils/v5_visserie.py), vues `carte_facade/doc/mecanique_V5/V5f_visserie_*.png`) :

| Usage | Pièce | Qté |
|---|---|---|
| Drive sur les bossages du dissipateur (H2 à H12) | vis M3×8 ISO 7380 + rondelle isolante M3×7×1 | 10 + 10 |
| Barrettes de phase sur les bornes REDCUBE M4 | vis M4×6 ISO 7380 | 6 |
| Barrettes DC sur les bornes REDCUBE M4 | vis M4×6 ISO 7380 | 6 |
| Barrettes de phase sur les goujons M6 des embases | écrou M6 mince DIN 439 laiton | 6 |
| Barrettes DC sur les goujons M8 des embases | écrou M8 laiton | 2 |

Les perçages des bossages du dissipateur passent de 3,5 à 8,5 mm de profondeur (à percer Ø2,5 et tarauder M3 sur
6 mm), ce qui laisse 5,1 mm en prise pour la M3×8. Contrôle d'interférences : aucune vis ne touche le dissipateur ni les
écrous. Les contacts restants viennent de la carte r02b encore dans l'assemblage : vis de phase dans le PCB, qui n'a pas
de trou à cet endroit en r02b (r03 et suivantes ont un trou Ø4,5), et têtes M3 contre des passifs déplacés en r05.

Guide de reprise du routage pour Halil (Word) : `doc/BSR_Drive_r05_reprise_routage_Halil.docx` (historique).

### État r05 dans l'instrument (2 décembre 2026)

Vues : `carte_facade/doc/mecanique_V5/V5e_busdc_*.png`. Pièces : `carte_facade/outils/bus_dc_r05.py` (macros) et
`v5_busdc_r05.py` (placement, interférences, vues). La carte r05 n'est pas importée dans SolidWorks, parce que l'import
d'un STEP le ferme. La languette, les bornes, les vis et les barrettes sont des pièces séparées, aux cotes de r05.

- **Barrettes cintrées** : cuivre de 3 mm, pli à 90° avec rayon intérieur 3 mm (= épaisseur) et rayon extérieur 6 mm.
  - La partie horizontale repose sur les 3 bornes (y 4,4 à 7,4).
  - La partie verticale est serrée contre l'épaulement du goujon M8 de l'embase SurLok.
- **Bornes CMS M4 h3** plutôt que M5 h5 : avec des bornes de 5 mm, les têtes de vis seraient montées dans l'écrou M8.
  - Avec h3 et des vis ISO 7380 M4×6, le haut des têtes est à y 9,6, sous le plat inférieur de l'écrou (posé plat en
    bas, y 10,5) : il reste 0,9 mm.
  - On passe de 2 × 70 A à **3 × 50 A = 150 A par polarité**, pour environ 143 A estimés.
  - C'est la même référence que les bornes de phase.
- **Interférences** : aucune entre la languette, les bornes, les vis, les barrettes, les écrous et les embases. Il n'y a
  que des contacts de surface (tête de vis sur barrette, borne sur PCB).

### État r04 dans l'instrument (2 décembre 2026)

Vues : `carte_facade/doc/mecanique_V5/V5d_busdc_*.png`. Pièces : `carte_facade/outils/bus_dc.py` (macros) et
`v5_busdc.py` (placement SolidWorks). STEP r04 exporté mais pas importé (l'import de STEP ferme SolidWorks) :
languette, bornes et barrettes placées comme pièces séparées.

- **Rondelles isolantes** : les trous H2-H12 tombent pile sur les 10 bossages du dissipateur ; H1 n'a pas de
  bossage en face → rondelle H1 supprimée (c'était le chevauchement H1/H5). 10 rondelles restent.
- **Bus DC** : barrettes cuivre en L (3 mm) des bornes M5 jusqu'aux goujons M8 des embases SurLok 8 mm, écrou
  laiton M8. Aucune interférence (languette, bornes, barrettes, écrous, embases).
- **Composants dans les keep-out**, à déplacer à la main (pistes) à la prochaine passe KiCad :
  - côté F (rondelle) : H9 C79, C40, FID3 ; H12 C55, C82 ; H5 R63, C85 ; H3 C44, R60 ; H2 R62 ;
    H8 R71, R74, C97 ; H7 C92, R69 ; H6 R68, C87 ;
  - côté B (tête de vis) : C11, C14, C21, C26 (H2) ; C16 (H12) ; C60, L2, C13 (H9) ; C18 (H3) ;
    **J1 (USB-C ajouté par Halil) en plein sur H10**.
- Le DRC ne signale pas ces conflits : les empreintes importées d'Altium n'ont pas de courtyard.
- Courant : ~143 A DC estimé contre 2 × 70 A par polarité ; phases ~61 A contre 50 A (REDCUBE M4) : à revoir
  avec le vrai profil de vol.

### État r03 dans l'instrument (2 décembre 2026)

Vues : `carte_facade/doc/mecanique_V5/V5c_triangle_*.png`. L'import du STEP r03 ferme SolidWorks (deux fois de
suite) : le contrôle a été fait avec la Drive r02b déjà dans l'assemblage (même géométrie hors pastilles de phase),
remontée de 0,91 mm ([`outils/sw_r03_move.py`](outils/sw_r03_move.py)).

- **Embases, fiches, barrettes, entretoises, écrous, bornes REDCUBE, tôles : aucune interférence.** Les bornes ne
  touchent le PCB que de 0,05 mm³ (tolérance d'épaisseur du modèle).
- Rondelles M3×7×1 : H1 et H5 se chevauchent (trous à 4,7 mm l'un de l'autre, un seul des deux sert sans doute
  de fixation) ; plusieurs rondelles Ø7 mordent des passifs 0603/1206 voisins des trous (0,1 à 2,4 mm³) :
  rondelle Ø6 ou dégagement à vérifier sur la vraie carte.
- Toujours au contact du relief du dissipateur : J2 (en-tête 6 broches, 1,7 mm³ par broche) et un C1210
  (4,3 mm³) : DNP ou poche dans le relief, à décider.
- Non modélisé : têtes des vis de fixation de la Drive (H6, H7 au voisinage des barrettes en biais).

### État r02 dans l'instrument

- La carte se place exactement à la place de l'ancien modèle Altium (même encombrement en x, z et côté
  MOSFET).
- **J2** (en-tête 6 broches, côté MOSFET) touche le dissipateur : à passer en DNP ou à loger dans une
  poche du relief.
- Petits contacts (0,1 à 7,5 mm³) entre le relief du dissipateur et des passifs côté MOSFET (C1210,
  R1206, 0603, D_SMA) : hauteurs des modèles génériques ; à vérifier sur la vraie carte.
- Les barrettes de phase mordent 0,35 mm dans le PCB (épaisseur réelle du stackup : 1,99 mm) :
  entretoises à rallonger.
- Bornes de phase actuelles (repère Altium, mm) : moteur 3 : J18 C x 26,0 / J17 B x 35,5 /
  J16 A x 45,0 ; moteur 2 : J13 C x 104,5 / J12 B x 114,0 / J11 A x 123,5 ; toutes à y 4,5.
  DC : J22 PGND x 67,0, J21 DC+ x 78,5. Les embases de l'instrument tombent à x 10,5 / 34,5 / 58,5 /
  82,5 / 106,5 / 130,5 : prochaine étape, choisir entre déplacer les bornes (reprise des zones de
  puissance) ou des barrettes coudées qui rejoignent les bornes existantes.
