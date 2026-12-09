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
| `instrument_KHEPRI_r16_interactif.glb`, `instrument_KHEPRI_r16_droites_interactif.glb` | Les deux GLB ci-dessus, **pilotables** : les 16 LED de l'anneau et les 16 secteurs de la bande sont des nœuds séparés, avec leur matériau ; les leviers des deux inverseurs et le capot rouge sont sur des pivots. Au repos le rendu est identique à l'original (vérifié pixel à pixel). Voir « Version pilotable » plus bas. |
| `instrument_KHEPRI_r16_interactif.json` | Table lue par le site : angle et position de chaque LED, pivots et angles des leviers, contacts de chaque position. Elle est aussi dans le GLB (voir plus bas). |
| `demo_interactif.html` | Page d'essai (three.js depuis un CDN) : animations de l'anneau, trois positions de SW101, deux de SW103, capot. À ouvrir par un serveur HTTP à côté du GLB (`python -m http.server`). |

Le STEP ne sait pas porter de texture : le tableau de bord y est en gris carbone uni (0,13 ; 0,13 ; 0,14), la trame n'existe
que dans le GLB et dans SolidWorks. Pour le web, partir du GLB (le simplifier : les composants électroniques des cartes
font l'essentiel du poids).

Script : `hardware/BSR flight power module/carte_facade/outils/export_instrument_r16.py` (c, r2, r3 : apparences dans
l'assemblage ; p : mêmes apparences posées sur les faces des pièces, pour le STEP ; s : STEP ; g : GLB ; v : vues).
L'export précédent (r05, 3 décembre) reste dans le dossier parent.

## Version pilotable (site)

Fichiers `*_interactif.glb`, produits à partir des GLB d'origine par
`hardware/BSR flight power module/carte_facade/outils/glb_interactif_r20.py` (`python glb_interactif_r20.py entree.glb sortie.glb [table.json]`,
à lancer sur l'export brut de SolidWorks). Le JSON du glTF est réécrit et des données sont ajoutées à la fin du binaire ;
la géométrie d'origine n'est pas touchée. Repère : celui de l'assemblage (mètres, Z vers le pilote, x à droite et y en haut
vus de face, axe du bouton à l'origine).

| Nœud | Rôle | Commande |
|---|---|---|
| `LED_00` … `LED_15` | les 16 LED de `Carte_LED_anneau-1` (un matériau chacune) | `material.emissive` (et `color`) |
| `BANDE_00` … `BANDE_15` | la bande transparente `Bande_LED-1` découpée en 16 secteurs de 22,5° centrés sur les LED (un matériau chacun, mode BLEND, alpha de départ 0,27) | `material.color`, `emissive`, `opacity` |
| `SW101_levier` | levier du 7211 (instrument) | `rotation.x` : ARRÊT +18°, MAINT 0°, VOL −18° |
| `SW103_levier` | levier du 7101 (coupure, sous le capot rouge) | `rotation.x` : MARCHE −18°, COUPURE +18° |
| `SW103_capot` | capot rouge, charnière côté bouton | `rotation.x` de 0 à 38° (la bague bloque vers 40°) |

- **Numérotation :** celle du logiciel (`KH_RING_LED0_DEG = 11,25`) : LED 0 à 11,25° du bas de l'écran, sens horaire vu de face, pas de 22,5°.
  Elle est à confirmer sur la carte (`kh_ring.h` le dit aussi). Pour la changer, il suffit de permuter les noms côté site.
- **Table :** `userData.khepri_interactif` du nœud `SmartKnob_KHEPRI_175_TDB` dans three.js (`extras` du nœud dans le glTF) : même contenu que
  `instrument_KHEPRI_r16_interactif.json`. Chaque levier y a ses quaternions et le contact du logiciel correspondant
  (`KP_SW_VOL`, `KP_SW_SOL`, `KP_SW_PROP_ON`, `KP_SW_PROP_CUT`).
- **État de départ :** celui du modèle : SW101 en ARRÊT, SW103 en MARCHE, capot fermé, LED éteintes. Les `rotation.x` ci-dessus sont les angles à donner
  aux nœuds depuis cet état (valeurs absolues, celles de la table, pas des écarts).
- **Voir l'anneau :** la bande est sous le bouton (r 21,6 à 27,5 mm, z 12,2 à 14,2) : on ne la voit pas de face, la bague la cache ; une caméra oblique ou rasante la montre.
  Le capot rouge masque le levier du SW103 : le cacher (`SW103_capot.visible = false` ou `Capot_Rouge_SW103-1`) pour le voir bouger.
- **Réserves :** le débattement de ±18° vient du modèle (levier incliné de 18° dans l'export) ; le haut du capot ne s'ouvre que de 40° environ sans traverser la bague ;
  la base du levier montre un petit jour (de l'ordre du millimètre) aux positions autres que celle du modèle.

```js
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
new GLTFLoader().load('instrument_KHEPRI_r16_interactif.glb', g => {
  scene.add(g.scene);
  const led = k => g.scene.getObjectByName('LED_' + String(k).padStart(2, '0'));
  const bande = k => g.scene.getObjectByName('BANDE_' + String(k).padStart(2, '0'));
  led(3).material.emissive.set(0x00ff66);                 // LED 3 verte
  bande(3).material.emissive.set(0x00ff66);
  bande(3).material.color.set(0x66ff99); bande(3).material.opacity = 0.7;
  g.scene.getObjectByName('SW101_levier').rotation.x = THREE.MathUtils.degToRad(-18);   // VOL
  g.scene.getObjectByName('SW103_capot').rotation.x  = THREE.MathUtils.degToRad(38);    // capot ouvert
});
```
