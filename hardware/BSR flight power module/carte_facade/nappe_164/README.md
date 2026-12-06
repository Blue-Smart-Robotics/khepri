# Nappe de la dalle 1,64" (r15b)

La dalle 1,64" se branche directement sur J9 de la carte façade par sa propre nappe (plus de carte Waveshare entre les
deux). La partie à composants reste collée au dos de la dalle ; seule la queue (≈ 32 mm) part en Z jusqu'à J9. Détail :
[`../README.md`](../README.md) (§ « Nappe de la dalle 1,64" ») et [`../doc/coupe_nappe_164.png`](../doc/coupe_nappe_164.png).
Pièces générées par [`../outils/nappe_164_r15b.py`](../outils/nappe_164_r15b.py) (macros SolidWorks), repère de
l'assemblage.

| Pièce | Rôle |
|---|---|
| [`step/Nappe_Dalle_164.step`](step/Nappe_Dalle_164.step) | queue de la nappe en Z (7,2 mm de large, 32 mm sur l'axe), du point où elle quitte la partie collée jusqu'au raidisseur posé sur J9 |
| [`step/MS-DO0164FMST02.step`](step/MS-DO0164FMST02.step) | dalle 1,64" (modèle Waveshare) avec sa partie à composants collée au dos, sans la queue d'origine (Z serré) ; repère propre de la dalle (axe en x 38,67, dos à z 10,5 dans l'assemblage) |
