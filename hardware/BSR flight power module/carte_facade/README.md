# Carte façade KHEPRI — smart knob + écran 1,64" sur un seul PCB octogonal

Carte posée derrière la façade de l'instrument de vol (BSR Flight Power Module). Elle réunit sur un
seul circuit :

- le **smart knob** (dérivé du SmartKnob de scottbez1) : moteur BLDC piloté en FOC par un
  **STM32G431**, étage de puissance **TMC6300**, capteur d'angle magnétique **MT6701**, jauges de
  contrainte lues par un **HX711** (appui sur le bouton), anneau de **8 LED SK6812** latérales et
  capteur de lumière **VEML7700** ;
- l'**écran AMOLED 1,64"** (repris du dépôt `bluesmart-robotics/ecran-1-64-inch`) : ESP32-S3-MINI-1U,
  nappe de la dalle et du tactile, abaisseur 3,3 V, programmation par Tag-Connect.

L'écran rond 1,75" n'est **pas** sur cette carte : il vit sous le bouton, sur sa propre carte
([`../ecran_rond_1.75/`](../ecran_rond_1.75/)), et se branche ici par J102.

État : **v0.1 — schéma complet (ERC : 0 erreur, 0 avertissement), PCB 4 couches placé et routé à
environ 95 %. Il reste 16 liaisons à finir à la main** (liste au § « Ce qui reste à faire »).
Rien n'a encore été fabriqué.

## Contenu

| Fichier | Rôle |
|---|---|
| `carte_facade.kicad_pro` / `.kicad_sch` | Projet KiCad 9.0.6 ; feuille racine + 8 sous-feuilles |
| `connecteurs_facade.kicad_sch` | J101 vers la carte de contrôle, J102 vers l'écran 1,75", TVS, trous de fixation |
| `stm32.kicad_sch` | STM32G431CBU6, découplage, VDDA filtré, LED d'état, SWD (J103) |
| `haptique.kicad_sch` | TMC6300 + connecteur moteur, MT6701, HX711 + 4 jauges en pont, alimentation analogique |
| `leds.kicad_sch` | 8 × SK6812-SIDE-A, adaptateur de niveau SN74LV1T34, VEML7700 |
| `abaisseur.kicad_sch`, `module.kicad_sch`, `ecran.kicad_sch`, `programmation.kicad_sch` | Feuilles reprises telles quelles de la carte 1,64" (TLV62569, ESP32-S3-MINI-1U, nappe dalle/tactile, TC2030) |
| `carte_facade.kicad_pcb` | PCB octogonal 80 mm / 95 mm, 4 couches, 103 empreintes |
| `lib/` | Symboles, empreintes et modèles 3D propres (`facade` : SmartKnob ; `edolly` : carte 1,64") |
| `netlist.xml`, `erc.rpt` | Netlist exportée par KiCad et rapport ERC |
| `doc/` | Rendus 3D des deux faces, cuivre routé, plan de placement, STEP de la carte, vues de la maquette V4 |
| `outils/` | Scripts Python (pcbnew) qui ont placé et routé la carte, rapport DRC (`drc.json`) |

## Géométrie et mécanique

- **Contour** : celui de l'instrument, un **octogone** : carré de 80 × 80 mm dont chaque coin est coupé
  à 45° (coins arrondis à 1 mm), avec **95 mm entre deux pans coupés opposés** (l'instrument fait 97 mm ; il reste 1 mm de
  chaque côté pour la tôle de fermeture). Les pans coupés mesurent environ 18 mm. Centré sur le centre
  du rond de 80 mm de l'instrument : dans KiCad, la carte va de 110 à 190 en x et de 60 à 140 en y,
  centre (150 ; 100).
- **Axe du bouton** : décalé vers la gauche, en **(132,67 ; 100)**. Le MT6701 est dans l'axe, face
  avant ; les 8 LED et leurs condensateurs reprennent exactement le cercle du SmartKnob d'origine.
- **Écran 1,64"** : décalé vers la droite. Son connecteur de nappe **J9** (Panasonic AXE530127,
  30 points au pas de 0,4 mm) est en **(171,35 ; 97,73)**, face avant, sous la dalle.
  La nappe de la dalle s'y branche directement (r15, § « Nappe de la dalle 1,64" ») : position gardée, avec
  ≈ 1,8 mm de mou d'après le modèle 3D de la dalle. ⚠️ **À confirmer sur la vraie dalle** (longueur de la nappe).
- **Trous** : M2 en (132,67 ; 70,2), (132,67 ; 129,8), (185 ; 82) et (184 ; 118) ; ce sont les 4 vis qui
  serrent plaque de fond, PCB et capot. Trois trous M1,6 pour le moteur autour de l'axe, comme sur le
  SmartKnob. Avec le passage à l'octogone, H103 et H104 ont quitté les coins, et le VEML7700 (U106,
  avec C158) et le Tag-Connect J103 ont été rentrés dans le contour.
- **Face avant (F)** : seulement ce qui doit voir la façade ou le bouton : MT6701, LED, VEML7700, J9,
  J102. Aucun composant face avant dans un rayon de 24 mm autour de l'axe, hors capteur et LED.
- **Face arrière (B)** : tout le reste (STM32, TMC6300, HX711, ESP32, alimentation, connecteurs).

### Intégration mécanique (SolidWorks, version V4)

La carte est intégrée dans la maquette SolidWorks du bouton (dossier `Smart Knob Facade\V4_Carte_facade` sur
le PC « Gen 4 », copie de la V3 « tableau de bord ») :

- la carte (STEP exporté de KiCad, [`doc/carte_facade.step`](doc/carte_facade.step)) remplace le PCB du
  SmartKnob **et** la carte du module Waveshare 1,64" ; il ne reste que la dalle 1,64", dont la nappe
  descend jusqu'à J9 (dessinée en r15, `Nappe_Dalle_164`) ;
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
  [`doc/toles/`](doc/toles/). Les coins de la carte, du capot et de la plaque sont arrondis à 1 mm pour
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
  sous-ensemble qu'on glisse dans les tôles. STEP : [`doc/fond/`](doc/fond/). Script d'assemblage :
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

### Nappe de la dalle 1,64" (r15)

Il n'y a plus de carte entre la dalle et la carte façade : la nappe de la dalle (avec sa fiche Panasonic A4S) se branche
directement sur **J9**. Sur le module Waveshare, cette nappe est repliée à plat derrière la dalle et se branche sur la
carte du module, collée derrière ; ici la carte façade est 8,35 mm plus bas. Trajet retenu
([`doc/coupe_nappe_164.png`](doc/coupe_nappe_164.png), pièces [`nappe_164/step/`](nappe_164/step/), générées par
[`outils/nappe_164_r15.py`](outils/nappe_164_r15.py)) :

- la nappe sort au **bas de la dalle**, descend à la verticale (par une fente du plancher du capot), tourne et revient
  **à plat sous l'écran, à 5,6 mm au-dessus de la carte**, composants (pilote, alimentation, tactile) tournés vers la
  carte ;
- la queue (raidisseur et fiche, 8,6 mm de large) descend sur **J9, qui ne bouge pas** : il reste environ 1,8 mm de
  mou ;
- une **cale mousse de 4,5 mm** collée sur la carte, sous la zone à composants, la soutient ;
- tout cela tient dans le vide du capot sous l'écran : rien ne touche la carte, hormis J9 et la cale.

Longueurs estimées sur le modèle 3D Waveshare de la dalle (nappe repliée, simplifiée) : ≈ 32 mm entre le bas de la
dalle et le centre de la fiche. **À confirmer sur la vraie dalle**, ainsi que la partie de la nappe qui porte des
composants (si elle ne peut pas se décoller de la dalle, il faut une petite nappe de rallonge A4S, ou rapprocher la
carte). Zone de la nappe et de la cale tracées en F.Fab ([`outils/facade_nappe_r15.py`](outils/facade_nappe_r15.py)) :
rien de plus haut que 4,5 mm sur la face avant à cet endroit (aujourd'hui seul J9 y est).

## Liaisons avec le reste de l'instrument (câblage en étoile par la façade)

### J101 — vers la carte de contrôle (JST GH 12 points, même brochage que J20 de la carte de contrôle)

| Broche | Signal | Rôle |
|---|---|---|
| 1, 2, 3 | VCC | 5 V IHM |
| 4, 11, 12 | GND | |
| 5 | CTRL_TX1 | STM32 USART2 TX (PA2) |
| 6 | CTRL_RX1 | STM32 USART2 RX (PA3), aussi UART du bootloader |
| 7 | RXD | UART0 de l'ESP32, en direct depuis la carte de contrôle |
| 8 | TXD | UART0 de l'ESP32 |
| 9 | STM_NRST | Reset du STM32 piloté par la carte de contrôle |
| 10 | STM_BOOT0 | BOOT0 du STM32 (mise à jour par UART) |

### J105 / J106 — USB-C de charge en façade (r13, déplacée en r14)

Prise **J105** (GCT USB4725 verticale IP67, PD EPR 240 W) en **(145,67 ; 134,8)** KiCad = (13 ; −34,8) assemblage depuis r14
(en bas, 4 mm à gauche de l'axe de l'instrument), côté avant. **Empreinte provisoire sans pastilles**
(`facade:GCT_USB4725_Verticale_PROVISOIRE`, plan GCT incomplet), modèle 3D d'encombrement
`lib/usbc.3dshapes/GCT_USB4725_encombrement.step`. TVS **D118** (SOD-123F, SMF54A à confirmer) en (141,5 ; 128) côté
arrière. Pastilles **J106** (`facade:Pastilles_Faisceau_USB_C_3x2`, 2 colonnes × 3 rangées au pas de 2,8, fils insérés
par l'arrière, soudés côté avant) au-dessus de SW102, pastille 1 en **(169 ; 116)** = (36,33 ; −16) :

| J106 | Position KiCad | Net | Trou | Fil | Vers la PMP (J10) |
|---|---|---|---|---|---|
| 1 | (169 ; 116) | VBUS_USB | 1,2 | AWG20 | VBUS_C |
| 2 | (171,8 ; 116) | GND_USB | 1,2 | AWG20 | GND |
| 3 | (169 ; 118,8) | USB_CC1 | 0,8 | AWG26 | C_CC1 |
| 4 | (171,8 ; 118,8) | USB_CC2 | 0,8 | AWG26 | C_CC2 |
| 5 | (169 ; 121,6) | USB_DP | 0,8 | AWG26 | PD_D_P |
| 6 | (171,8 ; 121,6) | USB_DN | 0,8 | AWG26 | PD_D_N |

**GND_USB n'est pas reliée à la GND de la façade** (coque et GND de la prise uniquement) : sinon une partie des 5 A
reviendrait par J101 et la carte de contrôle. À router avec l'empreinte GCT : J105 → D118 → J106, VBUS / GND en pistes
de 2,5 mm ou en zones (≈ 30 mm entre la prise et J106 depuis r14 : ≈ 7 mΩ et 0,2 W par conducteur à 5 A en cuivre 35 µm).
Faisceau, Nano-Fit et trajet : [`usb_c/README.md`](usb_c/README.md).

### SW101 à SW103 / J107 — commandes physiques (r14)

Inverseurs **C&K série 7000, 7101** (unipolaire, 2 positions verrouillées), **levier verrouillable K12** (tirer le levier
pour le basculer : pas de changement d'état involontaire), **bornes PC verticales AV2** (pas de 3,81), soudés côté avant.
Le corps (6,9 × 13 × 8,9 estimés) est logé sous le capot ; seuls le canon 1/4-40 (Ø6,35, 4 mm au-dessus de la face) et
le levier sortent, dans le disque de 79,6. Empreinte `facade:CK_7101_K12_AV2_Vertical`, modèle 3D d'encombrement
`lib/inverseurs.3dshapes/CK_7101_K12_encombrement.step` (levier dessiné en bas). **Dimensions estimées : à caler sur le
plan C&K** (corps, canon, levier, sens levier / borne).

| Réf. | Fonction | KiCad | Assemblage | Borne 1 (haut) | 2 | Borne 3 (bas) |
|---|---|---|---|---|---|---|
| SW101 | MARCHE / ARRÊT de l'instrument | (157,57 ; 130,4) | (24,9 ; −30,4) | — | SW_COM | SW_MARCHE |
| SW102 | VOL / SOL | (168,32 ; 130,4) | (35,65 ; −30,4) | SW_SOL | SW_COM | SW_VOL |
| SW103 | COUPURE PROPULSION, **capot rouge** | (162,3 ; 68) | (29,63 ; 32) | SW_PROP_MARCHE | SW_COM | SW_PROP_COUPE |

Sur un inverseur, le levier en bas ferme le commun avec la borne du haut. Donc : SW101 levier en haut = MARCHE ;
SW102 en haut = VOL, en bas = SOL ; SW103 en bas = MARCHE (capot fermé), en haut = COUPURE. SW102 et SW103 sont lus sur
leurs deux contacts : les deux ouverts = fil coupé ou inverseur défaillant.

**J107** (JST GH 6 vertical CMS, `BM06B-GHS-TBT`, côté arrière, en (150 ; 126,5)), câble GH 1:1 vers **J29** de la
carte de contrôle :

| J107 / J29 | Façade | Carte de contrôle |
|---|---|---|
| 1 | SW_COM (commun des 3 inverseurs, **non relié à la GND façade**) | GND |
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
- **Capot rouge** de SW103 (encombrement `Capot_Rouge_SW103`, SolidWorks) : embase serrée sur le canon par l'écrou avant,
  charnière en haut ; il ne se ferme que levier en bas (MARCHE) et y ramène le levier en se fermant. Son coin haut droit
  dépasse le disque de 79,6 d'environ 3 mm : il se monte (écrou avant) une fois l'instrument dans le tableau.
- Le bout du levier de SW102 en bas dépasse le disque d'environ 2 mm en projection (à 18 mm devant la façade) :
  introduire l'instrument dans le tableau levier en haut.
- Pour faire la place : vis de tôle du dessus déplacée de x 33 à x 38 (capot, tôle du haut), **J101 décalé de 5 mm vers
  la gauche** (145 ; 134,5), **U102 (TMC6300) et ses 7 condensateurs** (C101, C102, C128 à C132) déplacés sous l'écran
  1,64" autour de (173,2 ; 108) : placement grossier, à reprendre au routage.

### J102 — vers l'écran rond 1,75" (JST PH 4 points, J2 de la carte 1,75")

| Broche | Signal |
|---|---|
| 1 | VCC (5 V) |
| 2 | GND |
| 3 | S175_TX (STM32 USART1 TX, PB6) |
| 4 | S175_RX (STM32 USART1 RX, PB7) |

Le STM32 sert de **relais** : la carte de contrôle lui parle en USART2, il renvoie vers l'écran
1,75" (USART1) et vers l'ESP32 de l'écran 1,64" (USART3).

## Brochage du STM32G431

| Broches | Fonction |
|---|---|
| PA2 / PA3 | USART2 vers la carte de contrôle (CTRL_TX1 / CTRL_RX1) |
| PB6 / PB7 | USART1 vers l'écran 1,75" (S175_TX / S175_RX) |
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

## Alimentation

- **VCC** = 5 V IHM arrivant par J101, protégé par une TVS SMF5.0A ; il alimente le TMC6300, les LED
  et part vers l'écran 1,75" par J102.
- **3V3** : abaisseur TLV62569 repris de la carte 1,64" ; il alimente STM32, ESP32, dalle, MT6701,
  VEML7700, HX711 (numérique).
- **VDDA** du STM32 : 3V3 filtré par une perle de ferrite.
- **GNDA** : masse analogique du pont de jauges et du HX711, reliée à GND en un point par NT101.
- **HX_AVDD** : alimentation analogique du HX711 régulée par son transistor PNP (MMBT4403).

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
- J107 → SW101, SW102, SW103 (8 liaisons ; SW_COM en commun) ;
- J101 : reprendre ses 10 liaisons après le décalage de 5 mm (VCC, CTRL_TX1 / RX1, RXD, TXD, STM_NRST, STM_BOOT0) ;
  supprimer les bouts restants ;
- U102 et ses condensateurs : finir le placement autour de (173,2 ; 108), puis TMC_*, MOT_*, VCC, 3V3, TMC_1V8 ;
  vias thermiques et liaison GND des pastilles 9, 14 et du pad central ;
- J105 → D118 → J106 (USB-C, voir plus haut).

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

- Nappe de la dalle 1,64" : mesurer la vraie nappe (longueur, partie souple) et confirmer J9 et la cale mousse.
- Points ouverts de la V4 SolidWorks (voir § Intégration mécanique).

### 4. Firmware

- STM32 : FOC du bouton (base SmartKnob, portée du ESP32 vers le STM32G431), relais des trois UART,
  lecture HX711 et MT6701, LED.
- ESP32 de l'écran 1,64" : code existant de la carte 1,64", liaison série avec le STM32 sur IO1/IO2.
