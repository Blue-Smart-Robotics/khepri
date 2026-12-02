"""Bus DC r05 : languette de la Drive (16 mm, modele simplifie), bornes CMS REDCUBE M4 h3 (3 par polarite en triangle),
vis M4x6 ISO 7380, barrettes Cu 3 mm CINTREES (profil plie : rayon interieur 3 = ep, rayon exterieur 6) des bornes aux
goujons M8 des embases SurLok 8 mm, ecrous M8 plat en bas. Pieces dessinees dans le repere de l'assemblage (sauf
borne, vis, ecrou : repere local, axe z)."""
import os, json, math
from swgen import PartGen
from geo import circ, rect, loop
OUT = "/mnt/user-data/outputs/macros_busdc_r05"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
XI = CX["XI"]; BD = CX["bus_dc"]; L = CX["liaison"]; G = BD["goujon_dc"]; E = BD["barrette"]
p = PartGen("Drive_Languette_Bus_DC_r05", base=BASE)
p.sketch("front", rect(XI - 24.97, L["y_pcb_bas"], XI + 25.03, L["y_pcb_haut"]), "Esquisse_Languette")
p.extrude_z("Languette_PCB", BD["languette"]["z1"], BD["languette"]["z0"]); p.write(OUT)
p = PartGen("REDCUBE_746600430_CMS", base=BASE)
p.sketch("front", [circ(0, 0, 3.5), circ(0, 0, 2.0)], "Esquisse_Borne"); p.extrude_z("Borne_M4_h3", 0.0, 3.0); p.write(OUT)
p = PartGen("Vis_BusDC_M4x6_ISO7380", base=BASE)
p.sketch("front", [circ(0, 0, 3.8)], "Esquisse_Tete"); p.extrude_z("Tete", 0.0, 2.2)
p.sketch("front", [circ(0, 0, 2.0)], "Esquisse_Tige"); p.extrude_z("Tige", -6.0, 0.0); p.write(OUT)
p = PartGen("Ecrou_M8_Laiton_r05", base=BASE)       # sommet de l'hexagone sur x : plats en haut et en bas
p.sketch("front", [("POLY", (0, 0, 0), (13.0 / math.sqrt(3), 0, 0), 6), circ(0, 0, 4.25)], "Esquisse_Ecrou"); p.extrude_z("Ecrou_M8", 0.0, 6.5); p.write(OUT)
ep, r = E["ep"], E["r_int"]; y0 = E["y0"]; y1 = y0 + ep
zv0 = E["z_plaque0"]; zv1 = zv0 + ep               # jambe verticale (contre l'epaulement du goujon)
zc, yc = zv1 + r, y1 + r                           # centre du pli
R = r + ep; s = math.sqrt(0.5)
for pol, net, dxs in (("Plus", "DCBUS", -16.5), ("Moins", "PGND", 16.5)):
    bs = [v for v in BD["bornes"].values() if v["net"] == net]
    xs = [XI + v["dx"] for v in bs]
    x0, x1 = min(xs) - E["marge_bornes"], max(xs) + E["marge_bornes"]
    z_in = max(v["z"] for v in bs) + E["marge_bornes"]        # bout cote interieur de la carte
    y_top = G["y"] + 9.0
    prof = [(y0, z_in), (y0, zc), ("A", (yc - R * s, zc - R * s), (yc, zv0)), (y_top, zv0), (y_top, zv1), (yc, zv1),
            ("A", (yc - r * s, zc - r * s), (y1, zc)), (y1, z_in)]
    p = PartGen(f"Barrette_DC_{pol}_r05", base=BASE)
    p.sketch("right", loop(prof, "yz"), "Esquisse_Profil_Plie")
    p.extrude_off("Barrette_pliee", x0, x1 - x0)
    p.sketch("front", [circ(XI + dxs, G["y"], 4.25)], "Esquisse_Trou_Goujon")
    p.cut_z("Trou_goujon_M8", zv0 - 1, zv1 + 1)
    p.sketch("top", [("C", (XI + v["dx"], 0.0, v["z"]), 2.25) for v in bs], "Esquisse_Trous_Bornes")
    p.cut_through("Trous_vis_M4")
    p.write(OUT)
    print(pol, "x", round(x0, 2), round(x1, 2), "z_in", z_in, "pli centre (y,z)", (yc, zc))
print(sorted(os.listdir(OUT)))
