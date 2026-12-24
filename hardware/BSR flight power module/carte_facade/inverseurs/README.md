# Commandes physiques de la façade (r14)

Inverseurs SW101 à SW103 (SW101 + SW102 réunis en un 7211 à trois positions en r19) et capot rouge de la coupure propulsion. Description, brochage et logique :
[`../README.md`](../README.md) (§ SW101 à SW103) ; intégration dans l'instrument :
[`../../bsr_drive_instrument/README.md`](../../bsr_drive_instrument/README.md) (« Pile r14 »). Pièces générées par
[`../outils/inverseurs_r14.py`](../outils/inverseurs_r14.py) (macros SolidWorks).

| Pièce | Repère | Rôle |
|---|---|---|
| [`step/CK_7101_K12_encombrement.step`](step/CK_7101_K12_encombrement.step) | modèles 3D KiCad (origine = axe du canon, z 0 = dessus du circuit) | C&K 7101, levier verrouillable K12, bornes AV2 ; **encombrement estimé** (corps 6,9 × 13 × 8,9, canon 1/4-40 de 7,1 mm, levier de 18,6 mm incliné de 18°, dessiné en bas), à caler sur le plan C&K. Aussi dans [`../lib/inverseurs.3dshapes/`](../lib/inverseurs.3dshapes/) pour les empreintes |
| [`step/CK_7211_K12_encombrement.step`](step/CK_7211_K12_encombrement.step) | modèles 3D KiCad (origine = axe du canon, z 0 = dessus du circuit) | **r19** : C&K 7211 (bipolaire, trois positions ON-ON-ON verrouillées), levier K12, bornes AV2 en deux rangées de 3 ; **encombrement estimé** (corps 10 × 13 × 8,9, canon et levier comme le 7101), remplace SW101 et SW102 ; aussi dans [`../lib/inverseurs.3dshapes/`](../lib/inverseurs.3dshapes/) |
| [`step/Capot_Rouge_SW103.step`](step/Capot_Rouge_SW103.step) | axe du canon de SW103, z 0 = face du capot (posé en (29,63 ; 32 ; 12)) | **ancien volume d'encombrement, ne pas fabriquer** ; remplacé en r21 par l'embase, le couvercle et l'axe de [`../../fabrication/impression_3d/`](../../fabrication/impression_3d/LISEZMOI.md) (charnière à droite, ferme levier en haut). Ancienne description : embase de 1,5 mm serrée par l'écrou avant (AF 7,92), charnière en haut, capot fermé 12,6 × 15 × 24 ; ne se ferme que levier en bas (MARCHE) |

Capot de façade, plaque de fond et faisceau USB-C repris : [`../usb_c/step/`](../usb_c/step/) ; tôles :
[`../doc/archives/toles/`](../doc/archives/toles/).
