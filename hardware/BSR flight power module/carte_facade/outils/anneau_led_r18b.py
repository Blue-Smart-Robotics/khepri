"""r18b : l'anneau lumineux devient un guide de lumière en L de révolution (demande d'Antoine, 8 déc.) : pas de trou dans
le carbone ; une pièce translucide qui part des LED et remonte jusqu'à affleurer la face (dessus du tableau, z 12).

Profil en L (coupe radiale) : pied horizontal de r 21,7 (0,2 mm du MountBase, rayon 21,5) à r 27,4, de z 0,3 à 2,5, en face
des LED latérales (r 15 à 18, z 0 à 2, dont la lumière traverse le MountBase translucide) ; branche verticale de r 27,3 à
28,8 jusqu'à z 12 (déjà là en r18). Mêmes secteurs que r18 (52° à 112°, en haut et en bas) : au-delà, la face serait sous
le carbone à gauche et sous l'écran 1,64" à droite. Entailles des vis H101 / H102 refaites après le pied.
Pièce existante complétée (PartEdit)."""
import os, json
from swgen import PartGen
from geo import rect
import anneau_led_r18 as r18
OUT = "/mnt/user-data/outputs/macros_r18b"
os.makedirs(OUT, exist_ok=True)
p = r18.PartEdit("Anneau_LED_C", base=r18.AN)
p.sketch("front", r18.secteur(21.7, 27.4, r18.A_C), "Esquisse_Pied_L")
p.extrude_z("Pied_L_vers_LED", 0.3, 2.5)
p.sketch("front", rect(-3.4, 26.5, 3.4, 30.0) + rect(-3.4, -30.0, 3.4, -26.5), "Esquisse_Entailles_H101_H102_b")
p.cut_z("Entailles_bossages_vis_b", -0.5, 4.7)
p.write(OUT); json.dump([p.name], open(OUT + "/liste.json", "w")); print("ok")
