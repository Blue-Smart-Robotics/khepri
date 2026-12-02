"""V5b : liaison embase de phase -> BSR Drive. Le goujon M6 de l'embase (corps arriere sous la semelle du dissipateur)
monte a cote du bord de la Drive : entretoise cuivre, barrette cuivre posee sur la pastille de phase au bord de la Drive,
ecrou M6. Repere : axe du goujon = z, z = 0 en bas de la piece, barrette dirigee vers +x."""
import os
from swgen import PartGen
from geo import circ, rect
OUT = "/mnt/user-data/outputs/macros_liaison"
BASE = r"C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes".replace("\\\\", "\\")
os.makedirs(OUT, exist_ok=True)
E_H = 2.6          # entretoise : du haut du corps arriere de l'embase (y -2,5) au dessus du PCB de la Drive (y +0,1)
p = PartGen("Entretoise_Phase_Cu", base=BASE)
p.sketch("front", [circ(0, 0, 4.5), circ(0, 0, 3.2)], "Esquisse_Entretoise"); p.extrude_z("Entretoise", 0.0, E_H); p.write(OUT)
p = PartGen("Barrette_Phase_Cu", base=BASE)
p.sketch("front", rect(-4.5, -4.0, 10.5, 4.0) + [circ(0, 0, 3.2)], "Esquisse_Barrette"); p.extrude_z("Barrette_1_5", 0.0, 1.5); p.write(OUT)
p = PartGen("Ecrou_M6_Laiton", base=BASE)
p.sketch("front", [("POLY", (0, 0, 0), (0, 10.0 / 3 ** 0.5, 0), 6), circ(0, 0, 3.2)], "Esquisse_Ecrou"); p.extrude_z("Ecrou_M6", 0.0, 5.0); p.write(OUT)
print("ok")
