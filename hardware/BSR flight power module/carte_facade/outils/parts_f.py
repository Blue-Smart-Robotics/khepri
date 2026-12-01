"""V4 'carte facade' : capot et plaque de fond refaits pour la carte facade KiCad 80 x 80 (centree sur l'instrument).
Reprend parts_e.py (V3). Repere inchange : origine = axe du bouton, z 0 = dessus du PCB, centre instrument a (XI, 0).
Changements :
- boitier 100 x 100 centre sur l'instrument (au lieu de 109,8 x 100 impose par le PCB SmartKnob de 81,2 mm) ;
- cavite pour le PCB 80 x 80 (1,6 mm) au lieu du PCB SmartKnob, plus de prise USB ni d'ergots de clipsage ;
- le module Waveshare 1,64" n'existe plus (sa carte est fusionnee dans la carte facade) : la dalle seule reste
  dans le capot, sa nappe descend vers J9 ; l'ancien logement de la carte devient un degagement pour la nappe ;
- plaque : 4 vis M2 en (0 ; +-29,8) et (53,83 ; +-36,5) (trous H101 a H104 de la carte), plots d'appui sous les
  vis seulement (plus d'anneau ni de bras : le STM32 et les jauges sont sous le PCB), ouvertures pour J101 (faisceau),
  l'ESP32-S3 (cable d'antenne) et les deux Tag-Connect (J103 STM32, J3 ESP32)."""
import math, os, json
from swgen import PartGen
from geo import loop, rect, rrect, circ, pol2, axis_z
OUT = "/mnt/user-data/outputs/macros_v4"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction"
os.makedirs(OUT, exist_ok=True)
built = []
def done(p):
    p.write(OUT); built.append(p.name)

EP = 3.0
Z_PB = 9.0
Z_F = Z_PB + EP
D_FAC = 79.6
R_BORE = 27.5
R_PANEL = 40.0
R_ROTOR = 16.0
XI = 17.33
BOX = 50.0
X0, X1 = XI - BOX, XI + BOX          # -32.67 .. 67.33 : boitier 100 x 100 centre sur l'instrument
Y0, Y1 = -BOX, BOX
CORNERS = [(X0 + 5.5, 45.5), (X0 + 5.5, -45.5), (X1 - 5.5, 45.5), (X1 - 5.5, -45.5)]
WALL = 2.0
Z_PLATE0, Z_PLATE1 = 3.5, 5.3
R_BC = 44.5
PANEL_HOLES = [(XI + R_BC * math.cos(math.radians(a)), R_BC * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
R_BOSS4, R_INS4, D_INS4 = 5.5, 2.8, 4.8
R_BOSS3, R_INS3 = 3.5, 2.0
Z_BOT = -3.7
# carte facade (KiCad) : 80 x 80, centre (XI, 0), 1,6 mm, dessus a z 0
T_PCB = 1.6
PX0, PX1, PY = XI - 40.0, XI + 40.0, 40.0
JEU = 0.3
SCREWS = [(0.0, 29.8), (0.0, -29.8), (53.83, 36.5), (53.83, -36.5)]     # H101..H104
# dalle 1,64" (inchangee depuis la V3)
VA_W = 22.34
XM = R_BORE + VA_W / 2
Z_MOD = Z_F - 1.5
Z_BAGUE_BAS = Z_F + 0.4
R_COUV = R_ROTOR + 0.5

# ---------------- Capot facade 80 (V4) ----------------
p = PartGen("Capot_Facade_80_V4", base=V4)
p.sketch("front", rrect(X0, Y0, X1, Y1, 5.0), "Esquisse_Contour_Boitier")
p.extrude_z("Corps", Z_BOT, Z_PLATE1)
# tout l'interieur sous la facade est vide jusqu'a z 3,5 (les parois font 2 mm)
p.sketch("front", rrect(X0 + WALL, Y0 + WALL, X1 - WALL, Y1 - WALL, 3.0), "Esquisse_Interieur")
p.cut_z("Evidement_interieur", Z_BOT, Z_PLATE0)
# pattes qui viennent appuyer sur le dessus du PCB (bords libres de composants), de z 0 a z 3,5
tabs = []
for (x0, y0, x1, y1) in [
        (PX0 - JEU - 1.0, -6.0, PX0 + 1.5, 6.0),                 # bord gauche, milieu
        (PX1 - 1.5, -12.0, PX1 + JEU + 1.0, -4.0),               # bord droit, sous J9
        (PX0 + 6.0, PY - 1.5, PX0 + 14.0, PY + JEU + 1.0),       # bord haut, a gauche
        (30.0, PY - 1.5, 44.0, PY + JEU + 1.0),                  # bord haut, a droite de J102
        (PX0 + 6.0, -PY - JEU - 1.0, PX0 + 14.0, -PY + 1.5),     # bord bas
        (32.0, -PY - JEU - 1.0, 44.0, -PY + 1.5)]:
    tabs += rect(x0, y0, x1, y1)
p.sketch("front", tabs, "Esquisse_Pattes_Appui_PCB")
p.extrude_z("Pattes_appui_PCB", 0.0, Z_PLATE0)
# cadre qui centre le PCB (jeu 0,3) sous z 0 : liaison paroi / bord du PCB
frame = rrect(X0 + WALL - 0.1, Y0 + WALL - 0.1, X1 - WALL + 0.1, Y1 - WALL + 0.1, 3.0) + rect(PX0 - JEU, -PY - JEU, PX1 + JEU, PY + JEU)
p.sketch("front", frame, "Esquisse_Cadre_PCB")
p.extrude_z("Cadre_centrage_PCB", -T_PCB, 0.0)
p.sketch("front", [circ(XI, 0, D_FAC / 2)], "Esquisse_Facade")
p.extrude_z("Facade_80", Z_PLATE1, Z_F)
p.sketch("front", rrect(X0, Y0, X1, Y1, 5.0) + rrect(X0 + WALL, Y0 + WALL, X1 - WALL, Y1 - WALL, 3.0), "Esquisse_Bord_Appui")
p.extrude_z("Bord_appui_tableau", Z_PLATE1, Z_PB)
p.sketch("front", [circ(x, y, R_BOSS4) for x, y in PANEL_HOLES], "Esquisse_Bossages_M4")
p.extrude_z("Bossages_fixation_tableau", Z_PLATE1, Z_PB)
p.sketch("front", [circ(x, y, R_BOSS3) for x, y in CORNERS], "Esquisse_Bossages_M3")
p.extrude_z("Bossages_vis_plaque", Z_BOT, Z_PLATE0)
p.sketch("front", [circ(XI, 0, D_FAC / 2 - 2.0)], "Esquisse_Allegement")
p.cut_z("Allegement_facade", Z_PLATE0, Z_PB - 1.0)
p.sketch("front", [circ(0, 0, R_BORE + 2.0), circ(0, 0, R_BORE)], "Esquisse_Paroi_Alesage")
p.extrude_z("Paroi_alesage", Z_PLATE0, Z_PB - 1.0)
p.sketch("front", [circ(x, y, R_INS4) for x, y in PANEL_HOLES], "Esquisse_Inserts_M4")
p.cut_z("Logements_inserts_M4", Z_PB - D_INS4, Z_PB)
p.sketch("front", [circ(x, y, R_INS3) for x, y in CORNERS], "Esquisse_Inserts_M3")
p.cut_z("Logements_inserts_M3", Z_BOT, Z_BOT + 6.5)
p.sketch("front", [circ(0, 0, R_BORE)], "Esquisse_Alesage")
p.cut_through("Alesage_bague")
p.sketch("front", [circ(0, 0, R_BORE + 0.5), circ(0, 0, R_COUV)], "Esquisse_Couverture_Sous_Bague")
p.extrude_z("Couverture_sous_bague", Z_PB, Z_F)
p.sketch("front", rect(X0 - 20, Y0 - 20, X1 + 20, Y1 + 20) + [circ(XI, 0, D_FAC / 2)], "Esquisse_Detourage_Facade")
p.cut_z("Detourage_facade_80", Z_PB, Z_F)
# degagement pour la nappe de la dalle 1,64" qui descend vers J9 (ancien logement de la carte Waveshare)
p.sketch("front", rrect(XM - 14.30 - 0.3, -23.30 - 0.3, XM + 14.32 + 0.3, 21.27 + 0.3, 3.0), "Esquisse_Degagement_Nappe_164")
p.cut_z("Degagement_nappe_164", Z_PLATE0, Z_MOD - 2.4)
# forme interieure de l'ancien boitier Waveshare (assise de la dalle, passages des nappes)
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

# ---------------- Plaque de fond (V4) ----------------
Z_PL0, Z_PL1 = -5.2, Z_BOT          # plaque 1,5 mm
Z_APPUI = -T_PCB                     # dessus des bras = dessous du PCB
p = PartGen("Plaque_Fond_100_V4", base=V4)
p.sketch("front", rrect(X0, Y0, X1, Y1, 5.0), "Esquisse_Plaque")
p.extrude_z("Plaque", Z_PL0, Z_PL1)
# appui du PCB seulement sous les 4 vis : le PCB reste libre de flechir entre les vis quand on appuie sur le bouton
# (jauges R143 a R146 sur le dessous, suivant Y). Rayon 2,3 sous H101/H102 pour ne pas toucher R143/R146.
pads = [circ(x, y, 2.3) for x, y in SCREWS[:2]] + [circ(x, y, 3.0) for x, y in SCREWS[2:]]
p.sketch("front", pads, "Esquisse_Plots_Appui")
p.extrude_z("Plots_appui_PCB", Z_PL1, Z_APPUI)
# logements d'ecrous M2 + passages de vis
hexes = []   # ecrous de H101/H102 a 0 deg, ceux de H103/H104 a 90 deg (orientation des ecrous de la visserie d'origine)
for i, (cx, cy) in enumerate(SCREWS):
    r0 = 0 if i < 2 else 90
    hexes += loop([(cx + 2.367 * math.cos(math.radians(r0 + 60 * k)), cy + 2.367 * math.sin(math.radians(r0 + 60 * k))) for k in range(6)], "xy")
p.sketch("front", hexes, "Esquisse_Logements_Ecrous")
p.cut_z("Logements_ecrous_M2", Z_PL0 - 0.1, Z_PL1 + 0.3)
p.sketch("front", [circ(x, y, 1.1) for x, y in SCREWS], "Esquisse_Passages_Vis")
p.cut_z("Passages_vis_M2", Z_PL0, Z_APPUI + 0.1)
# ouvertures : faisceau J101, ESP32 + cable d'antenne, Tag-Connect J103 (STM32) et J3 (ESP32)
opens = rrect(6.0, -39.3, 28.6, -29.7, 1.5)            # J101 (JST GH 12 vertical, fiche par dessous)
opens += rrect(29.7, 14.1, 47.6, 32.0, 1.5)            # U4 ESP32-S3-MINI-1U (connecteur d'antenne dessous)
opens += [circ(-11.7, -34.0, 5.5), circ(47.3, -25.0, 5.5)]   # J103 / J3 (TC2030)
opens += rrect(9.4, -22.7, 22.7, -9.4, 1.5)            # J104 (Molex 532610371 du moteur, sous le PCB comme sur le SmartKnob)
p.sketch("front", opens, "Esquisse_Ouvertures")
p.cut_z("Ouvertures_faisceau_programmation", Z_PL0 - 0.1, Z_APPUI + 0.1)
p.sketch("front", [circ(x, y, 1.7) for x, y in CORNERS], "Esquisse_Trous_M3")
p.cut_z("Trous_vis_M3", Z_PL0 - 0.1, Z_PL1 + 0.1)
done(p)
print(built, "X0", X0, "X1", X1, "CORNERS", CORNERS)
