# Circuits imprimés — paramètres de commande (r28, carte de contrôle r29)

Pour chaque carte : `_gerbers.zip` (gerbers et perçages), `_nomenclature.csv` (complète, séparateur `;`), `_jlcpcb_bom.csv` et `_jlcpcb_placement.csv` (format JLCPCB), `_implantation_dessus.pdf` et `_implantation_dessous.pdf`. **La BSR Drive r28 et la carte de contrôle r29 ont leur propre dossier**, avec notes de fabrication, plan de montage et procédure d'essai : [`bsr_drive_instrument/LISEZMOI.md`](bsr_drive_instrument/LISEZMOI.md), [`carte_controle/LISEZMOI.md`](carte_controle/LISEZMOI.md).

| Carte | Dimensions (mm) | Couches | Épaisseur | Cuivre | Piste / isolement mini | Trou / pastille mini des vias |
|---|---|---|---|---|---|---|
| `carte_facade` | 79,7 × 79,7 | 4 | 1,6 mm | 35 µm | 0,15 / 0,125 | 0,25 / 0,45 |
| `carte_controle` (r29) | 79,6 × 150,0 | 4 | 1,6 mm | 35 µm sur les 4 couches | 0,20 / 0,19 | 0,3 / 0,6 |
| `carte_pmp` | 49,9 × 150,1 | 4 | 1,6 mm | 35 µm | 0,15 / 0,10 | 0,2 / 0,4 |
| `bsr_drive_instrument` (r28) | 156,5 × 50,0 | **6** | **2,0 mm** | **70 µm sur les 6 couches** | 0,2 / 0,2 | 0,3 / 0,6, bouchés et recouverts |
| `ecran_rond_1.75` | Ø 46,1 | 4 | **1,0 mm** | 35 µm | 0,15 / 0,125 | 0,2 / 0,45 |
| `carte_led_anneau` | Ø 42,85 (anneau) | 2 | **1,0 mm** | 35 µm | 0,2 / 0,2 | 0,3 / 0,6 |

Finition **ENIG** (or chimique) sur toutes, à cause des pas fins de 0,3 et 0,4 mm. Vernis épargne **vert** partout, vias recouverts de vernis : entre des broches écartées de 0,15 à 0,20 mm, c'est la couleur qui garde les barrettes les plus fines (chez PCBWay, les autres les perdent [sous 0,22 mm](https://www.pcbway.com/helpcenter/soldermask_issues/Soldermask_bridge.html)). FR-4 de Tg ≥ 150 °C pour la PMP et la carte de contrôle, ≥ 170 °C pour la BSR Drive.

**BSR Drive : à commander chez PCBWay** (empilage n° 60). JLCPCB ne propose pas ce cuivre en 6 couches.

L'épaisseur compte : les entretoises, les rainures et les prises sont calées dessus. Ne pas accepter une autre valeur.

## Assemblage

- **Carte de contrôle r29** : composants sur les deux faces. **Ne pas la laver** : elle porte trois capteurs de pression.
- **PMP** : tous les composants sont dessous. Rien ne se soude dessus.
- **Anneau LED** : tous les composants sont dessus, `J1` = 3 fils à souder.
- **BSR Drive** : les pièces de puissance côté dissipateur, les condensateurs et connecteurs de l'autre côté. Les 12 bornes REDCUBE demandent un profil de refusion long, ou une station à plaque chauffante.
- **À souder à la main, à la fin** : façade `SW101`, `J105`, `J102`, `J108` (3 fils), `SW103` (C&K 7101**SYC**, broches droites ; pas la version AV2), `J106` (4 fils) ; contrôle `U26`, `J14`, `J25`, `J26`, `TH1`, `TH2` (ses ponts `JP1` à `JP4` ne reçoivent rien) ; Drive `J3`, `J4`, `J8` ; PMP `J10` (4 fils).
- Souder les inverseurs et la prise USB-C de la façade **après essai à blanc dans le capot** (notice, étape 3).
- BSR Drive `J3` : embase JST EH 5, sur sa vraie empreinte. `D6` à `D17` : cathode vers les DRV8301.
- **Non montés, volontairement** : Drive `J2`, `J7` ; PMP `C65`, `C66`, `C67`, `J3`, `J5`, `J6`, `R3`, `R4`, `R5`, `R41`, `R42`, `R53`, `R111`, `U8`. Contrôle : tout est monté.
- PMP : la mémoire `U3` doit être **programmée** avec le fichier du TPS26750 (outil TI), sinon la charge ne démarre pas. `J3` n'étant pas monté, la programmer avant de la souder, ou en touchant ses trous.
- PMP : `R22`, `R23`, `R26`, `R27` valent 0 Ω. Cette valeur est **déduite** : le fichier d'origine ne portait qu'un identifiant interne.
- Isolateur USB de la façade : `ISOUSB111` avec `R201` à `R204` en 0 Ω. Avec un `ADuM3160`, les monter en 24 Ω 1 %.

## Vérifier à réception

1. Épaisseur au pied à coulisse, cuivre de 70 µm annoncé sur la Drive. Sur la Drive, présenter une borne de bus : son pion de 5,0 mm doit entrer sans forcer.
2. Ohmmètre entre chaque alimentation et la masse, avant toute mise sous tension.
3. Essais carte par carte : [notice, étape 2](../montage/NOTICE_DE_MONTAGE.md).
