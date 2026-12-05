"""r14 : commandes physiques en facade (inverseurs C&K 7101 K12 AV2), USB-C deplacee, macros SolidWorks.

Pieces neuves (dossier 13_inverseurs)
- CK_7101_K12_encombrement : inverseur C&K serie 7000 7101 (unipolaire, 2 positions verrouillees), levier verrouillable
  K12 (tirer pour basculer), bornes PC verticales AV2. Repere des modeles 3D KiCad : origine = axe du canon (borne 2),
  z 0 = dessus du circuit, levier en position basse (-y). Encombrement estime (plan C&K a confirmer) : corps 6,9 x 13 x
  8,9, canon 1/4-40 O6,35 de 7,1 mm, levier O3,2 / bague de verrouillage O4,8, 18,6 mm, incline de 18 deg, bornes
  0,8 x 0,5 sortant de 4 mm sous le circuit. Aussi modele 3D des empreintes SW101 a SW103 (lib/inverseurs.3dshapes).
- Capot_Rouge_SW103 : capot de protection rouge rabattable de la coupure propulsion (encombrement). Embase de 1,5 mm
  serree sur le canon de SW103 par l'ecrou avant (AF 7,92, 2,4 mm), charniere en haut (+y), capot ferme dessine :
  il ne se ferme que levier en bas (MARCHE) et le ramene en bas en se fermant. Repere : origine = axe du canon sur la
  face du capot (z 12 dans l'assemblage).
- Faisceau_USB_C (12_usb_c, regenere) : sortie de J106 a sa nouvelle place (pastilles en x 36,3 / 39,1 ; y -16 a -21,6),
  descente derriere la plaque de fond jusqu'a y -29,7, puis meme trajet qu'en r13.

Reprises (02_reconstruction, macros d'edition sur les pieces remises a l'etat d'avant r13 / d'avant r14)
- Capot_Facade_Octo : prise USB-C en (13 ; -34,8) (bossage, logement du corps, levre percee 10 x 4, logement du
  surmoulage) ; logements des corps des inverseurs (z 3,4 -> 9) et trous des canons O6,6 ; vis de tole du dessus
  deplacee de x 33 a x 38 (ancien logement d'insert rebouche, nouveau bossage et logement).
- Plaque_Fond_Octo : ouverture de J101 decalee de 5 mm vers la gauche (arretee avant le plot de H102) et prolongee
  jusqu'a la fiche de J107 ; fentes sous les bornes des inverseurs ; passage des fils de J106.
- Tole_Demi_Octo_Haut : trou fraise de la vis avant du dessus deplace de x 33 a x 38."""
import os, math, json
from swgen import PartGen
from geo import loop, rect, rrect, circ
OUT = "/mnt/user-data/outputs/macros_inter_r14"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
NAT = V4 + r"\02_reconstruction"; INV = V4 + r"\13_inverseurs"; US = V4 + r"\12_usb_c"
os.makedirs(OUT, exist_ok=True)
liste = []

class PartEdit(PartGen):
    """ouvre une piece existante, ajoute des fonctions, enregistre (piece + STEP)"""
    def macro(self):
        s = PartGen.macro(self)
        prt = f"{self.base}\\{self.name}.SLDPRT"
        new = ("    Set Part = swApp.OpenDoc6(\"" + prt + "\", 1, 1, \"\", e1, w1)\n"
               "    If Part Is Nothing Then\n        Lg \"FAIL|open\"\n        Exit Sub\n    End If\n"
               "    swApp.ActivateDoc3 Part.GetTitle, False, 0, e1\n"
               "    Lg \"init|vol=\" & Format(Vol(), \"0.000\") & \"|box=\" & BoxStr()")
        old = "    Set Part = swApp.NewDocument(swApp.GetUserPreferenceStringValue(8), 0, 0, 0)\n    If Part Is Nothing Then\n        Lg \"FAIL|newdoc\"\n        Exit Sub\n    End If"
        assert old in s
        s = s.replace(old, new)
        old2 = f'    bb = Part.Extension.SaveAs("{prt}", 0, 1, Nothing, e1, w1)'
        assert old2 in s
        s = s.replace(old2, "    Part.ForceRebuild3 False\n    bb = Part.Save3(1, e1, w1)")
        return s

def fini(p):
    p.write(OUT); liste.append(p.name)

# ---------------- geometrie commune ----------------
SW = {"SW101": (24.9, -30.4), "SW102": (35.65, -30.4), "SW103": (29.63, 32.0)}   # repere assemblage (axe du canon)
Z_CORPS, Z_CANON = 8.9, 16.0                     # dessus du corps, bout du canon (1/4-40, 7,1 mm)
L_LEV, A_LEV = 18.6, math.radians(18.0)          # levier K12, inclinaison
PX, PY = 13.0, -34.8                             # prise USB-C (J105)
VIS_HAUT_X = 38.0                                # vis de tole du dessus (avant : 33)
Z_F, Z_VIS, EP_T = 12.0, 6.25, 1.0

# ---------------- inverseur (repere KiCad) ----------------
p = PartGen("CK_7101_K12_encombrement", base=INV)
pins = []
for yp in (-3.81, 0.0, 3.81):
    pins += rect(-0.4, yp - 0.25, 0.4, yp + 0.25)
p.sketch("front", pins, "Esquisse_Bornes_AV2")
p.extrude_z("Bornes_AV2", -4.0, 0.5)
p.sketch("front", rrect(-3.45, -6.5, 3.45, 6.5, 0.4), "Esquisse_Corps")
p.extrude_z("Corps", 0.0, Z_CORPS)
p.sketch("front", [circ(0, 0, 3.175)], "Esquisse_Canon")
p.extrude_z("Canon_1_4_40", Z_CORPS, Z_CANON)
ay, az = -math.sin(A_LEV), math.cos(A_LEV)       # axe du levier (plan y z), vers le bas de la facade
ny, nz = math.cos(A_LEV), math.sin(A_LEV)
Q = lambda s, r: (s * ay + r * ny, Z_CANON + s * az + r * nz)
prof = [Q(0, 0), Q(0, 1.6), Q(1.0, 1.6), Q(1.0, 2.4), Q(6.5, 2.4), Q(6.5, 1.6), Q(18.0, 1.6), Q(L_LEV, 1.0), Q(L_LEV, 0)]
it = loop(prof, "yz") + [("CL", (0.0, *Q(-3.0, 0)), (0.0, *Q(L_LEV + 3.0, 0)))]
p.sketch("right", it, "Esquisse_Levier_K12")
p.revolve("Levier_K12_bague_verrouillage")
fini(p)

# ---------------- capot rouge de SW103 (repere : axe du canon, z 0 = face du capot) ----------------
p = PartGen("Capot_Rouge_SW103", base=INV)
p.sketch("front", rrect(-6.3, -9.5, 6.3, 7.0, 1.5), "Esquisse_Embase")
p.extrude_z("Embase", 0.0, 1.5)
p.sketch("front", [("POLY", (0, 0, 0), (0, 7.92 / math.sqrt(3), 0), 6)], "Esquisse_Ecrou_Avant")
p.extrude_z("Ecrou_avant_1_4_40", 1.5, 3.9)
p.sketch("front", rrect(-6.3, -9.5, 6.3, 5.5, 1.5), "Esquisse_Capot_Ferme")
p.extrude_z("Capot_ferme", 1.5, 24.0)
p.sketch("front", rrect(-4.8, -8.0, 4.8, 4.0, 1.0), "Esquisse_Interieur_Capot")
p.cut_z("Interieur_capot", 3.95, 22.5)
p.sketch("front", rect(-6.3, 5.5, 6.3, 7.0), "Esquisse_Charniere")
p.extrude_z("Charniere", 1.5, 5.0)
p.sketch("right", [("C", (0.0, 6.25, 3.5), 0.8)], "Esquisse_Axe_Charniere")
p.extrude_mid("Axe_charniere", 13.6)
p.sketch("front", [circ(0, 0, 3.25)], "Esquisse_Passage_Canon")
p.cut_z("Passage_canon", -0.1, 4.0)
fini(p)

# ---------------- faisceau USB-C (repere assemblage) ----------------
ZT0, ZT1 = -5.4, -9.1
CH_C = (54.18, -28.21)
q = math.sqrt(0.5)
NF = dict(y0=-1.0, ym=10.0, y1=22.0)
def prisme_rot(c, l_along, l_across):
    u, n = (q, q), (q, -q)
    a, b = l_along / 2, l_across / 2
    P = lambda s, t: (c[0] + u[0] * s + n[0] * t, c[1] + u[1] * s + n[1] * t)
    return loop([P(-a, -b), P(a, -b), P(a, b), P(-a, b)], "xy")
p = PartGen("Faisceau_USB_C", base=US)
segs = [
    ("Sortie_J106", rect(35.2, -22.7, 40.3, -14.9), -6.75, -1.65),      # 0,2 mm de jeu dans les coins du passage de la plaque
    ("Descente_derriere_plaque", rect(35.6, -29.7, 40.4, -14.7), ZT1, ZT0),
    ("Devant_ventilateur", rect(35.6, -29.7, 53.2, -26.0), ZT1, ZT0),
    ("Plongee_coin_bas_droit", prisme_rot(CH_C, 3.7, 2.3), -48.0, ZT0),
    ("Fente_flanc_droit_bas", rect(52.0, -28.2, 55.7, NF["y0"]), -48.0, -44.3),
    ("Fente_flanc_droit_haut", rect(52.3, NF["y1"], 56.0, 27.4), -50.7, -44.3),
    ("Sous_PMP", rect(33.5, 25.0, 55.0, 28.7), -50.7, -47.0),
    ("Entree_J10", rect(30.0, 28.7, 37.4, 32.0), -51.8, -47.3),
]
for nom, sk, z0, z1 in segs:
    p.sketch("front", sk, "Esquisse_" + nom)
    p.extrude_z(nom, z0, z1)
fini(p)

# ---------------- capot de facade (repris depuis Capot_Facade_Octo_avant_r13) ----------------
def prof_ins(pt, nrm, tr):
    (x, y), (nx, ny) = pt, nrm
    x0, y0 = x + nx * EP_T, y + ny * EP_T
    ux, uy = -ny, nx
    Qi = lambda t, r: (x0 - nx * t + ux * r, y0 - ny * t + uy * r)
    it = loop([Qi(t, r) for t, r in tr], "xy")
    it.append(("CL", (x0 + nx * 2, y0 + ny * 2, 0.0), (x0 - nx * 12, y0 - ny * 12, 0.0)))
    return it
INS_T = [(0.9, 0.0), (0.9, 1.75), (5.4, 1.75), (5.4, 1.3), (6.5, 1.3), (6.5, 0.0)]
p = PartEdit("Capot_Facade_Octo", base=NAT)
# prise USB-C (memes fonctions qu'en r13, deplacees ; bossage symetrique, logement du corps hors allegement)
p.sketch("front", rrect(5.0, PY - 4.5, PX + 7.4, PY + 4.5, 2.0), "Esquisse_Bossage_USB_C")
p.extrude_z("Bossage_prise_USB_C", 6.6, 8.0)
p.sketch("front", rrect(PX - 5.5, PY - 2.7, PX + 5.5, PY + 2.7, 1.0), "Esquisse_Logement_Corps_USB_C")
p.cut_z("Logement_corps_prise_USB_C", 3.4, 6.6)
p.sketch("front", rrect(PX - 6.4, PY - 3.5, PX + 6.4, PY + 3.5, 2.5), "Esquisse_Logement_Surmoulage_USB_C")
p.cut_z("Logement_surmoulage_USB_C", 7.3, Z_F + 0.1)
p.sketch("front", rrect(PX - 5.0, PY - 2.0, PX + 5.0, PY + 2.0, 1.5), "Esquisse_Ouverture_USB_C")
p.cut_z("Ouverture_prise_USB_C", 6.0, 7.4)
# vis de tole du dessus : ancien logement d'insert (x 33) rebouche, nouveau bossage et logement en x 38
p.sketch("front", rect(31.1, 34.3, 34.9, 40.0), "Esquisse_Rebouchage_Insert_Tole_3")
p.extrude_z("Rebouchage_insert_tole_3", 4.4, 8.2)
p.sketch("front", rect(VIS_HAUT_X - 3.5, 32.7, VIS_HAUT_X + 3.5, 40.0), "Esquisse_Bossage_Vis_Tole_Dessus_r14")
p.extrude_z("Bossage_vis_tole_dessus_r14", 3.5, 8.2)
p.sketch("front", prof_ins((VIS_HAUT_X, 40.0), (0.0, 1.0), INS_T), "Esquisse_Insert_Tole_Dessus_r14", plane_feat="Plan_vis_toles")
p.revolve("Logement_insert_tole_dessus_r14", cut=True)
# inverseurs : logement du corps (jeu 0,2) jusqu'au dessus du corps, trou du canon dans le plateau
p.sketch("front", sum((rrect(x - 3.65, y - 6.7, x + 3.65, y + 6.7, 0.5) for x, y in SW.values()), []), "Esquisse_Logements_Inverseurs")
p.cut_z("Logements_corps_inverseurs", 3.4, Z_CORPS + 0.1)
p.sketch("front", [circ(x, y, 3.3) for x, y in SW.values()], "Esquisse_Trous_Canons")
p.cut_z("Trous_canons_inverseurs", Z_CORPS, Z_F + 0.1)
fini(p)

# ---------------- plaque de fond (reprise depuis Plaque_Fond_Octo_avant_r13) ----------------
p = PartEdit("Plaque_Fond_Octo", base=NAT)
p.sketch("front", rect(23.4, -39.4, 28.7, -29.6), "Esquisse_Rebouchage_Ouverture_J101")
p.extrude_z("Rebouchage_ancienne_ouverture_J101", -5.2, -3.7)
p.sketch("front", loop([(2.8, -39.3), (23.6, -39.3), (23.6, -23.7), (11.6, -23.7), (11.6, -29.7), (2.8, -29.7)], "xy"),
         "Esquisse_Ouverture_J101_J107")
p.cut_z("Ouverture_J101_J107", -5.3, -1.5)
p.sketch("front", sum((rrect(x - 1.5, y - 5.3, x + 1.5, y + 5.3, 0.8) for x, y in SW.values()), []), "Esquisse_Fentes_Bornes_Inverseurs")
p.cut_z("Fentes_bornes_inverseurs", -5.3, -1.5)
p.sketch("front", rrect(34.6, -23.2, 40.9, -14.4, 1.2), "Esquisse_Passage_Faisceau_J106")
p.cut_z("Passage_faisceau_J106", -5.3, -1.5)
fini(p)

# ---------------- tole du haut : trou fraise de la vis avant du dessus ----------------
FRAISURE = [(-0.5, 0.0), (-0.5, 3.0), (0.0, 2.5), (1.05, 1.45), (1.6, 1.45), (1.6, 0.0)]
p = PartEdit("Tole_Demi_Octo_Haut", base=NAT)
p.raw('Set fe = FeatByName("Trou_fraise_3")')
p.raw("If fe Is Nothing Then")
p.raw('    Lg "FAIL|Trou_fraise_3 absent"')
p.raw("Else")
p.raw("    Part.ClearSelection2 True")
p.raw("    fe.Select2 False, 0")
p.raw('    Lg "ok|suppression Trou_fraise_3|" & Part.EditSuppress2()')
p.raw("End If")
p.sketch("front", prof_ins((VIS_HAUT_X, 40.0), (0.0, 1.0), FRAISURE), "Esquisse_Fraisure_Dessus_r14", plane_feat="Plan_vis_toles")
p.revolve("Trou_fraise_dessus_r14", cut=True)
fini(p)

json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
