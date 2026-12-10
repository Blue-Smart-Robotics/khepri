# Façade r19 / r20 — interface matérielle ⇄ logiciel

Fiche pour Halil (cartes) et Antoine : ce que chaque carte doit lire, envoyer ou piloter pour que les
deux écrans, l'anneau de LED, le bouton moteur et les deux interrupteurs de l'instrument fonctionnent avec le
code de ce dépôt. Tout ce qui est décrit ici est **codé et testé sur PC** (tests, aperçus, passerelle de
simulation) ; **rien n'a encore tourné sur une vraie carte**.

Sources de référence : `components/khepri_proto/include/` — `kp_frames.h` (trames), `kh_panel.h`
(interrupteurs, mode), `kh_fire.h` (incendie), `kh_ring.h` (anneau et voyants de puissance), `kh_haptic.h` (crans), `kh_wire.h`
(liaison série), `kh_facade.h` (niveaux d'alerte).

## 1. Qui parle à qui

```
  carte de contrôle (maître)  ── CAN ──  BMS EMUS, MPPT, BSR Drive, chaussettes
     │  PCA9555 : interrupteurs
     │  UART (lots KH, 921 600 bauds)
  carte façade (STM32G431)  ── bouton moteur (TMC6300, MT6701, HX711), anneau 16 SK6812 (r20), VEML7700
     ├── USART1 ──► écran rond 1,75"   (ESP32-S3, GPIO17 TX / GPIO18 RX)
     └── USART3 ──► écran 1,64"        (énergie ; seul sur le Wi-Fi ; lecteur UART à écrire, voir ci-dessous)
```

- Le contenu des liaisons est **celui d'ESP-NOW** : un lot « KH » de trames CAN (id 11 bits, dlc, 8 octets).
  L'écran rond accepte les deux transports (UART sur la carte BSR, ESP-NOW sinon). **L'écran énergie n'a pas
  encore de lecteur UART** : en attendant que les broches de son USART3 soient fixées, l'écran rond lui
  relaie en ESP-NOW tout ce qu'il reçoit de l'UART (dont `0x682`). ESP-NOW reste de toute façon utilisé pour
  la mise à jour de l'écran rond (poussée par l'écran énergie, seul connecté au Wi-Fi).
- Cadrage série (`kh_wire.c`) : `0xA5 0x5A | len | lot khn | CRC-16/CCITT-FALSE`, 8N1, 921 600 bauds.
  Le décodeur se resynchronise seul ; il existe en C pur, réutilisable tel quel sur le STM32 et le maître.

## 2. Trames de la façade

| Id | Sens | Cadence | Contenu |
|---|---|---|---|
| `0x682` PANEL | maître → écrans | à chaque changement, **au moins 1 Hz** | `kp_panel_t` : contacts bruts des interrupteurs, état de l'incendie, USB, drapeaux, n° de séquence |
| `0x690` KNOB | STM32 → écrans | 50 Hz | position du bouton en ‰ de la **pleine puissance** (0 à 1000), force, appui, défaut, butée |
| `0x691` KNOB_CFG | écran rond → STM32 | à chaque changement et 2 Hz | profil des crans : positions « soleil » et « palier », **fin de la zone verte** (`limit_pm`), crans fins, force |
| `0x692` RING | écran rond → STM32 | 10 Hz | ce que l'anneau doit montrer : les alarmes et les deux voyants de puissance, vert et rouge (`kp_ring_t`, champ `mot` dans les 4 bits forts de l'octet 0 ; `value_pm`, `power_pm` et `base` restent dans la trame mais l'anneau ne s'en sert plus) |
| `0x6F0` CMD | écrans → maître (via STM32) | à la demande | mot de 32 bits : code dans les 4 bits forts |

Codes de commande : `1` acquittement alarme vibratoire, `2` REPÈRE, `3` enregistrement, `4` battement de
cœur 1 Hz, `5` consigne de régime en ‰ de la pleine puissance (essais seulement), `6` **couper le son de l'incendie**, `7`
**remise à zéro après incendie**.

### Échelle de puissance : 100 % = pleine puissance, vert jusqu'à 3,5 kW

Demande de D. Colin (charge mentale) : ne pas afficher « 100 % → 180 % », mais **ne jamais dépasser 100 %** et
signaler par la couleur qu'on utilise plus que la puissance de référence. Techniquement c'est la même
puissance ; seule la présentation change.

| | Valeur | Réglage |
|---|---|---|
| **100 %** | pleine puissance, les deux moteurs au maximum : **6 kW** (≈ 2 × 2950 W) | `KHEPRI_THRUST_MAX_W` |
| **Zone verte** | de 0 à la puissance de référence : **3,5 kW** (2 × 1750 W), soit **≈ 58 %** (`limit_pm` = 583 ‰) | `KHEPRI_THRUST_REF_W` |
| **Zone ambre « OVERRIDE »** | de 3,5 kW à 6 kW, soit de ≈ 58 % à 100 % | |

- Tout le monde parle la même échelle : jauge ronde, bouton, voyants de puissance et trames `0x690`, `0x691`,
  `0x692`, `0x6F0` sont en **‰ de la pleine puissance, 0 à 1000**. `kh_pscale_init(ref_w, max_w)` en C pur
  donne `limit_pm`, `kh_pscale_pm(w)` convertit des watts (borné à 1000 : **jamais plus de 100 %**).
- `limit_pm` voyage dans `0x691` (octets 6-7) : le STM32 en tire le cran dur du bouton (l'anneau n'a plus de
  frontière vert / ambre : voir § 5). Sans `0x691`, le STM32 prend
  `KH_POWER_REF_W_DEFAULT / KH_POWER_MAX_W_DEFAULT` = 583 ‰. `limit_pm` absent, nul ou ≥ 1000 = pas de zone
  OVERRIDE (tout reste vert).
- **OVERRIDE n'est pas une mise en garde** : aucun niveau d'alerte, aucune pulsation, pas de bandeau. L'écran
  rond écrit « OVERRIDE » en ambre au-dessus du nombre dès que la puissance réelle dépasse 3,5 kW (retenue de
  1 %) ; le nombre et la fin de l'arc passent à l'ambre ; la consigne du bouton passe aussi à l'ambre quand
  on y entre. L'écran énergie écrit « OVERRIDE 4 807 W · 80 % » en ambre dans DÉTAILS. Le passage au rouge
  reste réservé au voyant « limite atteinte » (LED rouge du haut de l'anneau, ≥ 99 % de la pleine puissance, voir § 5).
- Changement de trame : `0x691` perd l'octet `flags` (toujours 0) et fait tenir `profile` (4 bits) et le pas
  des crans fins (4 bits, en %) dans l'octet 0 ; l'octet 1 est la force, les octets 2-3 « soleil », 4-5
  « palier », 6-7 `limit_pm`. Le STM32 n'existe pas encore : aucune carte n'est à reflasher pour cela.
- Côté maître : `KHN_CMD_THROTTLE` (code 5) et la consigne du bouton sont désormais en ‰ de la **pleine**
  puissance, plus de la puissance de référence. Un maître qui lirait encore 1000 ‰ = 3,5 kW enverrait 6 kW
  à 100 % : à aligner avant les essais.

**La consigne de régime ne passe pas par les écrans** : le STM32 envoie la position du bouton au maître
(par l'UART, vers le CAN), et reçoit les écrans en parallèle. Un écran planté ne doit pas pouvoir
bloquer ni fausser la consigne.

## 3. Interrupteurs (lus par le maître, PCA9555)

Deux interrupteurs verrouillés en façade, quatre contacts lus et envoyés bruts dans `kp_panel_t.sw` :

- **interrupteur du bas** (C&K 7211, trois positions) : **ARRÊT** en bas, **SOL** au milieu, **VOL** en haut ;
- **interrupteur du haut**, sous capot rouge : **COUPURE GÉNÉRALE**, il coupe **tout** : propulsion, BMS et
  MPPT. Levier en haut = MARCHE, en bas = COUPURE.

| Bit | Contact | Fermé quand |
|---|---|---|
| 0 `KP_SW_VOL` | interrupteur du bas | VOL |
| 1 `KP_SW_SOL` | interrupteur du bas | SOL (maintenance) |
| 2 `KP_SW_PROP_ON` | interrupteur du haut | levier en haut : MARCHE |
| 3 `KP_SW_PROP_CUT` | interrupteur du haut | levier en bas : COUPURE GÉNÉRALE |

(Les noms `PROP_*` et `prop_cut` datent de la première version, où l'interrupteur du haut ne coupait que la
propulsion ; les contacts et le câblage n'ont pas changé.)

La position ARRÊT coupe l'alimentation : le logiciel ne la voit jamais, il n'y a donc que VOL et SOL.

À reprendre tel quel sur le maître (`kh_panel.c`, C pur) : `kh_sw_filter` (antirebond 50 ms) puis
`kh_sw_decode`. Règles, déjà appliquées côté écrans :

- **Repos = VOL.** MAINT n'existe que si une trame `0x682` **fraîche** (< 3,5 s) la donne avec des contacts
  **cohérents**. Pas de trame, trame périmée ou contacts incohérents → VOL.
- **Deux contacts ouverts ou fermés ensemble** (fil coupé, interrupteur défaillant) = défaut : VOL, coupure
  générale tenue pour active (position sûre), et mise en garde ambre « DÉFAUT INVERSEUR » au bout de 1 s (le
  levier traverse un cran sans contact en passant d'une position à l'autre).
- **VOL** : fond noir, aucun tactile, pas de page SYSTÈME / RÉGLAGES, pas de Wi-Fi, pas de mise à jour.
- **MAINT** (interrupteur du bas sur SOL) : fond bleu, mot « MAINT », tactile et options (l'anneau reste éteint). Le
  bouton moteur est **verrouillé** (le STM32 tient la consigne à zéro).
- **COUPURE GÉNÉRALE** (interrupteur du haut en bas) : « COUPURE GÉNÉRALE » en ambre sur les deux écrans,
  anneau éteint. Ce n'est pas une panne : un choix du pilote, donc pas de rouge.

À faire côté maître (hors des écrans) : **inhiber la propulsion en SOL**, couper propulsion, BMS et MPPT sur
`PROP_CUT`, puis renseigner `KP_PF_PROP_CUT_SENT` quand la coupure a bien atteint le BMS et les MPPT.
**Reprise après une coupure ou un retour de SOL en VOL : ne pas relancer les moteurs sur une consigne non
nulle du bouton** (exiger un passage par zéro). Rien n'est codé pour cela dans les écrans.

## 4. Incendie (alarme indépendante du BMS)

**N'existe encore sur aucune carte : à ajouter** — détecteur d'incendie, diode rouge **poussoir** en partie
haute de l'instrument, buzzer. La logique est prête (`kh_fire.c`, machine à états sans matériel) :

| État `KP_FIRE_*` | Diode | Son | Sortie vers |
|---|---|---|---|
| `CLEAR` | éteinte | non | — |
| `ALARM` | fixe (profil LATCH) ou clignotante (PLAIN) | oui | appui sur la diode → `ACK` |
| `ACK` | idem | **coupé** | incendie maîtrisé = détecteur muet 10 s |
| `LATCHED` (LATCH seulement) | clignotement lent, sans son | non | remise à zéro volontaire **en SOL seulement** |

- Deux profils, un seul paramètre : **PLAIN** (tout s'éteint quand c'est fini) ou **LATCH** (la diode
  clignote lentement jusqu'à une remise à zéro en maintenance : un pack qui a brûlé ne se réutilise pas).
  La démonstration utilise LATCH. **À trancher avec Dominique.**
- Qui exécute la machine ? Proposition : **le maître**, avec ses propres sorties pour la diode et le buzzer,
  pour que l'alarme ne dépende ni du STM32 ni des écrans. L'état part dans `0x682` (`fire`) ; les écrans ne
  font que l'afficher en plein écran rouge (« INCENDIE — procédure du manuel de vol »).
- Couper le son : front d'appui de la diode **ou** commande `6` envoyée par l'écran rond (bouton ou appui
  sur le bouton moteur). Remise à zéro : commande `7` de l'écran rond, **refusée hors SOL**.
- L'anneau de LED montre aussi l'incendie (balayage rouge rapide, voir § 5) : c'est un renfort, la diode
  rouge dédiée reste nécessaire (alarme indépendante du STM32 et des écrans).
- Détecteur en défaut : `KP_PF_FIRE_SENSOR_FAULT` dans `kp_panel_t.flags` (non affiché pour l'instant).

## 5. Anneau de LED (r20 : 16 SK6812 autour du bouton, piloté par le STM32)

**L'anneau ne sert qu'à deux choses** (décision d'Antoine, 10 déc.) : les **alarmes**, et les **deux voyants de la
CS-22** (annexe I, § 3), **une seule LED chacun, en haut de l'anneau** : ils **remplacent la LED moteur** (elle
n'existe plus). Le reste (puissance, consigne, mode sol, mises en garde) est sur les écrans ; l'anneau reste éteint. L'écran rond décide, le STM32 dessine.
`kh_ring_render(const kp_ring_t*, t_ms, kh_rgb_t[16])` est une fonction pure, appelée à chaque image (≥ 30 Hz) avec la
dernière trame `0x692` reçue. Par ordre de priorité (`tools/preview/anneau` en donne un aperçu image,
`docs/apercus/anneau.png`) :

| Situation | Anneau |
|---|---|
| **Incendie** (alarme, son coupé ou non) | **balayage rouge rapide** sur 360°, deux têtes opposées, un tour en 0,8 s, fond rouge faible |
| Incendie maîtrisé, mémorisé (profil LATCH) | balayage rouge **lent** sur 360°, une tête, un tour en 3 s : rappel que le système a brûlé |
| **Alarme vibratoire** (niveau 2) | **balayage rouge** sur 360°, une seule tête, un tour en 1,4 s |
| **Puissance des performances annoncées atteinte** (`mot` = `KP_MOT_PERF`) | **une LED verte fixe** en haut de l'anneau (LED 7, à gauche de la verticale) |
| **Limite atteinte, pleine puissance** (`mot` = `KP_MOT_MAX`) | **une LED rouge fixe** en haut (LED 8, à droite de la verticale), **la verte reste allumée** : deux LED côte à côte |
| Tout le reste (puissance normale ou OVERRIDE, consigne, MAINT, mise en garde) | **éteint** |

- Les balayages tournent dans le sens horaire (LED 0, 1, 2…) ; le feu va plus vite que la vibration et a deux
  têtes, pour qu'on les distingue sans lire l'écran. Le rouge n'est utilisé que pour ces trois cas.
- Géométrie : LED 0 à 11,25° du bas de l'écran, sens horaire, pas de 22,5°, le haut de l'écran à 180°, **entre**
  les LED 7 (168,75°) et 8 (191,25°) : aucune LED n'est pile en haut, les deux voyants s'y placent de part et
  d'autre (`KH_RING_LED_PERF` = 7 pour le vert, `KH_RING_LED_MAX` = 8 pour le rouge). Vu du pilote : vert à gauche,
  rouge à droite, dans l'ordre où ils s'allument. **À vérifier sur la carte** (`KH_RING_LED0_DEG` dans `kh_ring.h` ;
  s'il change, changer aussi les deux numéros : le test `test_ring` le vérifie).
- Luminosité : plancher de lisibilité pour le feu (70 %), les deux voyants de puissance (70 %) et la vibration
  (60 %) : on doit les voir de jour comme de nuit. Le champ `bright` reprend le réglage de l'écran. Le **VEML7700** est
  sur la carte façade, mais **aucune trame ne transmet encore la lumière ambiante** aux écrans (à définir).
- Si le STM32 ne reçoit plus `0x692` depuis plus de 2 s : proposition, anneau éteint sauf incendie (le balayage
  rouge doit rester commandable sans l'écran rond : l'état de l'incendie arrive aussi par `0x682`).

### Voyants de puissance (ex-LED moteur) : CS-22, annexe I, § 3

L'annexe I de la CS-22 (motoplaneurs à moteur de maintien en vol, CS 22.1305, § 3) remplace le compte-tours par
deux « simples indications » : **(1)** « par exemple un voyant vert » que le moteur donne **la puissance sur laquelle
reposent les performances annoncées**, **(2)** « par exemple un voyant rouge » que **le régime limite est atteint**
(sauf s'il ne peut pas être dépassé jusqu'à la VNE). Les deux voyants sont donc là, une LED chacun. Le reste de ce
paragraphe (huile, culasse) vise les moteurs thermiques. **Pas des voyants, mais pas encore sur les écrans** : la
condition spéciale électrique SC-22.2014-01 (CS 22.1305, d'après le dossier réglementaire du projet) demande aussi la
**température moteur** et un **compteur de temps** de fonctionnement du moteur ; l'énergie restante est sur l'écran
énergie (CS 22.1553).

L'état est calculé par l'écran rond (`kh_motled_update`, avec hystérésis) et envoyé dans le champ `mot` de `0x692` :

| `mot` | Anneau | Quand |
|---|---|---|
| `KP_MOT_OFF` | éteint | moteurs arrêtés (puissance < 0,5 % à 1 % de la pleine puissance), mesure absente, **coupure générale** |
| `KP_MOT_RUN` | **éteint** (aucune lumière : l'écran suffit) | moteur en marche (puissance ≥ 1 %, soit ≈ 60 W), sous la puissance de référence |
| `KP_MOT_PERF` (3) | **LED verte** (LED 7) | puissance ≥ puissance de référence (`limit_pm`, **3,5 kW**, puissance continue), jusqu'à la pleine puissance |
| `KP_MOT_MAX` | **LED rouge** (LED 8) **+ LED verte** | puissance maximale atteinte (≥ 99 % de la **pleine** puissance, ≈ 5,9 kW) |

- « Puissance des performances annoncées » = **la puissance de référence, 3,5 kW** (`KHEPRI_THRUST_REF_W`, limite
  de la zone verte des écrans) : **hypothèse à confirmer avec le manuel de vol** (CS 22.1585(j), altitude maximale
  tenue). Si les performances sont annoncées à une autre puissance, changer ce réglage : le vert suit.
- Le vert reste allumé au-dessus de la référence (zone OVERRIDE, ambre sur les écrans) et avec le rouge : les
  performances annoncées sont a fortiori disponibles. Pour qu'il s'éteigne en OVERRIDE, il suffirait de borner `perf`
  dans `kh_motled_update`.
- « Régime limite » = ici **la pleine puissance** (le bouton est plafonné à 100 %). Si la limite qui compte pour le
  moteur est un régime (SC E-01), le voyant rouge devra suivre ce régime : la trame n'a pas de champ vitesse pour
  l'instant.
- Seuils avec hystérésis (`KH_MOTLED_*` dans `kh_ring.h`) : rouge à 99 % pour allumer, 96 % pour éteindre ; vert à
  la puissance de référence pour allumer, 2 % plus bas pour éteindre ; 1 % / 0,5 % pour « en marche ». Le vert est
  toujours allumé au plus tard avec le rouge, même si la référence est réglée à la pleine puissance (pas de zone
  OVERRIDE) ou absente. Plus de LED dédiée à placer sur la façade ni de 17ᵉ SK6812 : la carte LED r20 (16 SK6812) suffit.
- Pendant une alarme (incendie, vibration) le balayage rouge couvre tout l'anneau : les deux voyants n'y sont plus
  distinguables ; la puissance reste lisible sur la jauge de l'écran rond.
- Rouge : D. Colin le réserve aux dangers immédiats avec procédure ; décision d'Antoine (9 déc.), on reste en rouge
  pour l'instant (voir § 9).

## 6. Bouton moteur (BLDC en FOC : TMC6300, MT6701, HX711)

- Le bouton est **absolu** : sa position EST la consigne (‰ de la **pleine** puissance, 0 à 1000 : jamais plus de 100 %).
  Le STM32 envoie `0x690` à 50 Hz ; en dessous de 500 ms sans trame, l'écran rond retombe sur les gestes
  à l'accéléromètre (cartes Waveshare) au lieu de croire une valeur périmée.
- Les crans se calculent avec `kh_haptic_force(&cfg, pm)` (C pur, −1 à +1) à partir de la dernière trame
  `0x691` : arrêt (cran dur), crans fins tous les 5 % (jusqu'à la limite), « SOLEIL », « PALIER », « LIMITE » (cran
  dur à la fin de la zone verte, 3,5 kW), puis la **zone ambre OVERRIDE** jusqu'à 100 % avec rappel progressif
  vers la limite (il faut vouloir y rester), butée à 100 %. `strength` règle la force globale. Le rappel dans
  la zone OVERRIDE, large (≈ 40 % de la course), est à régler sur le vrai bouton : trop ferme, il fatigue
  le pilote en montée ; trop mou, on y entre sans le savoir.
- **L'écran rond n'affiche ni batterie ni solaire** (ni charge, ni production, ni durée de palier : tout est sur
  l'écran énergie). Il en garde deux usages sans affichage : la mise en garde ambre de l'anneau (batterie sous 15 %,
  autonomie sous 30 min) et les crans « SOLEIL » / « PALIER » du bouton, calculés à partir des trames `0x680` /
  `0x681`.
- Profils : `KNOB_THROTTLE` (en vol), `KNOB_LOCKED` (MAINT : le STM32 maintient zéro), `KNOB_FREE`.
- Appui (HX711) = `KP_KF_PRESSED` dans `0x690` ; l'écran rond s'en sert pour acquitter / changer de page.
- Les forces par défaut (`KHEPRI_KNOB_STRENGTH` = 160/255) sont un point de départ : **seul le bouton réel,
  avec des gants, dira les bonnes valeurs**. Le régénératif (cran à gauche de zéro) n'est pas défini.
- À décider : que fait le bouton sans `0x691` depuis plus de 2 s ? Proposition : crans fins, cran dur à 0
  et à 3,5 kW (calculables sans l'écran avec `KH_POWER_*_DEFAULT`).

## 7. Tâches du STM32 (résumé)

1. Lire MT6701, HX711, VEML7700 ; asservir le moteur (FOC) avec `kh_haptic_force`.
2. Envoyer `0x690` (50 Hz) aux écrans ; envoyer la position au maître. (L'écran énergie n'en a pas besoin ;
   le rond le lui relaie de toute façon.)
3. Relayer le lot KH du maître vers les deux écrans (UART), dont `0x682`.
4. Recevoir `0x691` / `0x692` de l'écran rond ; dessiner l'anneau (alarmes et voyants de puissance) ; relayer `0x6F0` vers le maître.
5. Maintenir la consigne à zéro quand le profil est `LOCKED`.

## 8. Tests possibles dès maintenant (sans la façade)

- **Passerelle de simulation** (`gateway_sim`, tout ESP32-S3) : joue le maître, les deux interrupteurs et le
  détecteur. Bouton **BOOT** : appui court = interrupteur du bas SOL ⇄ VOL, **appui long (1,5 s)** =
  interrupteur du haut, COUPURE GÉNÉRALE ⇄ MARCHE (la puissance simulée tombe à zéro) ; Kconfig
  `KHEPRI_GW_FIRE_TEST_PERIOD_S` = alarme d'essai périodique. Elle reçoit les commandes d'acquittement et de
  remise à zéro.
- **Écrans seuls** : `KHEPRI_MODE_BENCH` (par défaut oui) laisse l'écran en MAINT tant que l'interrupteur n'a
  jamais parlé, pour les régler sur table. **À désactiver dans l'instrument définitif.**
- **PC** : `make -C tests` (tables de vérité des interrupteurs, antirebond, incendie PLAIN/LATCH, trames,
  anneau et voyants de puissance, crans, liaison série avec octets perdus et corrompus), aperçus `tools/preview` (dont
  `anneau`, l'image de l'anneau), maquette du site `tools/navigateur`.

## 9. Décisions à valider (Antoine / Dominique)

1. Incendie : profil **PLAIN** ou **LATCH** ; la démonstration utilise LATCH.
2. Nom du mode SOL à l'écran : « **MAINT** » (choisi ici, changer `KH_MODE_NAME`) ou « SOL ».
3. Rouge = **danger immédiat avec procédure** ; ambre = mise en garde. Au-delà de 3,5 kW, c'est de l'ambre
   « OVERRIDE » **sur les écrans** (une couleur et un mot, pas une alerte) ; l'alarme vibratoire (niveau 2) est
   rouge, ce qui suppose une procédure du manuel de vol.
   **Voyant « limite atteinte »** (LED rouge du haut de l'anneau) : le rouge suit la demande d'Antoine et l'annexe I
   de la CS-22, mais c'est le point que D. Colin conteste pour le régime limite : le garder rouge (choix actuel,
   9 déc.), le passer en ambre, ou décrire la procédure dans le manuel de vol.
4. Bouton **verrouillé** en MAINT ; propulsion inhibée en SOL côté maître.
5. L'écran énergie ne peut ni couper le son ni remettre à zéro : seulement l'écran rond ou la diode.
6. Mise à jour des écrans par ESP-NOW **non authentifiée** : à chiffrer avant tout vol.
7. Anneau réduit aux alarmes et aux deux voyants de la CS-22, une LED chacun en haut (10 déc.) : plus de LED moteur
   dédiée, plus de vert « en marche », plus de bleu en MAINT, plus d'ambre de mise en garde ni d'arc de puissance
   sur l'anneau. À confirmer : le moteur en marche et le mode sol n'ont plus de lumière, la mise en garde ambre
   (batterie sous 15 %, autonomie sous 30 min, liaison perdue…) n'est plus que sur les écrans, et la « puissance
   des performances annoncées » du voyant vert est prise égale à la puissance de référence (3,5 kW).
8. Reprise après coupure générale ou retour de SOL en VOL : exiger la consigne à zéro avant de relancer les
   moteurs (côté maître).
9. Valeurs de l'échelle : pleine puissance **6 000 W** (≈ 2 × 2950 W) et limite verte **3 500 W** (2 × 1750 W) sont
   des réglages (`KHEPRI_THRUST_MAX_W`, `KHEPRI_THRUST_REF_W`) à confirmer par les essais au banc ; D. Colin écrit
   « 3,5 kWh - 6 kWh » : lu ici comme des **kW** (des puissances, pas des énergies) ; à lui confirmer.

## 10. Non vérifié

Rien n'a tourné sur le matériel de l'instrument : sens et décalage de l'anneau, forces du bouton, débit
réel de l'UART, comportement des écrans AMOLED sous lumière du jour, consommation. Le simulateur et les
aperçus valident la logique et la mise en page, pas le ressenti.
