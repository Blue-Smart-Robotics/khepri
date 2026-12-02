# Instrument KHEPRI : maquette 3D de référence

- **Date de l'export :** 3 décembre 2026
- **Assemblage SolidWorks source :** `SmartKnob_KHEPRI_175_TDB.SLDASM`, configuration « Défaut ». Chemin sur le poste :
  `Bureau\Smart Knob Facade\V4_Carte_facade\02_reconstruction\`.
- **Révision :** mécanique V5 (ventilateur à l'avant, phases sur un côté, bus DC par barrettes cintrées, visserie) avec la
  carte BSR Drive instrument **r05** importée depuis KiCad.

## Fichiers

| Fichier | Contenu |
|---|---|
| `instrument_KHEPRI_SmartKnob_175_TDB.step` | Assemblage complet en STEP AP214 (`AUTOMOTIVE_DESIGN`), environ 80 Mo |
| `instrument_iso_avant.png` | Vue isométrique, côté bouton |
| `instrument_iso_arriere.png` | Vue isométrique, côté connecteurs (phases, DC, Deutsch) |
| `instrument_face.png` | Vue de face (bouton, écran, plaque du tableau de bord) |
| `instrument_dessous.png` | Vue de dessous (fiches de phase coudées) |
| `instrument_dessus.png` | Vue de dessus |
| `instrument_cote_droit.png` | Vue de côté |

Le STEP garde l'arbre et les noms des pièces : 295 produits et 954 occurrences d'assemblage. Il contient aussi les
apparences (couleurs) et les propriétés des faces et arêtes.

Tous les composants non supprimés sont visibles ; le capot rotatif du bouton (`Bague_Rotative_175_TDB`) et le dissipateur,
qui étaient cachés, ont été réaffichés avant l'export. Restent volontairement supprimés, donc absents du STEP :
- l'ancien modèle Altium de la Drive (`bsr_drive`), gardé pour comparaison ;
- `BasePCB` et `view_base` ;
- les deux variantes de PCBA du module AMOLED 1,64".

Il n'existe pas de vue éclatée dans l'assemblage.

Ces fichiers servent à refaire la maquette 3D de la page `instrument.html` du site KHEPRI. Pour le web, il faudra
convertir le STEP en glTF/GLB, en simplifiant d'abord les composants électroniques de la carte.

Scripts d'export : `hardware/BSR flight power module/carte_facade/outils/export_instrument.py` (a : visibilité, s : STEP,
v : vues).
