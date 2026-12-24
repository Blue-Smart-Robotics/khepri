# Notice de montage — instrument de vol KHEPRI (r21)

24 décembre 2026. À lire avec les plans du dossier [`fabrication`](../README.md). Toutes les pièces, vis et câbles cités ont été modélisés et contrôlés ensemble en 3D ; **aucun exemplaire n'a encore été monté**. Le premier est un prototype : essais à blanc, réglages et contrôle par une personne qualifiée avant toute mise sous tension et avant tout usage en vol.

## Règles à respecter

- **Bus continu : 42 à 50,5 V, courant de défaut très élevé.** Travailler batterie débranchée, bagues et montre retirées. Attendre la décharge des condensateurs (tension sous 5 V entre les deux barrettes) avant de toucher.
- **Barrettes isolées** (gaine thermorétractable ou Kapton) avant le montage final, sauf aux points de contact.
- **Cellules lithium** : vérifier la polarité au multimètre avant chaque branchement. Ne jamais les souder ni les percer.
- **Ne jamais brancher en même temps** la prise USB J1 de la BSR Drive et le câble de J29 : ce sont les mêmes lignes.
- Cartes manipulées avec bracelet antistatique. Capteurs de pression (HSC, MS5611) : ne pas laver, ne pas souffler dedans.
- Frein filet bleu sur toutes les vis dans le métal, **jamais sur le plastique**.

Couples indicatifs, à confirmer avec les fiches des composants :

| Vis | Où | Couple |
|---|---|---|
| M2 et M2,5 | inserts, plastique | 0,15 à 0,3 N·m |
| M3 | aluminium | 0,8 N·m |
| M4 | bornes REDCUBE | 1 N·m |
| Écrou M6 laiton mince | phases | 2,5 N·m |
| Écrou M8 laiton mince | bus DC | 5 N·m |

Outils particuliers : clé six pans 2,5 mm **à boule** (vis du bus), **douille de 13 courte** (écrous M8), fer 80 W, pose-inserts, pince Deutsch à matricer (contacts taille 20), pinces JST et Molex.

## 1. Préparer les pièces

1. Poser les inserts au fer (PA12 : 240 à 260 °C) : capot 10 × M2,5 et 4 × M2, cadre du ventilateur 10 × M2,5, fond 10 × M2,5 et 8 × M4, brides Deutsch 4 × M3 chacune, joue arrière 1 × M2,5.
2. Vérifier à blanc que le capot, le cadre et le fond glissent dans les tôles : 0,12 mm de jeu par côté est prévu. Poncer si besoin.
3. Tarauder M4 le trou Ø3,3 de chaque barrette DC, puis isoler les barrettes.
4. Coller les deux cloches sur les MS5611 au mastic polyuréthane, sans boucher l'orifice du capteur. Laisser prendre 24 h.
5. Coller les deux CTN (10 kΩ, B 3435) chacune sur sa cellule et les souder en TH1 et TH2.
6. Capot : couper un jonc PMMA (acrylique) de Ø3 à **8,6 mm**, dépolir le bout intérieur, le coller dans le trou au-dessus du bouton, à fleur de la face avant. C'est lui qui amène la lumière au capteur de luminosité.
7. Capot : coller l'antenne souple 2,4 GHz sur la nervure ronde, face tournée vers le bouton, sortie du câble côté trou H109. Dans le boîtier en aluminium, derrière la carte, elle ne capterait presque rien.
8. Sur la carte de contrôle, visser par-dessous les 2 entretoises F-F de 15 mm (HM1, HM2) : 2 vis M3 × 6. Elles porteront la PMP.

## 2. Essayer chaque carte seule, avant d'empiler

Alimentation de laboratoire limitée en courant. Si la limite est atteinte, couper et chercher.

| Carte | Alimenter | Attendu |
|---|---|---|
| Contrôle | 48 V, 0,1 A sur JB1 (+) et JB2 (−), **J29 broche 2 reliée à la broche 1** (sans la façade, la carte se croit sur ARRÊT) | +24V ≈ 25 V ; +VSYS ≈ 25 V ; +3.3V ; +5V_SENS ; +5V_IHM |
| Contrôle, secours | 2 × 4 V sur J21 et J22 (2 × 0,1 A), sans bus | la carte démarre quand la façade est sur SOL ou VOL |
| Façade | 5 V, 0,5 A sur J101 (1-3 = +, 4 = −) | 3,3 V sur les deux branches ; programmation par J3 et J103 |
| Écran rond | USB (J1) | 3,3 V ; programmation par J1 |
| PMP | **EEPROM U3 programmée** (outil TI du TPS26750), puis source USB-C 5 V, 20 V, enfin 48 V | sortie de charge fixée à **50,5 V** |
| BSR Drive | 48 V, 0,3 A sur les bornes DC, moteurs débranchés | +5 V, 3,3 V ; programmation par J1 (USB) |

La ligne `PMP_CHG_EN` (IO12 de la carte de contrôle) **interdit** la charge à l'état haut.

## 3. Module façade

![Façade éclatée](images/01_facade_eclatee.jpg)

1. Souder les 3 fils W13 (20 mm) sur les pastilles J108 de la façade.
2. Poser le stator sur le socle, puis le socle sur la face avant de la carte : 3 vis M1,6 × 10 par l'arrière (à raccourcir si elles touchent le fond des taraudages du moteur reçu). Passer les 3 fils du moteur dans le trou H108 et brancher J104.
3. Brancher la nappe de l'écran 1,64" sur J9 en posant la carte dans le capot. Sortir les fils W13 par la fente à 67,5°. Passer d'abord le câble de l'antenne dans le trou H109, de l'avant vers l'arrière.
4. Essayer les deux inverseurs à blanc dans le capot, **puis** les souder. Même chose pour la prise USB-C.
5. Souder W04a sur J106 : rouge 1, noir 2, jaune 3, bleu 4. Gaine sur chaque soudure.
6. Clipser la fiche W.FL de l'antenne sur le module ESP32 et ranger le mou du câble en une boucle à plat sur la carte, là où il n'y a pas de composant.
7. Fermer avec la plaque de fond : 4 vis M2 × 8.
8. Souder W13 sur l'anneau, le retourner dans sa gorge, coller la bande diffusante par-dessus.

![Bouton éclaté](images/02_bouton_eclate.jpg)

9. Câble W03 : sertir les deux bouts, mettre le boîtier PH côté façade (J102), enfiler les 6 fils **un par un** dans l'arbre creux, puis mettre le boîtier GH.
10. Enfiler le rotor et sa fourche. Vérifier qu'il tourne sans frotter et que son aimant d'angle est bien au-dessus du capteur (jeu voisin de 2 mm).
11. Fixer le porte-écran sur l'arbre (méplat), souder le haut-parleur sur J5, brancher W03 sur J2, visser la carte ronde : 3 vis M2 × 4.
12. Coller l'entretoise, plier la nappe de la dalle une seule fois, la verrouiller dans J3, coller la dalle, enfiler la bague tournante.
13. Brancher W01 sur J101 et W02 sur J107.

![Façade de dos](images/03_facade_de_dos.jpg)

## 4. Base : tôle du bas, dissipateur, prises de phase

![Base](images/04_base_dissipateur.jpg)

1. Presser la joue avant : ses 4 languettes entrent entre les ailettes, du côté de l'encoche.
2. Poser le dissipateur dans la tôle du bas : 3 vis fraisées M2,5 × 6 dans le flanc droit.
3. Visser la joue arrière : 1 vis M2,5 × 6.
4. Par-dessous, monter les 6 prises SurLok : 12 vis M3 × 8. Ordre depuis l'avant : rouge, noir, orange, puis rouge, noir, orange.

## 5. BSR Drive et barrettes de phase

![Drive et phases](images/05_drive_et_phases.jpg)

1. Poser les 4 mousses thermiques sur le plateau, et les 10 rondelles isolantes sur les bossages.
2. **Avant de poser la carte**, préparer les faisceaux W10, W11, W05 et W06 : ils ne sont plus accessibles ensuite. W10 va sur J4 (moteur gauche), W11 sur J8 (moteur droit), W05 sur J29, W06 sur J3 (trous 2 à 5). Les contacts Deutsch de W10 et W11 sont sertis mais pas encore dans leurs boîtiers.
3. Poser la Drive, composants chauds vers le bas : 7 vis M3 × 8, et 3 entretoises M3 de 14 mm en H2, H4 et H7. Sur H7, présenter un plat de l'entretoise face à la barrette.
4. Contrôler à l'ohmmètre : aucune continuité entre le dissipateur et les bornes.
5. Sur chaque goujon M6 : entretoise cuivre, barrette, écrou M6. Vis M4 × 6 côté borne. Les barrettes longues des phases orange se montent retournées.

## 6. Carte de contrôle, ventilateur

![Contrôle et ventilateur](images/06_controle_et_ventilateur.jpg)

1. Visser le montant avant (2 vis M3 × 10) et le guide de nappe (1 vis fraisée M3 × 8) sur la face avant du dissipateur.
2. Brancher W05 sur J30 et W06 sur J31, puis descendre la carte sur les 3 entretoises en engageant son bord avant dans la rainure du montant.
3. La serrer avec 3 vis M3 × 6 en HD2, HD4 et HD7.
4. Mettre le bouchon W18 sur J27. Sans lui, la sortie 24 V des chaussettes reste coupée.
5. Descendre le ventilateur dans son cadre, puis l'ensemble dans la tôle : l'air va **de l'avant vers le dissipateur**. Brancher W08 sur J25.

## 7. Façade en place

![Façade branchée](images/07_facade_branchee.jpg)

1. Poser le module façade à l'avant de la tôle du bas.
2. Faire descendre W01 et W02 dans l'angle bas gauche, les remonter par le guide, les tenir avec 2 colliers de 2,5 mm.
3. Brancher W01 sur J20 et W02 sur J29 **maintenant** : la PMP les couvrira.

## 8. Ensemble arrière, sur table

![Ensemble arrière](images/08_ensemble_arriere.jpg)

1. Visser les 2 prises SurLok du bus : 8 vis M4 × 8. Rouge à gauche vu de l'avant.
2. Pour chaque pôle : barrette sur le goujon M8, cosse M8 de W19 (rouge) ou W20 (noir), écrou M8 mince. Serrer **à la douille de 13 par l'avant** : ce n'est plus possible une fois l'ensemble en place. Si le goujon dépasse l'écrou de plus de 5 mm, le recouper.
3. Monter les 3 traversées pneumatiques avec leur joint (haut du fond : Pt, TE, Ps en partant de la gauche, vu de l'avant).
4. Fixer les 3 boîtiers Deutsch avec les 2 brides : 8 vis M3 × 10 **par l'intérieur**. Au milieu DTM04-6P, à gauche DTM04-08PA (moteur gauche), à droite DTM04-08PB (moteur droit).

## 9. Pose de l'ensemble arrière

![Arrière en place](images/09_arriere_en_place.jpg)

1. Brancher W09 sur J26.
2. Glisser l'ensemble par l'arrière : la semelle basse des barrettes passe entre la Drive et la carte de contrôle, la semelle haute au-dessus. Rien ne doit forcer.
3. À 3 cm de la position finale, pousser les contacts de W09, W10 et W11 dans leurs boîtiers Deutsch jusqu'au clic, puis poser les cales WM.
4. Terminer la course. Poser les 6 vis M4 × 6 du bus à la pince, les serrer à la clé à boule par les trous de la semelle haute. Les deux vis à côté des goujons M8 se prennent en biais (20°), par l'extérieur.
5. Cosses M4 : W19 sur JB1 (+), W20 sur JB2 (−), avec 2 rondelles plates et 1 rondelle ressort sous chaque vis M4 × 6. **Vérifier la polarité à l'ohmmètre.**
6. Tubes silicone 1,6 × 3,2 mm : Pt sur l'embout gauche du HSC (T1) ; TE sur la cloche TE (T2) ; Ps sur le té (T3a), puis cloche statique (T3b) et embout droit du HSC (T3c).

## 10. Carte de charge PMP

![PMP](images/10_pmp.jpg)

1. Brancher W07 sur J8 (sous la PMP) **avant** de la poser, puis sur J24 de la carte de contrôle.
2. Poser la PMP dans la rainure du montant, sur les 2 entretoises et les 2 barrettes : 2 vis M4 × 6 dans les barrettes. Les 2 trous des entretoises restent libres : ils servent à l'étape 11. Film Kapton entre la PMP et la barrette +.
3. Accoupler les deux moitiés du connecteur Nano-Fit et le coller à la tôle avec une mousse adhésive.

## 11. Cellules de secours

![Cellules](images/11_cellules.jpg)

1. Clipser le tiroir sur la PMP et le fixer avec 2 vis M3 × 6, qui traversent la PMP et se prennent dans les entretoises. Coller les 2 cellules 404050 avec un adhésif fin.
2. Vérifier les polarités, puis brancher W16 (cellule basse) sur J21 et W15 (cellule haute) sur J22.
3. Coller un film isolant (Kapton ou Nomex) sous la tôle du haut, au-dessus des cellules.

## 12. Contrôles avant fermeture

- Isolement tôle / bus + et tôle / bus − : plus de 1 MΩ.
- Pas de court-circuit entre + et − du bus, ni entre deux phases.
- Continuité de chaque contact Deutsch jusqu'à la carte ([table des fils](../cables/table_des_fils.csv)).
- Étanchéité de Pt, TE et Ps à la poire, sans dépasser 5 kPa.
- Ventilateur libre, aucun fil dans les pales.
- Mise sous tension à 48 V limitée à 0,3 A, moteurs débranchés, inverseur sur SOL : écrans, bouton, anneau, ventilateur, mesures de pression.
- Charge par la prise de façade : 50,5 V au bus, puis courant au wattmètre.

## 13. Fermeture et pose dans le tableau

![Fermé](images/12_ferme.jpg)

1. Tôle du haut : 18 vis fraisées M2,5 × 6. Tôle du bas : finir les 18 siennes.
2. Présenter l'instrument par l'arrière du tableau (trou Ø80, 4 trous Ø4,3) : **4 vis M4 × 8**, 5 mm en prise dans le capot.
3. Visser le capot rouge de la coupure une fois l'instrument en place.
4. **Prévoir un appui à l'arrière.** L'instrument pèse environ 1,6 à 1,8 kg et dépasse de 235 mm derrière le tableau : les 4 vis du capot plastique ne doivent pas porter seules cette charge.

![Arrière fermé](images/13_ferme_arriere.jpg)
