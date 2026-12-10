# Écran énergie 1,64" — batterie, solaire, bilan (Waveshare ESP32-S3-Touch-AMOLED-1.64)

Écran rectangulaire 280×456 en portrait (CO5300 piloté comme un SH8601, tactile FT3168), posé à
côté de l'écran rond. Il montre l'énergie **en permanence, sans changer de page en vol** ; le rond
garde le régime moteur. Il est passif : aucune commande moteur ne part d'ici, et il ne peut ni couper
le son de l'alarme incendie ni la remettre à zéro (écran rond ou diode rouge).

Il se lie tout seul au rond au démarrage et affiche la télémétrie que celui-ci lui relaie. C'est
**le seul écran connecté au Wi-Fi** : il se met à jour, et met à jour le rond par ESP-NOW (voir le
README du dossier parent).

![Aperçus](../docs/apercus/energie/planche.png)

## Deux modes : VOL et MAINT

Le mode vient de l'interrupteur ARRÊT / SOL / VOL de la façade, lu par le maître et reçu dans la trame
`0x682` (relayée par l'écran rond), exactement comme sur l'écran rond :

| | VOL (interrupteur en haut) | MAINT (interrupteur sur SOL) |
|---|---|---|
| Fond | noir | **bleu** et mot « MAINT » en bas à gauche |
| Tactile | **aucun** | oui |
| Pages | ÉNERGIE seule | ÉNERGIE, DÉTAILS, RÉGLAGES |
| Wi-Fi, mises à jour | **coupés** (la liaison avec le rond reste) | disponibles |

Au repos, sans trame fraîche ou avec des contacts incohérents : VOL. Coupure générale (interrupteur du haut,
sous capot rouge) : « COUPURE GÉNÉRALE » en ambre ; interrupteur douteux : « DÉFAUT INVERSEUR » en ambre.
**Incendie et procédure thermique** : plein écran, prioritaire sur tout, sans consigne à lire : « INCENDIE », la source et
**sa température en rouge**, puis « BATTERIE DÉCONNECTÉE », « SOLAIRE DÉCONNECTÉ », « LAND » au fil de la procédure que le maître
déroule (puissance ramenée à 0 d'office) ; en **ambre** « COOLING » quand la température redescend ; « THERMAL RUNAWAY » si elle
continue à monter. Mêmes textes et mêmes règles que l'écran rond (`kh_therm_ui`). Une fois l'incendie maîtrisé (profil LATCH),
« INCENDIE MÉMORISÉ » reste affiché jusqu'à la remise à zéro en maintenance. Carte d'essai sans maître : `KHEPRI_MODE_BENCH` (par défaut oui) garde MAINT tant que
l'inverseur n'a jamais parlé ; à désactiver dans l'instrument.

## Page ÉNERGIE (toujours affichée en vol)

- **Au centre, la jauge de batterie** (état de charge) : verte, ambre sous 30 % (jamais rouge : le rouge est réservé au danger immédiat).
  Le pourcentage est dans la jauge, toujours loin du bord de remplissage : **en bas au-dessus de
  50 %** (en noir sur la couleur), **en haut en dessous** (en blanc, ou dans la couleur d'alerte).
- **À gauche, un fin trait jaune : la production solaire.** Vide : rien ; plein : puissance crête
  installée (980 W par défaut, ou la valeur envoyée par le maître).
- **À droite, le bilan de la batterie.** Une flèche part du milieu : **vers le haut quand la
  batterie se charge** (verte), **vers le bas quand elle se vide** (blanche — consommer n'est pas
  une faute). Sa longueur suit la racine carrée du flux, même échelle dans les deux sens, pleine
  longueur à la pleine puissance des moteurs (6 kW) : les petits flux restent visibles. Sous 25 W, pas de flèche : le trait du
  zéro s'épaissit (bilan nul, la motorisation suit le soleil).
- En haut, rien quand tout va bien ; sinon SIMULATION, ÉCRAN ROND PERDU, RECHERCHE ÉCRAN ROND,
  PAS DE DONNÉES (le rond répond mais n'a rien à relayer), COUPURE GÉNÉRALE, DÉFAUT INVERSEUR.
- Couleurs : **ambre = mise en garde** (batterie basse, liaison perdue, coupure générale…), **rouge = danger
  immédiat** (incendie, surchauffe). Une batterie basse n'est donc qu'ambre.

Le bilan est mesuré à la batterie (U × I du BMS, trame 0x680) ; sans BMS, il est déduit du
solaire moins les moteurs.

## Glisser le doigt vers la droite (MAINT seulement)

1. **DÉTAILS** : SOC, tension, courant (+ en charge), Wh et Ah restants ; solaire total, % de la
   crête, par aile ; bilan en W ; puissance des moteurs, en % de la pleine puissance (jamais plus de 100 % ; **en ambre avec « OVERRIDE »** au-delà de 3,5 kW) ; heures de palier, temps de recharge.
2. **RÉGLAGES** : écran rond (version, signal, canal ; RÉAPPAIRER), simulation locale,
   luminosité, Wi-Fi (liste des réseaux et clavier), mises à jour de cet écran (toucher pour
   vérifier) et du rond, révision de carte.

**Retour automatique à la page ÉNERGIE après 10 s sans toucher l'écran** (60 s dans la fenêtre
Wi-Fi).

## Deux révisions de carte

| Révision | Repérage sur le PCB | Écran (LCD_CS) | Image USB à flasher en 0x0 |
|---|---|---|---|
| V1 | sérigraphie de version **en haut** | GPIO9 | `release/ecran_energie/khepri_ecran_energie_1.64_V1_0x0.bin` |
| V1.1 | sérigraphie de version **à droite**, près des connecteurs | GPIO46 | `release/ecran_energie/khepri_ecran_energie_1.64_V1.1_0x0.bin` |

Une image de la mauvaise révision donne un **écran noir** (rien de cassé : reflasher l'autre).
Ensuite, chaque écran se met à jour tout seul avec l'image de **sa** révision : le manifeste
`release/ecran_energie/version.json` porte un champ par carte (`url_V1`, `url_V1.1`).

## Compiler

```
idf.py -B build_V1.1 -D SDKCONFIG=build_V1.1/sdkconfig -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.V1.1" build
idf.py -B build_V1   -D SDKCONFIG=build_V1/sdkconfig   -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.V1"   build
```

ou, depuis `IHM/code` : `python tools/publier_maj.py energie --compiler` (compile les deux et publie).

## Réglages

`menuconfig` → « KHEPRI - ecran energie 1.64 » : simulation au démarrage, broche CS, révision.
Les réglages communs (canal ESP-NOW, batterie 4 480 Wh, solaire 980 W, palier 2 500 W,
puissance de référence 3,5 kW et pleine puissance 6 kW, OTA) sont dans « KHEPRI - commun aux ecrans » : mêmes valeurs que l'écran rond.

## Simulation locale

Désactivée par défaut : l'écran affiche ce que lui relaie le rond (qui démarre lui-même en SIMU).
Activée dans RÉGLAGES, elle sert à tester cet écran seul : un pilote fictif alterne moteur arrêté,
suivi du soleil, croisière et montée, sur un cycle de 2 minutes.

## Non vérifié sur matériel

Brochage, commandes d'initialisation, décalage de 20 colonnes et lecture du FT3168 sont repris de
`bsr_screen`, qui tourne sur cette carte. À contrôler au premier essai : sens du tactile (glisser),
et la PSRAM (8 Mo octale annoncés par Waveshare pour l'ESP32-S3R8 ; `bsr_screen` ne l'utilisait pas).
