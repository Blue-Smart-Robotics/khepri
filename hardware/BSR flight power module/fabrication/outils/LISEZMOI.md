# Scripts du dossier de fabrication

Ils ont produit les fichiers r21. Les chemins sont ceux de l'espace de travail d'origine (`/home/claude/work/…`) : les adapter avant de relancer. Ils demandent KiCad 9, Python 3 avec `cadquery-ocp`, `vtk`, `shapely`, `ezdxf` et `gerbonara`, et un compilateur C++.

| Dossier | Rôle |
|---|---|
| racine | `dump_cartes.py` → `nomenclature.py`, `circuits.py` (gerbers, placement, implantation) ; `metal.py` (tôles, cuivre, usinage) ; `impressions.py` ; `cables_doc.py` ; `images_montage.py` ; `notice_pdf.py` ; `nomenclature_globale.py` ; `portees.py` (cuivre sous les vis) ; `verifref.py` (référence contre empreinte et rail) |
| `cao/` | pièces de l'instrument : `pieces.py` (pièces corrigées), `ajouts.py` (pièces et vis ajoutées), `trajets.py`, `cables.py`, `faisceaux.py` (câbles) |
| `scene/` | assemblage 3D, interférences (`verif.py`, `interf.cpp`), jeux (`jeu.cpp`), accès des outils (`acces.py`), introduction de l'ensemble arrière (`glisse.py`) |
| `fils/` | recherche de chemin et relaxation des fils (C++) |
| `routeur/` | routeur des cartes (`kroute.cpp`) et sa préparation |
| `kicad/` | petits outils sur les fichiers `.kicad_pcb` |
| `retouches_r21/` | retouches faites sur les cartes en r21. **Ne pas les relancer** : elles sont déjà dans les fichiers |

Ordre après une modification de pièce : `pieces.py`, `ajouts.py`, `cables.py 1000`, `faisceaux.py`, `verif.py`, puis les exports.
