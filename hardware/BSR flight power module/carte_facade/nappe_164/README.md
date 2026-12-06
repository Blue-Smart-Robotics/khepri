# Nappe de la dalle 1,64" (r15)

La dalle 1,64" se branche directement sur J9 de la carte façade par sa propre nappe (plus de carte Waveshare entre les
deux). Trajet, cale mousse et réserves : [`../README.md`](../README.md) (§ « Nappe de la dalle 1,64" ») et
[`../doc/coupe_nappe_164.png`](../doc/coupe_nappe_164.png). Pièces générées par
[`../outils/nappe_164_r15.py`](../outils/nappe_164_r15.py) (macros SolidWorks), repère de l'assemblage.

| Pièce | Rôle |
|---|---|
| [`step/Nappe_Dalle_164.step`](step/Nappe_Dalle_164.step) | encombrement de la nappe dépliée (descente au bas de la dalle, partie plate à 5,6 mm au-dessus de la carte, zone à composants, queue et raidisseur sur J9) et de la cale mousse de 4,5 mm ; **longueurs estimées sur le modèle 3D Waveshare, à confirmer sur la vraie dalle** |
| [`step/MS-DO0164FMST02.step`](step/MS-DO0164FMST02.step) | dalle 1,64" (modèle Waveshare) sans sa nappe repliée, repère propre de la dalle (axe en x 38,67, dos à z 10,5 dans l'assemblage) |
