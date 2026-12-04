"""Bus DC r08b : une barrette continue par polarite, en boucle "carree" vue de cote (remplace epine + coude visses) :
jambe r05 prolongee vers le haut (z -222,1 -> -219,1), retour vers l'avant sous la PMP retournee (dessus a y 32,0 =
dessous de la PMP, pastille JB3 / JB4 de la PMP vissee dessus), descente entre les deux cartes, puis pied qui revient
vers l'arriere sur la borne CMS REDCUBE M4 (h 3) de la carte de controle (dessous du pied a y 20,0).
Cu 3 mm, rayon interieur 2. Trou O9 dans la partie haute au-dessus de chaque vis du pied (passage de la vis et du
tournevis avant la pose de la PMP).
+ 3e tole en L de l'encoche des phases, avec joues avant et arriere decoupees a 45 deg comme l'octogone de l'instrument.
Repere de l'assemblage ; cartes : z = -29,55 - Y_KiCad, x = 161,33 - X_KiCad."""
import os, json
from swgen import PartGen
from geo import loop
from bus_dc_r07 import plie
OUT = "/mnt/user-data/outputs/macros_busdc_r08b"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
NAT = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\02_reconstruction"
os.makedirs(OUT, exist_ok=True)
XI = 17.33
zY = lambda Y: -29.55 - Y
xX = lambda X: 161.33 - X
Y_HAUT, Y_PIED, T, R = 32.0, 20.0, 3.0, 2.0     # dessous de la PMP / dessus des bornes REDCUBE (pile r08 sur entretoises 14 + 15 mm)
B = {  # bande X KiCad, Y de la face avant de la descente, Y du bout du pied, borne REDCUBE (X, Y), pastille PMP (X, Y)
    "Plus":  dict(X=(152.0, 163.0), Yd=138.5, Yp=150.0, rc=(158.0, 146.0), pmp=(157.5, 156.0)),
    "Moins": dict(X=(119.5, 140.0), Yd=151.0, Yp=165.0, rc=(127.5, 160.0), pmp=(137.0, 160.0))}   # PMP avancee de 12 mm
for pol, d in B.items():
    x0, x1 = sorted((xX(d["X"][0]), xX(d["X"][1])))
    prof = plie([(21.5, -222.1), (Y_HAUT, -222.1), (Y_HAUT, zY(d["Yd"])), (Y_PIED, zY(d["Yd"])), (Y_PIED, zY(d["Yp"]))], T, R)
    p = PartGen(f"Barrette_DC_Boucle_{pol}_r08", base=BASE)
    p.sketch("right", loop(prof, "yz"), "Esquisse_Profil_Boucle")
    p.extrude_off("Barrette_boucle", x0, x1 - x0)
    rx, rz = xX(d["rc"][0]), zY(d["rc"][1]); px, pz = xX(d["pmp"][0]), zY(d["pmp"][1])
    p.sketch("top", [("C", (rx, 0.0, rz), 4.5)], "Esquisse_Acces_Vis_Pied"); p.cut_off("Acces_vis_pied_O9", Y_HAUT + 0.5, 4.0)
    p.sketch("top", [("C", (rx, 0.0, rz), 2.25)], "Esquisse_Trou_Pied"); p.cut_off("Trou_vis_pied_O4_5", Y_PIED + 3.5, 4.0)
    p.sketch("top", [("C", (px, 0.0, pz), 1.65)], "Esquisse_Taraudage_PMP"); p.cut_off("Taraudage_M4_PMP", Y_HAUT + 0.5, 4.0)
    p.write(OUT)
    print(pol, "x", round(x0, 2), round(x1, 2), "descente z", zY(d["Yd"]), "pied z", zY(d["Yp"]), "borne", (round(rx, 2), rz), "PMP", (round(px, 2), pz))
# ---- 3e tole en L
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
EN = CX["encoche_phases"]
XW = XI + EN["dx1"]; TL = 1.0
X_COTE, Y_BAS = XI - 40.0 + 0.5, -40.0 + 0.5
Y_PL = -12.5
Z0, Z1 = EN["z0"], EN["z1"]
K = 47.5 * 2 ** 0.5 - 0.5 * 2 ** 0.5           # pans coupes interieurs de la tole, 0,5 mm de jeu
# r11 : piece abandonnee (retiree de l'assemblage) -> paroi, aile et joues pliees dans Tole_Demi_Octo_Bas (bords tombes)
p = PartGen("Tole_Encoche_Phases_L", base=NAT)
prof = plie([(Y_PL, X_COTE), (Y_PL, XW), (Y_BAS, XW)], TL, 1.0)
prof_xy = [((q[1], q[0]) if not isinstance(q[0], str) else (q[0], (q[1][1], q[1][0]), (q[2][1], q[2][0]))) for q in prof]
p.sketch("front", loop(prof_xy, "xy"), "Esquisse_Profil_L")
p.extrude_z("Tole_L", Z1, Z0)
ph = [(XI + dx, z) for _, z, dx in CX["phases"]]
p.sketch("top", [("C", (x, 0.0, z), 6.6) for x, z in ph] + [("C", (x + s * 6.5, 0.0, z + s * 6.5), 1.7) for x, z in ph for s in (1, -1)], "Esquisse_Trous_Embases")
p.cut_through("Trous_embases_et_M3")
xb = XI - (K + Y_BAS)                            # coin du pan coupe sur le fond
yc = -(K - (XI - X_COTE))                        # coin du pan coupe sur le cote
joue = [(X_COTE, Y_PL - TL), (XW - TL, Y_PL - TL), (XW - TL, Y_BAS), (xb, Y_BAS), (X_COTE, yc)]
p.sketch("front", loop(joue, "xy"), "Esquisse_Joue_Arriere_45")
p.extrude_z("Joue_arriere", Z1, Z1 + TL)
p.sketch("front", loop(joue, "xy"), "Esquisse_Joue_Avant_45")
p.extrude_z("Joue_avant", Z0 - TL, Z0)
p.write(OUT)
print("joue", [(round(a, 2), round(b, 2)) for a, b in joue])
