# Guide de lumière en L autour du bouton (r18, r18b)

> **r20 (9 déc.)** : ce guide en L est **remplacé dans l'assemblage SolidWorks** par un anneau de 16 SK6812 autour du rotor, au-dessus de la
> face, qui éclaire à travers une bande transparente fixe posée sous le bouton (le bouton remonte de 2,1 mm). `Anneau_LED_C` n'est plus
> dans l'assemblage ; les cartes KiCad ne sont pas encore modifiées (pas encore décidé). Voir
> [`ETUDE_carte_led_dediee.md`](ETUDE_carte_led_dediee.md). Nouvelles pièces (STEP dans `step/`) : `Carte_LED_anneau.step` (FR4 r 17,4 à 21,4,
> 16 LED, 16 condensateurs, 33 corps) et `Bande_LED.step` (PMMA r 21,6 à 27,5, z 12,2 à 14,2, pied de collage). Le STEP du capot repris est
> `../usb_c/step/Capot_Facade_Octo.step` (gorge, trou de fils, fente r18 rebouchée). Ce qui suit décrit l'état de r18, gardé pour l'historique.

Les 8 LED SK6812 latérales de la carte façade (cercle de rayon 15 à 18 mm autour de l'axe du bouton, z 0 à 2, comme le
SmartKnob View d'origine) éclairent une pièce translucide, `Anneau_LED_C`, qui affleure la façade autour de la bague.

**Comment fait l'original (modèle V1 relevé dans SolidWorks).** Pas de pièce dédiée : les LED sont logées dans la paroi
du MountBase (rayons 15 à 21,5), la jupe du bouton descend jusqu'à z 1,8 et la lumière sort par l'écart entre la jupe
(rayon 25,5) et le trou étagé du boîtier (rayons 27 et 28,8). Le liseré est donc un cercle complet.

**Pourquoi un C, et même deux arcs, chez nous.**
- La bague s'arrête au-dessus de la façade (z 12,4) : plus d'écart qui descende jusqu'aux LED, d'où une pièce qui
  conduit la lumière des LED jusqu'à la face.
- L'axe du bouton est à 17,33 mm à gauche du centre de l'instrument : à gauche, au-delà de ±112°, l'anneau passerait
  sous le tableau carbone (bord de l'ouverture O79,6) puis à travers la tôle du boîtier.
- À droite, l'écran 1,64" (x dès 25,3, y ±21,3, z 9,1 à 12) recouvre l'anneau jusqu'à ±52° ; sous lui, le SOIC-16 et un
  0402 de la carte façade heurtaient un anneau complet.
- Restent **deux arcs de 60°**, en haut et en bas (de 52° à 112°), éclairés chacun par 2 LED (61,5° et 106,5°).

| Pièce | Définition |
|---|---|
| `Anneau_LED_C` (neuve, `step/Anneau_LED_C.step`) | **r18b : profil en L de révolution** (sans aucun trou dans le carbone) : pied horizontal de r 21,7 à 27,4, z 0,3 à 2,5, en face des LED (0,2 mm du MountBase), qui remonte en branche verticale jusqu'à affleurer la face. Branche verticale : rayons 27,3 à 28,8 (liseré de 1,5 mm, jeu de 0,3 avec la bague de rayon 27,0), z 0,3 à 12,0 (affleure la face) ; entailles sous z 4,7, de ±3,4 mm, au droit des bossages des vis H101 / H102 (0 ; ±29,8). Matière : PMMA opale ou PETG / résine translucide blanche. Repère de l'assemblage (axe du bouton à l'origine). |
| `Capot_Facade_Octo` (reprise) | Logement des deux arcs (rayons 27,2 à 28,9, 0,3° de plus de chaque côté), z 3,4 à 12,5 : fonction `Logement_anneau_LED_r18`. Paroi restante de l'alésage : 0,6 mm. |
| `MountBase` | À imprimer en matière claire ou translucide : les LED sont dans sa paroi, la lumière doit la traverser. |

Vues r18b (guide en L) : [`V5s_guide_led_L_seul.png`](../doc/mecanique_V5/V5s_guide_led_L_seul.png), [`V5s_guide_led_L_iso.png`](../doc/mecanique_V5/V5s_guide_led_L_iso.png), [`V5s_guide_led_L_face.png`](../doc/mecanique_V5/V5s_guide_led_L_face.png). Script r18b : `outils/anneau_led_r18b.py`.

Interférences : aucune avec l'anneau (598 paires dans l'assemblage, les mêmes qu'avant). Vues :
[`V5s_anneau_led_C_face.png`](../doc/mecanique_V5/V5s_anneau_led_C_face.png),
[`V5s_anneau_led_C_iso.png`](../doc/mecanique_V5/V5s_anneau_led_C_iso.png),
[`V5s_anneau_led_C_seul.png`](../doc/mecanique_V5/V5s_anneau_led_C_seul.png) (anneau, carte et MountBase seuls).

À faire : maintien de l'anneau (collage dans le logement, ou ergots), essai d'impression pour l'homogénéité de la
lumière entre deux LED ; usage retenu (10 déc.) : alarmes (balayages rouges sur 360°) et voyant moteur, une seule LED en haut (LED 8, verte en marche, rouge à la puissance maximale), rien d'autre ; luminosité réglée par le VEML7700. Scripts : `outils/anneau_led_r18.py` (macros), `outils/sw_r18.py` (pose, interférences, vues).
