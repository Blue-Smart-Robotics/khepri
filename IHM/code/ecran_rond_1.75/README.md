# Écran rond 1,75" — régime moteur (Waveshare ESP32-S3-Touch-AMOLED-1.75)

Écran rond 466×466 (CO5300, tactile CST9217, IMU QMI8658, extenseur TCA9554, AXP2101). Rôle :
**commande et effet** — la jauge de régime, la consigne, les alertes. **Aucune information de batterie ni de solaire
sur cet écran** (ni état de charge, ni production, ni durée de palier) : tout cela est sur l'écran rectangulaire voisin
([`../ecran_energie_1.64`](../ecran_energie_1.64)).

![Aperçus](../docs/apercus/rond/planche.png)

## Deux modes : VOL et MAINT (interrupteur ARRÊT / SOL / VOL de la façade)

Le maître lit les deux interrupteurs (PCA9555) et envoie les contacts dans la trame `0x682` ; l'écran en déduit le mode
(`kh_panel.c`, même code que le maître et l'écran énergie).

| | VOL (interrupteur du bas en haut) | MAINT (interrupteur du bas sur SOL, au sol) |
|---|---|---|
| Fond | noir | **bleu** et mot « MAINT » |
| Tactile | **aucun** (le bouton ou un appui change de page) | oui |
| Page SYSTÈME, réglages, Wi-Fi, mises à jour | **n'existent pas** | disponibles |
| Bouton moteur | consigne de régime | **verrouillé** (consigne tenue à zéro) |
| Anneau de LED | alarmes et puissance maximale seulement | **éteint** (sauf alarmes) |

Au repos : VOL. MAINT n'existe que sur une trame fraîche (< 3,5 s) aux contacts cohérents ; deux contacts
ouverts ou fermés ensemble donnent VOL, coupure générale tenue pour active et « DÉFAUT INVERSEUR » en ambre.
« COUPURE GÉNÉRALE » (interrupteur du haut, sous capot rouge : propulsion, BMS et MPPT) s'affiche en ambre.

**Anneau de LED** (dessiné par le STM32, voir `docs/apercus/anneau.png`) : il ne sert qu'à deux choses, le reste est
sur les écrans. **Alarmes**, sur 360° : balayage rouge rapide à deux têtes pour l'incendie, balayage rouge plus lent à
une tête pour l'alarme vibratoire. **Voyant moteur** (celui de la CS-22, annexe I, § 3, remplace la LED moteur qui n'existe plus) : **une seule LED**, en haut de
l'anneau, **verte dès que le moteur tourne** (1 % de la pleine puissance) et **rouge à 99 %** de la pleine puissance (limite
atteinte) ; éteinte à la coupure générale. Ni arc de puissance, ni point de consigne, ni bleu en MAINT, ni ambre de
mise en garde sur l'anneau.

**Ambre = mise en garde** (*Caution* : batterie sous 15 %, autonomie sous 30 min, liaison perdue,
vibration à surveiller, inverseur douteux). Les deux premières ne sont plus expliquées sur l'écran rond : l'anneau
passe à l'ambre et le détail se lit sur l'écran énergie. **Rouge = danger immédiat**
(*Warning* : alarme vibratoire, incendie).

**Puissance : jamais plus de 100 %** (demande de D. Colin, charge mentale). 100 % = pleine puissance (6 kW,
`KHEPRI_THRUST_MAX_W`) ; **vert jusqu'à 3,5 kW** (`KHEPRI_THRUST_REF_W`, ≈ 58 %), **ambre avec la mention
« OVERRIDE »** au-delà. C'est la même puissance qu'avant, présentée autrement : ce n'est pas une mise en garde,
aucun niveau d'alerte.

**Incendie et procédure thermique** (chaîne indépendante du BMS, `kh_fire.c` et `kh_thermal.c`, exécutées par le maître) :
plein écran, sans consigne à lire. **« INCENDIE »**, la source (BATTERIE, MOTEURS, CONTRÔLEUR ou DÉTECTEUR) et **sa température
en rouge** ; la puissance revient à 0 toute seule (le bouton est verrouillé) ; puis, au fil de la procédure,
« BATTERIE DÉCONNECTÉE », « SOLAIRE DÉCONNECTÉ » et **« LAND »**. Quand la température redescend sous le seuil, tout passe à
l'**ambre** : « COOLING » ; si elle continue à monter après la coupure : **« THERMAL RUNAWAY »**. Le cadre clignote tant que
l'alarme sonne. Couper le son (toucher en MAINT, poussée ou PWR, diode, commande `6`) marche toujours mais n'est plus écrit à
l'écran. L'incendie maîtrisé, « INCENDIE MÉMORISÉ » (profil LATCH) reste affiché jusqu'à la remise à zéro, **en MAINT seulement**
(bouton de la page SYSTÈME, commande `7`). Simulation sur la carte d'essai : trois appuis rapides sur PWR = batterie à 70 °C
pendant 12 s (toute la procédure puis COOLING) ; trois appuis de plus pendant la procédure = emballement. Seuils provisoires :
voir la fiche d'interface.
Détail des échanges avec les cartes : [`../docs/INTERFACE_facade_materiel_logiciel.md`](../docs/INTERFACE_facade_materiel_logiciel.md).

## Pages

| Page | Contenu |
|---|---|
| Principale | Une seule jauge sur le pourtour, sens horaire : 0 % à 20° après le bas, 100 % à 45° avant le bas (100 % = pleine puissance, 6 kW électriques M0 + M1, `KHEPRI_THRUST_MAX_W`, jamais dépassé). **Verte jusqu'à 3,5 kW** (`KHEPRI_THRUST_REF_W`), **ambre au-delà** : la zone ambre se devine, très atténuée, avant d'y entrer ; dedans, la fin de l'arc, le nombre passent à l'ambre et « OVERRIDE » s'écrit au-dessus. Au centre, le pourcentage seul. Pastille blanche = consigne de régime (« consigne NN % » s'affiche 2 s pendant le réglage, en ambre dans la zone OVERRIDE). Les chaussettes n'apparaissent qu'en cas de vibration anormale |
| VIBRATIONS | RMS vectoriel par chaussette, repères 3 000 / 6 000 mg, amplitudes 1P M0 · M1 |
| SYSTÈME (MAINT) | Liaison radio, heure GPS, état et défauts des chaussettes ; LIER/DÉLIER, REPÈRE, SIMU, luminosité ; en bas : écran énergie et mises à jour |
| Alerte | Plein écran rouge sur trame ALARME niveau 2 ; acquittée au toucher (MAINT), par une poussée ou au bouton PWR, puis 30 s de silence pour cette chaussette |
| Incendie | Plein écran rouge, prioritaire sur tout ; acquittement = son coupé (voir ci-dessus) |

Une donnée plus vieille que 3 s s'affiche `---`. Principe : on ne dit rien quand tout va bien. Le bandeau du haut
reste vide si la liaison est bonne et n'indique que LIAISON PERDUE, NON APPAIRÉ ou SIMULATION.

## Entrées

- **Tactile** : glisser entre les pages, boutons de la page SYSTÈME.
- **Bouton PWR** (TCA9554 P4) : acquitte l'alerte, sinon revient à MOTEURS. Un appui long reste
  géré par l'AXP2101 (extinction).
- **Gestes à l'accéléromètre QMI8658** (`main/knob.c`, 100 Hz), en attendant le bouton haptique
  (moteur BLDC). Repère, écran face à soi : Z sort de l'écran vers le pilote, X vers le haut, Y vers
  la droite.
  - **petit coup vers l'arrière** (l'écran part vers −Z) → page suivante, ou acquittement de
    l'alerte affichée ; simule l'appui du futur bouton. Seuil 120 mg, 0,6 s de temps mort ;
  - **rouler l'écran vers la droite / la gauche** (rotation dans son plan, autour de Z) → la consigne
    de régime monte / descend, de 0 à 100 %. Zone morte 3°, vitesse croissante jusqu'à 40 %/s à 13° ;
    revenir droit garde la consigne. Actif seulement sur la page principale, hors alerte.
  La consigne pilote la simulation et part vers le maître (commande `KHN_CMD_THROTTLE`, ‰ de la pleine puissance 0-1000,
  10 Hz au plus). L'écran doit être tenu à peu près debout pour lire le roulis. En vol, les
  accélérations de l'avion perturbent ces gestes : c'est une solution d'atelier.

## Fluidité

- Une seule tâche touche LVGL (cœur 1, priorité 5) ; elle revient au moins toutes les 10 ms.
- La consigne de régime va directement de la tâche des gestes à l'affichage, à chaque tour de
  boucle : le repère suit le roulis sans attendre les données.
- Les données sont rafraîchies à 20 Hz, et l'écran n'est mis à jour qu'à l'arrivée d'un nouvel
  instantané (ou toutes les 250 ms pour faire vieillir l'affichage). Seule la page visible est
  recalculée, et un widget n'est touché que si sa valeur change.
- Le petit coup vers l'arrière change de page sans animation (une seule image à dessiner) ;
  l'alerte clignote en deux états au lieu d'un fondu redessiné à chaque image.
- Le journal série donne toutes les 10 s : images/s, temps de rendu moyen et maximal.

## Écran énergie voisin

L'écran rond se lie tout seul, au démarrage, à l'écran énergie posé à côté, et lui relaie la
télémétrie (celle du maître, ou sa simulation). Il ne va plus sur le Wi-Fi : c'est l'écran
énergie qui lui apporte ses mises à jour, par ESP-NOW. Il ne les accepte que moteurs arrêtés et
sans alerte, affiche alors « MISE À JOUR · NN % » en plein écran, puis redémarre. Le bas de la
page SYSTÈME indique l'écran énergie (version, Wi-Fi) et l'état des mises à jour.

## Réglages

`idf.py menuconfig` → « KHEPRI - ecran rond 1.75 » : simulation au démarrage, seuil de poussée,
zone morte / plage / vitesse et sens du roulis, **carte d'essai** (`KHEPRI_MODE_BENCH`, par défaut oui : MAINT
tant que l'inverseur n'a jamais parlé, pour régler sur table ; **à désactiver dans l'instrument**), force des
crans du bouton (`KHEPRI_KNOB_STRENGTH`, 160/255 à régler sur le vrai bouton). Les réglages communs aux deux écrans (canal
ESP-NOW, puissance de référence, batterie, solaire, palier, nœuds CANSimple, OTA) sont dans
« KHEPRI - commun aux ecrans ».

## Carte BSR (écran rond propre à KHEPRI)

`idf.py menuconfig` → « KHEPRI - ecran rond 1.75 » → *Carte* = **Carte ecran rond KHEPRI (BSR)**
pour la carte de [`hardware/BSR flight power module/ecran_rond_1.75`](../../../hardware/BSR%20flight%20power%20module/ecran_rond_1.75).
Différences gérées par ce choix :

- pas d'AXP2101 : le « bouton PWR » devient le bouton **BOOT** (GPIO0) ;
- pas de QMI8658 : aucun geste, la consigne de régime vient du bouton moteur par la façade ;
- **UART1** vers la carte façade (STM32) sur GPIO17 (TX) / GPIO18 (RX), 921 600 bauds par défaut
  (`KHEPRI_FACADE_UART_BAUD`, cadrage `kh_wire.h`) : télémétrie du maître, trames `0x682` (interrupteurs, incendie)
  et `0x690` (bouton) en entrée ; trames `0x691` (profil des crans), `0x692` (anneau de LED : alarmes et voyant moteur) et `0x6F0`
  (commandes) en sortie. Ce qu'il reçoit est relayé à l'écran énergie en ESP-NOW.

## Compiler

```
idf.py build                       # dans ce dossier, ESP-IDF 5.5
idf.py -p COMx flash monitor
```

## Non vérifié sur matériel

Points à contrôler au premier essai : sens et signes de l'accéléromètre (`KHEPRI_ROLL_INVERT`,
`KHEPRI_PUSH_INVERT`), lecture du bouton PWR par le TCA9554.
