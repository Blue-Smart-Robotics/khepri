# Contrôles faits sur la carte r29

Tous les contrôles portent sur les fichiers de ce dossier. La carte publiée avec la r28 est passée par les mêmes quand c'était possible. « Calcul » et « simulation » ne remplacent pas une mesure : la dernière partie dit ce qui reste à vérifier.

## Fichiers et fabrication

| Contrôle | Méthode | Carte de la r28 | r29 | Relevé |
|---|---|---|---|---|
| Règles de dessin, accord schéma et carte | KiCad 9.0.8 et 10.0.8, toutes sévérités, aucune règle ignorée | 0 erreur, 356 avertissements de sérigraphie | 0 erreur, 0 avertissement, 0 liaison manquante | `KiCad9_controle_carte.txt`, `KiCad10_controle_carte.txt` |
| Règles électriques du schéma | KiCad 9.0.8 et 10.0.8 | 21 avertissements | 0 erreur, 0 avertissement | `KiCad9_controle_schema.txt`, `KiCad10_controle_schema.txt` |
| Gerbers et perçages relus sans KiCad | Équipotentielles reconstruites et comparées au schéma | 878 pastilles : aucune coupure | 1018 pastilles, 250 équipotentielles : aucune coupure ; seuls contacts entre deux réseaux, les ponts JP2 à JP4, fermés exprès | `Gerbers_relus_sans_KiCad.txt` |
| Isolement, largeur, collerettes | Distances calculées sur les formes des Gerbers, puis mesurées à 0,02 mm près par une seconde méthode | écart mini 0,13 mm, collerette 0,10 mm | écart de 0,19 mm, pistes de 0,20 mm, collerette 0,15 mm, trou à trou 0,35 mm, cuivre à 0,30 mm du bord | `Gerbers_relus_sans_KiCad.txt`, `Mesures_de_fabrication.txt` |
| Barrettes de vernis | Mêmes méthodes | 14 sous 0,10 mm, autour de U4 | 0,20 mm au moins | `Gerbers_relus_sans_KiCad.txt` |
| Vias percés dans une pastille soudée | Comptage | 98 | 48, seulement sous les pastilles de masse de sept circuits | `Vias_dans_les_pastilles.txt` |
| Pâte à braser sous les grandes pastilles | Surface des fenêtres lue dans les Gerbers | non mesuré | 50 % sous les transistors, 37 à 63 % sous les circuits | `Pate_a_braser.txt` |
| Repères imprimés | Chaque repère comparé à la pièce la plus proche | non fait | 218 repères, deux à lire avec le plan de montage ; broche 1 marquée sur 32 circuits, cathode sur 12 diodes et voyants | `Legendes.txt` |
| Schéma, carte, achats, placement | Comparaison composant par composant | J31 et quatre pièces sans référence valable | 0 écart : 291 composants, 116 références | `Coherence.txt` |
| Limites publiées des fabricants | Chaque piste, trou et anneau | respectées | respectées | `Limites_fabricant.txt` |

## Composants et mécanique

| Contrôle | Méthode | Carte de la r28 | r29 | Relevé |
|---|---|---|---|---|
| Brochage des circuits, diodes, transistors et connecteurs | 527 broches comparées aux fiches techniques | U4 sans masse, D3 et D4 à l'envers | 0 écart | `Brochages.txt` |
| Empreintes | Superposition aux empreintes officielles de KiCad | J31, JB1, JB2, U43 fausses | 55 identiques ; U4 volontairement plus fine ; 8 modèles sans équivalent officiel, refaits d'après les fiches | `Empreintes.txt` |
| Tension et puissance de chaque composant | 203 résistances et condensateurs, 23 lignes de semi-conducteurs | U2, D2 et C24 à leur limite ou au-delà | 0 dépassement ; deux marges faibles, admises par les fiches : C24 et C91 (60 V pour 63, 72 en pointe), D13 (14,4 V pour 15) | `Tenue_des_composants.txt` |
| Température de chaque composant | Carte thermique 4 couches, 291 composants | Q18 vers 150 °C à 10 A, ventilateur en marche | 0 dépassement dans les trois régimes calculés | `Temperature_des_composants.txt`, `Temperatures.txt` |
| Encombrement sur la carte | 43 660 paires de corps | non fait | 0 collision, 0,20 mm au moins entre corps | `Encombrement.txt` |
| Hauteurs dans l'instrument | Volume 3D des 291 pièces comparé à l'assemblage de la r28 ; onze pièces ont un volume simplifié, à leurs cotes de fiche | référence | aucune pièce à moins de 0,3 mm ; la plus proche, le capteur U24, à 0,34 mm comme avant | `Hauteurs_dans_assemblage.txt` |
| Interchangeabilité | Contour, trous, position de chaque broche | référence | identiques à 0,01 mm près ; TH1, TH2 et U40 déplacés | `Positions_par_rapport_a_la_r28.txt` |
| Vibrations, 1 g de 20 à 500 Hz | Éléments finis, masses réelles des grosses pièces, appuis de l'instrument | même faiblesse | coin de J26 : 0,49 mm à 130 Hz, 474 µm/m sous F2 ; avec le plot conseillé : 0,07 mm et 155 µm/m | `Vibrations_et_chocs.txt` |
| Choc de 20 g, 11 ms | Même modèle | même faiblesse | sous F2, 1310 µm/m sans le plot, 650 avec ; une céramique peut fendre vers 1000 | même relevé |
| Aptitude au montage | Équilibre thermique des petites pièces, poids des pièces du dos | non fait | 24 petites pièces sur 173 à regarder après la refusion ; rien ne tombe au second passage | `Assemblage.txt` |

## Électrique

| Contrôle | Méthode | Carte de la r28 | r29 | Relevé |
|---|---|---|---|---|
| Isolement là où l'écart de tension dépasse 30 V | IPC-2221 : 0,13 mm sous vernis | non mesuré à part | 0,20 mm au moins | `Isolement.txt` |
| Pertes dans le cuivre | Réseau résistif 4 couches | 37 mV entre L16 et J26 à 10 A | 21 mV ; moins de 1 A par via | `Pertes_dans_le_cuivre.txt` |
| Boucle de commutation du 24 V des chaussettes | Éléments partiels sur le cuivre réel | 2,8 nH | 1,7 nH | `Boucle_de_commutation.txt` |
| Découplage | Distance réelle du cuivre, via de masse | U5 et U7 sans condensateur proche, chargeur à 5 à 12 mm | chaque broche a le sien, à 0,4 à 2,4 mm ; C56 à 4,5 mm, imposé par le brochage | `Decouplage.txt` |
| Diaphonie | Longueurs parallèles entre lignes sensibles et lignes qui commutent | non fait | 9 voisinages, 41 mm au total ; les deux plus longs sont sans effet : 18 mm entre une sortie de porte logique et CANL, 11 mm le long de IO0, lu seulement au démarrage | `Diaphonie.txt` |
| Radio de bord, 118 à 137 MHz | Raies du découpage et couplage par les câbles, estimation haute | non fait | 32 dB à trouver avec le boîtier fermé et des ferrites ; essai obligatoire | `Compas_radio_humidite.txt` |
| Compas de bord | Champ des boucles de courant à 10 A | non fait | 0,7° au plus à 30 cm, 0,2° à 50 cm ; la BSR Drive compte cinq fois plus | même relevé |
| Humidité | Fuite de surface admise à chaque point à haute impédance | non fait | deux points sensibles vers 1 MΩ, U47 et la ligne MARCHE ; vernis conseillé | même relevé |
| Plans de référence | Longueur des signaux sans plan ni masse en face | non fait | 15 % sans plan en face, par morceaux de 4,7 mm au plus | `Plans_de_reference.txt` |

## Simulations

| Cas | Carte de la r28 | r29 | Relevé |
|---|---|---|---|
| Stabilité du 24 V des chaussettes, 48 cas de tolérances | 35 à 58° | marge de phase 53 à 102°, marge de gain 13 dB | `Simulation_24V_chaussettes.txt` |
| Échelon de 1 à 10 A | non fait | creux et bosse de 0,4 V au plus, de 42 à 58 V d'entrée | `Simulation_24V_chaussettes.txt` |
| Ondulation dans les fils du bus à 10 A | 7,4 A | 0,5 A | `Simulation_24V_chaussettes.txt` |
| Batterie branchée, instrument déjà allumé | contacteur fermé sur 8 à 19 V d'écart | moins de 1 V | `Simulation_precharge_du_planeur.txt` |
| Batterie débranchée, puis rebranchée après 0,1 à 10 s | jusqu'à 20 V d'écart | moins de 1 V | même relevé |
| Mêmes cas, chaussettes restées commandées à 24 W | jusqu'à 44 V d'écart | moins de 1 V | même relevé |
| Contact de l'interrupteur MARCHE qui saute, cellules branchées | l'instrument s'éteint au-delà de 0,3 ms environ | supporté jusqu'à 4 ms | `Simulation_contact_MARCHE.txt` |
| Points de fonctionnement des quatre petites alimentations | non fait | courant de crête sous la limite partout, 5 % de marge pour le 5 V de la façade à 2 A | `Alimentations.txt` |
| Pointes de tension sur Q19, bus à 50,5 V puis 60 V | 77 V puis 89 V, pour 80 V admis | 55 V puis 61 V, 72 V au pire, pour 100 V admis | `Commutation_24V_chaussettes.txt` |
| Pertes des transistors Q18 et Q19 à 10 A | 4,5 W en tout | 3,6 W en tout | `Pertes_des_convertisseurs.txt` |

## Modes de défaillance

Vingt-trois pannes étudiées une par une sur le schéma, les deux cartes comparées : `Modes_de_defaillance.md`.

## Ce qui reste à vérifier

- **Aucune carte r29 n'existe encore.** Les 53 essais de `6_essais` sont à faire sur les deux premières.
- **Courant de court-circuit de la batterie du planeur** : inconnu. F2 coupe 1500 A.
- **Fiche des cellules de secours** : inconnue. La charge de 0,55 à 0,68 A suppose environ 1000 mAh, et chaque cellule doit avoir son circuit de protection.
- **Vibrations** : calculées avec des masses et un amortissement estimés. **Radio, compas, humidité** : ordres de grandeur. Les essais 49, 51 et 52 tranchent. Aucun essai de compatibilité électromagnétique normalisé n'est prévu.
- **Programme de l'ESP32** : il n'existe pas encore pour cette carte.
