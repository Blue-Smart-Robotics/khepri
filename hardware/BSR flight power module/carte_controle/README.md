# Carte de contrôle KHEPRI (r29)

Le cerveau de l'instrument de vol. Elle reçoit la batterie du planeur, fabrique le 24 V, le 5 V et le 3,3 V, garde l'instrument allumé sur deux cellules de secours, alimente les chaussettes en 24 V, lit les capteurs de pression et parle à la BSR Drive par CAN. 79,6 × 150 mm, 4 couches, 291 composants. Projet **KiCad 9**, contrôlé aussi avec KiCad 10.

> **État au 30 décembre 2026 : r29, aucune carte fabriquée.** Elle remplace la carte publiée avec la r28 de la BSR Drive, [qui ne pouvait pas fonctionner](../fabrication/circuits/carte_controle/LISEZMOI.md#pourquoi-une-r29). Tout est calculé ou simulé, rien n'est mesuré. À faire relire par une personne qualifiée avant de commander, puis deux prototypes et 53 essais.

![Carte équipée, vue 3D](../fabrication/circuits/carte_controle/images/vue_3d.png)

| Pour | Aller à |
|---|---|
| la commander, la faire assembler, l'essayer | [`fabrication/circuits/carte_controle/`](../fabrication/circuits/carte_controle/LISEZMOI.md) |
| la poser dans l'instrument | [notice de montage](../fabrication/montage/NOTICE_DE_MONTAGE.md), étapes 1, 2, 5 et 6 |
| écrire le programme de l'ESP32 | [`5_programme/`](../fabrication/circuits/carte_controle/5_programme/Adaptation_du_programme.md) : règles à respecter et broches en C++ |
| savoir ce qui a été contrôlé, et ce qui ne l'a pas été | [`7_controles/`](../fabrication/circuits/carte_controle/7_controles/README.md) |
| retrouver l'ancienne carte (`e_dolly`, r07 à r28) | historique du dépôt, au commit `bcfb2a6` |

## Ouvrir et modifier le projet

Ouvrir `khepri_carte_controle.kicad_pro`. Symboles, empreintes et modèles 3D propres à la carte sont dans `lib/` : rien d'autre à installer que KiCad.

**Ce projet est la source.** Les fichiers de `fabrication/circuits/carte_controle/` lui correspondent exactement. Après une retouche : nouvelle révision dans le cartouche, contrôles de règles (aujourd'hui 0 erreur et 0 avertissement), puis Gerbers, achats et placement refaits.

| Feuille | Contenu |
|---|---|
| `alim_24v` | bornes de la batterie, fusible, convertisseur 24 V, départ retardé |
| `secours` | passage du 24 V aux cellules, ligne MARCHE, mesure de consommation |
| `chargeur` | charge et jauge des deux cellules, thermistances |
| `alim_basse` | 3,3 V, et 5 V de la façade |
| `alim_ext` | 24 V des chaussettes et sa coupure J27 |
| `calculateur` | ESP32, USB, programmation |
| `can` | bus CAN vers la BSR Drive et les chaussettes |
| `i2c` | multiplexeur et extenseur |
| `facade` | façade et inverseurs |
| `annexes` | ventilateur, carte de charge |
| `pression` | pression statique, énergie totale, Pitot |
| `capteurs` | centrale inertielle, température |
| `reperes` | points d'essai, fixation |

## Alimentations

```
JB1 JB2 ─ F2 ─┬─ U2 ─ +24V, 2 A ─┬─ ventilateur J25
42 à 50,5 V   │                  ├─ U34 ─ chargeur U35 ─ cellules J21 J22
              │                  └─ U36 ───────┐
              │  cellules ─ F1 ─ Q14 ─ U37 ────┴─ +VSYS ─┬─ U1  ─ +3.3V ──── ESP32, logique
              │                                          ├─ U30 ─ +5V_IHM ── façade J20
              │                                          └─ U20 ─ +5V_SENS ─ pression
              └─ U43 Q18 Q19 ─ +24V_EXT, 10 A ─ chaussettes J26
```

- **U47 retient les deux 24 V environ 6 s après l'arrivée de la batterie**, le temps de la précharge du planeur. Sur cellules, le départ est immédiat.
- **MARCHE est câblé, sans logiciel** : la ligne `SW_SEC` (J29 broche 2 ou J23 broche 1) reliée à la masse allume l'instrument, ouverte elle l'éteint.
- J27 ouverte coupe le 24 V des chaussettes, **pas les moteurs**.

## ESP32-WROOM-32UE (U6)

| Broche | Rôle | Broche | Rôle |
|---|---|---|---|
| IO2 | remet le multiplexeur I²C à zéro | IO21 | reset du STM32 de la façade |
| IO4, IO5 | I²C : SCL, SDA | IO22, IO23 | centrale inertielle : horloge, MOSI |
| IO12 | 1 = charge permise (carte de charge), 0 au démarrage | IO25, IO26, IO27 | centrale inertielle : MISO, sélection, interruption |
| IO13 | 1 = coupe le 5 V de la façade | IO32 | libre, sur TP7 |
| IO14 | BOOT0 du STM32 de la façade | IO33 | tension du bus, divisée par 22,70 |
| IO15 | ventilateur : 1 = ralentit, 0 = à fond | IO34, IO35 | façade : réception 1 et 2 |
| IO16, IO17 | CAN : réception, émission | IO36 | interruption I²C commune, active à 0 |
| IO18, IO19 | façade : émission 1 et 2 | IO39 | tachymètre du ventilateur |

Programmation par la prise USB de la façade, à travers le hub U45, sans toucher aux boutons ; ou par J14, en basculant JP2 à JP4 du côté 2-3.

## Bus I²C (multiplexeur U5, 0x70)

| Canal | Derrière |
|---|---|
| 0 | carte de charge, par J24 |
| 1 | U35 chargeur 0x6A ou 0x6B, U38 jauge 0x36 |
| 2 | U24 pression statique 0x76, U25 énergie totale 0x77, U26 Pitot 0x28 |
| 3 | U40 température 0x48, U41 consommation 0x40 |
| 4 | U42 extenseur 0x20 |

Extenseur U42 :

| Broche | Sens | Rôle |
|---|---|---|
| P00 | sortie | 1 = demande le 24 V des chaussettes |
| P01 | sortie | 1 = le coupe, prioritaire |
| P02 | entrée | 1 = J27 fermée ; lit 0 tant que P01 est à 1 |
| P03 | entrée | 1 = 24 V des chaussettes présent |
| P04, P05 | entrées, actives à 0 | inverseur sur VOL, sur SOL |
| P06, P07 | entrées, actives à 0 | levier de propulsion sur MARCHE, sur COUPURE |
| P10 | entrée | 1 = 24 V principal présent, 0 = l'instrument vit sur ses cellules |
| P11, P12 | libres | sur TP8 et TP9 |

## Connecteurs

| Repère | Pour | Modèle | Broches |
|---|---|---|---|
| JB1, JB2 | batterie, W19 et W20 | Würth 746600430, M4 | JB1 : plus ; JB2 : moins |
| J14 | USB de dépannage | JST PH 6 | 1 = 5 V, 2 = CC1, 3 = CC2, 4 = D−, 5 = D+, 6 = masse |
| J20 | façade, W01 | JST GH 14 | 1 à 3 = 5 V, 4 = masse, 5 = émission 1, 6 = réception 1, 7 = émission 2, 8 = réception 2, 9 = reset, 10 = BOOT0, 11 et 12 = masse, 13 = USB D−, 14 = USB D+ |
| J21 | cellule basse, W16 | JST PH 2 | 1 = moins, 2 = plus |
| J22 | cellule haute, W15 | JST PH 2 | 1 = moins, 2 = plus |
| J23 | second fil MARCHE | JST PH 2 | 1 = ligne MARCHE, 2 = masse |
| J24 | carte de charge, W07 | JST PH 6 | 1 = masse, 2 = 3,3 V, 3 = SDA, 4 = SCL, 5 = interruption, 6 = charge permise |
| J25 | ventilateur 24 V, W08 | JST XH 4 | 1 = masse, 2 = 24 V, 3 = tachymètre, 4 = commande |
| J26 | chaussettes, W09 | Molex Micro-Fit 6 | 1 et 2 = 24 V, 3 et 4 = masse, 5 = CANH, 6 = CANL |
| J27 | coupure du 24 V des chaussettes, W18 | JST PH 2 | boucle fermée par le bouchon W18 |
| J29 | inverseurs de façade, W02 | JST GH 6 | 1 = masse, 2 = MARCHE, 3 = VOL, 4 = SOL, 5 = propulsion MARCHE, 6 = propulsion COUPURE |
| J30, dessous | USB de la BSR Drive, W05 | JST GH 4 | 1 = masse, 2 = D+, 3 = D−, 4 = masse |
| J31 | CAN de la BSR Drive, W06 | JST PH 4 | 1 = masse, 2 = CANH, 3 = CANL, 4 = masse |

**J21, J22, J23 et J27 ont la même prise.** Étiqueter W15, W16 et W18, et vérifier la polarité au voltmètre : une cellule à l'envers détruit la carte, une cellule branchée sur J23 est en court-circuit.

JP1 ajoute la terminaison CAN de 120 Ω ; elle reste ouverte ici, la Drive a la sienne. SW1 : reset. SW2 : BOOT.

Points d'essai : TP1 bus, TP2 24 V, TP3 VSYS, TP4 3,3 V, TP5 et TP6 masse, TP10 5 V de la façade, TP11 24 V des chaussettes.

## Place dans la pile

La carte est vissée au-dessus de la BSR Drive par trois entretoises de 14 mm, et porte la carte de charge sur deux entretoises de 15 mm. **Son coin de J26 s'appuie sur un plot souple**, une entretoise de 12 mm et 2 mm de mousse posées en H5 de la Drive : sans appui, ce coin résonne vers 130 Hz (calcul).

Repère commun, en millimètres KiCad : `x = 38,971 + y_Drive` et `y = x_Drive − 46,801`.

| Trou | Position | Rôle |
|---|---|---|
| HD2, HD4, HD7 | (139,87 ; 124,95), (121,47 ; 169,45), (163,47 ; 86,45) | entretoises H2, H4 et H7 de la Drive |
| HM1, HM2 | (136,50 ; 143,50), (156,00 ; 124,50) | entretoises de la carte de charge |
| H4 | (124,50 ; 104,79) | libre |
| sans trou | (163,48 ; 164,95) | plot souple, sur H5 de la Drive |

Modèle 3D dans ce repère : [`hardware/models 3d/carte_controle.step`](../../models%203d/carte_controle.step).
