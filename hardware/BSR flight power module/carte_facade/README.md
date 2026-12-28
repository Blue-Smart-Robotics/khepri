# Carte façade KHEPRI — smart knob + écran 1,64" sur un seul PCB octogonal

> ## État r21 (24 décembre 2026) — prévaut sur la suite
>
> **Fichiers à fabriquer : [`../fabrication/`](../fabrication/README.md).** Le texte plus bas est l'historique des révisions ; s'il contredit cet encadré, c'est cet encadré qui est juste.
>
> - Carte **entièrement routée** : 0 erreur de règles, 0 liaison manquante, schéma et circuit identiques.
> - **VEML7700 (`U106`) déplacé** en (138,87 ; 66,6). L'ancien emplacement était caché derrière le tableau de bord. Un jonc PMMA Ø 3 dans le capot lui amène la lumière, au-dessus du bouton.
> - **Antenne 2,4 GHz déplacée devant la carte**, collée sur une nervure du capot ; son câble passe par le trou `H109` (Ø 3,5, en (146 ; 80)). Derrière la carte, le boîtier en aluminium l'aurait blindée.
> - Prise USB-C `J105` : empreinte définitive GCT USB4725-03-C-KIT, en (145,67 ; 133,4). Faisceau de charge `J106` en 4 fils AWG 20 avec fiche Nano-Fit volante (W04a, W04b).
> - `SW103` : borne 1 = `SW_PROP_MARCHE`, borne 3 = `SW_PROP_COUPE`.
> - Liaisons série, vues du STM32 : `CTRL_TX1` = PA3 (réception), `CTRL_RX1` = PA2 (émission) ; `S175_TX` = PB7 (réception), `S175_RX` = PB6 (émission). Les noms des signaux sont ceux de l'autre carte.
> - Vis du tableau de bord : **M4 × 8**. Aucun cuivre sous les 3 vis du moteur ; leurs trous (`H105` à `H107`) passent de Ø 1,7 à **Ø 1,9 mm** pour que les 3 vis M1,6 tombent en face sans reprise.
> - Capot, plaque de fond, tôles et fond arrière : ne plus utiliser les anciens exports de `doc/`, prendre ceux de `../fabrication/`.

Carte posée derrière la façade de l'instrument de vol (BSR Flight Power Module). Elle réunit sur un
seul circuit :

- le **smart knob** (dérivé du SmartKnob de scottbez1) : moteur BLDC piloté en FOC par un
  **STM32G431**, étage de puissance **TMC6300**, capteur d'angle magnétique **MT6701**, jauges de
  contrainte lues par un **HX711** (appui sur le bouton), liaison vers l'anneau de **16 LED SK6812**
  latérales (carte dédiée depuis la r20, [`../carte_led_anneau`](../carte_led_anneau/README.md)) et
  capteur de lumière **VEML7700** ;
- l'**écran AMOLED 1,64"** (repris du dépôt `bluesmart-robotics/ecran-1-64-inch`) : ESP32-S3-MINI-1U,
  nappe de la dalle et du tactile, abaisseur 3,3 V, programmation par Tag-Connect.

L'écran rond 1,75" n'est **pas** sur cette carte : il vit sous le bouton, sur sa propre carte
([`../ecran_rond_1.75/`](../ecran_rond_1.75/)), et se branche ici par J102.

État : **v0.1 — schéma complet (ERC : 0 erreur, 0 avertissement), PCB 4 couches placé et routé à
environ 95 %. Il reste 16 liaisons à finir à la main** (liste au § « Ce qui reste à faire »).
Rien n'a encore été fabriqué. **r16** : la prise USB-C de façade transporte aussi les données USB, vers les 3 ESP32 et
les 2 STM32 de l'instrument (isolateur + hub 4 ports, § « USB de données par la prise de façade ») : schéma fait,
composants placés, **à router**.

## Contenu

| Fichier | Rôle |
|---|---|
| `carte_facade.kicad_pro` / `.kicad_sch` | Projet KiCad 9.0.6 ; feuille racine + 10 sous-feuilles |
| `connecteurs_facade.kicad_sch` | J101 vers la carte de contrôle (GH 14 depuis r16), J102 vers l'écran 1,75" (PH 6 depuis r16), TVS, trous de fixation |
| `usb.kicad_sch` | (r16) prise USB-C J105, TVS D118, pastilles J106, ESD U204, isolateur U201, régulateur U202, hub U203 |
| `commandes.kicad_sch` | (r16, report au schéma des pièces posées en r14 ; r19 : SW101 + SW102 → un 7211 à trois positions) inverseurs SW101, SW103, J107 |
| `stm32.kicad_sch` | STM32G431CBU6, découplage, VDDA filtré, LED d'état, SWD (J103) |
| `haptique.kicad_sch` | TMC6300 + connecteur moteur, MT6701, HX711 + 4 jauges en pont, alimentation analogique |
| `leds.kicad_sch` | (r20) pastilles J108 vers la carte anneau LED, adaptateur de niveau SN74LV1T34 (U105, C149), VEML7700 ; les 8 LED D110 à D117 et leurs condensateurs C150 à C157 ont été retirés |
| `abaisseur.kicad_sch`, `module.kicad_sch`, `ecran.kicad_sch`, `programmation.kicad_sch` | Feuilles reprises telles quelles de la carte 1,64" (TLV62569, ESP32-S3-MINI-1U, nappe dalle/tactile, TC2030) |
| `carte_facade.kicad_pcb` | PCB octogonal 80 mm / 95 mm, 4 couches, 117 empreintes (r20) |
| `lib/` | Symboles, empreintes et modèles 3D propres (`facade` : SmartKnob ; `edolly` : carte 1,64") |
| `netlist.xml`, `erc.rpt` | Netlist exportée par KiCad et rapport ERC |
| `doc/` | Rendus 3D des deux faces, cuivre routé, plan de placement, STEP de la carte, vues de la maquette V4 |
| `outils/` | Scripts Python (pcbnew) qui ont placé et routé la carte, rapport DRC (`drc.json`) ; r20 : `anneau_r20_sch.py`, `anneau_r20_pcb.py`, `anneau_r20_plan.json`, rapport `drc_facade_r20.json` |

## Géométrie et mécanique

- **Contour** : celui de l'instrument, un **octogone** : carré de 80 × 80 mm dont chaque coin est coupé
  à 45° (coins arrondis à 1 mm), avec **95 mm entre deux pans coupés opposés** (l'instrument fait 97 mm ; il reste 1 mm de
  chaque côté pour la tôle de fermeture). Les pans coupés mesurent environ 18 mm. Centré sur le centre
  du rond de 80 mm de l'instrument : dans KiCad, la carte va de 110 à 190 en x et de 60 à 140 en y,
  centre (150 ; 100).
- **Axe du bouton** : décalé vers la gauche, en **(132,67 ; 100)**. Le MT6701 est dans l'axe, face
  avant. Jusqu'en r19, les 8 LED et leurs condensateurs reprenaient le cercle du SmartKnob d'origine ; depuis la r20,
  l'anneau (16 LED) est une carte dédiée dans la gorge du capot, de même centre (r 17,4 à 21,4 mm).
- **Écran 1,64"** : décalé vers la droite. Son connecteur de nappe **J9** (Panasonic AXE530127,
  30 points au pas de 0,4 mm) est en **(171,35 ; 97,73)**, face avant, sous la dalle.
  La queue de la nappe de la dalle s'y branche directement, en Z (§ « Nappe de la dalle 1,64" ») : **position
  confirmée** sur la vraie dalle (même place que sur le module 1,64" seul, le Z est simplement moins serré).
- **Trous** : M2 en (132,67 ; 70,2), (132,67 ; 129,8), (185 ; 82) et (184 ; 118) ; ce sont les 4 vis qui
  serrent plaque de fond, PCB et capot. Trois trous M1,6 pour le moteur autour de l'axe, comme sur le
  SmartKnob. Avec le passage à l'octogone, H103 et H104 ont quitté les coins, et le VEML7700 (U106,
  avec C158) et le Tag-Connect J103 ont été rentrés dans le contour.
- **Face avant (F)** : seulement ce qui doit voir la façade ou le bouton : MT6701, pastilles J108 (fils de
  l'anneau), VEML7700, J9, J102. Aucun composant face avant dans un rayon de 24 mm autour de l'axe, hors capteur et
  pastilles J108.
- **Face arrière (B)** : tout le reste (STM32, TMC6300, HX711, ESP32, alimentation, connecteurs).

### Intégration mécanique (SolidWorks, version V4)

La carte est intégrée dans la maquette SolidWorks du bouton (dossier `Smart Knob Facade\V4_Carte_facade` sur
le PC « Gen 4 », copie de la V3 « tableau de bord ») :

- la carte (STEP exporté de KiCad, [`doc/carte_facade.step`](doc/carte_facade.step)) remplace le PCB du
  SmartKnob **et** la carte du module Waveshare 1,64" ; il ne reste que la dalle 1,64", dont la nappe
  part en Z jusqu'à J9 (queue dessinée en r15b, `Nappe_Dalle_164`) ;
- **contour octogonal** (80 mm entre côtés droits, 95 mm entre pans coupés) pour le capot, la carte et
  la plaque de fond ; la tôle de l'instrument vient fermer les côtés. La façade reste un disque de
  79,6 mm qui affleure dans le trou de 80 mm du tableau ;
- **capot** (`Capot_Facade_Octo`) : façade, rebord d'appui sur l'arrière du tableau (aux pans coupés),
  4 bossages qui descendent sur le PCB avec un **insert M2** chacun, avant-trous de 3,5 mm pour les vis
  M4 du tableau (vis à former : un insert M4 ne tient plus dans les pans coupés) ;
- **plaque de fond** (`Plaque_Fond_Octo`) : plots d'appui sous les 4 vis seulement (le PCB fléchit entre
  les vis pour les jauges), lamages pour les têtes, ouvertures pour J101 (faisceau), l'ESP32 (câble
  d'antenne), J104 (moteur) et les deux Tag-Connect (programmation sans démontage) ;
- **assemblage** : 4 vis M2 × 8 ISO 7380 passées par-dessous traversent la plaque et le PCB et se
  vissent dans les inserts du capot. Plus de vis M3 ni d'écrous ;
- **tôles de fermeture** : deux demi-tôles de 1 mm, 219 mm de long (elles couvrent le dissipateur, le
  ventilateur et le fond arrière), plaquées sur l'octogone (82 mm / 97 mm à l'extérieur). Elles se
  rejoignent sur les côtés verticaux à 10 mm des cassures, en haut à droite et en bas à gauche. La tôle
  du bas a la forme de celle du haut tournée de 180°. Chacune tient par :
  - 5 vis fraisées M2,5 × 6 (tête Ø5), une par face, dans des inserts M2,5 noyés dans le capot ;
  - 5 autres vis placées au même endroit, en miroir, dans le fond arrière ;
  - 3 vis dans le flanc du dissipateur.

  Les tôles diffèrent seulement par ces 3 derniers trous : à y −8,75, ils ne se correspondent pas par
  la rotation. Il y a donc deux pièces, `Tole_Demi_Octo_Haut` et `Tole_Demi_Octo_Bas`, avec chacune son
  développé (flan de 145,7 × 219 mm, plié à 45°, rayon intérieur 1 mm), en DXF et STEP dans
  [`doc/archives/toles/`](doc/archives/toles/) (anciennes, voir `../fabrication/`). Les coins de la carte, du capot et de la plaque sont arrondis à 1 mm pour
  suivre les pliages ;
- **dissipateur** : profilé 80 × 38,5 mm (semelle 11 mm, ailettes 1,4 mm) acheté en barre de 200 mm,
  ailettes vers le bas, de z −20 à −177 mm (20 mm laissés derrière la plaque de fond pour le faisceau).
  Deux exemplaires dans le modèle : la barre telle qu'achetée (référence pour les ordres de découpe) et
  la pièce de l'instrument, avec ses usinages :
  0. mise à longueur à 157 mm, au bout des oreilles de l'ancienne plaque ODrive (21,5 mm enlevés à
     chaque bout de la barre) ;
  1. arêtes basses coupées à 45° pour suivre les pans coupés (jeu 0,5 mm) ;
  2. 6 taraudages M2,5 × 6,5 chanfreinés dans les flancs, au milieu de la semelle fraisée (y −8,75),
     au milieu et aux quarts de la longueur. Il est vissé à travers les tôles par 6 vis fraisées
     M2,5 × 6, 3 par flanc ;
  3. face du haut fraisée à plat de 3,5 mm sur toute sa surface. Le niveau d'arrêt de la fraise est
     celui du dessus de la plaque de base de l'ancienne plaque ODrive de l'E-dolly : cette plaque de base,
     c'est maintenant le dissipateur lui-même. Ne dépassent que :
     - le plateau des MOSFET (2 mm) ;
     - les 10 bossages Ø7 (3,5 mm), percés Ø3 sur 3,5 mm, qui portent l'ODrive.
     
     Les 4 poches (2 mm) sont gardées. La plaque est décalée de 1,33 mm sur la largeur pour que la
     carte de contrôle (80 mm), calée sur la BSR Drive, tombe pile entre les tôles. Deux dégagements
     ont été ajoutés pour la BSR Drive v3.7 (la plaque d'origine visait l'ODrive v3.6) :
     - deux composants de 6,8 × 6 × 2,65 mm qui débordaient de 2,5 mm de leurs encoches ;
     - un composant de 0,6 mm sous le bord d'un bossage. Les contours viennent de la pièce d'origine (Parasolid importé),
     niveau par niveau, dans [`outils/plaque_odrive_niveaux.json`](outils/plaque_odrive_niveaux.json).

  Les ailettes reposent sur la tôle du bas (y −40). La semelle brute va de y −12,5 à −1,5 ; après
  fraisage, son dessus est à −5.
  Générateur : [`outils/dissipateur.py`](outils/dissipateur.py) ;
- **ventilateur** : NMB 3110KL, 80 × 80 × 25 mm (format 8025), modèle constructeur, de z −179 à −204 :
  2 mm de jeu avec le bout du dissipateur, côté étiquette (sortie d'air, bras du moteur) contre le fond.
  Il aspire l'air de l'instrument à travers les ailettes et le rejette au fond. Ses coins sont coupés à
  45° pour entrer dans l'octogone, à 3 mm à l'intérieur des pans des tôles ; ses trous de fixation
  disparaissent avec. Son câble suit le bras du moteur puis la gorge du flanc du cadre et ressort vers
  l'intérieur, en haut, au-dessus du dissipateur ;
- **fond arrière** (plastique, 6,1 mm, z −210,1 à −204) : même octogone que le capot. Il est vissé dans
  les tôles comme le capot, avec 5 vis par tôle placées en miroir des vis avant, donc les tôles restent
  identiques. La sortie d'air est un donut (moyeu plein Ø32, 12 nervures, un anneau à r 27, fentes
  jusqu'à r 38). Le ventilateur s'y **clipse** par 4 crochets souples venus de matière (bras 1,6 × 8 mm,
  26 mm de long) logés dans le jour entre ses coins recoupés et les tôles. Leurs becs (0,7 mm)
  accrochent la cuvette de 0,6 mm de sa bride d'entrée. Le fond et le ventilateur forment un
  sous-ensemble qu'on glisse dans les tôles. STEP : [`doc/archives/fond/`](doc/archives/fond/) (ancien, voir `../fabrication/`). Script d'assemblage :
  [`outils/v4_fond.py`](outils/v4_fond.py) ;
- **pile BSR** (STEP de [`../../models 3d/`](../../models%203d/), script
  [`outils/pile_place.py`](outils/pile_place.py)) : la BSR Drive est posée côté MOSFET sur les 10
  bossages ; ses trous M3 tombent exactement sur eux. La carte de contrôle est au-dessus (XT60 J9/J17 et
  trous M3 communs), et la PMP au-dessus encore. La hauteur de l'XT60 2+4 accouplée est **estimée** à
  23 mm de carte à carte, à mesurer. Dans cette configuration, la pile **ne rentre pas** :
  - la PMP coupe les pans coupés du haut ;
  - les composants de bord de la carte de contrôle (JST, XAL1510) touchent les pans.
  
  La carte de 80 mm ne peut être que là où l'octogone a ses 80 mm, c'est-à-dire sous y ≈ +26,8, et ses
  composants de bord doivent rester sous |x| + y ≤ 67. Voir les points ouverts.
- contrôle d'interférence : aucune collision entre la carte, le capot, la plaque, les tôles, le
  dissipateur, le ventilateur et le fond ; seuls restent les serrages voulus des inserts et des vis à
  former.

- **connecteurs sous l'instrument** (vue : [`doc/connecteurs/Planche_connecteurs.png`](doc/connecteurs/Planche_connecteurs.png)) :
  - Deutsch : STEP officiels TE pour DTM04-08PA-E005 et DTM04-08PB-E005 (Hall et thermistance, moteurs
    gauche et droit, clés A et B) et DTM04-6P-E005 (CAN) ;
  - SurLok Plus : aucun modèle 3D public (DigiKey, RS, SnapMagic et le site Amphenol vérifiés le
    1er décembre 2026). Les STEP ont été demandés à Amphenol (tech@amphenol-aio.com). En attendant,
    [`outils/connecteurs_surlok.py`](outils/connecteurs_surlok.py) génère des modèles **simplifiés
    d'encombrement**, colorés et avec la clavette au bon angle : 12 embases 3,6 mm (SLPHIRM…, bus bar
    et vissées, orange / noir / rouge, clavettes 20° et 30°) et 4 embases 8,0 mm (SLPIRB…, rouge en
    clavette 0, noir en clavette 1). Les longueurs hors-tout et la platine 8 mm viennent du catalogue,
    le reste est **estimé** ; ils sont à remplacer par les vrais modèles dès réception.

- **liaisons de puissance (posées le 1er décembre 2026)** : embases sous l'instrument, sur le fond plat
  de la tôle du bas, reliées à la BSR Drive par des **colonnes de cuivre droites** qui traversent le
  dissipateur. Positions dans [`outils/connexions.json`](outils/connexions.json), script
  [`outils/v4_connexions.py`](outils/v4_connexions.py) :
  - **phases** : 6 SurLok 3,6 mm vissées (goujon M6), en une rangée à 20 mm à gauche de l'axe. Elles
    sont placées entre les bossages, aux seuls endroits où ni le plateau des MOSFET ni un bossage ne
    gêne : z −50, −68,5 et −93 pour le moteur gauche (clavette 20°), z −111,5, −132 et −150,5 pour le
    moteur droit (clavette 30°). Couleurs orange / noir / rouge. Colonne Cu Ø7 × 29,5 (M6 en bas, M4
    en haut), passage Ø11 et lamage Ø13 côté ailettes ;
  - **bus DC (provisoire)** : 2 SurLok 8 mm vissées (goujon M8) côte à côte à l'avant, à 10 mm à droite
    de l'axe (+ à z −30,5, − à z −64,5). Leurs goujons s'arrêtent dans une poche Ø20 fraisée dans les
    ailettes. La liaison à la Drive sera refaite avec le futur PCB, qui aura ses terminaisons DC de ce
    côté ;
  - **Deutsch** : 2 DTM 8 voies (Hall + thermistance gauche et droite, z −98 et −131) et le DTM 6 voies
    (CAN, z −160,5), à 14 mm à droite. Leurs faisceaux remontent par des fentes oblongues du dissipateur qui débouchent entre le
    bord de la Drive et la tôle ;
  - **à modifier sur la BSR Drive** : pastilles de phase à déplacer au droit des colonnes, sur
    la face côté MOSFET, avec un trou M4 et une vis par le dessus. Les colonnes
    passent dans des gaines isolantes (PTFE ou PA) : il y a 58 V entre le cuivre et l'aluminium ;
  - **tôles** : deux tôles différentes. La tôle du bas porte les découpes des embases (phases : Ø12,5 +
    2 trous Ø3,2 en diagonale ; DC : Ø18,4 + 4 trous Ø4,5 ; Deutsch : fenêtres 14 × 26 et 14 × 18).
    La platine des embases 3,6 mm est **estimée** carrée de 18 mm : elle peut déborder d'environ 1,8 mm
    du fond plat, à vérifier sur le plan Amphenol ;
  - **contrôle d'interférence** : 32 interférences dans l'assemblage, dont seulement les 6 contacts
    voulus goujon M6 / colonne (107,99 mm³ chacun). Aucune collision des embases, des colonnes ou des
    Deutsch avec la Drive, le dissipateur ou les tôles. Vues :
    [`V4_connecteurs_dessous.png`](doc/mecanique_V4/V4_connecteurs_dessous.png),
    [`V4_connecteurs_gauche_sans_toles.png`](doc/mecanique_V4/V4_connecteurs_gauche_sans_toles.png),
    [`V4_connecteurs_iso_sans_toles.png`](doc/mecanique_V4/V4_connecteurs_iso_sans_toles.png) ;
  - **génération** : en tôlerie, la dernière fonction est l'état déplié ; [`outils/swgen.py`](outils/swgen.py)
    coupe désormais dans la fonction précédente. [`outils/tole_cut_fix.py`](outils/tole_cut_fix.py) a
    servi à reprendre la découpe de la tôle du bas par COM.

- **V5 (2 décembre 2026) : ventilateur à l'avant, connecteurs au fond.** Vues : [`doc/mecanique_V5/`](doc/mecanique_V5/),
  script d'assemblage [`outils/v5_ventilo_avant.py`](outils/v5_ventilo_avant.py) (sauvegarde de la V4 sur le PC dans
  `V4_Carte_facade/_sauvegarde_V4_2026-12-02`) :
  - le **ventilateur** est juste derrière la façade (face d'entrée z −15, sortie z −40) et **souffle** dans le
    dissipateur. Il est tenu par un **cadre imprimé** (`Cadre_Ventilateur`) vissé dans les tôles par 10 vis, comme
    la façade et le fond, avec les 4 crochets dans les coins recoupés. L'air entre par des fentes des tôles
    (z −6,5 à −12,5) entre la plaque de façade et le cerceau du cadre ;
  - **dissipateur, BSR Drive, pile et phases reculent de 33 mm** (dissipateur z −53 à −210). C'est la pile qui
    l'impose : la carte de contrôle avançait jusqu'à z −9 ;
  - **tôles de 243 mm (+24 mm)** : il faut 18 mm derrière le dissipateur pour le corps des embases du fond. L'air
    chaud sort par des fentes des tôles entre le dissipateur et le fond (z −212 à −225) ;
  - **fond arrière** = face arrière de l'instrument : 2 SurLok 8 mm (DC, en haut), les 3 Deutsch (Hall gauche,
    CAN, Hall droit, en bas) et 2 prises de pression M5 cannelées pour tube de 4 mm (statique et énergie totale,
    sur les côtés). Positions dans [`outils/connexions.json`](outils/connexions.json) ;
  - **phases** : restent sous l'instrument (6 SurLok 3,6 mm et colonnes de cuivre). Le dissipateur perd les poches
    DC et les fentes des Deutsch ;
  - **fiches câble coudées** (SLPHPM10BS…, modèle simplifié d'encombrement [`outils/fiches_surlok.py`](outils/fiches_surlok.py),
    STEP dans [`doc/connecteurs/fiches_surlok/`](doc/connecteurs/fiches_surlok/)) : tête Ø21,2, 26 mm sous la tôle,
    presse-étoupe Ø16 à 38 mm de l'axe, câble 10 mm² montré sur 40 mm. Lues sur le catalogue (cotes A 21,2 / B 48,6 /
    C 23,1 / D 16 non légendées, interprétation à vérifier). **V5b (2 décembre) : encoche en L.** Les 6 embases sont en une seule rangée
    équidistante (pas de 24 mm, têtes Ø21,2 sans contact) à 30 mm à gauche de l'axe, z −71,5 à −191,5. Elles sont
    plaquées sous la semelle du dissipateur (y −12,5, 2 taraudages M3 par platine) dans une **encoche en L** du coin
    bas-gauche : tôles (fond plat, pan et bas du flanc gauche) et ailettes enlevées de dx −40 à −17,9 et de y −41 à
    −12,5, sur z −59,4 à −203,6. Les fiches coudées sortent vers la gauche et **ne dépassent plus sous l'instrument**
    (point bas à y −38,6). Le corps arrière de l'embase traverse la semelle (alésage Ø13) ; son goujon M6 monte à côté
    du bord de la BSR Drive : entretoise cuivre, barrette cuivre posée sur la pastille de phase au bord de la Drive
    (dx −20,5, là où sont les pastilles d'origine), écrou M6 ([`outils/liaison_phase.py`](outils/liaison_phase.py)).
    Les colonnes de cuivre disparaissent. Les vis des flancs du dissipateur passent entre les phases (z −83,5, −131,5,
    −179,5). Coût thermique : environ 8 des 17 ailettes coupées sur 144 mm. Interférences : aucune pour les embases, les
    fiches, l'encoche ; les barrettes mordent 0,35 mm dans le PCB de la Drive (le modèle de PCB fait ~1,95 mm :
    entretoise à rallonger d'autant) ;
  - **nappe façade → carte de contrôle** : passe dans un des 4 coins, à côté d'un crochet (jour de 3 mm entre le
    coin recoupé du ventilateur et le pan de la tôle, environ 8 mm de large). Le connecteur J101 de la carte
    façade (aujourd'hui en bas, au milieu) est à rapprocher d'un coin, de préférence en haut ;
  - **contrôle d'interférence** : rien entre le ventilateur, le cadre, le dissipateur, la Drive, les connecteurs du
    fond et les tôles (0,09 mm³ entre un bec de crochet et le ventilateur). Restent les serrages voulus (inserts,
    vis à former, goujons de phase dans les colonnes) et la pile qui touche la tôle du haut (point ouvert 7).

Le script qui génère le capot, la plaque, les tôles et la visserie est [`outils/parts_h.py`](outils/parts_h.py) (il produit des
macros SOLIDWORKS). Vues : [`doc/mecanique_V4/`](doc/mecanique_V4/).

Points mécaniques encore ouverts :

1. Détection d'appui : la carte est tenue par 4 vis et fléchit entre elles ; les jauges R143 à R146 sont
   sur l'axe Y du bouton. À valider sur prototype.
2. Câble moteur : J104 est sous le PCB (comme le J1 du SmartKnob d'origine) ; les fils du moteur doivent
   passer de l'autre côté de la carte.
3. Câble J102 → écran 1,75" : trajet à définir.
4. L'**ESP32-S3-MINI-1U** a une antenne externe (connecteur W.FL / MHF III) : le câble sort par la plaque,
   l'emplacement de l'antenne reste à choisir.
5. Crochets du ventilateur (sur le cadre en V5) : les becs n'ont pas encore de chanfrein d'entrée dans le
   modèle, il faut l'ajouter (45°) avant d'imprimer. Le jeu de 1,1 mm entre les bras et les tôles laisse les
   crochets s'ouvrir de 0,7 mm. À valider sur une impression (matière : PETG ou ABS). En V5, prévoir aussi des
   silentblocs : le ventilateur est près des jauges du bouton et du MT6701.
6. Plaque ODrive sur le dissipateur : son sens (connecteurs vers l'avant ou vers le fond) est à
   confirmer. Les perçages Ø3 des bossages sont repris tels quels : à tarauder M3, ou à reprendre en
   Ø2,5 + taraudage selon la visserie de l'ODrive.
7. Pile BSR : décider comment loger la carte de contrôle et la PMP (voir les vues
   `V4_pile_arriere_section*.png`). Pour la carte de contrôle, il faut une face inférieure à y ≤ ≈ 20, soit
   ≤ ≈ 19,4 mm de carte à carte avec la Drive, ou des connecteurs de bord plus bas ou rentrés. Les cartes
   de 80 mm sont aussi à réduire d'environ 0,4 mm de chaque côté pour avoir du jeu avec les tôles.
8. Tolérance du dissipateur (80 ± 0,3) : en cote haute, il serre les tôles ; un surfaçage des flancs
   à 79,6 mm règlerait le problème.
9. V5 : surface des fentes d'air (environ 1 000 mm² en admission et autant en sortie) à valider par un essai
   thermique ; si c'est juste, allonger les fentes ou percer le fond entre les connecteurs.

### Nappe de la dalle 1,64" (r15b)

Il n'y a plus de carte entre la dalle et la carte façade : la nappe de la dalle (fiche Panasonic A4S) se branche
directement sur **J9**. Vérifié par Antoine sur la vraie dalle : toute la partie de la nappe qui porte des composants
(pilote, alimentation, tactile) **reste collée au dos de la dalle** ; seul le dernier morceau, la **queue d'environ
32 mm** (raidisseur et fiche au bout), part **en Z** jusqu'au connecteur. Sur le module 1,64" seul, ce Z est très serré
et la queue est collée au circuit ; ici la carte façade est 8,35 mm plus loin, le Z est simplement moins serré. **J9
reste à sa place** ([`doc/coupe_nappe_164.png`](doc/coupe_nappe_164.png), pièces [`nappe_164/step/`](nappe_164/step/),
générées par [`outils/nappe_164_r15b.py`](outils/nappe_164_r15b.py)).

La queue (7,2 mm de large, raidisseur de 8,6 mm) passe dans le vide du capot sous l'écran ; zone tracée en F.Fab
([`outils/facade_nappe_r15b.py`](outils/facade_nappe_r15b.py)) : rien d'autre que J9 sur la face avant sous la queue.
(Un premier essai, r15, dépliait toute la nappe avec une cale mousse : abandonné après examen de la vraie dalle.)

## Liaisons avec le reste de l'instrument (câblage en étoile par la façade)

### J101 — vers la carte de contrôle (JST GH 14 points depuis r16, même brochage que J20 de la carte de contrôle)

Câble GH 14 1:1. Broches 1 à 12 inchangées depuis la version GH 12 ; 13 et 14 ajoutées en r16 (port 4 du hub USB).
Face arrière en (145,25 ; 134,5), broche 1 en x 153,375 (0,25 mm à droite de l'ancienne), broche 14 en x 137,125.

| Broche | Signal | Rôle |
|---|---|---|
| 1, 2, 3 | VCC | 5 V IHM |
| 4, 11, 12 | GND | |
| 5 | CTRL_TX1 | émission de la carte de contrôle (IO18) → STM32 USART2 RX (PA3) |
| 6 | CTRL_RX1 | STM32 USART2 TX (PA2) → réception de la carte de contrôle (IO34), aussi UART du bootloader |
| 7 | RXD | UART0 de l'ESP32, en direct depuis la carte de contrôle |
| 8 | TXD | UART0 de l'ESP32 |
| 9 | STM_NRST | Reset du STM32 piloté par la carte de contrôle |
| 10 | STM_BOOT0 | BOOT0 du STM32 (mise à jour par UART ou par USB DFU) |
| 13 | USB_CTRL_DN | (r16) D− du port 4 du hub U203, vers le hub U45 de la carte de contrôle |
| 14 | USB_CTRL_DP | (r16) D+ du port 4 |

### J105 / J106 — USB-C de charge en façade (r13, déplacée en r14)

Prise **J105** (GCT USB4725 verticale IP67, PD EPR 240 W) en **(145,67 ; 134,8)** KiCad = (13 ; −34,8) assemblage depuis r14
(en bas, 4 mm à gauche de l'axe de l'instrument), côté avant. **Empreinte provisoire sans pastilles**
(`facade:GCT_USB4725_Verticale_PROVISOIRE`, plan GCT incomplet), modèle 3D d'encombrement
`lib/usbc.3dshapes/GCT_USB4725_encombrement.step`. TVS **D118** (SOD-123F, SMF54A à confirmer) en (141,5 ; 128) côté
arrière. Pastilles **J106** (fils insérés par l'arrière, soudés côté avant) au-dessus de SW102. **Depuis r16, 4 fils
seulement** : D+ / D− restent sur la façade (ESD U204 puis isolateur U201, § « USB de données ») et ne vont plus à la
PMP. Empreinte `facade:Pastilles_Faisceau_USB_C_2x2` (2 × 2 au pas de 2,8), descendue de 2,8 mm pour laisser la
place à l'isolateur : pastille 1 en **(169 ; 118,8)** = (36,33 ; −18,8) (r14 : 3 × 2 depuis (169 ; 116)) :

| J106 | Position KiCad | Net | Trou | Fil | Vers la PMP (J10) |
|---|---|---|---|---|---|
| 1 | (169 ; 118,8) | VBUS_USB | 1,2 | AWG20 | VBUS_C |
| 2 | (171,8 ; 118,8) | GND_USB | 1,2 | AWG20 | GND |
| 3 | (169 ; 121,6) | USB_CC1 | 0,8 | AWG26 | C_CC1 |
| 4 | (171,8 ; 121,6) | USB_CC2 | 0,8 | AWG26 | C_CC2 |

**GND_USB n'est pas reliée à la GND de la façade** (coque et GND de la prise uniquement) : sinon une partie des 5 A
reviendrait par J101 et la carte de contrôle. À router avec l'empreinte GCT : J105 → D118 → J106, VBUS / GND en pistes
de 2,5 mm ou en zones (≈ 30 mm entre la prise et J106 depuis r14 : ≈ 7 mΩ et 0,2 W par conducteur à 5 A en cuivre 35 µm).
Faisceau, Nano-Fit et trajet : [`usb_c/README.md`](usb_c/README.md).

### SW101, SW103 / J107 — commandes physiques (r14, inverseur à trois positions depuis r19)

Inverseurs **C&K série 7000, 7101** (unipolaire, 2 positions verrouillées), **levier verrouillable K12** (tirer le levier
pour le basculer : pas de changement d'état involontaire), **bornes PC verticales AV2** (pas de 3,81), soudés côté avant.
Le corps (6,9 × 13 × 8,9 estimés) est logé sous le capot ; seuls le canon 1/4-40 (Ø6,35, 4 mm au-dessus de la face) et
le levier sortent, dans le disque de 79,6. Empreinte `facade:CK_7101_SYC_Vertical` depuis r28, modèle 3D d'encombrement
`lib/inverseurs.3dshapes/CK_7101_SYC_encombrement.step`. **Dimensions estimées : à caler sur le
plan C&K** (corps, canon, levier, sens levier / borne).

**Depuis r19, SW101 et SW102 ne font plus qu'un :** un **C&K 7211 K12 AV2** (bipolaire, trois positions ON-ON-ON,
levier verrouillable K12, verrouillé à chaque cran, même canon et même anneau de verrouillage que les 7101) : **ARRÊT en
bas, SOL au milieu, VOL en haut**. Empreinte `facade:CK_7211_K12_AV2_Vertical` (deux rangées de 3 bornes, rangées à
5,08, corps 10 × 13 : **estimés, à caler sur le plan C&K du 7211 avant routage**), symbole `facade:SW_DPDT_ON-ON-ON`
(deux unités), modèle 3D `lib/inverseurs.3dshapes/CK_7211_K12_encombrement.step`. Contacts d'après la fiche C&K
(haut 2-3 / 5-6, milieu 2-3 / 5-4, bas 2-1 / 5-4 ; ordre haut / bas à confirmer sur le plan) :

| Réf. | Fonction | KiCad | Assemblage | Bornes |
|---|---|---|---|---|
| SW101 | ARRÊT / SOL / VOL (7211) | (162,95 ; 130,4) | (30,28 ; −30,4) | 1 —, 2 SW_COM, 3 SW_MARCHE ; 4 SW_SOL, 5 SW_COM, 6 SW_VOL |
| SW103 | COUPURE PROPULSION, **petit cache rouge** (**r28 : C&K 7101SYC**, levier simple) | (162,3 ; 68), 180° depuis r17 | (29,63 ; 32) | 1 SW_PROP_MARCHE, 2 SW_COM, 3 SW_PROP_COUPE |

Pôle 1 : MARCHE au milieu et en haut (l'instrument est alimenté en SOL et en VOL), ARRÊT en bas. Pôle 2 : VOL en haut,
SOL au milieu (et en bas, instrument éteint). Les nets sont ceux d'avant (SW_MARCHE, SW_VOL, SW_SOL) : J107, la carte de
contrôle et le logiciel ne changent pas. SW103 levier **en haut** = MARCHE (cache fermé), **en bas** = COUPURE. VOL / SOL et
SW103 sont lus sur leurs deux contacts : les deux ouverts = fil coupé ou inverseur défaillant.

**J107** (JST GH 6 vertical CMS, `BM06B-GHS-TBT`, côté arrière, en (150 ; 126,5)), câble GH 1:1 vers **J29** de la
carte de contrôle :

| J107 / J29 | Façade | Carte de contrôle |
|---|---|---|
| 1 | SW_COM (commun des inverseurs, **non relié à la GND façade**) | GND |
| 2 | SW_MARCHE | /Alimentation secours/SW_SEC (en parallèle de J23) |
| 3 | SW_VOL | U42 IO0_4 |
| 4 | SW_SOL | U42 IO0_5 |
| 5 | SW_PROP_MARCHE | U42 IO0_6 |
| 6 | SW_PROP_COUPE | U42 IO0_7 |

- **MARCHE / ARRÊT coupe tout l'instrument** : contact fermé = SW_SEC à la masse = batterie de secours branchée (Q14,
  comme J23) ; au schéma de la carte de contrôle (Halil), l'EN de U2 doit aussi suivre SW_SEC pour que l'arrêt coupe le
  bus.
- **La coupure propulsion ne coupe pas la Drive** : l'ESP32 de la carte de contrôle lit SW_PROP_* sur le PCA9555 et
  envoie une trame CAN au BMS et au MPPT ; l'instrument reste alimenté (secours) pour surveiller les défauts. La coupure
  dépend donc du logiciel : CS 22.1353 / annexe A § 5 recommandent une coupure directe. Option pour plus tard : 7201
  (bipolaire), le second contact ouvrant une ligne câblée vers le BMS.
- **r17, règles de D. Colin (7 déc. 2026) pour les interrupteurs à verrouillage** (CS-23/25, AC 20-175 de la FAA ; pour
  le CS-23 actuel, normes ASTM associées, F3117) : OFF en bas sur la face avant, ON en haut ; une seule logique sur tout
  le tableau ; fonctions lisibles sans ambiguïté (rétroéclairées si vol de nuit) ; encoche de détrompage dans la face ;
  pas de levier personnalisé.
  - **Interrupteur :** les 7101 **K12** sont déjà à levier verrouillable (« lift to actuate » : il faut tirer le levier pour
    le basculer, il se verrouille au relâcher). On les garde ; référence complète à figer avec Halil (canon D 1/4-40 à
    rainure, bornes AV2, contacts or ou argent), anneau de verrouillage et rondelle livrés.
  - **Orientation vérifiée :** SW101 MARCHE en haut, SW102 VOL en haut : conformes. SW103 donnait COUPURE en haut :
    non conforme, **retourné en r17** (empreinte à 180°, capot rouge charnière en bas : fermé, il tient le levier en haut
    sur MARCHE). Le modèle 3D de la carte dans l'assemblage SolidWorks est encore celui de r16 (levier de SW103 en bas) :
    le capot rouge retourné le traverse (32,8 mm³), à réimporter avec `doc/carte_facade.step` (r17).
  - **Encoches :** trou d'ergot O2,4, borgne de 1,5 mm, dans la face du capot (`Capot_Facade_Octo`, fonction
    `Ergots_inverseurs_r17`), à 7,2 mm de l'axe du canon : au-dessus pour SW101 et SW102, en dessous pour SW103 (au-dessus
    il tombait hors de la face, et sur le côté ceux de SW101 et SW102 mordraient le trou voisin). **Cotes provisoires**,
    à caler sur l'anneau livré. Le tableau de bord n'est pas touché (les inverseurs passent dans son ouverture de O79,6).
    Scripts `outils/encoches_inverseurs_r17.py`, `outils/sw_r17.py`, `outils/facade_sw103_r17.py` ; DRC r17 inchangé
    (11 erreurs `starved_thermal` comme en r16).
  - **Marquage :** fonction puis ▲ position haute, ▼ position basse, sur le tableau à côté de chaque levier ; KHEPRI ne vole pas de nuit, pas de rétroéclairage. Fourni en texture pour la maquette 3D (`hardware/models 3d/instrument/r16/marquage/`) ; sérigraphie ou gravure du tableau à faire.
- **r19 (8 déc. 2026) : SW101 et SW102 remplacés par un inverseur à trois positions** (proposition d'Antoine) : ARRÊT en
  bas, SOL au milieu, VOL en haut, verrouillé à chaque cran. Le mode SOL est un mode de maintenance, de dépannage et
  d'export des données, sélectionné au sol seulement ; la position VOL est vérifiée à la check-list avant décollage, et
  l'écran passe sur fond bleu en mode SOL (logiciel). Pour couper l'instrument depuis VOL, il faut deux gestes
  verrouillés (AC 20-175 § 2-10c(9)) ; une coupure en vol ne fait que couper la propulsion (le planeur reste planeur).
  - **Placement :** centré entre les anciennes places, (30,28 ; −30,4) : à la place de SW101, son corps bipolaire serait
    à 0,3 mm du logement du surmoulage de la prise USB-C (0,8 mm centré).
  - **Capot :** logements, trous de canon et trous d'ergot de SW101 / SW102 rebouchés ; logement du 7211 (10,4 × 13,4),
    trou de canon O6,6, trou d'ergot O2,4 borgne à 7,2 mm au-dessus de l'axe. **Plaque de fond :** fente de 8 × 10,6 sous
    les bornes. Aucune interférence (capot, plaque, carte, tableau, capot rouge).
  - **PCB :** pistes et vias des nets SW_COM / SW_MARCHE / SW_SOL / SW_VOL supprimés (à router de nouveau vers J107) ;
    pistes MOT_U, VCC, GND, TMC_1V8 qui passaient sous la borne 1 du 7211 supprimées (à reprendre) ; R207 déplacé en
    (160,2 ; 122,75) (son courtyard chevauchait le corps du 7211). ERC 0 ; DRC : 11 erreurs `starved_thermal` comme
    avant, aucune autre ; parité schéma / PCB inchangée (21 écarts anciens : J105, J103, NT101, U103, U4).
  - Scripts `outils/inverseur_3pos_r19.py` (empreinte, symbole, schéma), `outils/inverseur_3pos_r19_pcb.py`,
    `outils/inverseur_3pos_r19b_pcb.py`, `outils/inverseur_3pos_r19_meca.py` (SolidWorks) ; vues
    `doc/mecanique_V5/V5t_inverseur_3_positions_*.png`.
- **Réponse de D. Colin du 9 déc. 2026** (aux questions d'Antoine sur le 3 positions, les voyants et la recharge) :
  - **Un seul interrupteur par fonction** : deux interrupteurs pour une même fonction compliquent l'explication de la logique et
    l'accès (agir sur l'un sans toucher l'autre) : va dans le sens du 7211 à trois positions de la r19 (conservé).
  - **Pas de vol de nuit** : à écrire dans le manuel de vol (ou le manuel du kit) ; pas de rétroéclairage du marquage (déjà admis
    ci-dessus). Écrit nulle part pour l'instant : à ajouter au manuel.
  - **Mode SOL = MAINT (maintenance), en bleu** (ambre possible, mais alors avec le libellé « MAINT ») : libellé du marquage changé
    en « MAINT » (`hardware/models 3d/instrument/r16/marquage/`) ; le logiciel de l'écran dit déjà MAINT, fond bleu (l'anneau, lui, n'est plus bleu depuis le 10 déc. : voir ci-dessous).
  - **Couleurs** : ambre = mise en garde (anomalie, vigilance, action à court terme) ; rouge = danger immédiat avec action
    immédiate et procédure du manuel de vol. Il refuse le rouge pour « régime limite atteint » (le rouge serait un dépassement de
    la limite, avec procédure). Concerne le voyant de puissance maximale (`KP_MOT_MAX`) : **décision d'Antoine (9 déc.) : on
    reste en rouge pour l'instant** (annexe I de la CS-22 § 3) et la question est posée à D. Colin (procédure au manuel de vol, ou
    puissance plafonnée pour que le voyant ne soit plus exigé). **Décision d'Antoine (10 déc.) : l'anneau ne sert plus qu'aux alarmes
    (incendie, vibration, sur 360°) et au voyant moteur, qui remplace la LED moteur : une seule LED, en haut de l'anneau (LED 8, à droite
    de la verticale), verte dès que le moteur tourne (1 % de la pleine puissance) et rouge à 100 % ; plus de LED moteur dédiée, plus de
    bleu en MAINT ni d'ambre de mise en garde sur l'anneau.** (Une première version, plus tôt le même jour, mettait deux LED, une
    verte « puissance des performances annoncées » et une rouge ; la lecture stricte de l'annexe I de la CS-22 les demande : écart
    assumé, voir `IHM/code/docs/INTERFACE_facade_materiel_logiciel.md`.)
  - **Procédure incendie / thermique** (décision d'Antoine, 10 déc., 11 h 17) : les écrans ne renvoient plus au manuel de vol et
    n'écrivent plus comment couper le son. Le maître déroule une procédure automatique : la **température incriminée en rouge**, la
    puissance **ramenée à 0** toute seule (bouton verrouillé), puis « BATTERIE DÉCONNECTÉE », « SOLAIRE DÉCONNECTÉ », « LAND » ;
    sous un seuil de refroidissement, **ambre** et « COOLING » ; si la température continue à monter, « THERMAL RUNAWAY ».
    Trame `0x683`, machine à états `kh_thermal.c`. **Les seuils sont provisoires** (batterie 65 °C, moteurs 120 °C, contrôleurs
    100 °C ; refroidissement −10 °C ; emballement +5 °C batterie / +20 °C moteurs et contrôleurs, ou 100 / 180 / 150 °C) :
    à fixer avec le BMS et le dossier de qualification. **Matériel à prévoir** : températures batterie / moteurs / contrôleurs
    jusqu'au maître, retours de position des contacteurs de batterie et de solaire.
  - **Incendie** : diode rouge séparée en partie haute de l'instrument, alarme sonore si les conséquences sont très graves,
    coupée par un appui sur la diode (qui continue) ; soit tout s'éteint à l'incendie maîtrisé, soit (panachage) son plus diode
    fixe, puis diode qui clignote sans son pour rappeler que le système a brûlé. **Aucun de ces organes n'existe sur les cartes ni
    dans le capot** (détecteur, diode poussoir, buzzer) : **reportés (décision d'Antoine, 9 déc.)** ; l'état de la machine est codé côté logiciel (`kh_fire`, profils
    PLAIN et LATCH, le panachage est LATCH).
  - **Recharge** : en vol, pas de problème ; **charge au sol** à prévoir comme un véhicule électrique (batterie pleine au départ) ;
    la charge ne doit interférer avec la décharge ni physiquement ni logiquement ; câblage à protéger des vibrations ;
    **coupure physique de l'alimentation, hors logiciel** (c'est le point de la coupure propulsion ci-dessus : aujourd'hui par
    trame CAN) ; en parler à l'EASA pour compléter la CS. **Décision d'Antoine (9 déc.) : on garde la trame CAN, un contacteur physique
    existera de toute façon ailleurs dans le circuit de puissance.** Aucune modification de carte faite pour l'instant.
- **r28 : petit cache rouge, charnière en haut** (décision d'Antoine, 28 déc. 2026), à la place de la garde MS25224-1, trop grosse.
  - `Cache_Embase` sous l'écrou du canon, `Cache_Couvercle` qui bascule au-dessus du tableau de bord, vis M2 × 16 et écrou frein :
    le serrage règle le frottement, le cache doit tenir ouvert. Fermé, il ne laisse de place qu'au levier en haut (MARCHE).
  - SW103 devient un **C&K 7101SYC** : levier simple de 10,7 mm, **sans verrou à tirer**, broches droites. La version AV2 notée
    jusqu'ici se monte couchée. Pastilles au pas de **4,70 mm** (3,81 avant), trous de 1,5 mm, une piste prolongée ; le reste du
    cuivre est inchangé. **Pas et broches à mesurer sur la pièce reçue avant de lancer la carte.**
  - **SW101 (7211 K12 AV2) a le même défaut de référence : à corriger**, pas touché en r28.
  - Lettres blanches gravées : MARCHE et COUPURE GÉNÉRALE sont à gauche du cache.
- *(remplacé en r28)* **r27 : garde MS25224-1 à la place du capot rouge imprimé** (décision d'Antoine, 25 déc. 2026). Fermée, sa pente ramène et
  tient le levier sur MARCHE ; ouverte, le levier est libre et peut passer sur COUPURE.
  - Une garde à pente ne va pas avec un levier à verrou K12, et son trou demande un canon 15/32-32 : SW103 devient un
    **C&K 7101T** (levier de 17,5 mm, canon de 11,4 mm), sous un socle imprimé `Socle_Garde`, **couché** au-dessus de l'écran
    1,64", charnière à droite. Debout, la garde couvrirait l'écran ou toucherait le bouton.
  - **Cuivre inchangé.** 3 fils courts (faisceau W21) relient ses cosses aux trous de SW103 : cosse de droite au trou 1
    (`SW_PROP_MARCHE`), cosse du milieu au trou 2 (`SW_COM`), cosse de gauche au trou 3 (`SW_PROP_COUPE`). Sur cette série, le
    commun touche la cosse opposée au levier : à vérifier à l'ohmmètre avant de souder.
  - **Refermer la garde remet la propulsion sur MARCHE.** Le logiciel doit exiger un passage du bouton par zéro avant de
    redonner de la puissance (à écrire côté maître), et ce point est à faire relire par Dominique Colin.
  - Garde et inverseur sont **redessinés d'après les cotes publiées** (le modèle du fabricant demande un compte). Hypothèse à
    mesurer sur la garde reçue avant d'imprimer le socle : 13,5 mm entre l'axe du trou et le bout libre (14,5 au plus).
  - Marquage blanc gravé de 0,4 mm : MARCHE, COUPURE GÉNÉRALE, VOL, MAINT, ARRÊT, USB.
- *(remplacé en r27)* **Capot rouge** de SW103 (**r21 : vraie pièce articulée**, l'ancien `Capot_Rouge_SW103` n'était qu'un volume plein) :
  `Capot_Rouge_Embase`, serrée sur le canon par l'écrou avant, avec un ergot dans le trou de détrompage du capot de façade ;
  `Capot_Rouge_Couvercle`, qui tourne sur un axe d'acier de Ø 1,5 × 11 mm. Charnière **à droite** : en bas, le couvercle
  ouvert buterait sur la bague du bouton. Il s'ouvre de 0 à 95° et ne se ferme que levier en haut (MARCHE). Fichiers dans
  [`../fabrication/impression_3d/`](../fabrication/impression_3d/LISEZMOI.md), pose dans la
  [notice de montage](../fabrication/montage/NOTICE_DE_MONTAGE.md).
- (r14) Le bout du levier de SW102 en bas dépassait le disque d'environ 2 mm en projection ; le 7211 de r19, centré
  en x 30,28, est plus à l'intérieur du disque.
- Pour faire la place : vis de tôle du dessus déplacée de x 33 à x 38 (capot, tôle du haut), **J101 décalé de 5 mm vers
  la gauche** (145 ; 134,5), **U102 (TMC6300) et ses 7 condensateurs** (C101, C102, C128 à C132) déplacés sous l'écran
  1,64" autour de (173,2 ; 108) : placement grossier, à reprendre au routage.

### J108 — vers la carte anneau LED (r20, 9 déc. 2026)

Trois pastilles CMS de 0,7 × 1,4 mm au pas de 1,0 mm (empreinte `facade:Pastilles_Fils_Anneau_3`), face avant, en **(139,788 ; 82,816)**
(à 67,5° de l'axe du bouton, r 18,6 mm, tournées de 157,5°) : elles sont sous le trou de Ø 2 mm du capot et en face du trou de la carte
anneau ; trois fils AWG30 d'environ 2 cm vont de J108 aux pastilles de [`carte_led_anneau`](../carte_led_anneau/README.md) (J1).

| Broche | Net | Rôle |
|---|---|---|
| 1 | VCC | 5 V IHM, tronc de 0,3 mm conservé depuis J102.3 |
| 2 | LED_D0 | sortie de l'adaptateur de niveau U105 (SN74LV1T34, 5 V) ; 0,2 mm, deux vias (face F → B → F) |
| 3 | GND | via 0,45 / 0,2 et courte piste vers le plan de masse |

**Ce qui a changé par rapport à la r19 :**

- retirés : les 8 LED D110 à D117 et les 8 condensateurs C150 à C157 (face F, r 17,35 et 18 mm) ainsi que 217 segments de piste et un via de
  masse ; conservés : U105 et C149 (adaptateur de niveau, face B), U106 et C158 (VEML7700) ;
- le tronc 5 V de 0,3 mm qui faisait le tour des LED est réduit à l'arbre le plus court qui dessert J102.3, U105.5 et C149 (via 1 en
  (117,12 ; 105,059)), R121 (via 2 en (146,335 ; 96,824)), la sortie vers le bas (via 3 / 4 en (151,217 ; 127,124)) et J108.1 ;
- `LED_D0` rejoint J108.2 depuis le via de U105 (115,942 ; 103,3) par le haut de la carte ;
- schéma : la feuille 4 s'appelle « Liaison anneau LED (carte dédiée, 16 LED) et capteur de lumière VEML7700 » ;
  J108 y est un connecteur 1×3 (VCC, LED_D0, GND) ; ERC 0 erreur, 0 avertissement.

**Vérifications (KiCad 9.0.6, `kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all`, règles de la carte)** : la carte
avait déjà des violations avant la r20 (120 violations, 114 non connectés, 38 écarts de parité, voir « Ce qui reste à faire ») ;
après : **95 violations, 112 non connectés, 21 écarts de parité**, et **aucune violation nouvelle** (comparaison une à une avec l'état
précédent ; non connectés identiques par net sauf GND, 6 → 4). Les écarts de parité restants (2 `footprint_symbol_mismatch`, 19 `net_conflict`)
existaient avant. Isolement mesuré du nouveau cuivre : au moins 0,17 mm (règle 0,125). Rapport : `outils/drc_facade_r20.json`.

**Scripts (ne pas relancer sur la carte une fois des retouches faites à la main)** : `outils/anneau_r20_sch.py` (schéma : retire les LED et
leurs condensateurs, ajoute J108), `outils/anneau_r20_pcb.py` avec `outils/anneau_r20_plan.json` (carte : retire les pistes et le via, ajoute J108, les pistes et
les vias ; le plan liste chaque élément avec ses coordonnées). Avant la r20 : `carte_facade_avant_r20.kicad_pcb` sur le PC d'Antoine (copie de sauvegarde).

**Pour le firmware** : l'anneau est chaîné dans le sens trigonométrique vu du pilote, alors que la numérotation du firmware et de la maquette 3D est
horaire : la LED `i` du firmware est le pixel `j = 15 − i` de la chaîne (voir le README de l'anneau).

### J102 — vers l'écran rond 1,75" (JST PH 6 points depuis r16)

Face avant en (146 ; 66,5) : les broches 3 à 6 tombent exactement sur les anciennes broches 1 à 4 du PH 4 (routage
conservé), les broches 1 et 2 (USB) sont les deux nouvelles, à gauche. Côté écran rond, J2 reste un PH 4 (face F pleine
autour) et la paire USB arrive sur deux pastilles TP5 / TP6 à côté ([`../ecran_rond_1.75/README.md`](../ecran_rond_1.75/README.md)).
Faisceau :

| J102 (façade) | Signal | Carte ronde |
|---|---|---|
| 1 | S175_USB_DN (D−, port 2 du hub U203) | J2.1 (USB_N), torsadé avec le fil 2 |
| 2 | S175_USB_DP (D+) | J2.2 (USB_P) |
| 3 | VCC (5 V) | J2.3 (+5V_IN) |
| 4 | GND | J2.4 |
| 5 | S175_TX (STM32 USART1 RX, PB7) | J2.5 (IHM_TX, GPIO17) |
| 6 | S175_RX (STM32 USART1 TX, PB6) | J2.6 (IHM_RX, GPIO18) |

Le STM32 sert de **relais** : la carte de contrôle lui parle en USART2, il renvoie vers l'écran
1,75" (USART1) et vers l'ESP32 de l'écran 1,64" (USART3).

## USB de données par la prise de façade (r16)

La prise USB-C de façade (J105) ne servait qu'à la charge. Depuis r16, un PC branché en façade voit aussi, à travers
deux hubs, **les cinq microcontrôleurs de l'instrument** : les trois ESP32 (écran 1,64" de la façade, écran rond 1,75",
carte de contrôle) et les deux STM32 (bouton de la façade, BSR Drive), pour les flasher et lire leurs consoles sans
démonter l'instrument. Schéma : feuille 9 [`usb.kicad_sch`](usb.kicad_sch) ; principe :
[`doc/usb_r16_architecture.png`](doc/usb_r16_architecture.png).

```
PC ── J105 ── U204 (ESD) ── R201/R202 ── U201 isolateur ── R203/R204 ── U203 hub CH334R (façade)
      côté prise : GND_USB, VBUS 5 à 48 V      ║                          │
      U202 TPS7A1633 : 3V3_USB ───────────────┘║ barrière                 ├─ port 1 ─ R205/R206 ─ U4 ESP32-S3 (IO19/IO20)
                                                                         ├─ port 2 ─ J102.1/2 ─ fils ─ TP6/TP5 écran rond (ESP32-S3)
                                                                         ├─ port 3 ─ U101 STM32G431 (PA11/PA12)
                                                                         └─ port 4 ─ J101.13/14 ─ J20 carte de contrôle ─ U45 hub CH334R
                                                                                       ├─ port 1 ─ J30 ─ câble GH 4 ─ J29 BSR Drive (STM32F405)
                                                                                       ├─ port 2 ─ JP2/JP3 ─ U7 CP2102N ─ UART0 de l'ESP32
                                                                                       └─ ports 3 et 4 libres
```

**Choix de conception**
- **Pourquoi un isolateur** : la masse de la prise (GND_USB) n'est reliée qu'à la PMP, par le faisceau (§ J105 / J106),
  pour que le retour des 5 A de charge ne passe pas par la façade et la carte de contrôle. Les données traversent donc
  une barrière : U201 **ISOUSB111DWR** (TI, répéteur USB 2.0 basse / pleine vitesse isolé) ou **ADuM3160BRWZ** (ADI),
  même empreinte SOIC-16W. L'isolement est **fonctionnel** (les deux masses se rejoignent à la PMP) ; il protège aussi
  l'instrument si un câble ou un chargeur défaillant met VBUS (jusqu'à 48 V en EPR) sur D+ / D− : c'est l'isolateur qui
  encaisse, pas les cinq microcontrôleurs.
- **Côté prise de l'isolateur alimenté par la prise** : U202 **TPS7A1633** (60 V, 100 mA) tire 3V3_USB de VBUS (5 à
  48 V) à travers R207 47 Ω / C201 1 µF 100 V ; VBUS1 et V3P3V1 de l'ISOUSB111 sur 3V3_USB (alimentation en 3,3 V). À
  48 V, U202 dissipe ≈ 45 V × le courant du côté 1 (quelques mA, de l'ordre de 0,1 à 0,3 W) : soigner le cuivre du pad
  thermique.
- **R201 à R204** : 0 Ω pour l'ISOUSB111, **24 Ω 1 %** si l'on monte l'ADuM3160 (séries demandées par ADI). Broches
  4 / 5 / 13 (PDEN, SPU, SPD de l'ADuM3160, non connectées sur l'ISOUSB111) au 3,3 V de leur côté : pleine vitesse.
- **Pleine vitesse (12 Mbit/s) seulement** : l'isolateur ne passe pas la haute vitesse. Suffisant : les cinq cibles
  sont des périphériques pleine vitesse (USB-Serial/JTAG des ESP32-S3, USB FS des STM32G431 et F405, CP2102N).
- **Hub U203 CH334R** (WCH, 4 ports, QSOP-16 ; son amont étant en pleine vitesse, il fonctionne en pleine vitesse) :
  V5 et VDD33 sur le 3,3 V (régulateur interne inutilisé), quartz Y201 12 MHz (CL 12 pF) avec C210 / C211 18 pF,
  RESET#/CDP en l'air (rappel interne). Avec le second hub de la carte de contrôle : 2 hubs en cascade entre le PC et la
  Drive (la norme en permet 5).
- **ESD** : U204 USBLC6-2P6 sur D+ / D− côté prise (référence 3V3_USB) ; sur la carte de contrôle, les deux voies
  libres de U32 (TPD4E05U06) sur USB_FACADE_DP / DN.

**Composants** (feuille 9 ; références LCSC relevées le 6 décembre 2026)

| Réf. | Valeur | Boîtier | LCSC | Rôle |
|---|---|---|---|---|
| U201 | ISOUSB111DWR (ou ADuM3160BRWZ) | SOIC-16W | C5216549 (ADuM3160BRWZ : C108501) | isolateur USB pleine vitesse |
| U202 | TPS7A1633DGNR | HVSSOP-8 | C181239 | 3V3_USB depuis VBUS (60 V max) |
| U203 | CH334R | QSOP-16 | C4154405 | hub 4 ports |
| U204 | USBLC6-2P6 (ST) | SOT-666 | équivalent TECH PUBLIC : C2827693 | ESD D+ / D− |
| Y201 | 12 MHz ±20 ppm, CL 12 pF | 3225 | — | quartz du hub |
| R201 à R204 | 0 Ω (ISOUSB111) ou 24 Ω 1 % (ADuM3160) | 0402 | | séries de l'isolateur |
| R205, R206 | 22 Ω | 0402 | | séries de l'ESP32-S3 |
| R207 | 47 Ω | 0603 | | entrée de U202 |
| C201 | 1 µF 100 V X7S | 0805 | | entrée de U202 |
| C202 | 4,7 µF 10 V | 0603 | | sortie de U202 |
| C203, C204 | 100 nF | 0402 | | 3V3_USB (U201 côté 1, U204) |
| C205, C206 | 100 nF, 1 µF | 0402 | | U201 côté 2 |
| C207, C208, C209 | 100 nF, 1 µF, 10 µF (0603) | 0402 / 0603 | | hub |
| C210, C211 | 18 pF C0G | 0402 | | quartz |

**Placement** ([`doc/usb_r16_placement_avant.png`](doc/usb_r16_placement_avant.png),
[`doc/usb_r16_placement_arriere.png`](doc/usb_r16_placement_arriere.png)) — script
[`outils/facade_usb_r16.py`](outils/facade_usb_r16.py) (plan [`outils/pcb_r16_plan.json`](outils/pcb_r16_plan.json)),
finitions [`outils/facade_usb_r16_fin.py`](outils/facade_usb_r16_fin.py), schéma [`outils/usb_r16_sch.py`](outils/usb_r16_sch.py) :
- face avant, sous l'écran 1,64" : **U201** en (166 ; 108,3), tourné de 90° (rangée basse y 112,95 = côté prise,
  rangée haute y 103,65 = côté instrument) ; U202, U204, R201 / R202, R207, C201 à C204 sur l'**îlot GND_USB** (zone
  F.Cu `ILOT_GND_USB`, priorité 1, de (158,8 ; 110,6) à (173,4 ; 125,4), tracée aussi en F.Fab) ; C205 / C206 au-dessus
  de U201 ;
- face arrière, à droite du STM32 : **U203** en (166 ; 94,6), Y201, C207 à C211, R203 / R204 ;
- face arrière, au-dessus de l'ESP32 : R205 / R206 devant IO20 / IO19 ;
- 7 vias de la grille de couture GND retirés (sous l'îlot et sous le hub), ainsi qu'un bout de piste GND laissé par le
  déplacement de J101 en r14.

**Nets** : USB_DP / USB_DN (prise) → USB_ISO_UDP / UDN → U201 → USB_ISO_DDP / DDN → HUB_UDP / UDN (amont du hub) ;
ports : HUB_DP1 / DM1 → ESP_USB_DP / DN (après R205 / R206), S175_USB_DP / DN, STM_USB_DP / DM, USB_CTRL_DP / DN ;
alimentations 3V3_USB, USB_LDO_IN, VBUS_USB, GND_USB ; quartz HUB_XI / HUB_XO.

**Contrôles** : ERC 0 erreur, 0 avertissement ([`erc.rpt`](erc.rpt)). DRC r16
([`outils/drc_facade_r16.json`](outils/drc_facade_r16.json)) par rapport à r15b : **aucune nouvelle violation
d'isolement, de court-circuit, de courtyard ou de trou** ; 112 violations (105 avant) dont 3 « thermique insuffisant »
sur les pastilles de l'îlot GND_USB (avant routage) et 4 de sérigraphie ; 111 non connectés (61 avant) : les liaisons
USB à router ; parité schéma / PCB : 21 écarts, dont 17 pastilles de l'empreinte provisoire de J105 (sans cuivre).

**Programmation par la prise de façade**

| Cible | Où sur l'arbre USB | Comment | Conditions |
|---|---|---|---|
| ESP32-S3 de l'écran 1,64" (U4) | hub façade, port 1 | `idf.py flash` / `esptool` sur l'USB-Serial/JTAG intégré (port série + JTAG), reset et mode téléchargement automatiques | ne pas réaffecter IO19 / IO20 ni couper l'USB-Serial/JTAG dans le firmware |
| ESP32-S3 de l'écran rond | hub façade, port 2 | idem | ne pas brancher en même temps l'USB-C J1 de la carte ronde |
| STM32G431 du bouton (U101) | hub façade, port 3 | DFU du bootloader système (STM32CubeProgrammer, `dfu-util`) : BOOT0 (STM_BOOT0, J101.10) et reset (STM_NRST, J101.9) pilotés par la carte de contrôle, ou saut au bootloader depuis l'application ; sans quartz, le bootloader USB du G431 tourne sur HSI48 + CRS (AN2606) | l'application peut aussi exposer une console CDC |
| ESP32 de la carte de contrôle | hub carte de contrôle, port 2, CP2102N | `esptool` par le port série du CP2102N, reset automatique par DTR / RTS (Q20, r16) | JP2 / JP3 / JP4 de la carte de contrôle en position 1-2 (d'origine) |
| STM32F405 de la BSR Drive | hub carte de contrôle, port 1, J30 → J29 | firmware ODrive : `odrivetool` par l'USB natif, mise à jour `odrivetool dfu` (ou DFU système avec BOOT0) | ne pas brancher en même temps l'USB-C J1 de la Drive |

- **Ne pas brancher deux hôtes sur une même cible** : les prises USB d'origine (J1 de la carte ronde, J1 de la Drive,
  J14 de la carte de contrôle) sont en parallèle des ports du hub (J14 seulement si JP2 à JP4 sont basculés en 2-3).
- **Un PC branché en façade est aussi une source PD** : il peut alimenter ou charger l'instrument par la PMP ; si ce
  n'est pas voulu, le firmware de la carte de contrôle coupe la charge (PMP_CHG_EN, IO12 ; côté PMP, CHG_EN reste à
  raccorder, voir [`../carte_pmp/README.md`](../carte_pmp/README.md)).
- Les ports libres (3 et 4 du hub de la carte de contrôle) peuvent servir plus tard (par exemple GPS ou carte SD) sans
  toucher à la façade.

**Mécanique r16 (maquette SolidWorks à jour, contrôle d'interférences fait)** — chaîne
[`../bsr_drive_instrument/outils/r16_tout.ps1`](../bsr_drive_instrument/outils/r16_tout.ps1) : STEP KiCad des cartes façade,
contrôle et Drive, [`../bsr_drive_instrument/outils/sw_usb_r16.py`](../bsr_drive_instrument/outils/sw_usb_r16.py), macros
[`outils/usb_r16_meca.py`](outils/usb_r16_meca.py) :
- **J101 GH 14** : le corps (20,75 mm) dépasse à gauche jusqu'en x 2,21 de l'assemblage : ouverture de la plaque de
  fond prolongée à gauche jusqu'en x 1,75, seulement pour y ≤ −31,4 pour rester hors du plot d'appui de H102
  ([`usb_c/step/Plaque_Fond_Octo.step`](usb_c/step/Plaque_Fond_Octo.step)).
- **J102 PH 6**, **U201** (SOIC-16W, 2,65 mm) et les autres CMS de la face avant : aucune interférence avec le capot
  (le PH 6 tient dans l'allègement du capot, à 36,8 mm du centre de l'instrument pour 37,8 de rayon libre) : capot
  inchangé.
- **J106 2 × 2 et faisceau à 4 fils** : faisceau régénéré ([`usb_c/step/Faisceau_USB_C.step`](usb_c/step/Faisceau_USB_C.step)),
  il part 2,8 mm plus bas et passe toujours dans le passage de la plaque de fond.
- **Contrôle d'interférences** (configurations « Fiches coudées » et « Fiches droites ») : 90 paires = les 86 de r15b
  + 4 contacts du nouveau câble GH 4 de la Drive avec ses embases (fiches posées sur J29 et J30, 0,05 à 0,29 mm³).
  Aucune interférence nouvelle pour les cartes façade, contrôle et Drive r16.
- Vues : [`doc/mecanique_V5/V5q_plaque_fond_J101_GH14.png`](doc/mecanique_V5/V5q_plaque_fond_J101_GH14.png),
  [`V5q_carte_facade_arriere_r16.png`](doc/mecanique_V5/V5q_carte_facade_arriere_r16.png),
  [`V5q_carte_facade_avant_r16.png`](doc/mecanique_V5/V5q_carte_facade_avant_r16.png),
  [`V5q_faisceau_4_fils.png`](doc/mecanique_V5/V5q_faisceau_4_fils.png).
- Non modélisés : les faisceaux J101 → J20 (GH 14) et J102 → écran rond (PH 6 → PH 4 + 2 fils).

## Brochage du STM32G431

| Broches | Fonction |
|---|---|
| PA2 / PA3 | USART2 vers la carte de contrôle : PA2 émet sur CTRL_RX1, PA3 reçoit CTRL_TX1 |
| PB6 / PB7 | USART1 vers l'écran 1,75" : PB6 émet sur S175_RX, PB7 reçoit S175_TX |
| PB10 / PB11 | USART3 vers l'ESP32-S3 (IO2 / IO1) |
| PA4 / PA5 / PA6 | MT6701 en SSI (CSN / CLK / DO) |
| PA8 / PA9 / PA10 | TIM1 CH1 à CH3 → TMC6300 UH / VH / WH |
| PB13 / PB14 / PB15 | TIM1 CH1N à CH3N → TMC6300 UL / VL / WL |
| PB3 | TMC_DIAG |
| PA15 / PB9 | I2C1 SCL / SDA (VEML7700) |
| PB4 | Données des LED (passe par le SN74LV1T34 en 5 V) |
| PB0 / PB1 | HX711 SCK / DOUT |
| PB5 / PA7 | CHIP_EN et BOOT de l'ESP32 (le STM32 peut redémarrer l'ESP32) |
| PC13 | LED d'état |
| PA0 | Mesure de VCC (pont diviseur) |
| PG10 / PB8 | NRST / BOOT0, reliés à J101 |
| PA11 / PA12 | (r16) USB pleine vitesse D− / D+ (STM_USB_DM / STM_USB_DP), port 3 du hub : DFU et console CDC |

## Alimentation

- **VCC** = 5 V IHM arrivant par J101, protégé par une TVS SMF5.0A ; il alimente le TMC6300, les LED
  de l'anneau (fil de J108) et part vers l'écran 1,75" par J102.
- **3V3** : abaisseur TLV62569 repris de la carte 1,64" ; il alimente STM32, ESP32, dalle, MT6701,
  VEML7700, HX711 (numérique).
- **VDDA** du STM32 : 3V3 filtré par une perle de ferrite.
- **GNDA** : masse analogique du pont de jauges et du HX711, reliée à GND en un point par NT101.
- **HX_AVDD** : alimentation analogique du HX711 régulée par son transistor PNP (MMBT4403).
- **3V3_USB** (r16) : côté prise de l'isolateur U201 et ESD U204, référencé à GND_USB, fourni par U202 (TPS7A1633)
  depuis VBUS_USB de la prise ; n'existe que lorsqu'un câble alimenté est branché en façade. Le hub U203 et le côté
  instrument de U201 sont sur le 3V3 de la carte.

## PCB

- 4 couches : **F.Cu** signaux + plan GND, **In1.Cu** plan GND plein, **In2.Cu** plan 3V3 plein,
  **B.Cu** signaux + plan GND.
- Règles : piste et isolement par défaut 0,15 / 0,125 mm ; classe *Puissance* (VCC, nœud de
  commutation de l'abaisseur) 0,3 mm ; classe *Moteur* (MOT_U/V/W) 0,3 mm ; vias 0,45 / 0,2 mm.
  Compatible avec l'offre 4 couches standard de JLCPCB.
- Chaque pastille CMS GND ou 3V3 descend sur son plan par une via à côté de la pastille ; une
  grille de vias de couture GND au pas de 4 mm relie les trois plans de masse.

### Comment le routage a été fait

Le routage automatique (Freerouting) se perd dès qu'on lui donne les plans d'alimentation : il
n'arrive pas à relier les pastilles GND/3V3 aux plans et ne finit pas les signaux. Le routage a
donc été fait en trois étapes, toutes scriptées dans `outils/` :

1. **Signaux seuls** : Freerouting route tout sauf GND et 3V3.
2. **Vias d'alimentation** : `power_vias.py` pose une via et un court tronçon à côté de chaque
   pastille GND/3V3, en contrôlant l'isolement, puis la grille de couture GND.
3. **Reprise des signaux** : Freerouting repasse avec les vias d'alimentation en obstacles ;
   `merge_ses.py` réinjecte le résultat sans toucher aux vias d'alimentation, et `finish.py`
   ajoute les plans F/B et remplit les zones.

Les scripts contiennent le chemin du projet sur le PC « Gen 4 » ; il faut l'adapter pour les
relancer ailleurs. Ils régénèrent le PCB : **ne pas les relancer une fois que des modifications
ont été faites à la main dans KiCad**.

## Ce qui reste à faire

### 0. Routage r14 (commandes physiques, USB-C déplacée)

DRC r14 ([`outils/drc_facade_r14.json`](outils/drc_facade_r14.json)) : aucune nouvelle violation d'isolement, de
courtyard ou de trou par rapport à l'état d'avant r14 ; 105 violations (82 avant) dont 23 bouts de pistes et vias
« en l'air » laissés par les déplacements de J101 et de U102, et 3 « thermique insuffisant » sur U102 à sa
nouvelle place (2 avant) ; 61 non connectés (21 avant). À faire :
- J107 → SW101 (7211, 5 bornes reliées) et SW103 (8 liaisons ; SW_COM en commun) ;
- J101 : reprendre ses 10 liaisons après le décalage de 5 mm (VCC, CTRL_TX1 / RX1, RXD, TXD, STM_NRST, STM_BOOT0) ;
  supprimer les bouts restants ;
- U102 et ses condensateurs : finir le placement autour de (173,2 ; 108), puis TMC_*, MOT_*, VCC, 3V3, TMC_1V8 ;
  vias thermiques et liaison GND des pastilles 9, 14 et du pad central ;
- J105 → D118 → J106 (USB-C, voir plus haut).

### 0 bis. Routage r16 (USB de données)

- **Côté prise, tout sur l'îlot GND_USB** : J105 (D+ / D− des deux faces déjà réunies dans la prise) → U204 → R201 /
  R202 → U201 rangée basse ; U202 (entrée par R207 / C201 depuis VBUS_USB, sortie 3V3_USB vers U201.1 / U201.3 à 5,
  U204.5, C202 à C204) ; pastilles GND_USB reliées à la zone de l'îlot, **aucune via GND de l'instrument dans l'îlot**.
- **Côté instrument** : U201 rangée haute → R203 / R204 → via vers la face B → U203 (amont 10 / 11) ; découplage
  C205 / C206 au plus près de U201.14 / 16 ; quartz Y201 et C210 / C211 serrés contre U203.15 / 16.
- **Ports** : U203.7 / 8 → R205 / R206 → U4.23 / 24 (IO19 / IO20) ; U203.5 / 6 → J102.1 / 2 ; U203.3 / 4 →
  U101.33 / 34 (PA11 / PA12) ; U203.1 / 2 → J101.13 / 14.
- Paires D+ / D− : à 12 Mbit/s une impédance approchée suffit (90 Ω différentiel si le stackup le permet sans peine),
  pistes appariées à 2 mm près, sans stub, au-dessus d'un plan continu. Les plans internes GND / 3V3 peuvent passer sous
  l'îlot (isolement fonctionnel) ; garder sur F.Cu l'isolement de la zone (0,3 mm) entre GND_USB et le reste.
- Contrôle après routage : DRC sans non connecté sur les nets USB_*, HUB_*, ESP_USB_*, STM_USB_*, S175_USB_*,
  USB_CTRL_*, 3V3_USB, USB_LDO_IN.

### 1. Finir le routage à la main (16 liaisons)

DRC actuel : **0 violation d'isolement, 0 court-circuit, 19 éléments non connectés.**
Les 16 liaisons à tirer (positions en mm, repère KiCad) :

| Net | De → à | Remarque |
|---|---|---|
| TMC_WL | U101.28 (154,4 ; 94,8) → U102.7 (155,6 ; 125,5) | via d'arrivée déjà posée en (154,2 ; 124,1) |
| TMC_UH | U102.3 (154,6 ; 127,0) → piste existante en (155,7 ; 97,4) | |
| TMC_DIAG | U102.12 (157,4 ; 126,6) → piste existante en (152,4 ; 100,4) | |
| MOT_V | U102.17 (156,4 ; 128,4) → via en (153,9 ; 121,2) | classe Moteur, 0,3 mm |
| STRAIN_SCK | U101.17 (150,2 ; 92,6) → piste en (146,8 ; 103,7) | |
| S175_TX | U101.45 (149,8 ; 99,4) → J102.3 (154,0 ; 66,5) | |
| GNDA | R146.1 (132,7 ; 79,5) → piste en (130,5 ; 112,3) | retour du pont de jauges |
| 3V3 | U101.23, U101.35, C3.1, J103.1 | pas de place pour une via d'alimentation ; relier à la via 3V3 la plus proche (pour J103.1, la via en (119,0 ; 133,1), hors de la zone interdite du Tag-Connect) |
| GND | J9.1, J9.2, J9.17, C112.2, U102.14 | relier au plan F/B ou au pad thermique de U102 |

La zone la plus chargée est autour du **TMC6300 (U102)** : boîtier QFN 3 × 3 mm au pas de 0,4 mm,
dont l'empreinte à vias thermiques met aussi un grand pad sur la face avant. Si ça coince, deux
options : écarter un peu les condensateurs C128 à C131, ou passer à l'empreinte QFN-20 sans
« LargerViaHoles ».

Les 10 vias et 3 bouts de piste signalés « non connectés » par le DRC sont les extrémités de ces
liaisons inachevées ; ils disparaissent quand les liaisons sont finies.

### 2. Nettoyage avant fabrication

- Sérigraphie : 40 chevauchements de textes et 15 textes sur cuivre à déplacer (purement esthétique).
- 7 avertissements « thermique insuffisant » sur le pad thermique du TMC6300 et une LED : à
  vérifier, éventuellement passer ces pads en connexion pleine.

### 3. Mécanique

- Points ouverts de la V4 SolidWorks (voir § Intégration mécanique).
- r20 : le STEP `doc/carte_facade.step` et le sous-ensemble SolidWorks `Carte_facade_octo_r19b` sont ceux d'avant la r20 (ils portent encore
  les 8 LED D110 à D117) : à réexporter et réimporter. Le trajet des 3 fils (anneau → trou du capot → J108) n'est pas contrôlé en 3D.
- r16 : plaque de fond reprise pour J101 GH 14, faisceau à 4 fils, capot inchangé (contrôlé dans SolidWorks, § « USB de
  données par la prise de façade »).

### 4. Firmware

- STM32 : FOC du bouton (base SmartKnob, portée du ESP32 vers le STM32G431), relais des trois UART,
  lecture HX711 et MT6701, LED.
- ESP32 de l'écran 1,64" : code existant de la carte 1,64", liaison série avec le STM32 sur IO1/IO2.
- (r16) Garder l'USB-Serial/JTAG des deux ESP32-S3 actif (IO19 / IO20) ; STM32 : USB DFU par BOOT0 ou saut au
  bootloader depuis l'application, console CDC facultative (voir « Programmation par la prise de façade »).
