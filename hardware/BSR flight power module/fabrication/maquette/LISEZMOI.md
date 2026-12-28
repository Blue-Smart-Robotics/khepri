# Maquette 3D, atelier et animation d'assemblage (r28)

| Fichier | Pour quoi faire |
|---|---|
| [`Assemblage.mp4`](Assemblage.mp4) | la vidéo : l'atelier (découpe laser et pliage, fraiseuse, tour, imprimante 3D), puis le montage en 36 étapes, 5 min 50. Se lit partout, téléphone compris |
| [`Assemblage_interactif.html`](Assemblage_interactif.html) | la même animation en 3D : tourner, zoomer, passer d'une étape à l'autre, toucher une pièce pour lire son nom. **Télécharger le fichier puis l'ouvrir dans un navigateur** (GitHub n'affiche que son code). Marche sans internet et sans compte |
| `KHEPRI_instrument_r28.zip` | assemblage complet en STEP, pour SolidWorks ou une autre CAO (80 Mo une fois ouvert) |
| [`artefact_claude/project/`](artefact_claude/project) | les fichiers sources de la maquette « 3D Builds » de Claude : pièces, étapes (`build_it.tab.txt`), démonstration (`try_it.tab.txt`) |

## Rouvrir la maquette dans Claude

La maquette en ligne reste sur le compte d'Antoine : <https://claude.ai/artifact/2MEDxo43VgqwcTuj2Szkhz> (privée). Si elle disparaît, donner ce dossier à Claude et demander : « crée un artefact 3D Builds avec les fichiers de `artefact_claude/project` ».

## Refaire l'animation

`outils/lecteur/lecteur.py` fabrique la page (`atelier.py` et `atelier.js` pour les machines), `outils/lecteur/film.py` la vidéo. Il faut l'export `--built` de l'outil 3D Builds et `build_it.tab.txt`.
