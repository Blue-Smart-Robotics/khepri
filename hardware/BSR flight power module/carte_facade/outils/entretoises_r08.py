"""Entretoises hexagonales de la pile r08 (repere local : axe z, z 0 = face d'appui basse, sur 6 pans de 5,5 mm).
- Entretoise_M3_MF_14_Wurth_971140321 : male-femelle M3, corps 14 mm, goujon 6 mm (BSR Drive -> carte de controle,
  goujon dans le taraudage M3 du bossage du dissipateur, a travers la Drive et la rondelle isolante).
- Entretoise_M3_FF_15_Wurth_970150321 : femelle-femelle M3, corps 15 mm (carte de controle -> PMP).
- Vis_M3x6_ISO7380 : vis a tete bombee M3 x 6 (tete D5,7 h 1,65) pour les entretoises femelles."""
import os, math
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_entretoises_r08"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
R6 = 5.5 / math.sqrt(3)
def hexa(name, L, male):
    p = PartGen(name, base=BASE)
    p.sketch("front", [("POLY", (0, 0, 0), (R6, 0, 0), 6)], "Esquisse_Six_Pans"); p.extrude_z("Corps_6_pans_5_5", 0.0, L)
    if male:
        p.sketch("front", [circ(0, 0, 1.5)], "Esquisse_Goujon"); p.extrude_z("Goujon_M3x6", -6.0, 0.0)
        p.sketch("front", [circ(0, 0, 1.25)], "Esquisse_Taraudage_Haut"); p.cut_z("Taraudage_M3_haut", L - 6.0, L + 0.1)
    else:
        p.sketch("front", [circ(0, 0, 1.25)], "Esquisse_Taraudage"); p.cut_z("Taraudage_M3_traversant", -0.1, L + 0.1)
    p.write(OUT)
hexa("Entretoise_M3_MF_14_Wurth_971140321", 14.0, True)
hexa("Entretoise_M3_FF_15_Wurth_970150321", 15.0, False)
p = PartGen("Vis_M3x6_ISO7380", base=BASE)
p.sketch("front", [circ(0, 0, 2.85)], "Esquisse_Tete"); p.extrude_z("Tete", 0.0, 1.65)
p.sketch("front", [circ(0, 0, 1.5)], "Esquisse_Tige"); p.extrude_z("Tige", -6.0, 0.0); p.write(OUT)
print(sorted(os.listdir(OUT)))
