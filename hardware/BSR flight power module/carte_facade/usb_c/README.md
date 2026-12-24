# USB-C de charge en façade (r13, déplacée en r14, faisceau à 4 fils en r16)

> **État r21 (24 décembre 2026)** : prise GCT USB4725-03-C-KIT définitive, capot et plaque de fond repris. Les pièces à fabriquer et le faisceau (W04a, W04b) sont dans [`../../fabrication/`](../../fabrication/README.md) ; les STEP de ce dossier datent de la r14.

L'USB-C de la PMP (J1, chargeur PD EPR 240 W TPS26750 + BQ25756) n'est plus accessible une fois l'instrument monté.
Il est remplacé par une **prise USB-C sur la carte façade**, reliée à la PMP par un **faisceau de 6 fils** qui contourne
le ventilateur. Pièces générées par [`../outils/usbc_r13.py`](../outils/usbc_r13.py) (macros SolidWorks), STEP dans
[`step/`](step/). **r14** : la prise descend en bas de la façade (13 ; −34,8) pour laisser la place aux inverseurs
(voir [`../README.md`](../README.md), § SW101 à SW103) ; J106, le capot, la plaque de fond et le début du faisceau sont
repris par [`../outils/inverseurs_r14.py`](../outils/inverseurs_r14.py). **r16** : D+ / D− ne vont plus à la PMP ; ils restent
sur la façade (isolateur et hub USB, voir [`../README.md`](../README.md), § « USB de données par la prise de façade ») :
le faisceau passe à **4 fils** et J106 à 2 × 2 pastilles.

## Chaîne électrique

```
prise J105 (façade) ── J106 (pastilles) ══ 4 fils ══ Nano-Fit 2×3 ══ J10 (pastilles PMP) ── C3-C5 / L1, U2
     │  TVS D118 (VBUS_USB → GND_USB)
     ├─ D+ / D− : ESD U204 → isolateur U201 → hub U203 (façade, r16)
     └─ masse GND_USB séparée de la GND façade
```

| Fil | Façade J106 | PMP J10 | Section | Courant |
|---|---|---|---|---|
| 1 | VBUS_USB | VBUS_C | AWG20 PTFE (Ø ≈ 1,4) | 5 A (48 V EPR) |
| 2 | GND_USB | GND | AWG20 PTFE | 5 A |
| 3 | USB_CC1 | C_CC1 | AWG26 PTFE (Ø ≈ 0,85) | signal PD |
| 4 | USB_CC2 | C_CC2 | AWG26 PTFE | signal PD |

(r13 à r15 : deux fils de plus, USB_DP → PD_D_P et USB_DN → PD_D_N, retirés en r16 ; pastilles 5 et 6 de J10 inutilisées,
R17 / R19 de la PMP non montées.)

- **Pourquoi des fils et pas une nappe FFC** : 5 A permanents sous 48 V ; une nappe FFC au pas de 1 mm tient ≈ 1 A par
  conducteur, il faudrait 5 conducteurs ou plus par polarité et des contacts à l'avenant. Deux AWG20 (≈ 33 mΩ/m) font chacun ≈ 0,8 W/m à 5 A, sans souci
  sur 25 cm.
- **Pourquoi pas une rallonge USB-C** : la norme USB-C interdit les rallonges C-C (l'e-marker et la négociation PD ne
  sont pas faits pour), et une rallonge 240 W ne rentre pas dans le coin du ventilateur.
- **Masse GND_USB séparée** : la coque et les broches GND de la prise ne sont reliées qu'au fil 2, donc à la GND de la PMP.
  Les relier aussi à la GND de la façade ferait une boucle de masse (façade → J101 → carte de contrôle → PMP) parcourue
  par une partie des 5 A.
- La protection des lignes CC reste sur la PMP (U2, TPD4S480, tient un court-circuit CC-VBUS en 48 V). Sur la façade :
  le TVS de VBUS (D118, SMF54A à confirmer selon la tenue de la PMP) et, depuis r16, l'ESD U204 sur D+ / D− suivie de
  l'isolateur U201, qui encaisse un court-circuit VBUS-D± à la place des microcontrôleurs.
- Le connecteur Nano-Fit 2 × 3 (r21 : prise **105308-1206** + contacts 105300 + verrou 105325 côté PMP ; fiche mâle volante de la série **201444**, par exemple 201444-2106, + contacts 201447 côté façade) est annoncé
  6,5 A par Heilind pour la version 2 × 3 ; seuls 2 circuits portent du courant. Depuis r16, 4 positions sur 6 servent
  (le 2 × 3 est gardé pour ne pas reprendre la maquette ; un 2 × 2 de la même série irait aussi).

## Pièces

| Pièce | Fabrication | Rôle |
|---|---|---|
| `GCT_USB4725_encombrement.step` | modèle 3D | prise GCT USB4725 verticale CMS IP67 (5 A / 48 V / 240 W), **encombrement provisoire** : pattes 11,4 × 7,5, coque 8,94 × 3,26 jusqu'à 6,55 mm, collerette de joint 10,4 × 4,8. Aussi modèle 3D de J105 (`../lib/usbc.3dshapes/`) |
| `NanoFit_2x3_accouple_encombrement.step` | modèle 3D | boîte du couple fiche + embase accouplé (10,5 × 10 × 23) |
| `Faisceau_USB_C.step` | modèle 3D | trajet du faisceau (prismes de 3,7 × 3,7 ou 3,7 × 2,3) |
| `Capot_Facade_Octo.step` | impression | capot repris : bossage sous le plateau, ouverture de la coque 10 × 4, logement du surmoulage de la fiche 12,8 × 7 ; en r14, logement du corps de la prise (hors allègement) |
| `Plaque_Fond_Octo.step` | impression | plaque de fond reprise : passage des fils de J106, 6,3 × 8,8 en r14 (10,6 × 5,7 en r13) |

### Prise dans le capot

Depuis r14, la prise est en **(13 ; −34,8)** dans le repère de l'assemblage (en bas, 4 mm à gauche de l'axe de
l'instrument ; r13 : (34 ; −27), sous l'écran 1,64"). Sous le plateau du capot (z 8 → 12), un **bossage** de 15,4 × 9
(z 6,6 → 8) laisse une **lèvre de 0,7 mm** percée de 10 × 4 (coque de la fiche 8,25 × 2,4) : le joint de la prise appuie
dessous (jeu 0,05 mm au dessin), le surmoulage de la fiche entre dans un **logement de 12,8 × 7** sur 4,7 mm (surmoulage
maxi recommandé par la norme USB-C : 12,35 × 6,5), dans le disque de 79,6 (0,6 mm du bord au coin). Le bas de la prise sort
de l'allègement du capot : un logement de 11 × 5,4 (z 3,4 → 6,6) dégage le corps. Le surmoulage bute sur la lèvre à
0,75 mm de la face de la prise : à vérifier avec le plan GCT (profondeur d'accouplement) dès qu'il est complet, et à
réduire si besoin en amincissant la lèvre.

## Trajet du faisceau

1. **Sortie de J106** (r16 : pastilles en x 36,3 / 39,1 ; y −18,8 → −21,6, au-dessus de SW102 ; r14 : y −16 → −21,6), fils insérés par
   l'arrière de la façade, soudure côté capot (3,5 mm libres entre circuit et capot), à travers le passage de la plaque de
   fond (6,3 × 8,8), puis **descente derrière la plaque** jusqu'à y −29,7.
2. **Devant le ventilateur** (z −5,4 → −9,1, entre la plaque de fond et le cerceau du cadre) : le faisceau, entre y −29,7
   et −26, file vers la droite **entre le bossage de vis du pan bas droit** (sommet à y −29,85) **et celui du flanc droit**
   (y ≥ −25,7). Il passe derrière le trou de programmation de J3 (Ø11 dans la plaque) : l'écarter pour brancher le
   Tag-Connect (on programme façade sortie).
3. **Plongée dans le haut du coin bas droit** (canal de 3 mm entre le ventilateur et le pan, entre le crochet du cadre et
   la vis du flanc droit, 5 mm de long) : faisceau en deux couches (2 × AWG20 + AWG26 / 3 × AWG26, ≈ 3,7 × 2,3).
4. **Fente ventilateur / dissipateur** (z −41,9 → −53) : le faisceau remonte le flanc droit, **Nano-Fit** entre
   y −1 et y 22 (x 46,7 → 57,2), accessible en retirant la demi-tôle du haut.
5. **Sous le coin avant droit de la PMP** (y 25 → 28,7 ; z −47 → −50,7), puis montée dans les pastilles **J10** par
   en dessous (soudure sur le dessus de la PMP, 6,4 mm libres sous la tôle).

Longueur : ≈ 140 mm côté façade (J106 → Nano-Fit, r13 : 130), ≈ 35 mm côté PMP, plus 20 mm de mou de chaque côté.
Les tuyaux pneumatiques de la carte de contrôle montent devant le bord avant de la PMP (z −41,9 → −46,4) : le faisceau
passe derrière ce bord (z ≤ −47), au-dessus de la boucle statique (y ≈ 19 → 22).

## Contrôles

- DRC façade : 82 violations comme avant (aucune nouvelle), 21 non connectés = 19 + VBUS / GND entre D118 et J106
  (à router avec l'empreinte GCT).
- DRC PMP : une violation de plus, `lib_footprint_issues` sur J10 (bibliothèque KHEPRI absente, comme les 176 autres) ;
  5 non connectés de plus (pastilles 1, 3 à 6 de J10, GND passe par la zone).
- Interférences SolidWorks : 85 paires dans chaque configuration, **liste identique à r12** ; rien ne touche la prise,
  le capot repris, la plaque reprise, le Nano-Fit ou le faisceau.
- **r14** (prise en (13 ; −34,8), J106 au-dessus de SW102, faisceau repris) : DRC façade sans nouvelle violation
  d'isolement, de courtyard ou de trou ; interférences : 85 paires dans chaque configuration, liste identique à r13.

## Ce qui reste ouvert

- **Empreinte GCT USB4725** : le plan reçu est incomplet (pas de pastilles cotées) ; J105 est une empreinte provisoire
  sans pastilles. Importer l'empreinte GCT, vérifier ses ergots traversants contre J101 (dessous, au même endroit depuis
  r14) et les vias de couture GND sous la prise.
- **Routage** façade (J105 → D118 → J106, VBUS / GND en ≥ 2 mm ; D+ / D− vers U204 et U201, r16) et PMP (J10 → C3-C5 / L1,
  U2 ; plus de PD_D_P / PD_D_N depuis r16) : Halil.
- **Faisceau r16** : 4 fils au lieu de 6 ; le passage de la plaque de fond (6,3 × 8,8) couvre toujours la sortie de J106,
  2,8 mm plus bas. Maquette SolidWorks du faisceau à mettre à jour (4 fils).
- Valeur du TVS (SMF54A provisoire) à caler sur la tenue de VBUS côté PMP.
