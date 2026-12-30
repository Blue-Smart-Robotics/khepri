# Contrôle du montage, pièce par pièce (r28)

Chaque pièce est amenée à sa place le long du trajet indiqué, avec les formes CAO exactes, contre tout ce qui est déjà monté. Pour chaque vis, un cylindre au diamètre de l'outil vérifie qu'on peut la serrer. Les fils sont souples : seules leurs fiches sont testées.

Script : [`../outils/montage/montage_complet.py`](../outils/montage/montage_complet.py). **C'est un calcul, pas un essai :** aucun exemplaire n'a encore été monté.

**Fait avec la carte de contrôle de la r28.** La r29 a le même contour, les mêmes trous et les mêmes prises aux mêmes places. Ses 291 pièces ont été comparées à cet assemblage : aucune n'est à moins de 0,3 mm d'une autre pièce, hors contacts voulus ([relevé](../circuits/carte_controle/7_controles/Hauteurs_dans_assemblage.txt)). L'entretoise de 12 mm ajoutée en H5 de la BSR Drive a la place libre sur 5 mm autour d'elle ; sa pose et le glissement de la carte sur la mousse n'ont pas été rejoués.

| Étape de la notice | Pièce | Corps | Trajet essayé | Passe |
|---|---|---|---|---|
| 3 Façade | socle du moteur | 1 | par l'avant | oui |
| 3 Façade | stator | 1 | par l'avant | oui |
| 3 Façade | 3 vis M1,6 × 10 | 3 | par l'arrière | oui |
| 3 Façade | capot de façade, antenne collée | 16 | par l'avant, leviers au milieu | oui |
| 3 Façade | guide de lumière | 1 | par l'avant | oui |
| 3 Façade | dalle 1,64" | 1 | par l'avant, nappe déjà sur J9 | oui |
| 3 Façade | plaque de fond | 1 | par l'arrière | oui |
| 3 Façade | haut-parleur dans sa bague | 1 | par l'arrière | oui |
| 3 Façade | 4 vis M2 × 8 | 4 | par l'arrière | oui |
| 3 Façade | anneau LED | 33 | par l'avant | oui |
| 3 Façade | rotor | 1 | par l'avant | oui |
| 3 Module écran | carte ronde sur son support | 133 | sur table | oui |
| 3 Module écran | 3 vis M2 × 4 | 3 | par l'avant | oui |
| 3 Module écran | entretoise puis dalle ronde | 2 | sur table | oui |
| 4 Base | tôle du bas | 1 | par-dessous (ou dissipateur par-dessus) | oui |
| 4 Base | 3 vis du flanc | 3 | par la droite | oui |
| 4 Base | 6 prises de phase | 6 | par-dessous | oui |
| 4 Base | 12 vis M3 × 8 | 12 | par-dessous | oui |
| 5 Drive | 2 mousses, pâte thermique, rondelles isolantes | 14 | par-dessus | oui |
| 5 Drive | BSR Drive avec ses 4 fiches | 265 | par-dessus | oui |
| 5 Drive | 7 vis M3 × 8 | 7 | par-dessus | oui |
| 5 Drive | 3 entretoises de 14 mm | 3 | par-dessus | oui |
| 5 Drive | 6 entretoises cuivre et 6 barrettes | 12 | par-dessus | oui |
| 5 Drive | 6 écrous M6 à collet | 6 | par-dessus | oui |
| 5 Drive | 6 rondelles M5 | 6 | par-dessus | oui |
| 5 Drive | 6 vis M5 × 8 | 6 | par-dessus | oui |
| 6 Contrôle | montant avant | 1 | par l'avant | oui |
| 6 Contrôle | 2 vis M3 × 10 | 2 | par l'avant | oui |
| 6 Contrôle | guide de nappe | 1 | par l'avant | oui |
| 6 Contrôle | vis fraisée M3 × 8 | 1 | par l'avant | oui |
| 6 Contrôle | carte de contrôle équipée | 276 | 5 mm en arrière, descendre, avancer | oui |
| 6 Contrôle | 3 vis M3 × 6 | 3 | par-dessus | oui |
| 6 Contrôle | ventilateur clipsé dans son cadre | 1 | par l'arrière du cadre, 4 crochets | oui |
| 6 Contrôle | cadre et ventilateur | 12 | par-dessus | oui |
| 7 Façade | module façade | 211 | par l'avant | oui |
| 8 Arrière | 3 boîtiers Deutsch | 3 | par l'extérieur | oui |
| 8 Arrière | bride basse | 5 | par-dessous | oui |
| 8 Arrière | bride haute | 5 | par-dessus, avant les prises du bus | oui |
| 8 Arrière | 8 vis M3 × 10 | 8 | par l'intérieur | oui |
| 8 Arrière | 3 traversées et joints | 6 | par l'extérieur | oui |
| 8 Arrière | 3 écrous M4 | 3 | par l'intérieur | oui |
| 8 Arrière | 2 prises du bus | 2 | par l'extérieur | oui |
| 8 Arrière | 8 vis M4 × 8 | 8 | par l'extérieur | oui |
| 8 Arrière | 2 barrettes DC, 6 vis M4 × 6 déjà dedans | 8 | par l'intérieur | oui |
| 8 Arrière | cosses M8 | 4 | par l'intérieur | oui |
| 8 Arrière | 2 écrous M8 | 2 | douille de 13 courte | oui |
| 9 Pose arrière | ensemble arrière dans la tôle | 73 | 3,5 mm plus haut, glisser, descendre | oui |
| 9 Pose arrière | clé à boule sur la vis x 37, z -212 | 1 | clé inclinée de 20° | oui |
| 9 Pose arrière | clé à boule sur la vis x 26, z -212 | 1 | clé inclinée de 0° | oui |
| 9 Pose arrière | clé à boule sur la vis x 32, z -204 | 1 | clé inclinée de 0° | oui |
| 9 Pose arrière | clé à boule sur la vis x 9, z -212 | 1 | clé inclinée de 0° | oui |
| 9 Pose arrière | clé à boule sur la vis x -3, z -212 | 1 | clé inclinée de 20° | oui |
| 9 Pose arrière | clé à boule sur la vis x 3, z -204 | 1 | clé inclinée de 0° | oui |
| 9 Pose arrière | rondelles de JB1 et JB2 | 2 | à la pince, sous la semelle haute | oui |
| 9 Pose arrière | cosse M4 + | 2 | à la pince, glissée dans l'axe de son fil | oui |
| 9 Pose arrière | cosse M4 − | 2 | à la pince, glissée dans l'axe de son fil | oui |
| 9 Pose arrière | 2 vis M4 × 6 (JB1, JB2) | 2 | par-dessus | oui |
| 10 PMP | carte de charge | 311 | en biais (4,5°), avant dans la rainure, rabattre | oui |
| 10 PMP | 2 vis M4 × 6 | 2 | par-dessus | oui |
| 11 Cellules | tiroir | 1 | clipsé par-dessus | oui |
| 11 Cellules | 2 vis M3 × 6 | 2 | par-dessus | oui |
| 11 Cellules | 2 cellules et leurs circuits | 4 | par-dessus | oui |
| 13 Fermeture | tôle du haut | 1 | par-dessus | oui |
| 13 Fermeture | 33 vis fraisées M2,5 × 6 | 33 | perpendiculaires à chaque pan | oui |
| 13 Fermeture | instrument dans le tableau | 1292 | par l'arrière, levier de coupure en haut (MARCHE) | oui |
| 13 Fermeture | 4 vis M4 × 8 | 4 | par l'avant | oui |
| 14 Bouton | bande diffusante | 1 | par l'avant, sur le tableau | oui |
| 14 Bouton | bague et sa fourche, déjà assemblées | 2 | par l'avant, pressées sur le rotor | oui |
| 14 Bouton | fiche GH 8 : enfoncée dans J2 | 1 | module tenu devant la bague | oui |
| 14 Bouton | fiche GH 8 : entrée par la fenêtre du support | 1 | par derrière, en biais ; frôle la coque de la prise USB-C (0,2 mm³ de la boîte simplifiée de la fiche) : à essayer sur le premier exemplaire | oui |
| 14 Bouton | module écran clipsé | 140 | par l'avant, pousser jusqu'au clic | oui |
| 15 Cache | embase du cache | 1 | par l'avant, ergot dans son trou | oui |
| 15 Cache | écrou du canon | 1 | par l'avant | oui |
| 15 Cache | clé à tube de 8, Ø 12 mm au plus, sur l'écrou | 1 | avant le couvercle | oui |
| 15 Cache | couvercle, présenté ouvert à 90° | 1 | par l'avant | oui |
| 15 Cache | vis M2 × 16 de la charnière | 1 | par la droite | oui |
| 15 Cache | écrou frein M2 | 1 | par la gauche | oui |
| 15 Cache | couvercle rouge, levier sur MARCHE, ouverture 4 à 96° | 1 | bascule vers le haut, au-dessus du tableau | oui |
| 15 Cache | couvercle rouge, levier sur COUPURE, ouverture 60 à 96° | 1 | bascule vers le haut, au-dessus du tableau | oui |
| 15 Cache | le cache ne se ferme que levier sur MARCHE | 1 | coupe plane, course de 10 à 15° | oui |
| 16 Au sol | carte microSD | 1 | à la pince fine, repère du bouton en haut ; bloquée aux autres angles (essai tous les 5°) | oui |
| 3 Écran | pile CR1220, avant l'entretoise et la dalle | 1 | glissée depuis le bord de la carte | oui |
