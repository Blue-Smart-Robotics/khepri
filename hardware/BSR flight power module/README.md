# BSR Flight Power Module

Instrument de vol de KHEPRI : un module de 80 mm de diamètre qui réunit la
commande moteur, le bus CAN et l'interface pilote dans un seul boîtier à
dissipateur.

> **À fabriquer : [`fabrication/`](fabrication/README.md)** (r28, 28 décembre 2026 ; carte de contrôle r29, 30 décembre). Gerbers, nomenclatures, plans de tôlerie et d'usinage, pièces à imprimer, faisceaux et notice de montage. Prototype jamais monté : à faire relire par une personne qualifiée avant de commander.

> **Voir le montage** : [vidéo](fabrication/maquette/Assemblage.mp4) ou [page 3D interactive](fabrication/maquette/LISEZMOI.md). **Reprendre le travail** : [`REPRISE.md`](REPRISE.md).

## Architecture

- **Façade** — smart knob et écran rond Waveshare ESP32-S3-Touch-AMOLED 1,75".
  Le code des écrans pilote vit dans [`../../IHM/`](../../IHM/) à la racine de
  ce dépôt, et se met à jour en OTA depuis là.
- **`carte_facade/`** — carte 80 × 80 mm derrière la façade : smart knob
  (STM32G431, TMC6300, MT6701, jauges HX711) et écran AMOLED
  1,64" (ESP32-S3) sur un seul PCB 4 couches. Relie en étoile la carte de
  contrôle (J101) et l'écran rond 1,75" (J102).
- **`ecran_rond_1.75/`** — carte de l'écran rond, sous le bouton.
- **`carte_led_anneau/`** — anneau de 16 LED autour du bouton.
- **`bsr-drive/`** — contrôleur moteur BSR Drive v3.8.1, la carte de base, en sous-module vers le
  dépôt [Blue-Smart-Robotics/mod-drive](https://github.com/Blue-Smart-Robotics/mod-drive).
  Y vivent le firmware (fork ODrive), les GUI et la conception de la carte
  (`hardware/bsr-drive-v3.8.1/`).
- **`bsr_drive_instrument/`** — variante de la BSR Drive pour l'instrument, révision **r28** (KiCad 9, avec son schéma). C'est ici qu'on la modifie ; le sous-module `bsr-drive/` reste la
  référence et n'est pas touché. Boucle KiCad → STEP → SolidWorks décrite dans son README.
- **`carte_controle/`** — le cerveau de l'instrument, révision **r29** (KiCad 9) : entrée de la
  batterie, 24 V, 5 V et 3,3 V, cellules de secours, 24 V des chaussettes, ESP32-WROOM-32UE,
  capteurs de pression, centrale inertielle, CAN et USB. Broches, adresses et connecteurs dans
  [son README](carte_controle/README.md).
- **`carte_pmp/`** — carte de charge USB-C EPR 240 W (PMP41115), dérivée du dépôt `batterie`, posée
  au-dessus de la carte de contrôle, sur 2 entretoises et sur les barrettes du bus DC. Charge à 50,5 V,
  liaison I²C avec la carte de contrôle par JST PH 6.
- **Alimentation de secours** — 2 cellules LiPo plates 404050, pour continuer à afficher les erreurs et à
  journaliser si la batterie du planeur défaille.
- **Ventilation pilotée** et surveillance des températures.

## Rattachement aux autres dépôts

`bsr-drive/` est un **sous-module** : il pointe vers un commit du dépôt
mod-drive, qui reste la seule source de vérité. Une mise à jour là-bas se
récupère ici par un `git submodule update --remote`.

`carte_controle/` venait à l'origine de la carte de l'E-dolly. Depuis la r29, c'est une carte
indépendante, avec son propre schéma et sa propre bibliothèque : rien n'est à reporter de l'une à
l'autre.

## Sous-modules

Un clonage simple laisse les sous-modules vides. Pour récupérer leur contenu :

```
git clone --recurse-submodules https://github.com/bluesmart-robotics/khepri
```

ou, si le dépôt est déjà cloné :

```
git submodule update --init --recursive
```
