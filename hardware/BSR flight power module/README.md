# BSR Flight Power Module

Instrument de vol de KHEPRI : un module de 80 mm de diamètre qui réunit la
commande moteur, le bus CAN et l'interface pilote dans un seul boîtier à
dissipateur.

> **À fabriquer : [`fabrication/`](fabrication/README.md)** (r27, 25 décembre 2026 ; BSR Drive en r28, 28 décembre). Gerbers, nomenclatures, plans de tôlerie et d'usinage, pièces à imprimer, faisceaux et notice de montage. Prototype jamais monté : à faire relire par une personne qualifiée avant de commander.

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
- **`bsr-drive/`** — contrôleur moteur BSR Drive v3.7, en sous-module vers le
  dépôt [bluesmart-robotics/Bsr-drive](https://github.com/bluesmart-robotics/Bsr-drive).
  Y vivent le firmware (fork ODrive), les GUI et la conception de la carte
  (`hardware/bsr-drive-v3.7/`).
- **`bsr_drive_instrument/`** — variante KiCad de la BSR Drive pour l'instrument (importée du routage
  Altium du 3 novembre 2026, redessinée en r28 avec son schéma). C'est ici qu'on la modifie ; le sous-module `bsr-drive/` reste la
  référence et n'est pas touché. Boucle KiCad → STEP → SolidWorks décrite dans son README.
- **`carte_controle/`** — carte qui pilote le bus CAN entre la commande moteur
  et la façade : ESP32-WROOM-32UE, transceiver CAN SN65HVD230, centrale
  inertielle ICM-42688-P, multiplexeur I²C TCA9548A, deux abaisseurs MP2565 et
  TPS54560. Projet KiCad 9 avec sa nomenclature, ses gerbers et sa
  bibliothèque.
- **`carte_pmp/`** — carte de charge USB-C EPR 240 W (PMP41115), dérivée du dépôt `batterie`, posée
  au-dessus de la carte de contrôle, sur 2 entretoises et sur les barrettes du bus DC. Charge à 50,5 V,
  liaison I²C avec la carte de contrôle par JST PH 6.
- **Alimentation de secours** — 2 cellules LiPo plates 404050, pour continuer à afficher les erreurs et à
  journaliser si la batterie du planeur défaille.
- **Ventilation pilotée** et surveillance des températures.

## Deux modes de rattachement, à connaître

`bsr-drive/` est un **sous-module** : il pointe vers un commit du dépôt
Bsr-drive, qui reste la seule source de vérité. Une mise à jour là-bas se
récupère ici par un `git submodule update --remote`.

`carte_controle/` est une **copie**, prise du dépôt E-dolly (`hardware/pcb_controle/`)
au commit `20ab2e3`. E-dolly étant privé et ce dépôt public, un sous-module
n'était pas possible. Depuis novembre 2026, les deux copies ont **volontairement
divergé** : la version KHEPRI a perdu l'E-stop, les contacteurs et les entrées
de puissance, et gagné le bloc capteurs de pression (détails dans
[`carte_controle/README.md`](carte_controle/README.md)). Ne pas reporter ces
changements dans E-dolly, qui a besoin de son E-stop.

## Sous-modules

Un clonage simple laisse les sous-modules vides. Pour récupérer leur contenu :

```
git clone --recurse-submodules https://github.com/bluesmart-robotics/khepri
```

ou, si le dépôt est déjà cloné :

```
git submodule update --init --recursive
```
