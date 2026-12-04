"""Modeles SIMPLIFIES (encombrement) des embases SurLok Plus, en attendant les STEP Amphenol.
Cotes des catalogues Amphenol (3,6 mm : A 16,3 / B 39 visse, 41 bus bar ; 8,0 mm : A 19 / B 46,2 visse, 61,2 bus bar,
platine 30, perçages 21 x 21 M4, decoupe panneau 18,2). Les autres cotes sont estimees : a remplacer par les vrais modeles.
Repere : panneau a z 0, cote accouplement vers +z, arriere (goujon ou bus bar) vers -z. Clavette = nervure dans l'alesage
a l'angle du code (3,6 mm : 1 = 20 deg, 2 = 30 deg ; 8 mm : 0 = 90, 1 = 180 deg), mesure depuis +y."""
import math, json, os
from swgen import PartGen
from geo import loop, rect, circ
OUT = "/mnt/user-data/outputs/macros_conn_r11"
REV36 = "_r11"   # r11 : platine 3,6 mm elargie -> nouveaux noms de pieces (evite les ID internes / documents en memoire)
BASE = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\10_connecteurs\SurLok_simplifies"
os.makedirs(OUT, exist_ok=True)
S36 = dict(flange_w=21.0, flange_l=21.0, flange_t=2.5, holes=[(7.5, 7.5), (-7.5, -7.5)], hole_d=3.2,   # r11 : platine 21, trous a 10,6 mm de l axe (tetes M3 hors du corps avant O14)     # platine estimee : carree 18, 2 trous en diagonale
           od=14.0, bore=9.6, pin=3.6, front=14.0, rear_od=12.0, rear_body=10.0,
           stud=(6.0, 12.5), bus=(10.0, 2.0, 14.5, 6.5), keys={"1": 20.0, "2": 30.0})
S80 = dict(flange_w=30.0, flange_l=30.0, flange_t=3.0, holes=[(sx * 10.5, sy * 10.5) for sx in (1, -1) for sy in (1, -1)], hole_d=4.5,
           od=19.0, bore=14.0, pin=8.0, front=18.0, rear_od=18.0, rear_body=12.0,
           stud=(8.0, 13.2), bus=(16.0, 3.0, 28.2, 8.5), keys={"0": 90.0, "1": 180.0})
def piece(name, S, term, key_deg):
    p = PartGen(name, base=BASE)
    w, l, t = S["flange_w"], S["flange_l"], S["flange_t"]
    r = min(w, l) / 2 - 0.01
    if abs(w - l) < 1e-6:
        p.sketch("front", rect(-w / 2, -l / 2, w / 2, l / 2), "Esquisse_Platine")
    else:                                    # platine oblongue a deux oreilles
        a = l / 2 - w / 2
        p.sketch("front", loop([(-w / 2, -a), (-w / 2, a), ("A", (0, a + w / 2), (w / 2, a)), (w / 2, -a), ("A", (0, -a - w / 2), (-w / 2, -a))], "xy"), "Esquisse_Platine")
    p.extrude_z("Platine", 0.0, t)
    p.sketch("front", [circ(0, 0, S["od"] / 2)], "Esquisse_Corps_Avant")
    p.extrude_z("Corps_avant", t, t + S["front"])
    p.sketch("front", [circ(0, 0, S["rear_od"] / 2)], "Esquisse_Corps_Arriere")
    p.extrude_z("Corps_arriere", -S["rear_body"], 0.0)
    p.sketch("front", [circ(0, 0, S["bore"] / 2)], "Esquisse_Alesage")
    p.cut_z("Alesage_contact", t + 1.0, t + S["front"] + 0.1)
    p.sketch("front", [circ(0, 0, S["pin"] / 2)], "Esquisse_Broche")
    p.extrude_z("Broche_RADSOK", t + 1.0, t + S["front"] - 1.0)
    a = math.radians(key_deg); ux, uy = math.sin(a), math.cos(a); vx, vy = -uy, ux
    rb, kw, kd = S["bore"] / 2, 1.4, 1.0
    pts = [(ux * (rb - kd) + vx * kw / 2, uy * (rb - kd) + vy * kw / 2), (ux * (rb + 0.2) + vx * kw / 2, uy * (rb + 0.2) + vy * kw / 2),
           (ux * (rb + 0.2) - vx * kw / 2, uy * (rb + 0.2) - vy * kw / 2), (ux * (rb - kd) - vx * kw / 2, uy * (rb - kd) - vy * kw / 2)]
    p.sketch("front", loop(pts, "xy"), "Esquisse_Clavette")
    p.extrude_z(f"Clavette_{int(key_deg)}deg", t + 1.0, t + S["front"])
    p.sketch("front", [circ(x, y, S["hole_d"] / 2) for x, y in S["holes"]], "Esquisse_Percages")
    p.cut_z("Percages_fixation", -0.1, t + 0.1)
    z0 = -S["rear_body"]
    if term == "T":
        d, L = S["stud"]
        p.sketch("front", [circ(0, 0, d / 2)], "Esquisse_Goujon")
        p.extrude_z(f"Goujon_M{int(d)}", z0 - L, z0)
    else:
        bw, bt, bl, bh = S["bus"]
        p.sketch("front", rect(-bw / 2, -bt / 2, bw / 2, bt / 2), "Esquisse_Patte_Bus_Bar")
        p.extrude_z("Patte_bus_bar", z0 - bl, z0 + 0.5)
        p.sketch("top", [circ(0, 0, bh / 2, z0 - bl + bw / 2 + 1.0)], "Esquisse_Trou_Bus_Bar")
        p.cut_through("Trou_bus_bar")
    p.write(OUT)
    return name
COL = {"O": "orange", "B": "noir", "R": "rouge"}
liste = []
for term in ("B", "T"):
    for k in ("1", "2"):
        for c in ("O", "B", "R"):
            n = f"SLPHIRM{term}PS{c}{k}{REV36}"; piece(n, S36, term, S36["keys"][k]); liste.append([n, c, term, "3.6"])
    for c, k in (("R", "0"), ("B", "1")):
        n = f"SLPIRB{term}PS{c}{k}"; piece(n, S80, term, S80["keys"][k]); liste.append([n, c, term, "8.0"])
json.dump(liste, open(OUT + "/liste.json", "w"))
print(len(liste), "pieces")
