# BSR Drive — variante instrument KHEPRI (KiCad)

Version **KiCad 9** de la BSR Drive v3.7, modifiée pour l'instrument de vol. La carte de
référence reste dans le sous-module [`../bsr-drive/`](../bsr-drive/) (Altium,
`hardware/bsr-drive-v3.7/`), qu'on **ne modifie pas** ici.

## Origine

- Routage Altium du **3 novembre 2026** (Halil), dépôt Bsr-drive, branche `bsr-v3.7`,
  commit `a53723c` (`hardware/bsr-drive-v3.7/PCB.PcbDoc`).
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
| r06 | **Liaison de pile sans XT60** : J9 (XT60 2+4) retirée ; **J30, barrette mâle 2 × 10 au pas de 2,54** au même endroit (face B, X 80,7 / 83,2, Y 103,5 → 126,4) : 8 broches PGND (côté USB-C), 8 DCBUS, une rangée CAN_L / CAN_H, une rangée GND. Puissance et CAN de la carte de contrôle passent par là ; la Drive est alimentée par les barrettes du bus DC. Pistes CAN de l'ancienne J9 supprimées : **CAN_H / CAN_L à router jusqu'à J30**. DRC : pas de nouveau court-circuit, 31 non connectés (27 de r05 + CAN). [`outils/r06_pile.py`](outils/r06_pile.py), [`outils/r06_pile_fill.py`](outils/r06_pile_fill.py). | voir « Pile r06 » |
| r05 | **25 composants déplacés hors des zones de vissage** (rondelles côté F, têtes de vis côté B), dont J1 USB-C (+2,5 mm le long du bord) et C79 (posé sur la languette). **Routage d'origine conservé**, repères sur User.Comments, liste dans [`REPRISE_ROUTAGE_r05.md`](REPRISE_ROUTAGE_r05.md). **Bus DC : languette de 16 mm, 6 bornes CMS REDCUBE 746600430 (M4, 50 A), 3 par polarité en triangle** (150 A par polarité), pastille Ø8 avec trou métallisé Ø4,5 au centre, 111 vias de couture. DRC : 27 non connectés (à router), courts-circuits volontaires listés. Scripts [`outils/r05.py`](outils/r05.py), [`outils/deplacements2.py`](outils/deplacements2.py). | voir « État r05 » |
| r04 | **Languette bus DC de 14 mm** au bout opposé au XT90 (Edge.Cuts prolongé, carte X 78,25 → 232,78), zones PGND / DCBUS sur F, B et couches internes ; **4 bornes REDCUBE WP-SMBU 7466005** (M5, Ø9, h 5, 70 A) côté pile : JDC1-JDC2 PGND, JDC3-JDC4 DCBUS (2 × 70 A par polarité). **20 zones keep-out** (pas de composant) autour des trous H2-H12 : Ø8 côté F (rondelle Ø7), Ø6,5 côté B (tête de vis). DRC : 808 violations (héritées), 0 non connecté. Script [`outils/r04c.py`](outils/r04c.py), analyse [`outils/analyse_r04.py`](outils/analyse_r04.py). | voir « État r04 » |
| r03 | **Bornes de phase J11-J13, J16-J18 → Würth REDCUBE WP-SMBU 746600430** (M4, Ø7, h 3, 50 A), sur B.Cu (côté pile), décalées de 1 mm vers l'intérieur (y Altium 5,5) ; pastille Ø8 à trou métallisé Ø4,5 (empreinte provisoire, à caler sur le dessin Würth). DRC : 0 non connecté, aucune violation sur les nouvelles bornes. Placement SolidWorks : face F (MOSFET) à y −0,5 sur rondelles isolantes M3×7×1. | voir « État r03 » |
| r02 | **J14, J19, J23 (borniers à vis 7,62 mm, côté MOSFET, au bord) en DNP** : ils tomberaient contre le dissipateur ; phases et DC passent par les pastilles à cosse M3. Orientation du modèle de J3 corrigée. | voir ci-dessous |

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

Guide de reprise du routage pour Halil (Word) : [`doc/BSR_Drive_r05_reprise_routage_Halil.docx`](doc/BSR_Drive_r05_reprise_routage_Halil.docx).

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
