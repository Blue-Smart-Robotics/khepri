# Carte de charge PMP — version KHEPRI empilable

> ## État r21 (24 décembre 2026) — prévaut sur la suite
>
> **Fichiers à fabriquer : [`../fabrication/`](../fabrication/README.md).** Le texte plus bas est l'historique ; s'il contredit cet encadré, c'est cet encadré qui est juste.
>
> - Carte **entièrement routée** : 0 erreur de règles, 0 liaison manquante. Elle n'a pas de schéma KiCad : le contrôle porte sur la liste de connexions reprise d'Altium.
> - Tension de charge fixée par la carte à **50,5 V** (et non 50,9 V).
> - Entrée USB-C par `J10`, 4 fils soudés venant de la prise de façade (W04b).
> - `J8` broche 6 = `PMP_CHG_EN` : à l'état **haut, la charge est permise**. En bas, en l'air ou carte de contrôle éteinte, elle est **interdite**. `Q12` est passé en série dans la commande de `U9`, entre `R1` et `Q2` : aucun composant ajouté. Avant le 24 décembre au soir c'était l'inverse, la charge partait toute seule. Essai de la carte seule : mettre 3,3 V sur `J8.6`.
> - **`U3` (EEPROM du TPS26750) doit être programmée**, sinon rien ne démarre. `J3` n'est pas monté (trop haut), ses trous restent accessibles.
> - `R22`, `R23`, `R26`, `R27` = 0 Ω, valeur **déduite** : le fichier Altium ne portait qu'un identifiant interne.
> - Fixation : 2 vis M4 × 6 dans les barrettes DC, 2 vis M3 × 6 à travers le tiroir des cellules. Aucun cuivre sous les entretoises.

Chargeur USB-C EPR 240 W dérivé du design TI **PMP41115** (TPS26750 + BQ25756),
repris du dépôt `bluesmart-robotics/batterie` (`chargeur_pmp41115/`, Altium) et
converti en KiCad 9 pour être empilé au-dessus de la carte de contrôle et de la
BSR Drive. **Le dépôt `batterie` n'est pas modifié** (E-dolly garde sa version).

## Ce qui a été fait (04/11/2026)

1. **Import Altium → KiCad** (`PMP41115.PcbDoc`, importeur Altium de KiCad),
   puis ouverture et sauvegarde en KiCad 9.
2. **Bloc PMP tourné de −90°** et placé dans le contour de la pile : bloc
   d'origine 103 × 47 mm maintenant en x 134,5 → 181,3, y 31,0 → 134,0. Le
   connecteur USB-C J1 est en haut, à ≈ 7 mm du bord haut (bord à y 28,85).
   L'ancien contour Altium est conservé sur la couche `User.9` comme repère.
3. **Contour agrandi à 80 × 150 mm**, **même repère que la carte de contrôle**
   (x 104 → 184, y 28,85 → 178,85) : les deux fichiers KiCad se superposent
   sans décalage.
4. **XT60 2+4 J7**, même empreinte et **même position que J17 de la carte de
   contrôle** (138,125 ; 156,075), côté dessous (B.Cu). Liaison bidirectionnelle
   vers le pack : P = `BAT` (sortie/entrée batterie du BQ25756), N et broche 3 =
   GND, broches 1, 2, 4 (CAN, ESTOP) non reliées sur cette carte.
   Liaison en pistes de 1,5 mm (BAT sur B.Cu ≈ 23 mm, GND) : **à remplacer
   par des zones de cuivre** pour 5 A permanents.
5. **Connecteur de communication J8**, JST PH 6 voies (même empreinte que J24
   de la carte de contrôle, même position x 108,75 ; y 57), câble court entre
   les deux cartes :

   | J8 | Signal carte de contrôle (J24) | Net sur la PMP |
   |---|---|---|
   | 1 | GND | GND |
   | 2 | +3,3 V | `3V3_CTRL` — **non relié** (ne pas raccorder au LDO_3V3 de la PMP) |
   | 3 | SDA canal 0 | `I2Ct_SDA` (I²C cible du TPS26750, comme J6) |
   | 4 | SCL canal 0 | `I2Ct_SCL` |
   | 5 | INT_PWR | `~{I2Ct_IRQ}` (drain ouvert) |
   | 6 | PMP_CHG_EN | haut = charge permise, bas = charge interdite (r21, `Q12` vers la commande de `U9`) |

6. **Trous M3** H11 à H15 aux positions des trous de la BSR Drive qui tombent
   hors du bloc PMP : (124,53 ; 66,30), (124,53 ; 104,80), (124,53 ; 147,30),
   (148,13 ; 147,30), (166,53 ; 157,30). Les trous BSR (148,13 ; 66,30) et
   (148,13 ; 104,80) tombent dans le bloc PMP et n'ont pas été percés (choix
   validé : garder le routage puissance d'origine).

## Pile r07 (3 décembre 2026) : carte tournée de 180°, puissance par le bus DC

- La PMP tourne de 180° avec la carte de contrôle (même repère KiCad) : l'USB-C J1 passe côté façade.
- **J7 (XT60 2+4) retirée.** Puissance par deux **entrées pour coude du bus DC** : **JB3 BAT (168,0 ; 146,0)** et **JB4 GND (135,0 ; 173,5)**
  (décalés pour que chaque coude ait sa place sur la semelle de l'épine), trou métallisé Ø4,5, pastille Ø9.
  Barres plates en cuivre 2 mm sur le dessus de la PMP, vis M4 par le dessus, écrou dessous. Aucun composant ni cuivre
  d'un autre net sur 4,8 mm autour ; sous les écrous, la carte de contrôle n'a que des composants bas.
- **À router** : la piste BAT (B.Cu, ≈ 22 mm) et les pistes GND de l'ancienne J7 s'arrêtent maintenant dans le vide ;
  les prolonger (ou mieux, des zones) jusqu'à JB3 / JB4.
- Entretoises de **12 mm** vers la carte de contrôle sur H12, H14, H15 ; **H11 sans vis-à-vis** (H5 de la carte de
  contrôle est retiré), H13 reste libre.
- DRC : aucune nouvelle erreur, seulement les pistes orphelines ci-dessus. STEP : [`step/PMP_r07.step`](step/PMP_r07.step)
  (circuit nu, voir point 5 ci-dessous). Script : [`outils/pmp_r07_a.py`](outils/pmp_r07_a.py).
- **⚠ Hauteur** : avec la PMP à 12 mm au-dessus de la carte de contrôle, ses condensateurs de 12,8 mm (C48, C51, C55, C57),
  L2 et J8 sortent de l'octogone de la tôle (détail et pistes dans `../bsr_drive_instrument/README.md`, « Pile r07 »).
- Les points 3 et 6 de « Ce qui a été fait » (XT60 J7, trou H11) sont remplacés par ceci.

## Pile r13 (5 décembre 2026) : USB-C déporté en façade

- L'USB-C **J1 n'est plus monté** (attribut DNP, hors BOM ; empreinte gardée) : la prise est sur la carte façade (J105) et
  arrive par un faisceau de 6 fils. Détail : [`../carte_facade/usb_c/README.md`](../carte_facade/usb_c/README.md).
- **J10** (`KHEPRI:Pastilles_Faisceau_USB_C_2x3`, côté dessous : fils insérés par-dessous, soudure sur le dessus) au coin
  avant droit, dans la bande avant libre de tout cuivre (Y 17 → 24) :

  | J10 | Net | Position | Trou | Fil |
  |---|---|---|---|---|
  | 1 | VBUS_C | (125,0 ; 18,7) | 1,2 | AWG20 |
  | 2 | GND | (127,8 ; 18,7) | 1,2 | AWG20 |
  | 3 | C_CC1 | (130,4 ; 18,7) | 0,8 | AWG26 |
  | 4 | C_CC2 | (125,0 ; 21,5) | 0,8 | AWG26 |
  | 5 | PD_D_P | (127,6 ; 21,5) | 0,8 | AWG26 |
  | 6 | PD_D_N | (130,2 ; 21,5) | 0,8 | AWG26 |

- **À router** : VBUS_C (5 A, zone ou piste large) vers C3-C5 / L1, C_CC1 / C_CC2 vers U2 (TPD4S480, qui reste la
  protection CC du connecteur) ; ~~PD_D_P / PD_D_N vers R17 / R19~~ (plus utile depuis r16, voir plus bas).
- DRC : une violation de plus (`lib_footprint_issues` sur J10, comme les autres empreintes KHEPRI), 5 non connectés de
  plus (pastilles de J10). Script : [`outils/pmp_r13_a.py`](outils/pmp_r13_a.py).
- **Contour réel** (le point 3 de « Ce qui a été fait » n'est plus à jour) : X 123,2 → 173,0, Y 16,85 → 166,85
  (80 × 150 mm, même repère que la carte de contrôle) ; J1 est en (167,0 ; 23,8), tourné de −32°.

## Pile r16 (6 décembre 2026) : D+ / D− de la prise de façade gardés sur la façade

- La prise USB-C de façade transporte maintenant des données USB vers les microcontrôleurs de l'instrument (isolateur et
  hub sur la carte façade : [`../carte_facade/README.md`](../carte_facade/README.md), § « USB de données par la prise de
  façade »). Ses D+ / D− **ne viennent plus sur la PMP** : faisceau à **4 fils** (VBUS, GND, CC1, CC2) ; les pastilles
  5 et 6 de J10 restent sur le circuit mais ne reçoivent plus de fil.
- **R17 et R19** (0 Ω 0201 entre PD_D_P / PD_D_N et GPIO4 / GPIO5 du TPS26750) passent **non montés** (DNP, hors BOM
  et hors fichier de placement) ; plus rien à router entre J10.5 / J10.6 et R17 / R19. Script :
  [`outils/pmp_usb_r16.py`](outils/pmp_usb_r16.py). Pas de DRC refait (seuls les attributs ont changé).
- **Configuration du TPS26750** (fichier de l'outil TI) : ne plus utiliser GPIO4 / GPIO5 pour la détection BC1.2 ni
  pour D+ / D− (ils restent en l'air) ; la négociation PD passe uniquement par CC1 / CC2.
- Un PC branché en façade se présente comme une source USB-C (5 V, ou plus s'il sait le PD) : il peut alimenter ou
  charger l'instrument. CHG_EN (J8.6, depuis IO12 de la carte de contrôle) reste à raccorder pour que le logiciel puisse
  couper la charge dans ce cas.

## À reprendre par l'ingénieur

1. **Schéma** : il reste en Altium dans le dépôt `batterie`. J7, J8, H11–H15 et
   leurs nets n'existent que dans ce PCB. À reporter dans un schéma (ou importer
   les SchDoc dans KiCad) avant toute mise à jour schéma → PCB.
2. **Erreurs d'import Altium à vérifier contre le PcbDoc d'origine** (DRC KiCad :
   ≈ 1 060 erreurs, aucune ne vient des ajouts ci-dessus) :
   - pastilles « complex pad stack » non importées correctement : pastilles
     thermiques sans net de Q4, Q5, Q6, Q7 et U5 → 81 « courts-circuits »
     avec les vias VSYS, P_OUT, SW1, SW2 ;
   - 199 vias 0,3/0,2 mm d'Altium hors des règles par défaut de KiCad
     (diamètre, anneau) : ajuster les règles ou les vias ;
   - U8.5 (GND) et U1.28/29 (PP5V) non reliés après import.
3. Remplacer les pistes BAT / GND de J7 par des zones, ajouter des vias en
   parallèle.
4. Raccorder J8.2 et J8.6 (tableau ci-dessus).
5. Modèles 3D des composants : non repris de l'Altium, le STEP de cette carte
   ne montre que le circuit nu et les composants ajoutés.
