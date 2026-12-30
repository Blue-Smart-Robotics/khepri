# Carte de contrôle KHEPRI r29 : dossier de fabrication

Calculateur de l'instrument KHEPRI : entrée batterie, alimentations 24 V, 5 V et 3,3 V, cellules de secours, 24 V des chaussettes, ESP32, capteurs de pression, CAN et USB. 79,6 x 150 mm, 4 couches, cuivre 35 µm partout. Issue d'un audit complet de la carte publiée avec la r28 de la BSR Drive (commit `bcfb2a6`), qu'elle remplace.

**Statut au 30 décembre 2026 : conception terminée, aucune carte r29 n'a encore été fabriquée.** Toutes les valeurs ci-dessous sont calculées ou simulées. Faire relire par une personne qualifiée avant de commander. Le montage dans un planeur suppose la réussite des essais du dossier `6_essais`.

![Carte équipée, vue 3D](images/vue_3d.png)

| Dessus, carte équipée | Dessous, carte équipée |
|---|---|
| ![Dessus de la carte équipée](images/dessus_3d.png) | ![Dessous de la carte équipée](images/dessous_3d.png) |

Rendus KiCad 9 du projet [`carte_controle/`](../../../carte_controle/README.md). Les bornes de puissance, l'inductance L16, le capteur U26 et quelques connecteurs y sont des volumes simplifiés. Circuit nu, dessiné depuis les Gerbers : `images/dessus.png`, `images/dessous.png`.

## Pourquoi une r29

**La carte de la r28 ne doit pas être fabriquée telle quelle.** Trois défauts l'empêchent de fonctionner :

- **Arrivée de la batterie** : JB1 et JB2 n'ont pas de trou, alors que la borne commandée a un pion de 5 mm. Elles ne se posent pas, la carte n'est pas alimentée.
- **CAN vers la BSR Drive** : J31 a les pastilles du modèle couché, le modèle commandé est vertical. Il ne se soude pas.
- **Centrale inertielle** : la broche de masse de U4 n'est reliée à rien.

Quatre autres peuvent la détruire, la rendre instable ou user le contacteur du planeur :

- **Entrée batterie** : U2, D2 et C24 tiennent 60 à 63 V, le bus peut monter à 60 V si la batterie se débranche pendant que les moteurs freinent, et l'écrêteur n'agissait qu'à partir de 64 V.
- **24 V des chaussettes** : à 10 A, 7,4 A d'ondulation passaient dans les fils du bus et 2 A dans un condensateur prévu pour 0,4 A. Bus à 60 V, les transistors de 80 V recevaient des pointes de 89 V à chaque commutation (simulation).
- **Chargeur des cellules** : condensateurs à 5 à 12 mm de U35, contre l'avis de sa fiche.
- **Mise sous tension du planeur** : l'instrument démarrait dès 32 V, pendant la précharge. Le bus n'atteignait jamais la tension de la batterie et le contacteur se fermait sur 8 à 19 V d'écart, soit 200 à 500 A, et sur plus de 40 V si les chaussettes étaient restées commandées. La r29 attend environ 6 s avant de tirer quoi que ce soit sur le bus, et ce retard repart de zéro à chaque débranchement (U47).

La liste complète est dans l'onglet « Changements r28 à r29 » de `2_assemblage/KHEPRI_carte_controle_r29_nomenclature.xlsx`.

## Ce qui ne change pas

Contour, encoches, trous M3, place et brochage de tous les connecteurs, boutons, capteurs de pression, module ESP32. **Boîtier, entretoises et câbles W01 à W20 restent les mêmes.** Changent de place : les fils des deux thermistances des cellules (TH1 de 4 mm, TH2 de 11 mm). Hauteurs comparées à l'assemblage 3D de la r28 : aucun contact. **Un appui est à ajouter au montage** : voir « Monter la carte dans l'instrument ».

## Principaux circuits

| Repère | Pièce | Rôle |
|---|---|---|
| U6 | ESP32-WROOM-32UE-N16 | calculateur et radio, antenne externe |
| U2 | LMR38020, 80 V | bus vers 24 V, 2 A |
| U43, Q18, Q19 | LM5146, BSC070N10NS5 | bus vers 24 V des deux chaussettes (un servo et un ESP32 dans chacune) |
| U47 | TPS3840, 3,0 V | retarde les deux 24 V, le temps de la précharge du planeur |
| U1, U30, U34 | AP63203, AP63205 | 3,3 V, 5 V de la façade, 5 V du chargeur |
| U36, U37 | LM74700 | passage sans coupure du 24 V aux cellules |
| U35, U38 | BQ25887, MAX17205 | charge et jauge des deux cellules |
| U24, U25, U26 | MS5611, MS5611, Honeywell HSC | pression statique, énergie totale, Pitot |
| U4, U40, U41 | ICM-42688-P, TMP117, INA226 | centrale inertielle, température, consommation |
| U3 | SN65HVD233 | CAN vers la BSR Drive et les chaussettes |
| U5, U42 | TCA9548A, PCA9555 | multiplexeur et extenseur I2C |
| U7, U45 | CP2102N, CH334R | USB : programmation, concentrateur |

## Contenu

| Dossier | Pour quoi faire |
|---|---|
| `1_fabrication` | Gerbers et perçages (zip à téléverser), netlist IPC-D-356 pour le test électrique, notes en anglais pour le fabricant |
| `2_assemblage` | Classeur de nomenclature, fichier d'achat CSV, fichier de placement CSV, plan de montage |
| `3_schema` | Schéma en PDF, carte équipée en STEP |
| [`carte_controle/`](../../../carte_controle/README.md) | Projet KiCad 9 complet, avec ses symboles, ses empreintes et ses modèles 3D propres, contrôlé aussi avec KiCad 10. Sa page donne les broches, les adresses et les connecteurs |
| `5_programme` | Ce que le programme de l'ESP32 devra faire, table des broches en C++ |
| `6_essais` | Procédure d'essai des premiers exemplaires, 53 essais à cocher |
| `7_controles` | Relevés des contrôles faits sur ces fichiers, et ce qui reste à vérifier |

## Commander les 2 premières cartes

1. Relire la fiche des deux cellules : courant de charge admis, et **circuit de protection obligatoire dans chacune** (sous-tension, surtension, court-circuit). Relire aussi la fiche de la batterie du planeur (courant de court-circuit, à comparer aux 1500 A que F2 sait couper).
2. Envoyer au fabricant le zip des Gerbers et le PDF des notes. Lui faire confirmer : 35 µm sur les quatre couches, trous de 5,2 mm non métallisés sous JB1 et JB2.
3. À l'assembleur : fichier d'achat, fichier de placement, plan de montage. Les pièces absentes de JLCPCB (JB1, JB2, F2, L16, U26, C24, C91) sont dans l'onglet « À surveiller ». **Pas de lavage** : trois capteurs de pression.
4. Écrire le programme (dossier `5_programme`) et figer la mémoire de l'ESP32 à 3,3 V avant tout.
5. Suivre la procédure d'essai dans l'ordre.

## Monter la carte dans l'instrument

Suivre la [notice de montage](../../montage/NOTICE_DE_MONTAGE.md), étapes 1, 2, 5 et 6. Mêmes entretoises et mêmes câbles que pour la carte de la r28, avec un appui de plus. Le coin de J26, à l'arrière (à droite vu de dessus, à gauche vu de l'avant de l'instrument), porte les pièces lourdes et rien ne le tient. Le calcul donne une résonance vers 130 Hz, dans la plage des vibrations d'une hélice, et c'est F2, le fusible de la batterie, qui se plie le plus. La carte de la r28 a le même défaut.

- Sur la BSR Drive, remplacer la vis H5 par une entretoise M3 mâle-femelle de 12 mm.
- Coller dessus une pastille de mousse acrylique adhésive de 2 mm. Laisser le film du dessus, sa languette vers l'arrière.
- Poser et visser la carte comme d'habitude, puis tirer la languette et appuyer dix secondes sur le coin de J26.

Résultat calculé : flèche divisée par sept, déformation de F2 divisée par trois. Vis M4 des bornes JB1 et JB2 : 1 N·m, comme dans la notice.

Après les essais, un vernis acrylique au pinceau est conseillé autour de U47, C106, R149, R150, J23 et J29, les deux points sensibles à la condensation. Jamais de vernis sur les capteurs U24, U25, U26 et U40, ni à moins de 5 mm d'eux, ni dans un connecteur, sur une borne, un bouton, un pont à souder ou un point d'essai.

## Valeurs nominales calculées, à 25 °C

| Grandeur | Valeur |
|---|---|
| Entrée | 42 à 50,5 V, 60 V en pointe ; marche à partir de 34 V, arrêt à 33 V |
| Départ sur batterie | environ 6 s après l'arrivée du bus (2,5 à 11 s avec les tolérances) ; sur cellules, immédiat |
| Courant d'entrée | 6,6 A au plus, fusible F2 de 10 A |
| 24 V principal | 24,15 V, 2 A |
| 24 V des chaussettes | 24,3 V ; 5 A en permanence, 10 A avec le ventilateur en marche ou pour les mouvements de servo |
| 5 V de la façade, 3,3 V | 2 A chacun |
| Secours | deux LiPo 404050 en série, charge 0,55 à 0,68 A, environ 1 heure avec la façade à 1 A |
| Température la plus haute, ventilateur en marche | 80 °C (U30) avec 5 A aux chaussettes, 114 °C (Q18) avec 10 A |

## Ce que la carte ne fait pas

- **Elle ne coupe pas les moteurs.** J27 coupe seulement le 24 V des chaussettes. Le levier rouge de la façade est lu par le programme, qui envoie un ordre par CAN au BMS et à la BSR Drive : une coupure câblée sur le contacteur de la batterie reste à prévoir.
- **Un fil MARCHE coupé éteint tout l'instrument, même sur cellules.** Parade sans modifier la carte : un second câble entre l'interrupteur et J23. Un contact qui saute moins de 4 ms, lui, ne l'éteint plus tant que les cellules sont branchées.
- **Précharge du planeur** : le contacteur doit se fermer entre 0,3 et 2,5 s après son début (résistance de 22 à 47 Ω). Plus tard, l'instrument tente de démarrer à travers la résistance, puis renonce et recommence.
- **Une cellule branchée à l'envers la détruit.** Le voltmètre est obligatoire avant de brancher J21 et J22.
- **Quatre prises à deux points sont identiques : J21, J22, J23 et J27**, et J23 est à 10 mm de J21. Étiqueter W15, W16 et W18. Une cellule branchée sur J23 est mise en court-circuit à travers D13 ; le bouchon W18 posé sur J23 empêche d'éteindre l'instrument.
- **Elle ne coupe pas les cellules en fin de décharge.** Oublié sur MARCHE sans batterie, l'instrument les vide jusqu'à ce que leur propre circuit de protection coupe. Le programme doit prévenir et éteindre la façade avant.
- **Pas d'alarme incendie** : les documents de la façade la prévoient, aucune carte ne la porte. Trois lignes libres sont sorties sur TP7, TP8 et TP9.
- **Radio et compas de bord, humidité** : chiffrés par ordre de grandeur seulement (`7_controles/Compas_radio_humidite.txt`). Sans boîtier fermé ni ferrites, le convertisseur des chaussettes s'entendrait dans la radio : l'essai est obligatoire avant tout vol.
