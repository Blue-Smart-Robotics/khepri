"""Visserie de la carte et des barrettes (macros) : vis ISO 7380 (tete bombee basse) - reperes locaux, axe z, dessous de
tete a z = 0, tige vers -z.
- Vis_Phase_M4x6_ISO7380 : barrettes de phase sur les bornes REDCUBE M4 h3 (barrette 2 mm : 4 mm en prise) ;
- Vis_Drive_M3x8_ISO7380 : fixation de la BSR Drive sur les bossages du dissipateur (PCB 1,9 + rondelle 1 : 5,1 mm en
  prise dans le bossage taraude M3). Les vis M4x6 des barrettes DC sont dans bus_dc_r05.py (Vis_BusDC_M4x6_ISO7380)."""
import os
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_visserie"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
for nom, dk, k, d, l in (("Vis_Phase_M4x6_ISO7380", 7.6, 2.2, 4.0, 6.0), ("Vis_Drive_M3x8_ISO7380", 5.7, 1.65, 3.0, 8.0)):
    p = PartGen(nom, base=BASE)
    p.sketch("front", [circ(0, 0, dk / 2)], "Esquisse_Tete"); p.extrude_z("Tete", 0.0, k)
    p.sketch("front", [circ(0, 0, d / 2)], "Esquisse_Tige"); p.extrude_z("Tige", -l, 0.0)
    p.write(OUT)
print(sorted(os.listdir(OUT)))
