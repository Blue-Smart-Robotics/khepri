"""Bus DC : languette de la Drive (14 mm, modele simplifie en attendant l'import du STEP), 4 bornes REDCUBE M5,
2 barrettes Cu en L (3 mm) des bornes aux goujons M8 des embases SurLok 8 mm du fond, ecrous M8.
Pieces dessinees directement dans le repere de l'assemblage (placement identite)."""
import os, json, math
from swgen import PartGen
from geo import circ, rect, loop
OUT = "/mnt/user-data/outputs/macros_busdc"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
XI = CX["XI"]; BD = CX["bus_dc"]; L = CX["liaison"]; G = BD["goujon_dc"]; E = BD["barrette"]
Y_PCB0, Y_PCB1 = L["y_pcb_bas"], L["y_pcb_haut"]
# languette (PCB prolonge)
p = PartGen("Drive_Languette_Bus_DC", base=BASE)
p.sketch("front", rect(XI - 24.97, Y_PCB0, XI + 25.03, Y_PCB1), "Esquisse_Languette")
p.extrude_z("Languette_PCB", BD["languette"]["z1"], BD["languette"]["z0"])
p.sketch("front", [], "vide") if False else None
p.write(OUT)
# borne M5 (repere local : axe z)
p = PartGen("REDCUBE_7466005", base=BASE)
p.sketch("front", [circ(0, 0, 4.5), circ(0, 0, 2.5)], "Esquisse_Borne"); p.extrude_z("Borne_M5_h5", 0.0, 5.0); p.write(OUT)
# ecrou M8 (repere local : axe z)
p = PartGen("Ecrou_M8_Laiton", base=BASE)
p.sketch("front", [("POLY", (0, 0, 0), (0, 13.0 / math.sqrt(3), 0), 6), circ(0, 0, 4.25)], "Esquisse_Ecrou"); p.extrude_z("Ecrou_M8", 0.0, 6.5); p.write(OUT)
# barrettes en L
for pol, net, dxs in (("Plus", "DCBUS", -16.5), ("Moins", "PGND", 16.5)):
    bs = [v for v in BD["bornes"].values() if v["net"] == net]
    xs = [XI + v["dx"] for v in bs]; zb = bs[0]["z"]
    x0, x1 = min(xs) - 4.5, max(xs) + 4.5
    xs_g = XI + dxs
    p = PartGen(f"Barrette_DC_{pol}", base=BASE)
    # plaque horizontale sur les bornes (y0 -> y0 + ep), de l'epaulement du goujon jusqu'au-dela des bornes
    p.plane_offset("Plan_dessous_barrette", "top", E["y0"])
    p.sketch("top", loop([(x0, E["z_plaque0"]), (x1, E["z_plaque0"]), (x1, zb + 5.0), (x0, zb + 5.0)], "xz"), "Esquisse_Plaque_Bornes", plane_feat="Plan_dessous_barrette")
    p.extrude_dir("Plaque_bornes", E["ep"])
    # plaque verticale sur le goujon M8
    p.sketch("front", rect(x0, E["y0"], x1, G["y"] + 9.0), "Esquisse_Plaque_Goujon")
    p.extrude_z("Plaque_goujon", E["z_plaque0"], E["z_plaque0"] + E["ep"])
    p.sketch("front", [circ(xs_g, G["y"], 4.25)], "Esquisse_Trou_Goujon")
    p.cut_z("Trou_goujon_M8", E["z_plaque0"] - 1, E["z_plaque0"] + E["ep"] + 1)
    p.sketch("top", [("C", (x, 0.0, zb), 2.75) for x in xs], "Esquisse_Trous_Bornes")
    p.cut_through("Trous_vis_M5")
    p.write(OUT)
print(sorted(os.listdir(OUT)))
