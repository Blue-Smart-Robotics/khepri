# Contrôles faits sur la r28

Tous les contrôles ci-dessous portent sur les fichiers de ce dossier. La r27 est passée par les mêmes, comme point de comparaison. « Calcul » et « simulation » ne remplacent pas une mesure : la dernière partie dit ce qui reste à mesurer.

## Fichiers et fabrication

| Contrôle | Méthode | r27 | r28 | Rapport |
|---|---|---|---|---|
| Règles de dessin et accord schéma/carte | KiCad 9.0.8 et 10.0.8, toutes sévérités, écart mini 0,20 mm | pas de schéma, règles réglées à 0,10 mm | 0 erreur, 0 avertissement, 0 liaison manquante | `KiCad_controle_carte.txt`, `KiCad10_controle_carte.txt` |
| Règles électriques du schéma | KiCad 9.0.8 et 10.0.8 | pas de schéma | 0 erreur, 2 avertissements voulus (retour de mesure de la phase A) | `KiCad_controle_schema.txt`, `KiCad10_controle_schema.txt` |
| Passages étroits du cuivre | Fusion puis érosion du cuivre de chaque alimentation | aucun sous 0,20 mm | aucun sous 0,20 mm, comme pour KiCad | `Passages_etroits.txt` |
| Relecture indépendante des Gerbers et perçages | Lecture sans KiCad, équipotentielles reconstruites et comparées au schéma | 928 pastilles, 0 court-circuit, 0 coupure ; pâte hors des ouvertures de vernis à 16 endroits | 923 pastilles, 202 équipotentielles, 0 court-circuit, 0 coupure | `Gerbers_relecture.txt` |
| Cohérence schéma, carte, achats, placement | Comparaison composant par composant | J3 : embase de 5 points pour 20 trous | 0 différence sur 257 composants | `Coherence.txt` |
| Limites publiées de PCBWay (cuivre 70 µm) | Mesure de chaque piste, trou et anneau | 161 paires de trous à 0,20 mm l'un de l'autre, pour 0,28 demandé | respectées ; 728 anneaux sur 1 983 au niveau « difficulté moyenne » (0,15 mm) | `Limites_fabricant.txt` |
| Cuivre au bord des trous non métallisés | Relecture des Gerbers | 0,165 mm aux ergots de J1 | 0,25 mm au moins | `Gerbers_relecture.txt` |
| Pâte à braser | Surface des fenêtres lue dans les Gerbers | 100 % sous les DRV8301, sur des trous ouverts | 56 % sous les DRV8301, 43 % sous les drains, 73 à 77 % sous les bornes | `Pate_a_braser.txt` |
| Vias percés dans une pastille | Comptage | 302 dans 54 pastilles, dont R33 et C9 | 785 dans 26 pastilles (bornes, drains, DRV8301), à boucher et recouvrir | `Vias_dans_pastilles.txt` |

## Composants et mécanique

| Contrôle | Méthode | r27 | r28 | Rapport |
|---|---|---|---|---|
| Brochage des circuits | 211 broches comparées aux fiches techniques | PWRGD, DC_CAL, SS_TR, BOOT1 mal traités | 0 écart | `Brochages.txt` |
| Boîtier de chaque référence | Code de taille décodé, comparé à l'empreinte | J3, SW1, D4, D5 ne vont pas | 257 pièces, 0 écart | `Boitiers.txt` |
| Empreintes | Superposition aux empreintes officielles de KiCad, cotes Würth pour les bornes | trous de 4,5 mm pour les pions de 5,0 mm de JDC1 à JDC6 | conformes ; à confirmer sur plan : L1, L2, U9 | `Empreintes.txt` |
| Sens des pièces polarisées | Netlist et empreintes officielles | conforme | conforme | `Polarites.txt` |
| Tension et puissance des résistances et condensateurs | 174 composants, bus à 60 V | D1 à 40 V sur un nœud à 50 V | aucun au-delà de 80 % en tension ni 60 % en puissance, sauf les 12 condensateurs de bus : 50,5 V pour 63 V en service, 89 % à 56 V | `Tenues.txt` |
| Circuits, transistors, diodes, bobinages, connecteurs | 42 grandeurs face à leur limite | non fait | une au-delà : la borne de bus la plus chargée, 49 à 52 A à 55 A par phase et 58 A à 61 A, pour 50 A nominaux | `Tenues_actifs.txt` |
| Encombrement | 35 511 paires de corps | 5 pièces posées sur la pastille d'une autre | 0 collision ; 0,17 mm entre R5 et U1, 0,20 mm au moins partout ailleurs | `Encombrement.txt` |
| Place dans l'instrument | 265 pièces de l'assemblage posées face à la carte, hauteurs comprises | J29 sur la pastille de C16, R63 sous la tête de vis de H1 si ce trou sert | 0 interférence ; barre de bus la plus proche à 1,3 mm | `Logement.txt`, `Voisinage_3D.txt` |
| Aptitude au montage | Équilibre thermique, bords, masse des pièces | 11 petits composants déséquilibrés | 9, dont C28 à surveiller ; condensateurs de bus : face dessous refondue en dernier | `Assemblage.txt` |
| Interchangeabilité | Contour, trous, connecteurs, bornes | référence | identiques, sauf H1 supprimé, J29 déplacé de 18 mm, J1 de 2,5 mm | `Mecanique.txt` |

## Électrique

| Contrôle | Méthode | r27 | r28 | Rapport |
|---|---|---|---|---|
| Isolement 50 V | Distances entre groupes de potentiel, IPC-2221 | 0,20 mm, conforme | 0,20 mm sous vernis pour 0,13 demandé, conforme | `Isolement.txt` |
| Boucles de commutation | Éléments partiels sur le cuivre réel, validé à 1,5 % près | 1,3 à 5,3 nH | 1,2 à 3,1 nH | `Boucles.txt` |
| Temps mort et commutation | ngspice, 50,5 V, 86 à 170 A | conduction simultanée : 1 555 µJ par cycle à 86 A si les deux temps morts ne s'ajoutent pas | 185 à 195 µJ ; 70 V au plus à 86 A, 75 V à 120 A ; 80 V à 170 A, sur défaut : la limite du transistor, sans marge | `Commutation.txt` |
| Pertes du cuivre | Réseau résistif 3D, 143 A et 2 x 61 A efficaces | 37 W | 27 W ; via le plus chargé : 4,7 A, 1,4 °C d'échauffement propre | `Chute_de_tension.txt` |
| Mesure de courant | Réseau résistif autour des shunts | −0,5 à −2,7 % | −0,1 à +0,4 % | `Mesure_de_courant.txt` |
| Mode commun des amplificateurs | Potentiel de chaque shunt sous 143 A | dans la limite | −70 à +64 mV pour ±150 admis | `Masse_commune.txt` |
| Ondulation du bus | Modulation vectorielle, partage entre condensateurs | 4,2 A par condensateur à 55 A, pour 1,4 A admis | 2,9 A pour 3,0 A admis ; 3,3 A à 61 A | `Ondulation_bus.txt` |
| Mise sous tension | Circuit RLC | 70 à 81 V sans précharge | 62 à 76 V sans précharge ; 17 A au plus après une précharge de 22 à 47 Ω | `Branchement_batterie.txt` |
| Découplage | Longueur jusqu'au via le plus proche | médiane 1,60 mm | médiane 0,20 mm | `Decouplage.txt` |
| Diaphonie | Longueurs parallèles entre lignes sensibles et lignes qui commutent | 35 mm sur les sorties de mesure de courant | 26 mm ; le reste sur des lignes lentes et filtrées | `Diaphonie.txt` |
| Plans de référence | Longueur des signaux rapides sans plan ni masse en face | 470 mm | 299 mm | `Plans_de_reference.txt` |
| Abaisseur 5 V | Boucle d'asservissement, 144 cas | identique | marge de phase 82°, 39° au pire | `Abaisseur_5V.txt` |

## Thermique

| Contrôle | Méthode | r27 | r28 | Rapport |
|---|---|---|---|---|
| Point le plus chaud, 50 A efficaces, air à 25 °C | Réseau thermique, dissipateur compris | 127 °C avec les mousses prévues | 84 °C avec la pâte | `Thermique.txt` |
| Même chose à 61 A | | 169 °C | 107 °C ; 135 °C si on garde les mousses | `Thermique.txt` |
| Température de chaque composant face à sa limite | Même modèle, 255 composants | céramiques X5R (85 °C) à côté des DRV8301 | aucun hors limite à 55 A et 25 °C d'air, 50 A et 30 °C, 40 A et 40 °C | `Temperature_composants.txt` |

## Micrologiciel

Le correctif s'applique sans conflit et le résultat se compile avec l'option `BSR_DRIVE_KHEPRI` : 96 fichiers, 0 échec (`Micrologiciel.txt`).

## Ce qu'aucun de ces contrôles ne peut dire

À mesurer sur les prototypes (dossier 6) : temps mort réel, surtensions réelles, températures dans l'instrument fermé, bruit de la mesure de courant, stabilité des boucles, tenue aux courts-circuits, émissions et immunité électromagnétiques, vibrations, endurance.

Temps mort réel : les fiches de TI se contredisent. Celle du DRV8301 dit qu'en mode 6 PWM, celui du micrologiciel, il s'ajoute à celui du processeur ; celles du DRV8301-Q1, du DRV8302 et du DRV8303 disent le contraire. La simulation couvre les deux cas ; l'essai 21 tranche.

À confirmer sur les fiches ou par les fournisseurs : 5.0SMDJ51A, TS3USB30E, stock de NTMFS2D1N08XT1G, courant admissible des EEHZV1J101UP à 125 °C, plage de température de SW1 et de J1, coefficient de la thermistance des moteurs, distance de 0,25 mm entre trou et cuivre intérieur chez PCBWay.

Non faits : simulation électromagnétique complète, calcul de fiabilité prévisionnelle, relecture entière du micrologiciel, calcul mécanique de tenue aux vibrations. L'outil de vérification JLCPCB de BoardRepo n'a pas été lancé : il demande d'y déposer la carte, et JLCPCB ne fabrique pas cet empilage.
