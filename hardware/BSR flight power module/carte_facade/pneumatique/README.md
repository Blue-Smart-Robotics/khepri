# Pneumatique de l'instrument KHEPRI (r12)

> **État r21 (24 décembre 2026) — prévaut sur la suite.** Chaque cloche n'a plus qu'**un seul embout**. La ligne statique passe par un **té 1/16"** : une branche vers la cloche statique, une vers le HSC. Le HSC a été tourné : ses 2 embouts regardent l'arrière, Pt à gauche et Ps à droite, vus de l'avant. Pièces à fabriquer et longueurs des 5 tubes : [`../../fabrication/`](../../fabrication/README.md). Les STEP de ce dossier datent de la r12.

Pièces générées par [`../outils/pneumatique_r12.py`](../outils/pneumatique_r12.py) (macros SolidWorks), STEP ici.

| Pièce | Qté | Fabrication | Rôle |
|---|---|---|---|
| `Traversee_Pneumatique.step` | 3 | laiton décolleté | traversée du fond arrière : embout 5 mm dehors, M4 à travers le fond, embout Ø1,93 dedans |
| `Joint_Traversee.step` | 3 | nitrile Ø7,4 × Ø4,2 × 0,8 | sous la collerette, côté extérieur |
| `Ecrou_M4_Mince.step` | 3 | DIN 439 M4 laiton (7 sur plats × 2,2) | côté intérieur |
| `Cloche_MS5611_Statique.step` | 1 | résine (SLA) | capot du MS5611 statique (U24), 2 embouts : entrée Ps, sortie vers P-stat du HSC |
| `Cloche_MS5611_TE.step` | 1 | résine (SLA) | capot du MS5611 énergie totale (U25), 1 embout |
| `HSC_SMT_RR_Honeywell.step` | — | modèle 3D | HSCMRRN001PD2A3 (U26), aussi copié dans `carte_controle/Bibliotheque_kicad/edolly_3D/Honeywell_HSC_SMT_RR.step` |

Tuyaux : dehors, tuyau d'instrument 5 mm intérieur (PVC 5 × 8 ou silicone 5 × 8) ; dedans, silicone 1/16"
(1,6 × 3,2 mm) sur toutes les cannelures Ø1,93 (HSC, cloches, traversées).

Ordre sur le fond, **vu de l'arrière, de gauche à droite : Ps, TE, Pt** (repère de l'assemblage : Ps x 23, TE x 13,
Pt x 3, y 36), au-dessus des embases DC (Ps au-dessus de la noire, TE et Pt au-dessus de la rouge). Le fond n'a pas de
marquage : repérer les trois lignes à l'étiquette.

Collage des cloches au Sikaflex (étanche à l'air) :
1. dégraisser le vernis autour du capteur (alcool isopropylique), ne rien mettre sur le capteur ;
2. remplir la gorge sous le pied (0,6 × 0,4 mm) d'un cordon fin, sans excès côté intérieur ;
3. poser la cloche dans le cadre `CAPOT_STATIQUE` / `CAPOT_TE` de la sérigraphie, embouts vers le bord avant de la carte,
   appuyer, faire un congé à l'extérieur du pied ;
4. laisser polymériser (24 h) avant de brancher les tuyaux, puis contrôler l'étanchéité (dépression sur la ligne,
   lecture stable du capteur).

Jeu sous la PMP : 0,29 mm entre le toit de la cloche et le condensateur PCR 100 µF, 1,0 mm entre le bossage et le
CP 10 × 10,5. Le HSC : entraxe 4,0 et saillie 4,6 des ports lus sur le plan Honeywell « SMT RR » sans légende, à vérifier.
