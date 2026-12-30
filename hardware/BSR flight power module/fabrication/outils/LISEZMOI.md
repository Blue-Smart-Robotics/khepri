# Scripts du dossier de fabrication

Ils ont produit les fichiers r21 à r28. **La BSR Drive r28 et la carte de contrôle r29 ont leur propre dossier de fabrication : ne pas lancer `nomenclature.py` ni `circuits.py` sur elles** (`circuits.py` accepte le nom des cartes à traiter en dernier argument). Les chemins sont ceux de l'espace de travail d'origine (`/home/claude/work/…`) : les adapter avant de relancer. Ils demandent KiCad 9, Python 3 avec `cadquery-ocp`, `vtk`, `shapely`, `ezdxf` et `gerbonara`, et un compilateur C++.

| Dossier | Rôle |
|---|---|
| racine | `dump_cartes.py` → `nomenclature.py`, `circuits.py` (gerbers, placement, implantation) ; `metal.py` (tôles, cuivre, usinage) ; `impressions.py` ; `cables_doc.py` ; `images_montage.py` ; `notice_pdf.py` ; `nomenclature_globale.py` ; `portees.py` (cuivre sous les vis) ; `verifref.py` (référence contre empreinte et rail) |
| `cao/` | pièces de l'instrument : `pieces.py` (pièces corrigées), `ajouts.py` (pièces et vis ajoutées), `trajets.py`, `cables.py`, `faisceaux.py` (câbles) |
| `scene/` | assemblage 3D, interférences (`verif.py`, `interf.cpp` ; `compare_interf.py` donne celles qui apparaissent ou disparaissent entre deux versions), jeux (`jeu.cpp`), accès des outils (`acces.py`), introduction de l'ensemble arrière (`glisse.py`) |
| `montage/` | montage rejoué pièce par pièce : `montage_complet.py` (ordre complet, accès des outils), `fiches.py` (enfichage), `trajet.py` (balayage exact), `etat.py`, `isol.py` (distance entre pièces nues de potentiels différents) |
| `web/` | maquette 3D interactive : `web_step.py`, `web_cables.py`, `web_stl.py`, `web_projet.py`, `web_build.py` (étapes de montage), `web_try.py` (démonstration). Deux variables à définir : `MAQUETTE`, le dossier de la maquette, et `CAD`, la commande de l'outil 3D Builds |
| `lecteur/` | animation d'assemblage : page 3D autonome (`lecteur.py`) et vidéo (`film.py`) |
| `atelier/` | **tout l'espace de travail**, pièces CAO comprises, pour reprendre sans rien reconstruire (voir [`REPRISE.md`](../../REPRISE.md)) |
| `fils/` | recherche de chemin et relaxation des fils (C++) |
| `routeur/` | routeur des cartes (`kroute.cpp`) et sa préparation |
| `kicad/` | petits outils sur les fichiers `.kicad_pcb` |
| `retouches_r21/` | retouches faites sur les cartes en r21. **Ne pas les relancer** : elles sont déjà dans les fichiers |

Ordre après une modification de pièce : `pieces.py`, `ajouts.py`, `cables.py 1000`, `faisceaux.py`, `verif.py`, `montage_complet.py`, puis les exports.
