# Instrument KHEPRI, pile r16 : export de présentation

- **Date :** 7 décembre 2026, réexporté le 8 décembre (façade r19 : inverseur à trois positions ARRÊT / SOL / VOL à la
  place de MARCHE/ARRÊT et VOL/SOL, capot rouge de la coupure propulsion retourné, encoches de détrompage), puis le 9 décembre
  (**r20** : l'anneau lumineux en C est remplacé par une carte LED annulaire de 16 LED autour du rotor, au-dessus de la face
  (`Carte_LED_anneau`), et une bande transparente fixe sous le bouton (`Bande_LED`) ; le bas de la bague et du spacer remonte
  de z 12,4 à 14,5, le capot reçoit une gorge et un trou de fils. Voir
  [`ETUDE_carte_led_dediee.md`](../../../BSR%20flight%20power%20module/carte_facade/anneau_led/ETUDE_carte_led_dediee.md))
- **Source :** `SmartKnob_KHEPRI_175_TDB.SLDASM`, configuration « Fiches coudées » (et « Fiches droites » pour les fichiers `_droites`), cartes façade, contrôle et BSR Drive r16
  (USB de façade, câble GH 4 J30 → J29).
- **Apparences :** tableau de bord (`Tableau_de_bord_ep3`) en carbone (apparence SolidWorks « carbon fiber eproxy 2d ») ;
  façade en noir satiné : capot (`Capot_Facade_Octo`), bouton (`Bague_Rotative_175_TDB`, `RotorSpacer_TDB`, support et
  entretoise de l'écran rond), les inverseurs (C&K 7211 à trois positions et 7101 sous le capot rouge) et les 4 vis du tableau ; écrans (1,75" et 1,64") en verre noir.
  Le capot rouge de l'inverseur protégé (`Capot_Rouge_SW103`) reste rouge.

| Fichier | Contenu |
|---|---|
| `instrument_KHEPRI_r16.step.zip` | STEP AP214 (`AUTOMOTIVE_DESIGN`) de l'assemblage complet, arbre et noms conservés, couleurs par face. 111 Mo décompressé (au-delà de la limite GitHub de 100 Mo, d'où le zip). |
| `instrument_KHEPRI_r16.glb` | glTF binaire exporté par SolidWorks, **avec la texture carbone** (couleur, rugosité, normales). Extensions requises : `KHR_materials_sheen`, `KHR_materials_specular`. Pas de simplification. |
| `instrument_KHEPRI_r16_*.png` | Vues iso avant, face, iso arrière, côté droit. |
| `instrument_KHEPRI_r16_droites.step.zip`, `instrument_KHEPRI_r16_droites.glb`, `instrument_KHEPRI_r16_droites_iso_*.png` | Même instrument, configuration « Fiches droites » : fiches de phase et de bus DC droites au lieu de coudées. Mêmes apparences, même repère, même arbre (seules les fiches changent) : on peut basculer d'un modèle à l'autre sur le site. |

Le STEP ne sait pas porter de texture : le tableau de bord y est en gris carbone uni (0,13 ; 0,13 ; 0,14), la trame n'existe
que dans le GLB et dans SolidWorks. Pour le web, partir du GLB (le simplifier : les composants électroniques des cartes
font l'essentiel du poids).

Script : `hardware/BSR flight power module/carte_facade/outils/export_instrument_r16.py` (c, r2, r3 : apparences dans
l'assemblage ; p : mêmes apparences posées sur les faces des pièces, pour le STEP ; s : STEP ; g : GLB ; v : vues).
L'export précédent (r05, 3 décembre) reste dans le dossier parent.
