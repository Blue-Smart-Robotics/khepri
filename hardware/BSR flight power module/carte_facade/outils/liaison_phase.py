"""r03 : liaison embase de phase -> BSR Drive. Goujon M6 de l'embase (corps arriere sous la semelle du dissipateur),
entretoise Cu jusqu'au niveau du dessus des bornes, barrette Cu 2 x 7 mm vissee sur une borne CMS Wurth REDCUBE
WP-SMBU M4 (746600430, h 3, D7, 50 A) soudee cote pile de la Drive, ecrou M6 mince sur le goujon.
Barrettes : droite pour l'embase du milieu de chaque moteur, en biais pour les deux autres (triangle).
Rondelles isolantes M3 x 7 x 1 sous la Drive. Reperes : z = axe de la piece, z = 0 en bas."""
import os, json, math
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_liaison"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
L = CX["liaison"]
Y_BAR = L["y_pcb_haut"] + L["h_borne"]                   # dessous des barrettes
E_H = Y_BAR - L["y_corps_arriere"]                      # entretoise
p = PartGen("Entretoise_Phase_Cu", base=BASE)
p.sketch("front", [circ(0, 0, 4.5), circ(0, 0, 3.2)], "Esquisse_Entretoise"); p.extrude_z("Entretoise", 0.0, E_H); p.write(OUT)
p = PartGen("Ecrou_M6_Mince_Laiton", base=BASE)
p.sketch("front", [("POLY", (0, 0, 0), (0, 10.0 / math.sqrt(3), 0), 6), circ(0, 0, 3.2)], "Esquisse_Ecrou"); p.extrude_z("Ecrou_M6_DIN439", 0.0, 3.2); p.write(OUT)
p = PartGen("REDCUBE_746600430", base=BASE)
p.sketch("front", [circ(0, 0, 3.5), circ(0, 0, 2.0)], "Esquisse_Borne"); p.extrude_z("Borne_M4_h3", 0.0, L["h_borne"]); p.write(OUT)
p = PartGen("Rondelle_Isolante_M3x7x1", base=BASE)
p.sketch("front", [circ(0, 0, 3.5), circ(0, 0, 1.6)], "Esquisse_Rondelle"); p.extrude_z("Rondelle", 0.0, 1.0); p.write(OUT)
W = L["larg_barrette"] / 2
noms = []
for b in CX["barrettes"]:
    # repere local : origine sur le goujon, x local = dx assemblage, y local = z_embase - z assemblage
    tx, ty = b["dx_borne"] - (-30.0), b["z_embase"] - b["z_borne"]
    a = math.atan2(ty, tx); nx, ny = -math.sin(a) * W, math.cos(a) * W
    it = [("L", (nx, ny, 0), (tx + nx, ty + ny, 0)), ("A", (tx + nx, ty + ny, 0), (tx + W * math.cos(a), ty + W * math.sin(a), 0), (tx - nx, ty - ny, 0)),
          ("L", (tx - nx, ty - ny, 0), (-nx, -ny, 0)), ("A", (-nx, -ny, 0), (-W * math.cos(a), -W * math.sin(a), 0), (nx, ny, 0)),
          circ(0, 0, 3.2), circ(tx, ty, 2.15)]
    n = "Barrette_Phase_" + b["embase"]
    p = PartGen(n, base=BASE)
    p.sketch("front", it, "Esquisse_Barrette"); p.extrude_z("Barrette_Cu_2", 0.0, L["ep_barrette"]); p.write(OUT); noms.append(n)
print("E_H", E_H, "Y_BAR", Y_BAR, noms)
