# Reprendre l'instrument de vol KHEPRI

État au 28 décembre 2026, révision **r28**. Cette page suffit pour repartir sans l'historique des conversations. L'instrument n'a jamais été fabriqué ni mis sous tension : tout ce qui suit est vérifié par calcul seulement.

## Où est quoi

| Sujet | Endroit |
|---|---|
| Les 6 cartes (KiCad 9) | `carte_facade/`, `carte_controle/` (`e_dolly`), `carte_pmp/`, `bsr_drive_instrument/`, `ecran_rond_1.75/`, `carte_led_anneau/` ; empreintes et modèles communs dans `bibliotheque_khepri/` |
| Fichiers à commander | [`fabrication/`](fabrication/README.md) : gerbers, tôlerie, usinage, impression, câbles, notice |
| Animation d'assemblage et 3D | [`fabrication/maquette/`](fabrication/maquette/LISEZMOI.md) |
| Scripts | [`fabrication/outils/`](fabrication/outils/LISEZMOI.md) |
| Espace de travail complet | `fabrication/outils/atelier/atelier_r28.tar.xz` |
| Anciennes macros SolidWorks et scripts KiCad (avant r21) | `fabrication/outils/atelier/anciens_scripts_solidworks_kicad.zip`, pour mémoire |
| Code des écrans | [`../../IHM/`](../../IHM/) |

**Attention aux doubles** : les dépôts séparés `khepri-carte-facade`, `khepri-carte-controle`, `khepri-carte-pmp`, `khepri-bsr-drive` et `khepri-ecran-rond-1.75` ont été synchronisés en r26 le 25 décembre au soir. `khepri-bsr-drive`, que suit BoardRepo, est en r28 depuis le 28 décembre. La carte de contrôle a changé en r27, la carte façade en r28 : à resynchroniser. La référence est **ici**.

## Décisions prises, à ne pas défaire

- Coupure sous un **petit cache rouge imprimé** (17 × 18 mm), charnière **en haut** : il bascule au-dessus du tableau de bord, seul l'interrupteur est dans le rond. Fermé = MARCHE, ouvert = coupure possible. Levier **simple, sans verrou à tirer** (décision d'Antoine : rien ne doit gêner une coupure d'urgence). La garde MS25224-1 de r27 (trop grosse) et la CSG d'APEM (canon de 12 mm aussi) sont abandonnées.
- Ventilateur : **80 × 25 mm, 24 V, 4 fils, fiche XH** (GDSTIME). J25 de la carte de contrôle : 1 noir, 2 rouge +24 V, 3 jaune, 4 bleu (1 et 2 échangés en r27).
- Le levier sous le cache rouge envoie une trame CAN. La coupure physique (contacteur) sera ailleurs dans le planeur.
- Bornes de phase de la BSR Drive en M5, 70 A.
- BSR Drive **r28** : 6 couches, chez PCBWay. Ne pas revenir à la r27, qui ne peut être ni montée ni démarrée ([pourquoi](fabrication/circuits/bsr_drive_instrument/LISEZMOI.md)). Pâte thermique sous les transistors, précharge du planeur pour 1 200 µF.
- Tableau de bord : un simple trou de Ø 80 et 4 trous Ø 4,3. Le bouton se clipse en dernier, par l'avant.
- La carte microSD sort par une encoche de la bague, à un seul angle (trait en haut), au sol. La pile CR1220 n'est plus accessible une fois l'écran collé.
- Chaque faisceau est une pièce unique ; un seul haut-parleur du commerce.
- La tôle du bas est une seule feuille, joues de l'encoche comprises.
- La BSR Drive de base (`bsr-drive/`, sous-module, v3.8.1) sert de référence et ne se modifie pas ici.
- Les scripts de `retouches_r21/` et des dossiers `outils*/` des cartes sont déjà appliqués : ne pas les relancer.

## Ce qui reste à faire

1. La liste « À régler avant de commander » de [`fabrication/README.md`](fabrication/README.md), en commençant par mesurer une vraie prise SurLok de phase et une de bus.
2. Acheter le C&K **7101SYCBE** et mesurer ses broches (pas de 4,70 mm repris de mémoire de la fiche, trous de 1,5 mm) avant de lancer la carte façade. **SW101 est à reprendre aussi** : sa référence « 7211 K12 AV2 » désigne un modèle couché ; choisir la version à broches droites (code C) et refaire son empreinte (aujourd'hui au pas de 3,81).
3. Comparer l'ordre des couleurs du ventilateur reçu aux lettres N, R, J, B de la carte (J25) avant de le brancher.
4. Logiciel : remettre le levier sur MARCHE réautorise la propulsion ; exiger un passage du bouton par zéro. À faire relire par Dominique Colin.
5. Faire relire le dossier par une personne qualifiée.
6. Faire plier une première tôle du bas et l'essayer avec une prise : 0,4 mm de jeu à l'avant.
7. Dessiner la patte de l'appui arrière (1,7 kg, 235 mm derrière le tableau).
8. Côté planeur : fusible principal, précharge (1 200 µF : 22 à 47 Ω, 0,3 s au moins) et coupure câblée en dur ([étape 14 de la notice](fabrication/montage/NOTICE_DE_MONTAGE.md)).
9. Logiciel : `PMP_CHG_EN` (IO12) haut = charge permise, bas par défaut ; chien de garde de la BSR Drive ; courant limité à 50 A efficaces aux premiers essais.

## Remettre l'atelier en route

Les chemins sont écrits en dur : tout doit être sous `/home/claude`, avec ce dépôt cloné dans `/home/claude/khepri`.

```bash
mkdir -p /home/claude/work
tar -xJf "fabrication/outils/atelier/atelier_r28.tar.xz" -C /home/claude/work
```

Il faut Linux, KiCad 9, un compilateur C++ et Python 3 avec `cadquery-ocp` 8.0.1.2.0 (les scripts échouent avec la 7.9), `vtk`, `shapely`, `ezdxf` et `gerbonara`. `atelier_bin/kc` et `atelier_bin/kpy` lançaient KiCad 9 depuis `/opt/kc9` : avec un KiCad 9 installé normalement, les remplacer par un appel direct. L'archive ne contient pas les fichiers recalculables (STEP des cartes, maillages, images) : lancer d'abord `step/export.sh` puis `step/maj.sh`. Les fichiers de `fab/sortie/` et `fab/circuits/` sont ceux de `fabrication/`. L'ancien assemblage SolidWorks r16 a été retiré le 29 décembre 2026 ; il reste dans l'historique du dépôt, au commit `4b8c5c5` (`hardware/models 3d/instrument/r16/`).

Après une modification de pièce : `cad3/pieces.py`, `cad3/ajouts.py`, puis `final/refaire.sh` (interférences et montage), `final/docs3d.sh` (notice et STEP) et `fab/maj_depot.py` (copie dans ce dépôt).
