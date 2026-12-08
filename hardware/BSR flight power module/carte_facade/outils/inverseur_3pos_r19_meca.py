"""r19 : mécanique de l'inverseur à trois positions (C&K 7211 K12 AV2), macros SolidWorks.

L'inverseur unique est centré entre les anciennes places de SW101 et SW102 : axe du canon en (30,28 ; -30,4) (repère
assemblage), KiCad (162,95 ; 130,4). Centré, son corps bipolaire (10 x 13, estimé) reste à 0,8 mm du logement du
surmoulage de la prise USB-C ; à la place de l'ancien SW101, il n'en serait qu'à 0,3 mm.
- CK_7211_K12_encombrement (13_inverseurs, neuve) : comme le 7101 (canon, levier K12 de 18,6 mm à 18°), corps 10 x 13 x
  8,9, deux rangées de 3 bornes AV2 (x ±2,54, pas 3,81) ; cotes ESTIMÉES, à caler sur le plan C&K. Modèle 3D de
  l'empreinte facade:CK_7211_K12_AV2_Vertical (lib/inverseurs.3dshapes).
- Capot_Facade_Octo : logements des corps de SW101 / SW102, trous des canons et trous d'ergot r17 rebouchés ;
  logement du 7211 (10,4 x 13,4), trou de canon O6,6 et trou d'ergot O2,4 borgne à 7,2 mm au-dessus de l'axe.
- Plaque_Fond_Octo : fente sous les deux rangées de bornes (8 x 10,6)."""
import os, math, json
from swgen import PartGen
from geo import loop, rect, rrect, circ
OUT = "/mnt/user-data/outputs/macros_r19"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
NAT = V4 + r"\02_reconstruction"; INV = V4 + r"\13_inverseurs"
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "inverseurs_r14.py")).read()
exec(src[src.index("class PartEdit"):src.index("def fini")])
liste = []
def fini(p): p.write(OUT); liste.append(p.name)
ANC = {"SW101": (24.9, -30.4), "SW102": (35.65, -30.4)}
X3, Y3 = 30.28, -30.4
Z_CORPS, Z_CANON, Z_F = 8.9, 16.0, 12.0
L_LEV, A_LEV = 18.6, math.radians(18.0)
R_ERGOT, D_ERGOT, PROF = 7.2, 2.4, 1.5

# ---------------- inverseur 7211 (repère KiCad de l'empreinte) ----------------
p = PartGen("CK_7211_K12_encombrement", base=INV)
pins = []
for xp in (-2.54, 2.54):
    for yp in (-3.81, 0.0, 3.81):
        pins += rect(xp - 0.4, yp - 0.25, xp + 0.4, yp + 0.25)
p.sketch("front", pins, "Esquisse_Bornes_AV2")
p.extrude_z("Bornes_AV2", -4.0, 0.5)
p.sketch("front", rrect(-5.0, -6.5, 5.0, 6.5, 0.4), "Esquisse_Corps")
p.extrude_z("Corps", 0.0, Z_CORPS)
p.sketch("front", [circ(0, 0, 3.175)], "Esquisse_Canon")
p.extrude_z("Canon_1_4_40", Z_CORPS, Z_CANON)
ay, az = -math.sin(A_LEV), math.cos(A_LEV)
ny, nz = math.cos(A_LEV), math.sin(A_LEV)
Q = lambda s, r: (s * ay + r * ny, Z_CANON + s * az + r * nz)
prof = [Q(0, 0), Q(0, 1.6), Q(1.0, 1.6), Q(1.0, 2.4), Q(6.5, 2.4), Q(6.5, 1.6), Q(18.0, 1.6), Q(L_LEV, 1.0), Q(L_LEV, 0)]
it = loop(prof, "yz") + [("CL", (0.0, *Q(-3.0, 0)), (0.0, *Q(L_LEV + 3.0, 0)))]
p.sketch("right", it, "Esquisse_Levier_K12")
p.revolve("Levier_K12_bague_verrouillage")
fini(p)

# ---------------- capot ----------------
p = PartEdit("Capot_Facade_Octo", base=NAT)
p.sketch("front", sum((rrect(x - 3.65, y - 6.7, x + 3.65, y + 6.7, 0.5) for x, y in ANC.values()), []), "Esquisse_Rebouchage_Logements_SW101_SW102")
p.extrude_z("Rebouchage_logements_SW101_SW102", 3.4, Z_CORPS + 0.1)
p.sketch("front", [circ(x, y, 3.35) for x, y in ANC.values()], "Esquisse_Rebouchage_Canons_SW101_SW102")
p.extrude_z("Rebouchage_canons_SW101_SW102", Z_CORPS, Z_F)
p.sketch("front", [circ(x, y + R_ERGOT, D_ERGOT / 2 + 0.05) for x, y in ANC.values()], "Esquisse_Rebouchage_Ergots_SW101_SW102")
p.extrude_z("Rebouchage_ergots_SW101_SW102", Z_F - PROF - 0.1, Z_F)
p.sketch("front", rrect(X3 - 5.2, Y3 - 6.7, X3 + 5.2, Y3 + 6.7, 0.5), "Esquisse_Logement_Inverseur_3_positions")
p.cut_z("Logement_inverseur_3_positions", 3.4, Z_CORPS + 0.1)
p.sketch("front", [circ(X3, Y3, 3.3)], "Esquisse_Trou_Canon_Inverseur_3_positions")
p.cut_z("Trou_canon_inverseur_3_positions", Z_CORPS, Z_F + 0.1)
p.sketch("front", [circ(X3, Y3 + R_ERGOT, D_ERGOT / 2)], "Esquisse_Ergot_Inverseur_3_positions")
p.cut_z("Ergot_inverseur_3_positions", Z_F - PROF, Z_F + 0.5)
fini(p)

# ---------------- plaque de fond ----------------
p = PartEdit("Plaque_Fond_Octo", base=NAT)
p.sketch("front", rrect(X3 - 4.0, Y3 - 5.3, X3 + 4.0, Y3 + 5.3, 0.8), "Esquisse_Fente_Bornes_Inverseur_3_positions")
p.cut_z("Fente_bornes_inverseur_3_positions", -5.3, -1.5)
fini(p)
json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
