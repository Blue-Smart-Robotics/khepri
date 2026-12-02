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
| r04 | **Languette bus DC de 14 mm** au bout opposé au XT90 (Edge.Cuts prolongé, carte X 78,25 → 232,78), zones PGND / DCBUS sur F, B et couches internes ; **4 bornes REDCUBE WP-SMBU 7466005** (M5, Ø9, h 5, 70 A) côté pile : JDC1-JDC2 PGND, JDC3-JDC4 DCBUS (2 × 70 A par polarité). **20 zones keep-out** (pas de composant) autour des trous H2-H12 : Ø8 côté F (rondelle Ø7), Ø6,5 côté B (tête de vis). DRC : 808 violations (héritées), 0 non connecté. Script [`outils/r04c.py`](outils/r04c.py), analyse [`outils/analyse_r04.py`](outils/analyse_r04.py). | voir « État r04 » |
| r03 | **Bornes de phase J11-J13, J16-J18 → Würth REDCUBE WP-SMBU 746600430** (M4, Ø7, h 3, 50 A), sur B.Cu (côté pile), décalées de 1 mm vers l'intérieur (y Altium 5,5) ; pastille Ø8 à trou métallisé Ø4,5 (empreinte provisoire, à caler sur le dessin Würth). DRC : 0 non connecté, aucune violation sur les nouvelles bornes. Placement SolidWorks : face F (MOSFET) à y −0,5 sur rondelles isolantes M3×7×1. | voir « État r03 » |
| r02 | **J14, J19, J23 (borniers à vis 7,62 mm, côté MOSFET, au bord) en DNP** : ils tomberaient contre le dissipateur ; phases et DC passent par les pastilles à cosse M3. Orientation du modèle de J3 corrigée. | voir ci-dessous |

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
