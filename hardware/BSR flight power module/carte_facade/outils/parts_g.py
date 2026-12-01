"""V4 octogone : capot et plaque de fond au contour reel de l'instrument.
Contour = carre de 80 mm aux coins coupes a 45 deg, 95 mm entre pans coupes opposes (l'instrument fait 97 mm,
une tole de fermeture vient autour). Meme contour pour le PCB, le capot (sous la facade) et la plaque de fond.
La facade reste un disque de 79,6 mm qui affleure dans le trou de 80 mm du tableau.
Repere inchange : origine = axe du bouton, z 0 = dessus du PCB, centre de l'instrument a (XI, 0).
Assemblage : 4 vis M2 x 8 ISO 7380 passees par-dessous (tetes dans des lamages de la plaque) traversent la
plaque, ses plots d'appui et le PCB (trous H101 a H104) et se vissent dans 4 inserts M2 noyes dans des
bossages du capot. Plus de vis M3 ni d'ecrous. Les vis M4 du tableau se vissent directement dans le capot
(avant-trous de 3,5 mm pour vis a former) : un insert M4 ne tient plus dans les pans coupes."""
import math, os, json
from swgen import PartGen
from geo import loop, rect, rrect, circ, pol2, axis_z
OUT = "/mnt/user-data/outputs/macros_v4"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction"
os.makedirs(OUT, exist_ok=True)
built = []
def done(p):
    p.base = V4; p.write(OUT); built.append(p.name)

EP = 3.0
Z_PB = 9.0
Z_F = Z_PB + EP
D_FAC = 79.6
R_BORE = 27.5
R_ROTOR = 16.0
XI = 17.33
H = 40.0                          # demi-largeur entre cotes droits
DIAG = 95.0                       # distance entre pans coupes opposes
C = DIAG / 2 * math.sqrt(2)       # |dx| + |dy| <= C sur les pans coupes
WALL = 2.0
Z_PLATE0, Z_PLATE1 = 3.5, 5.3
R_BC = 44.5
PANEL_HOLES = [(XI + R_BC * math.cos(math.radians(a)), R_BC * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
R_BOSS4, R_PILOT4 = 5.5, 1.75
T_PCB = 1.6
SCREWS = [(0.0, 29.8), (0.0, -29.8), (52.33, 18.0), (51.33, -18.0)]     # H101..H104 (KiCad 132,67/70,2 ; 132,67/129,8 ; 185/82 ; 184/118)
R_BOSS2, R_INS2, H_INS2 = 3.0, 1.6, 4.2      # insert M2 (diametre 3,2, longueur 3) + bout de vis, bossage de 4,5 mm
VA_W = 22.34
XM = R_BORE + VA_W / 2
Z_MOD = Z_F - 1.5
R_COUV = R_ROTOR + 0.5

def octo(off=0.0, cx=XI, cy=0.0):
    """contour octogonal decale vers l'interieur de off"""
    h = H - off; c = C - off * math.sqrt(2)
    v = [(h, c - h), (c - h, h), (-(c - h), h), (-h, c - h), (-h, -(c - h)), (-(c - h), -h), (c - h, -h), (h, -(c - h))]
    return loop([(cx + x, cy + y) for x, y in v], "xy")
BIG = rect(XI - 80, -80, XI + 80, 80)

# ---------------- Capot (octogone) ----------------
p = PartGen("Capot_Facade_Octo")
p.sketch("front", octo(), "Esquisse_Contour_Octogone")
p.extrude_z("Corps", Z_PLATE0, Z_PLATE1)
p.sketch("front", [circ(XI, 0, D_FAC / 2)], "Esquisse_Facade")
p.extrude_z("Facade_80", Z_PLATE1, Z_F)
p.sketch("front", octo() + octo(WALL), "Esquisse_Bord_Appui")
p.extrude_z("Bord_appui_tableau", Z_PLATE1, Z_PB)
p.sketch("front", [circ(x, y, R_BOSS4) for x, y in PANEL_HOLES], "Esquisse_Bossages_M4")
p.extrude_z("Bossages_fixation_tableau", Z_PLATE1, Z_PB)
p.sketch("front", [circ(x, y, R_BOSS2) for x, y in SCREWS], "Esquisse_Bossages_M2")
p.extrude_z("Bossages_vis_M2", 0.0, Z_PLATE0 + 1.0)
p.sketch("front", [circ(XI, 0, D_FAC / 2 - 2.0)], "Esquisse_Allegement")
p.cut_z("Allegement_facade", Z_PLATE0, Z_PB - 1.0)
p.sketch("front", [circ(0, 0, R_BORE + 2.0), circ(0, 0, R_BORE)], "Esquisse_Paroi_Alesage")
p.extrude_z("Paroi_alesage", Z_PLATE0, Z_PB - 1.0)
p.sketch("front", [circ(x, y, R_PILOT4) for x, y in PANEL_HOLES], "Esquisse_Avant_Trous_M4")
p.cut_z("Avant_trous_M4", Z_PB - 6.0, Z_PB)
p.sketch("front", [circ(x, y, R_INS2) for x, y in SCREWS], "Esquisse_Inserts_M2")
p.cut_z("Logements_inserts_M2", -0.1, H_INS2)
p.sketch("front", [circ(0, 0, R_BORE)], "Esquisse_Alesage")
p.cut_z("Alesage_bague", Z_PLATE0, Z_F + 1.0)
p.sketch("front", [circ(x, y, R_BOSS2) for x, y in SCREWS[:2]], "Esquisse_Bossages_M2_haut")
p.extrude_z("Bossages_vis_M2_haut", Z_PLATE0, Z_PLATE0 + 1.0)       # haut des bossages H101/H102, recoupe par l'alesage
p.sketch("front", [circ(x, y, R_INS2) for x, y in SCREWS[:2]], "Esquisse_Inserts_M2_haut")
p.cut_z("Logements_inserts_M2_haut", Z_PLATE0 - 0.1, H_INS2)
p.sketch("front", [circ(0, 0, R_BORE + 0.5), circ(0, 0, R_COUV)], "Esquisse_Couverture_Sous_Bague")
p.extrude_z("Couverture_sous_bague", Z_PB, Z_F)
p.sketch("front", rect(XI - 80, -80, XI + 80, 80) + [circ(XI, 0, D_FAC / 2)], "Esquisse_Detourage_Facade")
p.cut_z("Detourage_facade_80", Z_PB, Z_F)
p.sketch("front", BIG + octo(), "Esquisse_Detourage_Octogone")
p.cut_z("Detourage_octogone", -1.0, Z_PB)                             # bossages M4 recoupes par les pans coupes
p.sketch("front", rrect(XM - 14.30 - 0.3, -23.30 - 0.3, XM + 14.32 + 0.3, 21.27 + 0.3, 3.0), "Esquisse_Degagement_Nappe_164")
p.cut_z("Degagement_nappe_164", Z_PLATE0 + 1.0, Z_MOD - 2.4)
CASE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "case_layers.json")))
def case_items(loops):
    it = []
    for L in loops:
        for s_ in L["items"]:
            if s_[0] == "C":
                it.append(circ(s_[1][0] + XM, s_[1][1], s_[2]))
            elif s_[0] == "L":
                it.append(("L", (s_[1][0] + XM, s_[1][1], 0.0), (s_[2][0] + XM, s_[2][1], 0.0)))
            else:
                it.append(("A", (s_[1][0] + XM, s_[1][1], 0.0), (s_[2][0] + XM, s_[2][1], 0.0), (s_[3][0] + XM, s_[3][1], 0.0)))
    return it
for key, nom in (("L12", "Assise_dalle"), ("L3", "Cadre_dalle"), ("L4", "Plancher_nappes"), ("L5", "Passages_composants")):
    lay = CASE[key]
    p.sketch("front", case_items(lay["holes"]), "Esquisse_" + nom)
    p.cut_z(nom, Z_MOD + lay["z0"], min(Z_MOD + lay["z1"], Z_F))
done(p)

# ---------------- Plaque de fond (octogone) ----------------
Z_PL0, Z_PL1 = -5.2, -3.7
Z_APPUI = -T_PCB
p = PartGen("Plaque_Fond_Octo")
p.sketch("front", octo(), "Esquisse_Plaque")
p.extrude_z("Plaque", Z_PL0, Z_PL1)
pads = [circ(x, y, 2.3) for x, y in SCREWS[:2]] + [circ(x, y, 3.0) for x, y in SCREWS[2:]]
p.sketch("front", pads, "Esquisse_Plots_Appui")
p.extrude_z("Plots_appui_PCB", Z_PL1, Z_APPUI)
p.sketch("front", [circ(x, y, 1.1) for x, y in SCREWS], "Esquisse_Passages_Vis")
p.cut_z("Passages_vis_M2", Z_PL0 - 0.1, Z_APPUI + 0.1)
p.sketch("front", [circ(x, y, 2.0) for x, y in SCREWS], "Esquisse_Lamages")
p.cut_z("Lamages_tetes_M2", Z_PL0 - 0.1, Z_PL0 + 1.2)
opens = rrect(6.0, -39.3, 28.6, -29.7, 1.5)            # J101 (faisceau)
opens += rrect(29.7, 14.1, 47.6, 32.0, 1.5)            # U4 ESP32-S3-MINI-1U (cable d'antenne)
opens += rrect(9.4, -22.7, 22.7, -9.4, 1.5)            # J104 (moteur)
opens += [circ(-7.32, -28.9, 4.0), circ(47.3, -25.0, 5.5)]   # Tag-Connect J103 (STM32) et J3 (ESP32)
p.sketch("front", opens, "Esquisse_Ouvertures")
p.cut_z("Ouvertures_faisceau_programmation", Z_PL0 - 0.1, Z_APPUI + 0.1)
done(p)

# ---------------- Visserie ----------------
def button_screw(name, d, L, dk, k, s):
    """vis a tete bombee ISO 7380 : face d'appui a z = -k, tete au-dessus, tige vers -z"""
    q = PartGen(name)
    r = d / 2
    prof = loop([(0.0, -k - L), (r - 0.3, -k - L), (r, -k - L + 0.3), (r, -k), (dk / 2, -k), (dk / 2, -k + 0.3),
                 ("A", (0.8 * dk / 2, -0.35 * k), (0.5 * dk / 2, 0.0)), (0.0, 0.0)], "xz") + [axis_z()]
    q.sketch("top", prof, "Esquisse_Profil_Vis")
    q.revolve("Corps_vis")
    q.sketch("front", [("POLY", (0, 0, 0), (0, s / math.sqrt(3), 0), 6)], "Esquisse_Empreinte")
    q.cut_z("Empreinte_hexagonale", -0.6 * k, 0.0)
    done(q)
def insert(name, od, d, L):
    q = PartGen(name)
    q.sketch("front", [circ(0, 0, od / 2), circ(0, 0, d / 2)], "Esquisse_Insert")
    q.extrude_z("Insert", 0.0, L)
    done(q)
button_screw("Vis_M2x8_ISO7380", 2.0, 8.0, 3.5, 1.1, 1.3)
insert("Insert_M2_L3", 3.2, 2.0, 3.0)
print(built)
