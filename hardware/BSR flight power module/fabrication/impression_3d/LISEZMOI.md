# Pièces imprimées (r24)

21 pièces, un exemplaire de chaque. Les fichiers [`STL/`](STL) sont déjà posés dans le bon sens, en millimètres ; les [`STEP/`](STEP) sont dans le repère de l'assemblage. Volume total : 114 cm³.

**Le plus simple** : commander en PA12 (MJF ou SLS), noir, **ignifugé UL 94 V-0** si le fournisseur l'a. Deux pièces l'exigent : `Fond_Arriere_Octo`, qui porte les bornes de la batterie, et `Berceau_Cellules`. Ce procédé n'a pas besoin de supports et tient la chaleur du dissipateur. En FDM, prendre de l'ASA, à défaut du PETG : couche de 0,2 mm, 4 parois, remplissage 40 %. Pas de PLA, il ramollit derrière un tableau de bord au soleil.

Trois exceptions :

- **`Cloche_MS5611_TE` et `Cloche_MS5611_Statique`** : résine (SLA) seulement. Elles doivent être étanches, une pièce FDM fuit.
- **`Bande_LED`** : PETG ou résine **translucide**, c'est le diffuseur de l'anneau.
- **`Capot_Rouge_Embase` et `Capot_Rouge_Couvercle`** : rouges. Les deux s'articulent sur un axe d'acier de Ø 1,5 × 11 mm.

| Pièce | Matière | Encombrement (mm) | Volume (cm³) | Supports | À savoir |
|---|---|---|---|---|---|
| `Fond_Arriere_Octo` | **PA12 ignifugé, UL 94 V-0** | 79,8 × 79,8 × 6,1 | 25,29 | non (ponts courts) | 10 inserts M2,5, 8 inserts M4, 3 passages M4 des traversées |
| `Capot_Facade_Octo` | PA12 MJF noir (conseillé) ou ASA / PETG | 79,8 × 79,8 × 12,0 | 17,62 | oui, dans les poches | 10 inserts M2,5 et 4 inserts M2 ; avant-trous Ø3,5 des 4 vis de tableau à tarauder M4 ; percer à Ø3,1 le guide de lumière si besoin |
| `Bride_DTM_haute` | PA12 MJF noir (conseillé) ou ASA / PETG | 71,8 × 19,4 × 12,5 | 9,94 | non | 4 inserts M3 |
| `Bague_Rotative_175_TDB` | PA12 MJF noir (conseillé) ou ASA / PETG | 54,0 × 54,0 × 20,5 | 9,85 | non | bague tournante, encoche microSD / pile (r24), face visible : couche ≤ 0,12 mm |
| `Bride_DTM_basse` | PA12 MJF noir (conseillé) ou ASA / PETG | 71,8 × 19,5 × 12,5 | 9,68 | non | 4 inserts M3 |
| `Cadre_Ventilateur` | PA12 MJF noir (conseillé) ou ASA / PETG | 79,8 × 79,8 × 34,2 | 7,47 | oui | 10 inserts M2,5 ; grille d'aspiration venue de matière |
| `Plaque_Fond_Octo` | PA12 MJF noir (conseillé) ou ASA / PETG | 79,8 × 79,8 × 3,6 | 7,2 | non | serrée par 4 vis M2×8 |
| `Berceau_Cellules` | **PA12 ignifugé, UL 94 V-0** | 123,8 × 7,7 × 56,5 | 6,15 | oui, légers | tiroir des 2 cellules |
| `MountBase` | PA12 MJF noir (conseillé) ou ASA / PETG | 43,0 × 43,0 × 22,0 | 4,8 | oui, sous la couronne | socle du moteur ; 3 vis Moteur M1,6 |
| `Montant_Avant` | PA12 MJF noir (conseillé) ou ASA / PETG | 35,1 × 17,7 × 47,4 | 3,47 | oui | tient l'avant de la carte de contrôle |
| `RotorSpacer_TDB` | PA12 MJF noir (conseillé) ou ASA / PETG | 41,0 × 43,0 × 5,8 | 2,02 | non | fourche entre rotor et bague |
| `Joue_Encoche_Arriere` | PA12 MJF noir (conseillé) ou ASA / PETG | 23,8 × 27,7 × 11,1 | 1,95 | non | 1 insert M2,5 |
| `Bande_LED` | PETG ou résine translucide | 55,0 × 55,0 × 2,2 | 1,84 | non | diffuseur : PETG ou résine translucide |
| `Support_Ecran_175` | PA12 MJF noir (conseillé) ou ASA / PETG | 40,6 × 40,6 × 8,4 | 1,43 | oui, 1 mm sous le plateau | 3 avant-trous Ø1,6 pour vis M2×4 autoformeuses |
| `Joue_Encoche_Avant` | PA12 MJF noir (conseillé) ou ASA / PETG | 22,9 × 27,4 × 8,9 | 1,43 | non | 4 languettes serrées entre les ailettes : retoucher à la lime si besoin |
| `Entretoise_Ecran_175` | PA12 MJF noir (conseillé) ou ASA / PETG | 48,8 × 48,8 × 4,0 | 1,35 | non | à coller (adhésif double face 0,1 mm) |
| `Capot_Rouge_Couvercle` | PA12 teinté ou ASA rouge | 16,5 × 17,5 × 23,5 | 1,21 | oui, sous la charnière | couvercle du capot de coupure ; charnière à droite ; ne ferme que levier en haut (MARCHE) |
| `Guide_Nappe_Gauche` | PA12 MJF noir (conseillé) ou ASA / PETG | 9,2 × 15,9 × 7,4 | 0,41 | non | 1 vis fraisée M3×8 |
| `Capot_Rouge_Embase` | PA12 teinté ou ASA rouge | 14,9 × 16,5 × 5,4 | 0,24 | oui, sous la plaque (ergot) | serrée par l'écrou avant de l'inverseur ; son ergot entre dans le trou de détrompage du capot |
| `Cloche_MS5611_TE` | résine SLA rigide | 8,6 × 5,5 × 16,4 | 0,13 | au choix du fournisseur | étanche : résine (SLA) seulement, pas de FDM |
| `Cloche_MS5611_Statique` | résine SLA rigide | 8,6 × 5,5 × 16,4 | 0,13 | au choix du fournisseur | étanche : résine (SLA) seulement, pas de FDM |

## Après impression

1. Souffler la poudre des trous borgnes et des avant-trous.
2. Essayer le capot, le cadre et le fond dans les tôles. Le jeu prévu est de 0,12 mm par côté.
3. Poser les inserts au fer, à 240-260 °C pour le PA12, bien droits et à fleur.
4. Vérifier que le bouton et sa bague tournent sans frotter avant de monter les écrans.
5. Repasser les trous de la charnière rouge : foret de 1,5 mm dans l'embase, 1,7 mm dans le couvercle. L'axe doit tenir dans l'embase et le couvercle tourner librement dessus.
