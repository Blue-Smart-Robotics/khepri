# Drive KHEPRI r28 : dossier de fabrication

Commande des deux moteurs de l'instrument KHEPRI : 42 à 51 V continus, 143 A à l'entrée, 156,5 x 50 mm, 6 couches de cuivre 70 µm, 2,0 mm. Établi le 28 décembre 2026 après audit de la révision 27 (dépôt khepri, commit 569381f). Remplace la r27.

**Statut au 28 décembre 2026 : conception terminée, aucune carte r28 n'a encore été fabriquée.** Tout ce qui suit vient de calculs, de simulations et de relectures de fichiers. Aucun vol avant la réussite des essais du dossier 6.

| Dessus (vers le dissipateur) | Dessous (vers la carte de contrôle) |
|---|---|
| ![Dessus](images/dessus.png) | ![Dessous](images/dessous.png) |

## Pourquoi ne pas fabriquer la r27

- **Les six bornes du bus (JDC1 à JDC6) ne rentrent pas** : trou de 4,5 mm pour un pion de 5,0 mm.
- **Les huit condensateurs de bus reçoivent trois fois le courant qu'ils admettent** : 4,2 A chacun pour 1,4 A, à 55 A efficaces par phase.
- **Le processeur reste en reset** : superviseur à 4,63 V sur une alimentation de 3,3 V (B6).
- **La tension du bus n'est pas mesurable** : la mesure sature à 36 V, la batterie en donne 42 à 50 (R6, R7). La protection de surtension ne peut pas agir.
- **D1 tient 40 V** sur un nœud qui monte à 50 V.
- **Les deux transistors d'un demi-pont risquent de conduire ensemble** à chaque commutation : temps mort de 150 ns trop court pour leurs grilles.
- **À 61 A efficaces**, avec les mousses prévues : 146 °C aux jonctions, 161 °C aux condensateurs, 169 °C dans le cuivre.

## Contenu

| Dossier | Pour quoi faire |
|---|---|
| `1_fabrication` | Gerbers et perçages (zip à téléverser), netlist IPC-D-356 pour le test électrique, notes en anglais pour le fabricant |
| `2_assemblage` | Classeur de nomenclature (avec les changements r27 à r28), fichier d'achat CSV, fichier de placement CSV, plan de montage |
| `3_schema` | Schéma en PDF, circuit nu en STEP, carte avec l'encombrement des pièces en STEP pour l'assemblage SolidWorks |
| [`bsr_drive_instrument/`](../../../bsr_drive_instrument/) | Projet KiCad 9 complet, avec ses bibliothèques et ses modèles 3D. Contrôlé aussi avec KiCad 10. La r27 n'avait pas de schéma |
| `5_micrologiciel` | Correctif, option de compilation et réglages de départ |
| `6_essais` | Procédure d'essai des premiers exemplaires, 42 essais à cocher |
| `7_controles` | Rapports des contrôles faits sur ces fichiers |

## Commander les 2 premières cartes

1. Fabricant : **PCBWay**, empilage catalogue n° 60 (6 couches, 2,0 mm, 70 µm partout). JLCPCB ne propose pas ce cuivre en 6 couches de 2,0 mm. Envoyer le zip et les notes. Faire confirmer par écrit : empilage, cuivre 70 µm sur les six couches, vias bouchés et recouverts, 12 grands trous non métallisés à ±0,05 mm, anneaux de 0,15 mm, **vernis vert** avec ses barrettes entre les broches de U2, U4, U5, U7, U9 et J1 (0,20 mm d'écart : dans une autre couleur, PCBWay les perd [sous 0,22 mm](https://www.pcbway.com/helpcenter/soldermask_issues/Soldermask_bridge.html)).
2. Assembleur : fichier d'achat, fichier de placement, plan de montage. Vérifier avec lui le sens de chaque pièce polarisée.
3. Fournisseurs : confirmer NTMFS2D1N08XT1G (délai d'usine annoncé de 66 semaines ; remplaçant : NTMFS6H801NT1G, plus résistant de 47 %) et EEHZV1J101UP. Diodes D6 à D17 : PMEG2010BELD, garantie pour des pointes répétées de 3 A quand la simulation en donne 2 ; ne pas la remplacer par une PMEG3005EL, garantie pour 1 A.
4. Micrologiciel du dossier 5, puis procédure d'essai dans l'ordre.

## Ce qui change dans l'instrument

| Sujet | r27 | r28 |
|---|---|---|
| Contour, trous de fixation, bornes de phase et de bus, J4, J8 | | identiques, au même endroit |
| Trou H1 | présent, sans bossage en face | supprimé |
| Thermique | mousses de 1,5 mm sous les transistors | **pâte thermique de 5 W/m·K au moins**, environ 3 mL, dans l'espace de 2,4 mm entre la carte et le plateau. Les mousses des DRV8301 restent |
| Précharge du planeur | 448 µF | **1 200 µF** : 22 à 47 Ω, 0,3 s au moins, 1,6 J par mise sous tension (2,5 s au plus avec la carte de contrôle r29) |
| Câble W05 (USB) | J29 à 23 mm du bord gauche | J29 à 5 mm du bord gauche ; les 100 mm du câble suffisent |
| J1 (USB-C, usage au banc) | centre à 11,5 mm de l'axe de H10 | 9,0 mm, à la place de la carte de base. Une fiche de largeur normale (12,35 mm au plus) passe à 0,9 mm de la tête de vis ; un surmoulage plus large pourrait la toucher |
| Câble W06 (CAN) | JST EH dans des trous de barrette | vraie embase JST EH, même place |
| J1 et J29 | ne jamais brancher les deux | aiguillage automatique, les deux peuvent rester branchés |
| SW1 (terminaison CAN, mode DFU) | | à régler avant de visser la carte |
| Condensateurs de bus | 8 | 12, à coller après les essais |
| Étage de frein | sous tension sans emploi | supprimé |

## Valeurs nominales (calculées, à confirmer par les essais)

| Grandeur | Valeur |
|---|---|
| Tension du bus | 42 à 51 V, coupure réglée à 54 V |
| Courant par phase, deux moteurs, en continu | **55 A efficaces jusqu'à 25 °C d'air, 50 A jusqu'à 30 °C, 40 A jusqu'à 40 °C** (55 A est aussi la limite du moteur) |
| Courant par phase en montée | 61 A efficaces, 107 °C au point le plus chaud à 25 °C d'air ; durée à fixer par les essais |
| Pertes de la carte | 62 W à 50 A, 86 W à 61 A |
| Courant de la borne de bus la plus chargée | 49 à 52 A à 55 A par phase, 58 A à 61 A, pour 50 A nominaux (Würth) : à surveiller aux essais |

## Ce que la carte ne protège pas

- **Inversion de polarité** : destruction immédiate.
- **Branchement direct sur la batterie** : 600 à 1 300 A et jusqu'à 76 V en pointe. Précharge obligatoire.
- **Court-circuit** : pas de fusible sur la carte. Fusible de 200 A près de la batterie, comme le dit la notice.
- **Récupération d'énergie** : plus d'étage de frein. La batterie doit accepter le courant rendu, sinon les moteurs se coupent à 54 V.
- **Arrêt de sécurité** : la carte n'a pas de coupure câblée. Le chien de garde du micrologiciel coupe les moteurs après 0,5 s sans message ; le contacteur du planeur reste la vraie coupure.

## Licence

Matériel dérivé de l'ODrive v3 (© 2016 Oskar Weigl, licence MIT). `LICENCE_ODrive_MIT.txt` doit rester avec les fichiers de conception. Le nom ODrive ne doit pas servir à désigner le produit.
