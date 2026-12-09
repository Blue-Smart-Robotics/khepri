# Façade r19 / r20 — interface matérielle ⇄ logiciel

Fiche pour Halil (cartes) et Antoine : ce que chaque carte doit lire, envoyer ou piloter pour que les
deux écrans, l'anneau de LED, le bouton moteur et les inverseurs de l'instrument fonctionnent avec le
code de ce dépôt. Tout ce qui est décrit ici est **codé et testé sur PC** (tests, aperçus, passerelle de
simulation) ; **rien n'a encore tourné sur une vraie carte**.

Sources de référence : `components/khepri_proto/include/` — `kp_frames.h` (trames), `kh_panel.h`
(inverseurs, mode), `kh_fire.h` (incendie), `kh_ring.h` (anneau), `kh_haptic.h` (crans), `kh_wire.h`
(liaison série), `kh_facade.h` (niveaux d'alerte).

## 1. Qui parle à qui

```
  carte de contrôle (maître)  ── CAN ──  BMS EMUS, MPPT, BSR Drive, chaussettes
     │  PCA9555 : inverseurs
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
| `0x682` PANEL | maître → écrans | à chaque changement, **au moins 1 Hz** | `kp_panel_t` : contacts bruts des inverseurs, état de l'incendie, USB, drapeaux, n° de séquence |
| `0x690` KNOB | STM32 → écrans | 50 Hz | position du bouton en ‰ (0 à 1220), force, appui, défaut, butée |
| `0x691` KNOB_CFG | écran rond → STM32 | à chaque changement et 2 Hz | profil des crans : positions « soleil » et « palier », crans fins, force |
| `0x692` RING | écran rond → STM32 | 10 Hz | ce que l'anneau doit montrer (`kp_ring_t`) |
| `0x6F0` CMD | écrans → maître (via STM32) | à la demande | mot de 32 bits : code dans les 4 bits forts |

Codes de commande : `1` acquittement alarme vibratoire, `2` REPÈRE, `3` enregistrement, `4` battement de
cœur 1 Hz, `5` consigne de régime en ‰ (essais seulement), `6` **couper le son de l'incendie**, `7`
**remise à zéro après incendie**.

**La consigne de régime ne passe pas par les écrans** : le STM32 envoie la position du bouton au maître
(par l'UART, vers le CAN), et reçoit les écrans en parallèle. Un écran planté ne doit pas pouvoir
bloquer ni fausser la consigne.

## 3. Inverseurs (lus par le maître, PCA9555)

Le maître lit **quatre contacts** et les envoie bruts dans `kp_panel_t.sw` :

| Bit | Contact | Fermé quand |
|---|---|---|
| 0 `KP_SW_VOL` | inverseur 3 positions C&K 7211, haut | VOL |
| 1 `KP_SW_SOL` | idem, milieu | SOL (maintenance) |
| 2 `KP_SW_PROP_ON` | coupure propulsion, sous capot rouge | levier en haut : MARCHE |
| 3 `KP_SW_PROP_CUT` | idem | levier en bas : COUPURE |

La position ARRÊT coupe l'alimentation : le logiciel ne la voit jamais, il n'y a donc que VOL et SOL.

À reprendre tel quel sur le maître (`kh_panel.c`, C pur) : `kh_sw_filter` (antirebond 50 ms) puis
`kh_sw_decode`. Règles, déjà appliquées côté écrans :

- **Repos = VOL.** MAINT n'existe que si une trame `0x682` **fraîche** (< 3,5 s) la donne avec des contacts
  **cohérents**. Pas de trame, trame périmée ou contacts incohérents → VOL.
- **Deux contacts ouverts ou fermés ensemble** (fil coupé, inverseur défaillant) = défaut : VOL, propulsion
  tenue pour coupée, et mise en garde ambre « DÉFAUT INVERSEUR » au bout de 1 s (le levier traverse un cran
  sans contact en passant d'une position à l'autre).
- **VOL** : fond noir, aucun tactile, pas de page SYSTÈME / RÉGLAGES, pas de Wi-Fi, pas de mise à jour.
- **MAINT** (inverseur sur SOL) : fond bleu, mot « MAINT », tactile et options. Le bouton moteur est
  **verrouillé** (le STM32 tient la consigne à zéro).

À faire côté maître (hors des écrans) : **inhiber la propulsion en SOL** et honorer `PROP_CUT`, puis
renseigner `KP_PF_PROP_CUT_SENT` quand la coupure a bien atteint le BMS et les MPPT.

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
- Détecteur en défaut : `KP_PF_FIRE_SENSOR_FAULT` dans `kp_panel_t.flags` (non affiché pour l'instant).

## 5. Anneau de LED (r20 : 16 SK6812 autour du bouton, piloté par le STM32)

L'écran rond décide, le STM32 dessine. `kh_ring_render(const kp_ring_t*, t_ms, kh_rgb_t[16])` est une
fonction pure, appelée à chaque image (≥ 30 Hz) avec la dernière trame `0x692` reçue.

- Silence quand tout va bien (consigne et puissance nulles = anneau éteint).
- Vert : l'arc suit la **puissance réelle** comme la jauge ronde, ambre au-delà de 100 % ; un point blanc
  marque la consigne. Bleu respirant en MAINT. Ambre = mise en garde, rouge clignotant = alarme.
- **Incendie : rouge fixe, prioritaire sur tout** ; clignotement lent de rappel ensuite.
- Géométrie : LED 0 à 11,25° du bas de l'écran, sens horaire, pas de 22,5° ; 0 % à 20°, 100 % à 315°.
  **À vérifier sur la carte** (`KH_RING_LED0_DEG` dans `kh_ring.h`).
- Si le STM32 ne reçoit plus `0x692` depuis plus de 2 s : proposition, anneau éteint sauf incendie (le
  rouge fixe doit rester commandable sans l'écran rond : l'état de l'incendie arrive aussi par `0x682`).
- Luminosité : aujourd'hui le champ `bright` reprend le réglage de l'écran. Le **VEML7700** est sur la
  carte façade, mais **aucune trame ne transmet encore la lumière ambiante** aux écrans (à définir).

## 6. Bouton moteur (BLDC en FOC : TMC6300, MT6701, HX711)

- Le bouton est **absolu** : sa position EST la consigne (‰ de la puissance de référence, 0 à 1220).
  Le STM32 envoie `0x690` à 50 Hz ; en dessous de 500 ms sans trame, l'écran rond retombe sur les gestes
  à l'accéléromètre (cartes Waveshare) au lieu de croire une valeur périmée.
- Les crans se calculent avec `kh_haptic_force(&cfg, pm)` (C pur, −1 à +1) à partir de la dernière trame
  `0x691` : arrêt (cran dur), crans fins tous les 5 %, « SOLEIL », « PALIER », 100 % (cran dur), zone
  ambre au-delà avec rappel progressif, butées. `strength` règle la force globale.
- Profils : `KNOB_THROTTLE` (en vol), `KNOB_LOCKED` (MAINT : le STM32 maintient zéro), `KNOB_FREE`.
- Appui (HX711) = `KP_KF_PRESSED` dans `0x690` ; l'écran rond s'en sert pour acquitter / changer de page.
- Les forces par défaut (`KHEPRI_KNOB_STRENGTH` = 160/255) sont un point de départ : **seul le bouton réel,
  avec des gants, dira les bonnes valeurs**. Le régénératif (cran à gauche de zéro) n'est pas défini.
- À décider : que fait le bouton sans `0x691` depuis plus de 2 s ? Proposition : crans fins, cran dur à 0
  et à 100 % (calculables sans l'écran).

## 7. Tâches du STM32 (résumé)

1. Lire MT6701, HX711, VEML7700 ; asservir le moteur (FOC) avec `kh_haptic_force`.
2. Envoyer `0x690` (50 Hz) aux écrans ; envoyer la position au maître. (L'écran énergie n'en a pas besoin ;
   le rond le lui relaie de toute façon.)
3. Relayer le lot KH du maître vers les deux écrans (UART), dont `0x682`.
4. Recevoir `0x691` / `0x692` de l'écran rond ; dessiner l'anneau ; relayer `0x6F0` vers le maître.
5. Maintenir la consigne à zéro quand le profil est `LOCKED`.

## 8. Tests possibles dès maintenant (sans la façade)

- **Passerelle de simulation** (`gateway_sim`, tout ESP32-S3) : joue le maître, l'inverseur et le
  détecteur. Bouton **BOOT** = bascule SOL ⇄ VOL ; Kconfig `KHEPRI_GW_FIRE_TEST_PERIOD_S` = alarme
  d'essai périodique. Elle reçoit les commandes d'acquittement et de remise à zéro.
- **Écrans seuls** : `KHEPRI_MODE_BENCH` (par défaut oui) laisse l'écran en MAINT tant que l'inverseur n'a
  jamais parlé, pour les régler sur table. **À désactiver dans l'instrument définitif.**
- **PC** : `make -C tests` (tables de vérité des inverseurs, antirebond, incendie PLAIN/LATCH, trames,
  anneau, crans, liaison série avec octets perdus et corrompus), aperçus `tools/preview`, maquette du site
  `tools/navigateur`.

## 9. Décisions à valider (Antoine / Dominique)

1. Incendie : profil **PLAIN** ou **LATCH** ; la démonstration utilise LATCH.
2. Nom du mode SOL à l'écran : « **MAINT** » (choisi ici, changer `KH_MODE_NAME`) ou « SOL ».
3. Rouge = **danger immédiat avec procédure** ; ambre = mise en garde. Le régime limite n'est donc qu'ambre ;
   l'alarme vibratoire (niveau 2) est rouge, ce qui suppose une procédure du manuel de vol.
4. Bouton **verrouillé** en MAINT ; propulsion inhibée en SOL côté maître.
5. L'écran énergie ne peut ni couper le son ni remettre à zéro : seulement l'écran rond ou la diode.
6. Mise à jour des écrans par ESP-NOW **non authentifiée** : à chiffrer avant tout vol.

## 10. Non vérifié

Rien n'a tourné sur le matériel de l'instrument : sens et décalage de l'anneau, forces du bouton, débit
réel de l'UART, comportement des écrans AMOLED sous lumière du jour, consommation. Le simulateur et les
aperçus valident la logique et la mise en page, pas le ressenti.
