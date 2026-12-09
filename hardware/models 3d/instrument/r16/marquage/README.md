# Marquage des inverseurs (r19) : texture à poser sur le modèle 3D

Le marquage des fonctions n'est pas encore dans la CAO (ni sérigraphie, ni gravure) : il est fourni ici comme texture,
à poser par-dessus la face avant de l'instrument dans la maquette web.

Contenu : `marquage_facade_r19.png` (3500 × 3500 px, fond transparent, texte blanc), `marquage_facade_r19.json`
(placement et liste des libellés), `marquage_facade_r19_controle.png` (aperçu avec l'ouverture du tableau, les canons, le
capot rouge et les vis, pour vérifier), `genere_marquage.py` (régénère les trois).

| Inverseur | Fonction | Positions (haut → bas) | Libellé placé |
|---|---|---|---|
| SW101, trois positions (r19) | INSTRUMENT | ▲ VOL, ● MAINT, ▼ ARRÊT | sous l'inverseur, sur le carbone |
| SW103 (capot rouge) | PROPULSION | ▲ MARCHE, ▼ COUPURE | au-dessus du capot rouge, sur le carbone |

Depuis r19, MARCHE/ARRÊT et VOL/SOL sont réunis dans un seul inverseur à trois positions, centré en (30,28 ; −30,4).

Le mode SOL s'appelle **MAINT** (maintenance) depuis le 9 déc. 2026, à la demande de D. Colin (même mot que l'écran, en bleu).
Le contact du bas s'appelle toujours `SW_SOL` au schéma et au PCB : seul le libellé change.

Règles suivies (D. Colin, 7 déc. 2026) : ON en haut, une seule logique (fonction, puis les positions de haut en bas),
lisible sans ambiguïté. Les libellés sont hors de l'ouverture du tableau : dedans, la place est prise par l'écran 1,64",
les anneaux de verrouillage et le capot rouge.

## Pose dans la maquette (GLB `../instrument_KHEPRI_r16.glb` ou `../instrument_KHEPRI_r16_droites.glb`)

Le GLB est dans le repère SolidWorks, **en mètres, Z vers le pilote (pas Y en haut)** : sous le nœud racine
`SmartKnob_KHEPRI_175_TDB`, le tableau de bord occupe x −0,05267 → 0,08733, y −0,07 → 0,07, dessus en z 0,012 ; le capot
x −0,02267 → 0,05733, y −0,04 → 0,04, face en z 0,012 (même plan). Ignorer le nœud `current camera`.

La texture couvre exactement le tableau de bord. Poser un plan de 0,14 × 0,14 m, normale +Z, centré en
**(0,01733 ; 0 ; 0,01205)**, enfant du nœud `SmartKnob_KHEPRI_175_TDB` (il hérite de toute transformation appliquée au
modèle, y compris une rotation pour passer en Y en haut) :

```js
import * as THREE from 'three';
const tex = await new THREE.TextureLoader().loadAsync('marquage_facade_r19.png');
tex.colorSpace = THREE.SRGBColorSpace;
tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
const mat = new THREE.MeshBasicMaterial({
  map: tex, transparent: true, depthWrite: false,
  polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,   // évite le z-fighting avec le carbone
});
const plan = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 0.14), mat);   // PlaneGeometry : normale +Z, UV (0,0) en bas à gauche
plan.position.set(0.01733, 0, 0.01205);
plan.name = 'marquage_inverseurs';
gltf.scene.getObjectByName('SmartKnob_KHEPRI_175_TDB').add(plan);
```

- Ne pas retourner la texture : en vue de face, son haut est vers +y (là où est le capot rouge) et sa gauche vers −x.
- Le texte est en `MeshBasicMaterial` (non éclairé) pour rester lisible ; pour un rendu plus réaliste (texte imprimé sur le
  carbone), `MeshStandardMaterial` avec `roughness: 0.6`.
- Valable pour les deux variantes (fiches coudées et droites) : la face avant est la même.
- Contrôle : les libellés « INSTRUMENT » tombe juste sous l'inverseur du bas, « PROPULSION » juste
  au-dessus du capot rouge ; s'ils sont en miroir ou à l'opposé, le plan a été posé ailleurs que sous ce nœud.
- Option du site « fiches coudées / droites » : poser le plan une fois par GLB chargé (ou le garder et le rattacher au
  nœud racine du modèle affiché).

Les GLB et STEP de ce dossier sont réexportés en r19 (inverseur à trois positions, capot rouge retourné, encoches).
