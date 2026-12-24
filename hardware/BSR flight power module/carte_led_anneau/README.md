# Carte anneau LED (r20)

> **État r21 (24 décembre 2026)** : carte inchangée, revérifiée (0 erreur, 0 liaison manquante). Fichiers à fabriquer : [`../fabrication/circuits/`](../fabrication/circuits/LISEZMOI.md). Épaisseur 1,0 mm.

Carte annulaire de **16 LED SK6812 latérales** qui remplace, à partir de la r20, les 8 LED montées sur la [carte façade](../carte_facade/README.md).
Elle se loge dans la gorge de la plaque du capot (étude : [`ETUDE_carte_led_dediee.md`](../carte_facade/anneau_led/ETUDE_carte_led_dediee.md), concept B) et
se raccorde à la carte façade par **3 fils** : 5 V, `LED_D0`, masse.

## En bref

| | |
|---|---|
| Circuit imprimé | FR4 de **1,0 mm**, 2 couches, annulaire **r 17,4 à 21,4** mm autour de l'axe du bouton (KiCad : 132,67 ; 100) |
| LED | 16 × SK6812-SIDE-A (émission vers l'extérieur), un 100 nF 0402 par LED, tout en face F |
| Face F | face tournée vers le pilote (la vue de dessus de KiCad est la vue du pilote) |
| Liaison | trou Ø 1,6 mm et 3 pastilles de fils à **67,5°, r 18,6** (entre deux LED), empreinte `anneau:Fils_Anneau_LED` |
| Alimentation | 5 V de l'IHM (`VCC`), comme sur la carte façade ; courant maximal 0,58 à 0,96 A à pleine luminosité blanche (limiter au firmware) |

## Pastilles de fils (J1)

| Broche | Net | Pastille | Côté carte façade (J108) |
|---|---|---|---|
| 1 | `VCC` (5 V IHM) | CMS, face F | pastille 1 |
| 2 | `LED_D0` | à trou métallisé | pastille 2 |
| 3 | `GND` | à trou métallisé | pastille 3 |

Trois fils AWG30 d'environ 2 cm. Les pastilles de la carte façade (`facade:Pastilles_Fils_Anneau_3`, pas 1,0 mm, face F, en (139,788 ; 82,816)) sont
alignées sous le trou de 2 mm du capot : les fils descendent droit.

## Conducteurs

| Couche | Contenu |
|---|---|
| F.Cu | anneau 5 V (R 17,9 mm, 0,4 mm), dérivations 0,3 mm vers chaque LED et chaque condensateur, arcs de chaîne `DOUT(k) → DIN(k+1)` (R 20,85 mm, 0,2 mm) |
| B.Cu | anneau de masse (relié par un via de masse à chaque LED et à son condensateur, départ à la pastille GND du trou) et piste `LED_D0` (arc de R 20,05 mm de la pastille du trou jusqu'à `DIN` de la LED 0, par un via) |

La sortie de la dernière LED (`DOUT` de D16) reste libre. Les 16 condensateurs sont C1 à C16, les LED D1 à D16, les fils J1.

## Sens de la chaîne et numérotation (à retenir côté firmware)

L'empreinte SK6812-SIDE-A, LED tournées vers l'extérieur, place `DOUT` du côté **trigonométrique** de la LED : la chaîne tourne donc dans le sens
**trigonométrique vu du pilote**, sans croisement ni via. La LED de la chaîne d'indice `k` (référence `D(k+1)`) est à l'angle **281,25° + 22,5° × k**
(D1 à droite du bas, vue du pilote).

La numérotation du firmware et de la maquette 3D est l'inverse (LED `i` à 258,75° − 22,5° × i, sens horaire) :

> **i = 15 − k** : le firmware doit envoyer à l'anneau le pixel `j = 15 − i` pour la LED `i` (par exemple `px[15 - i]` dans `kh_ring.c`).

La maquette 3D (GLB) garde sa numérotation ; seul l'ordre d'envoi change. Le fichier firmware (`IHM/code/components/khepri_proto/`) n'est pas modifié ici.

## Fichiers

| Fichier | Rôle |
|---|---|
| `carte_led_anneau.kicad_pro` | projet (règles de la carte façade : piste 0,15 / isolement 0,125 mm) |
| `carte_led_anneau.kicad_sch` | schéma (16 LED, 16 condensateurs, connecteur de fils, `PWR_FLAG`) |
| `carte_led_anneau.kicad_pcb` | circuit imprimé |
| `lib/anneau.pretty/Fils_Anneau_LED.kicad_mod` | trou et 3 pastilles de fils |
| `lib/sk6812.3dshapes/SK6812-SIDE-A.step` | modèle 3D de la LED |
| `netlist.xml`, `erc.rpt`, `drc_anneau_r20.json` | netlist, rapports ERC et DRC |
| `doc/` | vues : face pilote, dos, rendu 3D |
| `outils/` | scripts de génération |

Les symboles (SK6812SIDE-A, condensateur, connecteur 1×3) et l'empreinte de la LED viennent de la carte façade (`../carte_facade/lib/`).

## Vérifications faites le 9 décembre 2026 (KiCad 9.0.6)

| Contrôle | Résultat |
|---|---|
| DRC (`kicad-cli pcb drc --schematic-parity --all-track-errors`, règles du projet) | **0 violation, 0 non connecté, 0 écart schéma/PCB** |
| ERC | 0 erreur, 2 avertissements `lib_symbol_mismatch` sur les `PWR_FLAG` (sans effet) |
| Épaisseur de carte | 1,0 mm (`(thickness 1)`) |

Non vérifié : fabrication (pas de fichiers Gerber produits), ajustement mécanique des fils entre l'anneau, le trou du capot et la carte façade
(étudié dans SolidWorks sur les pièces, pas sur les fils), revue à la main dans KiCad.

## Régénérer

Les scripts reconstruisent les deux fichiers : **ne pas les relancer une fois des modifications faites à la main** dans KiCad.

```
python outils/genere_anneau_sch.py                       # schéma, projet, tables de bibliothèques, empreinte des fils
python outils/genere_anneau_pcb.py sortie.kicad_pcb ../carte_facade/lib/facade.pretty lib/anneau.pretty <dossier Capacitor_SMD.pretty>
```

Le second s'exécute avec le Python de KiCad 9 (`pcbnew`). `outils/anneau_geo.py` porte la géométrie commune (rayons, angles, largeurs de pistes).
