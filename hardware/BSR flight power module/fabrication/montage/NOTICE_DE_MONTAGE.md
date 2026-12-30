# Notice de montage — instrument de vol KHEPRI (r28)

24 décembre 2026, étapes de la BSR Drive revues le 28 décembre, règles et étapes 2, 5, 6, 11, 12 et 14 revues le 30 décembre pour la carte de contrôle **r29**. À lire avec les plans du dossier [`fabrication`](../README.md). Toutes les pièces, vis et câbles cités ont été modélisés, et le montage a été rejoué en 3D pièce par pièce, dans l'ordre de cette notice ([résultat](CONTROLE_DU_MONTAGE.md)). Les images montrent encore la carte de contrôle de la r28 : même contour, mêmes trous et mêmes prises que la r29. **Aucun exemplaire n'a encore été monté.** Le premier est un prototype : essais à blanc, réglages et contrôle par une personne qualifiée avant toute mise sous tension et avant tout usage en vol.

**Suivre l'ordre des étapes.** Plusieurs pièces ne passent plus si on en pose une autre avant : elles sont signalées par « avant ».

## Règles à respecter

- **Bus continu : 42 à 50,5 V, courant de défaut très élevé.** Travailler batterie débranchée, bagues et montre retirées. Attendre la décharge des condensateurs (tension sous 5 V entre les deux barrettes) avant de toucher.
- **Protection en amont obligatoire.** L'instrument n'a pas de fusible principal. Il faut, au plus près de la batterie du planeur, un fusible continu d'environ 200 A prévu pour au moins 58 V, puis un contacteur avec précharge. Ne jamais brancher ni débrancher les prises SurLok sous tension : elles ne sont pas anti-étincelle, et les condensateurs de l'instrument appellent un très fort courant.
- **Barrettes isolées** (gaine thermorétractable, ou deux couches de Kapton) avant le montage final, sauf aux points de contact. L'air seul fait 2 mm entre barrettes : assez pour 48 V au sec, pas pour une limaille ou une goutte d'eau.
- **Cellules lithium** : vérifier la polarité au multimètre avant chaque branchement. Ne jamais les souder ni les percer. Sur la carte de contrôle, `J21`, `J22`, `J23` et `J27` ont la même prise : **étiqueter W15, W16 et W18** avant de commencer. Chaque cellule doit avoir son circuit de protection, la carte ne la coupe pas en fin de décharge.
- **BSR Drive r28** : la prise USB J1 et le câble de J29 peuvent rester branchés ensemble, J1 est prioritaire. Sur une carte r27, ne jamais brancher les deux.
- Cartes manipulées avec bracelet antistatique. Capteurs de pression (HSC, MS5611) : ne pas laver, ne pas souffler dedans.
- Frein filet bleu sur toutes les vis dans le métal, **jamais sur le plastique**.

Couples indicatifs, à confirmer avec les fiches des composants :

| Vis | Où | Couple |
|---|---|---|
| M2 et M2,5 | inserts, plastique | 0,15 à 0,3 N·m |
| M3 | aluminium | 0,8 N·m |
| M4 | bornes REDCUBE du bus | 1 N·m |
| M5 | bornes REDCUBE des phases | 2 N·m (2,2 au maximum) |
| Écrou M6 à collet, laiton | phases | 2,5 N·m |
| Écrou M8 laiton mince | bus DC | 5 N·m |

Outils particuliers : clé six pans 2,5 mm **à boule** (vis du bus), **douille de 13 courte** (écrous M8), fer 80 W, pose-inserts, pince Deutsch à matricer (contacts taille 20), pinces JST et Molex.

## 1. Préparer les pièces

1. Poser les inserts au fer (PA12 : 240 à 260 °C) : capot 10 × M2,5 et 4 × M2, cadre du ventilateur 10 × M2,5, fond 10 × M2,5 et 8 × M4, brides Deutsch 4 × M3 chacune. Tarauder M4 les 4 trous de fixation du capot.
2. Vérifier à blanc que le capot, le cadre et le fond glissent dans les tôles : 0,12 mm de jeu par côté est prévu. Poncer si besoin.
3. Tarauder M4 le trou Ø3,3 de chaque barrette DC, puis isoler les barrettes.
4. Coller les deux cloches sur les MS5611 au mastic polyuréthane, sans boucher l'orifice du capteur. Laisser prendre 24 h.
5. Souder les deux CTN (10 kΩ, B 3435, fils isolés) en TH1 et TH2, **sans les cellules**. Les cellules restent rangées à part jusqu'à l'étape 11.
6. Capot : couper un jonc PMMA (acrylique) de Ø3 à **8,6 mm**, dépolir le bout intérieur, le coller dans le trou au-dessus du bouton, à fleur de la face avant. C'est lui qui amène la lumière au capteur de luminosité.
7. Capot : coller l'antenne souple 2,4 GHz sur la nervure ronde, face tournée vers le bouton, sortie du câble côté trou H109. Dans le boîtier en aluminium, derrière la carte, elle ne capterait presque rien.
8. Sur la carte de contrôle, visser par-dessous les 2 entretoises F-F de 15 mm (HM1, HM2) : 2 vis M3 × 6. Elles porteront la PMP.

## 2. Essayer chaque carte seule, avant d'empiler

Alimentation de laboratoire limitée en courant. Si la limite est atteinte, couper et chercher.

| Carte | Alimenter | Attendu |
|---|---|---|
| Contrôle r29 | 48 V, 0,2 A sur JB1 (+) et JB2 (−). Attendre 15 s, puis **relier les deux broches de J23** (sans la façade, la carte se croit sur ARRÊT) | départ immédiat : TP2 24 V (23,5 à 24,8), TP4 3,3 V, TP10 5 V, D5 allumée. Si J23 est déjà fermée, le 24 V arrive environ 6 s après le bus |
| Contrôle r29, secours | partie 3 de sa procédure d'essai, avec les deux cellules | l'instrument passe du bus aux cellules sans redémarrer |
| Façade | 5 V, 0,5 A sur J101 (1-3 = +, 4 = −) | 3,3 V sur les deux branches ; programmation par J3 et J103 |
| Écran rond | USB (J1) | 3,3 V ; programmation par J1 |
| PMP | **EEPROM U3 programmée** (outil TI du TPS26750). Mettre 3,3 V sur J8 broche 6 (− sur broche 1), puis source USB-C 5 V, 20 V, enfin 48 V | sortie de charge fixée à **50,5 V** ; **0 V dès qu'on retire le 3,3 V** |
| BSR Drive | 48 V, 0,3 A sur les bornes DC, moteurs débranchés | +5 V, 3,3 V ; programmation par J1 (USB) |

Suivre ensuite leurs procédures d'essai : [BSR Drive](../circuits/bsr_drive_instrument/6_essais/Drive_KHEPRI_r28_procedure_essais.pdf), 42 essais ; [carte de contrôle](../circuits/carte_controle/6_essais/KHEPRI_carte_controle_r29_procedure_essais.pdf), 53 essais.

La charge est **interdite par défaut**. Elle ne démarre que si la carte de contrôle met `PMP_CHG_EN` (IO12) à l'état haut. Instrument éteint, câble débranché ou programme planté : pas de charge.

## 3. Module façade

![Façade éclatée](images/01_facade_eclatee.jpg)

1. Carte de façade, face avant : souder les 3 fils W13 (20 mm) sur les pastilles J108.
2. Câble W03, en Y : sertir le bout PH 6 et mettre son boîtier ; laisser nus les 2 fils orange et gris du haut-parleur. Enfiler les 8 fils **un par un**, par le dessous du socle, dans l'arbre creux. Le boîtier GH 8, côté écran, se met après.
3. Brancher W03 sur J102, face avant, et passer les 2 fils du haut-parleur dans le trou H109, vers l'arrière. Poser le stator sur le socle, puis le socle sur la carte, les 8 fils à plat dans sa rainure : 3 vis M1,6 × 10 par l'arrière (à raccourcir si elles touchent le fond des taraudages du moteur reçu). Passer les 3 fils du moteur dans le trou H108 et brancher J104.
4. Essayer les deux inverseurs (SW101 en bas, SW103 en haut) et la prise USB-C à blanc dans le capot, **puis** les souder. SW103 est un C&K 7101SYC : levier simple, broches droites. **Vérifier à l'ohmmètre** : levier en haut, broches 1 et 2 se touchent (MARCHE) ; levier en bas, broches 2 et 3 (COUPURE).
5. Remplir de peinture blanche les lettres gravées du capot, essuyer le surplus. Poser le capot par l'avant, les deux leviers au milieu. Passer d'abord le câble de l'antenne dans le trou H109, de l'avant vers l'arrière, et sortir les fils W13 par la fente à 67,5°.
6. Écran 1,64" : par la fenêtre du capot, brancher sa nappe sur J9, puis coller la dalle dans sa feuillure, par l'avant (colle souple ou adhésif fin).
7. Au dos, souder W04a sur J106 : rouge 1, noir 2, jaune 3, bleu 4. Gaine sur chaque soudure.
8. Clipser la fiche W.FL de l'antenne sur le module ESP32 et ranger le mou du câble en une boucle à plat sur la carte, là où il n'y a pas de composant.
9. Sortir les 2 fils du haut-parleur par le trou de la plaque de fond, puis fermer : 4 vis M2 × 8.
10. Souder ces 2 fils sur le **haut-parleur Ø28** (orange sur +, gris sur −). Le poser dans sa bague, dos contre la plaque et membrane vers l'arrière, avec un filet de colle souple sur le bord.
11. Souder W13 sur l'anneau de LED et le retourner dans sa gorge. **Ne pas poser la bande diffusante.**
12. Enfiler le rotor : le bout fendu de l'arbre se resserre au passage. Vérifier que l'aimant d'angle est bien au-dessus du capteur (jeu voisin de 2 mm) et que le rotor tourne librement.
13. Brancher W01 sur J101 et W02 sur J107.

Le bouton reste nu jusqu'à la pose dans le tableau. **Protéger la fiche GH 8 qui dépasse de l'arbre.**

### Module écran et bague, sur table

![Module écran éclaté](images/02_bouton_eclate.jpg)

1. Glisser la **pile CR1220** depuis le bord de la carte, face **+ vers l'écran** : on n'y accède plus une fois la dalle collée. Prendre une pile neuve. Essayer aussi la **microSD**.
2. Visser la carte sur son support : 3 vis M2 × 4.
3. Coller l'entretoise, plier la nappe de la dalle une seule fois, la verrouiller dans J3, coller la dalle.
4. Presser la fourche dans la bague tournante : les deux se posent ensuite d'un bloc.
5. Essayer tout de suite, sur table, la fiche GH 8 dans J2 par la fenêtre du support, puis le clic du support sur l'arbre. La fiche passe au ras de la prise USB-C : l'incliner un peu.

![Façade de dos](images/03_facade_de_dos.jpg)

## 4. Base : tôle du bas, dissipateur, prises de phase

![Base](images/04_base_dissipateur.jpg)

1. Poser le dissipateur dans la tôle du bas : 3 vis fraisées M2,5 × 6 dans le flanc droit.
2. Par-dessous, monter les 6 prises SurLok : 12 vis M3 × 8. Ordre depuis l'avant : rouge **1**, noir **1**, orange **1** (moteur gauche), puis rouge **2**, noir **2**, orange **2** (moteur droit). Le chiffre est la clé de détrompage : avec deux séries identiques, on pourrait inverser les moteurs. Étiqueter les prises GAUCHE et DROIT.

## 5. BSR Drive et barrettes de phase

![Drive et phases](images/05_drive_et_phases.jpg)

1. **Régler SW1 de la Drive** (terminaison CAN, démarrage normal) : il n'est plus accessible une fois la carte vissée. Poser les 2 petites mousses (8 × 14 mm) en face des DRV8301, et les 10 rondelles isolantes sur les bossages. Sur le plateau, en face des transistors, étaler environ 3 mL de **pâte thermique** à combler les jeux (5 W/m·K au moins, isolante, qui ne durcit pas) : elle doit remplir 2,4 mm. Pas de mousse sous les transistors.
2. **Avant de poser la carte**, préparer les faisceaux W10, W11, W05 et W06 : ils ne sont plus accessibles ensuite. W10 va sur J4 (moteur gauche), W11 sur J8 (moteur droit), W05 sur J29, W06 sur J3 (broches 2 à 5). Les contacts Deutsch de W10 et W11 sont sertis mais pas encore dans leurs boîtiers.
3. Poser la Drive, composants chauds vers le bas : 6 vis M3 × 8, 3 entretoises M3 de 14 mm en H2, H4 et H7, et **1 entretoise M3 de 12 mm en H5**. Sur H7, présenter un plat de l'entretoise face à la barrette.
   - Sur l'entretoise de H5, coller une pastille de **mousse acrylique adhésive de 2 mm**. Laisser le film du dessus, sa languette tournée vers l'arrière. C'est l'appui du coin de J26, à l'arrière de la carte de contrôle, à gauche vu de l'avant. Ce coin porte les pièces lourdes : sans appui, le calcul le fait résonner vers 130 Hz.
4. Contrôler à l'ohmmètre : aucune continuité entre le dissipateur et les bornes.
5. Sur chaque goujon M6 : entretoise cuivre, le bout de Ø11 vers le haut, puis la barrette de la couleur de la prise. Visser l'écrou à collet à la main, collet dans le trou de la barrette. Poser la vis M5 × 8 et sa rondelle Ø9 côté borne, à la main. Serrer l'écrou à 2,5 N·m, puis la vis à 2 N·m. Vérifier qu'il reste au moins 1,5 mm entre deux barrettes voisines.

## 6. Carte de contrôle, ventilateur

![Contrôle et ventilateur](images/06_controle_et_ventilateur.jpg)

1. Visser le montant avant (2 vis M3 × 10) et le guide de nappe (1 vis fraisée M3 × 8) sur la face avant du dissipateur.
2. Brancher W05 sur J30 et W06 sur J31, descendre la carte 5 mm en arrière de sa place, puis l'avancer : son bord avant entre dans la rainure du montant.
3. La serrer avec 3 vis M3 × 6 en HD2, HD4 et HD7. Tirer ensuite la languette du film, par l'arrière, puis appuyer dix secondes sur le coin de J26.
4. Mettre le bouchon W18 sur **J27** (repère « COUPURE 24V CH. NF »), jamais sur J23. Sans lui, la sortie 24 V des chaussettes reste coupée. Il ne coupe pas les moteurs.
5. Clipser le ventilateur dans son cadre par l'arrière (4 crochets), puis descendre l'ensemble dans la tôle : l'air va **de l'avant vers le dissipateur**. Brancher W08 sur J25, **ventilateur 24 V à 4 fils** : fil noir en face du repère 1 (G), puis rouge (24V), jaune (TACH), bleu (PWM). Si l'ordre du ventilateur reçu est différent, ne pas brancher : déplacer les contacts dans la fiche. Ranger le fil en trop ou le raccourcir, loin des pales.

## 7. Façade en place

![Façade branchée](images/07_facade_branchee.jpg)

1. Poser le module façade à l'avant de la tôle du bas.
2. Faire descendre W01 et W02 dans l'angle bas gauche, les remonter par le guide, les tenir avec 2 colliers de 2,5 mm.
3. Brancher W01 sur J20 et W02 sur J29 **maintenant** : la PMP les couvrira.

## 8. Ensemble arrière, sur table

![Ensemble arrière](images/08_ensemble_arriere.jpg)

1. Poser les 3 boîtiers Deutsch par l'extérieur, puis les 2 brides : 8 vis M3 × 10 **par l'intérieur**. Au milieu DTM04-6P, à gauche DTM04-08PA (moteur gauche), à droite DTM04-08PB (moteur droit), vu de l'avant. À faire **avant les prises du bus** : ensuite la bride haute ne passe plus.
2. Monter les 3 traversées pneumatiques avec leur joint (haut du fond : Pt, TE, Ps en partant de la gauche, vu de l'avant).
3. Visser les 2 prises SurLok du bus par l'extérieur : 8 vis M4 × 8. Rouge à gauche vu de l'avant.
4. Mettre **3 vis M4 × 6 dans la semelle basse de chaque barrette avant de la poser** : une fois la barrette sur son goujon, quatre d'entre elles n'entrent plus. Elles tiennent par leur tête.
5. Pour chaque pôle : barrette sur le goujon M8, cosse M8 de W19 (rouge) ou W20 (noir), écrou M8 mince. Serrer **à la douille de 13 par l'avant** : ce n'est plus possible une fois l'ensemble en place. Si le goujon dépasse l'écrou de plus de 5 mm, le recouper.

## 9. Pose de l'ensemble arrière

![Arrière en place](images/09_arriere_en_place.jpg)

1. Brancher W09 sur J26.
2. Présenter l'ensemble par l'arrière, **3 à 4 mm plus haut que sa place** : les pointes des 6 vis passent au-dessus des bornes. La semelle basse des barrettes passe entre la Drive et la carte de contrôle, la semelle haute au-dessus. Rien ne doit forcer.
3. À 3 cm de la position finale, pousser les contacts de W09, W10 et W11 dans leurs boîtiers Deutsch jusqu'au clic, puis poser les cales WM.
4. Terminer la course, puis descendre : les 6 vis tombent dans leurs bornes. **Vérifier à la lampe qu'il reste 2 mm** entre la barrette + et la barrette de phase orange arrière, et que la gaine n'est ni pincée ni coupée. Les serrer à la clé à boule par les trous de la semelle haute. Les deux vis à côté des goujons M8 se prennent en biais (20°), par l'extérieur.
5. Cosses M4 : W19 sur JB1 (+), W20 sur JB2 (−), glissées à la pince dans l'axe de leur fil, avec 2 rondelles plates et 1 rondelle ressort sous chaque vis M4 × 6. **Vérifier la polarité à l'ohmmètre.**
6. Tubes silicone 1,6 × 3,2 mm : Pt sur l'embout gauche du HSC (T1) ; TE sur la cloche TE (T2) ; Ps sur le té (T3a), puis cloche statique (T3b) et embout droit du HSC (T3c).

## 10. Carte de charge PMP

![PMP](images/10_pmp.jpg)

1. Brancher W07 sur J8 (sous la PMP) **avant** de la poser, puis sur J24 de la carte de contrôle.
2. Présenter la PMP en biais, l'arrière relevé d'environ 12 mm, engager son bord avant dans la rainure du montant, puis la rabattre sur les 2 entretoises et les 2 barrettes : 2 vis M4 × 6 dans les barrettes. Les 2 trous des entretoises restent libres : ils servent à l'étape 11. Film Kapton entre la PMP et la barrette +.
3. Accoupler les deux moitiés du connecteur Nano-Fit et le coller à la tôle avec une mousse adhésive.

## 11. Cellules de secours

![Cellules](images/11_cellules.jpg)

1. Clipser le tiroir sur la PMP et le fixer avec 2 vis M3 × 6, qui traversent la PMP et se prennent dans les entretoises. Coller les 2 cellules 404050 avec un adhésif fin, puis une CTN sur chaque cellule (ruban Kapton) : **TH1 sur la cellule arrière**, qui est au-dessus de l'inductance de la PMP et chauffe le plus, TH2 sur la cellule avant.
2. Vérifier les polarités (fil 1 = moins, fil 2 = plus), puis brancher W16 (cellule basse) sur J21 et W15 (cellule haute) sur J22. **Jamais sur J23**, à 10 mm de J21 : la cellule y serait en court-circuit.
3. Coller un film isolant (Kapton ou Nomex) sous la tôle du haut, au-dessus des cellules.

## 12. Contrôles avant fermeture

- Isolement à l'ohmmètre, plus de 1 MΩ : tôle / bus +, tôle / bus −, tôle / chaque phase.
- Pas de court-circuit entre + et − du bus, ni entre deux phases.
- Continuité de chaque contact Deutsch jusqu'à la carte ([table des fils](../cables/table_des_fils.csv)).
- Étanchéité de Pt, TE et Ps à la poire, sans dépasser 5 kPa.
- Ventilateur libre, aucun fil dans les pales.
- Mise sous tension à 48 V limitée à 0,5 A, moteurs débranchés, inverseur sur SOL. L'instrument s'allume tout de suite sur ses cellules, le ventilateur environ 6 s après l'arrivée du 48 V : écrans, bouton, anneau, ventilateur, mesures de pression.
- Charge par la prise de façade : 50,5 V au bus, puis courant au wattmètre. **Contrôler qu'elle s'arrête** quand on met l'inverseur sur ARRÊT.

## 13. Fermeture et pose dans le tableau

![Fermé](images/12_ferme.jpg)

1. Tôle du haut : 19 vis fraisées M2,5 × 6. Tôle du bas : les 14 qui restent.
2. Découper le tableau au [gabarit](../tolerie_et_cuivre/Gabarit_tableau_de_bord.dxf) : **un simple trou de Ø80** et 4 trous Ø4,3.
3. Présenter l'instrument par l'arrière, sans son bouton, levier de la coupure en haut : **4 vis M4 × 8** par l'avant, 5 mm en prise dans le capot.

4. **Clipser le bouton par l'avant.**

![Bouton par l'avant](images/17_bouton_par_l_avant.jpg)

   - Bande lumineuse : la centrer sur l'anneau de LED, à cheval sur le tableau, avec 2 points d'adhésif fin.
   - Bague et fourche : les pousser ensemble sur le rotor, jusqu'en butée. La bague doit tourner sans toucher la bande.
   - Module écran : le tenir devant la bague, passer la fiche GH 8 par la fenêtre, la brancher sur J2, glisser les fils dans la fente du moyeu.
   - Aligner la nervure du support avec la fente de l'arbre, ranger les 35 mm de mou en boucle sous la carte, puis **pousser jusqu'au clic**. Aucune colle.
   - Pour l'enlever : une petite ventouse sur l'écran, tirer droit, débrancher J2.

![Dans le tableau](images/15_tableau_de_bord.jpg)

5. **Cache rouge de la coupure**, charnière en haut. Poser l'embase sur le canon de l'inverseur, ergot dans son trou, et serrer l'écrou du canon avec une clé à tube de 8 (Ø 12 mm au plus dehors). Présenter le couvercle ouvert vers le haut, passer la vis M2 × 16 par la droite, l'écrou frein à gauche. Serrer peu à peu : le couvercle doit **tenir ouvert tout seul**, et se fermer d'un doigt. Contrôler ensuite, dix fois de suite :
   - il se soulève par la languette et bascule au-dessus du tableau de bord sans toucher le levier ;
   - ouvert, le levier descend sur **COUPURE** d'un seul geste, sans rien tirer ;
   - levier en bas, il refuse de se fermer ; levier en haut, il se ferme sur **MARCHE** ;
   - fermé, il ne s'ouvre pas en secouant le tableau. Sinon, resserrer la vis.

   Remettre le levier en haut réautorise la propulsion : le logiciel doit exiger un retour du bouton à zéro avant de redonner de la puissance.

![Cache fermé](images/19_cache_ferme.jpg)

![Cache ouvert](images/16_cache_ouvert.jpg)

6. **Poser un appui à l'arrière.** L'instrument pèse environ 1,6 à 1,8 kg et dépasse de 235 mm derrière le tableau : les 4 vis du capot plastique ne doivent pas porter seules cette charge. Deux taraudages M4 l'attendent dans le flanc droit du dissipateur, à 170 et 212 mm derrière le tableau : 2 vis M4 × 10 à travers la tôle (épaisseur de patte 2 mm au plus). La patte dépend du planeur, elle reste à dessiner.
7. **Brider les câbles** 35 et 10 mm² à la structure, à moins de 150 mm des prises. Sinon leur poids tire sur les barrettes, et les barrettes sur les bornes soudées.

![Arrière fermé](images/13_ferme_arriere.jpg)

### Carte microSD, au sol

![Encoche du bouton](images/18_encoche_microsd.jpg)

La bague a une seule encoche, repérée par un trait gravé en face avant. **Instrument coupé, au sol uniquement.**

- **MicroSD** : trait **en haut**. Appuyer sur la carte avec une pince fine en plastique jusqu'au clic, elle ressort de 4 mm, la tirer. Au remontage, l'enfoncer jusqu'au clic. Ne pas tourner le bouton tant qu'elle dépasse : elle le bloque.
- Ensuite, tourner le bouton d'un quart de tour : l'ouverture est refermée.

## 14. Avant de raccorder au planeur

Rien de ce qui suit n'est dans l'instrument. **Ne pas le brancher à une batterie tant que ce n'est pas fait.**

1. **Fusible principal** : environ 200 A, continu, 58 V au moins, au plus près de la batterie.
2. **Contacteur avec précharge**, commandé par le BMS. Pour les 1 420 µF de l'instrument (Drive r28 et carte de contrôle r29) : résistance de 22 à 47 Ω, 1,8 J par mise sous tension, contacteur fermé **entre 0,3 et 2,5 s** après le début de la précharge. Sans précharge, le calcul donne 600 à 1 300 A et jusqu'à 76 V sur le bus. Au-delà de 2,5 s, l'instrument essaie de démarrer à travers la résistance.
3. **Coupure câblée en dur.** Le levier sous le cache rouge ne coupe rien lui-même : il envoie un signal, que le logiciel transforme en ordre au BMS. J27 ne coupe que le 24 V des chaussettes. Il faut un organe à portée du pilote qui ouvre la bobine du contacteur sans passer par un logiciel.
4. **Sur ARRÊT, seule la carte de contrôle s'éteint** : la BSR Drive reste alimentée par le bus. Avant tout essai avec un moteur, activer dans la Drive le chien de garde de chaque axe (`enable_watchdog`, `watchdog_timeout`) : sans message pendant 0,5 s, les moteurs doivent se couper.
5. **Courant moteur limité à 50 A efficaces par phase** (70 A crête), soit environ 2,4 kW par moteur, **pour les premiers essais**. Les prises SurLok et les bornes M5 (Würth 7466005R) sont annoncées pour 70 A ; à 3 kW par moteur il en passe environ 61. Monter par paliers en mesurant l'échauffement des bornes, des barrettes et du circuit.
6. **Second fil MARCHE.** Un seul fil coupé dans W02 éteint tout l'instrument, même sur ses cellules. Un second câble entre l'inverseur et `J23` supprime ce risque ; il n'est pas encore dans la table des faisceaux.
7. **Radio de bord** : écouter de 118 à 137 MHz, instrument éteint puis allumé, chaussettes en marche. En cas de souffle ou de sifflement, clipser des ferrites sur W09, W19 et W20, contre le fond.
8. **Logiciel à écrire et à essayer moteurs déposés** ([carte de contrôle](../circuits/carte_controle/5_programme/Adaptation_du_programme.md)) : retour du bouton à zéro exigé avant tout redémarrage ; charge permise seulement si le ventilateur tourne et si les deux CTN sont entre 0 et 45 °C ; coupure des moteurs si le ventilateur s'arrête ou si le dissipateur chauffe trop.
