"""V4 octogone + toles : capot et plaque de fond au contour reel de l'instrument, toles de fermeture.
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
OUT = "/mnt/user-data/outputs/macros_v5"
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
# ---- toles de fermeture : 2 demi-toles de 1 mm, 200 mm de long depuis l'arriere du tableau (z 9 -> -191),
# symetriques par rotation de 180 deg autour de l'axe de l'instrument. Jonctions sur les cotes verticaux, a 10 mm
# des cassures : en haut a droite, en bas a gauche. Une vis fraisee par face (tete 5 mm, M2,5) dans un insert.
EP_T, L_T, Z_T0 = 1.0, 243.0, Z_PB - 0.1   # V5 : +24 mm (ventilateur passe a l'avant, connecteurs au fond)          # 0,1 mm de jeu avec l'arriere du tableau
JOINT = 10.0                      # jonction a 10 mm sous / au-dessus de la cassure
JEU_T = 0.5                       # jeu entre les deux toles
Z_VIS = 6.25                      # hauteur des vis de tole (milieu de la ceinture plastique z 3,5 -> 9)
def vis_tole():
    """(point sur la surface du plastique, normale sortante) des 5 vis de la tole du haut, repere bouton"""
    h = H; c = C
    q = math.sqrt(0.5)
    return [((XI - h, 22.2), (-1.0, 0.0)),                                 # cote gauche (partie longue)
            ((XI - (c - h) / 2 - h / 2 + 3.889, (c - h) / 2 + h / 2 + 3.889), (-q, q)),   # pan haut-gauche
            ((33.0, h), (0.0, 1.0)),                                       # dessus
            ((XI + (c - h) / 2 + h / 2 - 3.889, (c - h) / 2 + h / 2 + 3.889), (q, q)),    # pan haut-droit
            ((XI + h, 22.2), (1.0, 0.0))]                                  # cote droit (languette de 10 mm)
def rot180(p, n):
    return (2 * XI - p[0], -p[1]), (-n[0], -n[1])
VIS_T = vis_tole() + [rot180(p, n) for p, n in vis_tole()]
# ---- arriere : fond plastique visse a travers les toles, comme a l'avant (vis en miroir en z -> toles identiques)
Z_E = Z_T0 - L_T                  # bout arriere des toles (-251,1)
Z_FO = -228.0                     # face interieure du fond (V5 : 18 mm derriere le bout du dissipateur, z -210)
# ---- V5 : ventilateur juste derriere la facade, soufflant dans le dissipateur. Dissipateur, Drive et pile reculent
# de DZ = -33 mm. Un cadre imprime visse dans les toles (comme le fond) porte les 4 crochets qui tiennent le ventilateur.
DZ = -33.0
Z_VO = -40.0                      # face de sortie du ventilateur (vers le dissipateur, dont l'avant est a z -53)
Z_VI = Z_VO + 25.0                # face d'entree du ventilateur (-15) = face arriere du cadre
Z_CV0 = -7.0                      # face avant du cadre (1,8 mm derriere la plaque de fond de la facade)
Z_VIS_CV = (Z_CV0 + Z_VI) / 2     # vis de tole du cadre (-11)
Z_ADM = (-6.5, -12.5)             # fentes d'admission dans les toles, entre la plaque de facade et le cerceau du cadre
Z_ECH = (-212.0, -225.0)          # fentes d'echappement dans les toles, entre le dissipateur et le fond
Z_VIS_AR = Z_E + (Z_T0 - Z_VIS)   # vis de tole du fond, miroir des vis avant (-248,45)
# ---- dissipateur : 3 vis par cote (milieu et quarts de sa longueur), au milieu de la semelle fraisee (y -8,75) ;
# ailettes contre la tole du bas, dissipateur de 157 mm, z -20 -> -177. Les deux trous ne se correspondent plus par
# la rotation de 180 deg : deux toles differentes, la haute (repere de construction) et la basse (tournee de 180 deg).
Z_DIS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))["z_vis_dissipateur"]   # V5b : entre les embases de phase
Y_DIS = -8.75
VIS_D_HAUT = [((XI - H, Y_DIS), (-1.0, 0.0))]             # tole du haut : cote gauche
VIS_D_BAS = [rot180((XI + H, Y_DIS), (1.0, 0.0))]          # tole du bas : cote droit, ecrit dans le repere de construction
# ---- ventilateur clipse : ses coins sont recoupes a 2,5 mm de plus que les pans (face a 44,5 mm du centre) ;
# 4 crochets souples venus du fond passent dans ce jour et accrochent sa face d'entree (recouvrement 0,7 mm).
D_FAN = C / math.sqrt(2) - 3.0               # face des coins recoupes du ventilateur (44,5)
D_ARM0, D_ARM1, W_ARM = D_FAN + 0.3, D_FAN + 1.9, 8.0   # bras de 1,6 mm, 1,1 mm de jeu avec la tole pour s'ouvrir
D_LIP = D_FAN - 0.7                           # bec du crochet
T_LIP = 1.2
VA_W = 22.34
XM = R_BORE + VA_W / 2
Z_MOD = Z_F - 1.5
R_COUV = R_ROTOR + 0.5

R_PLI = 1.0                       # rayon interieur des pliages de la tole = rayon des coins du plastique
def octo_pts(off=0.0):
    h = H - off; c = C - off * math.sqrt(2)
    return [(h, c - h), (c - h, h), (-(c - h), h), (-h, c - h), (-h, -(c - h)), (-(c - h), -h), (c - h, -h), (h, -(c - h))]
def octo(off=0.0, cx=XI, cy=0.0, r=None):
    """contour octogonal decale vers l'interieur de off, coins arrondis (r = R_PLI - off, mini 0,3)"""
    r = max(0.3, R_PLI - off) if r is None else r
    v = octo_pts(off); n = len(v); pts = []
    tg = r * math.tan(math.radians(22.5))
    for i in range(n):
        p0, p1, p2 = v[i - 1], v[i], v[(i + 1) % n]
        d0 = ((p1[0] - p0[0]), (p1[1] - p0[1])); l0 = math.hypot(*d0); d0 = (d0[0] / l0, d0[1] / l0)
        d1 = ((p2[0] - p1[0]), (p2[1] - p1[1])); l1 = math.hypot(*d1); d1 = (d1[0] / l1, d1[1] / l1)
        a = (p1[0] - d0[0] * tg, p1[1] - d0[1] * tg); b = (p1[0] + d1[0] * tg, p1[1] + d1[1] * tg)
        bis = (d1[0] - d0[0], d1[1] - d0[1]); lb = math.hypot(*bis); bis = (bis[0] / lb, bis[1] / lb)
        k = r / math.cos(math.radians(22.5)) - r
        m = (p1[0] + bis[0] * k, p1[1] + bis[1] * k)
        pts += [(cx + a[0], cy + a[1]), ("A", (cx + m[0], cy + m[1]), (cx + b[0], cy + b[1]))]
    return loop(pts, "xy")
BIG = rect(XI - 80, -80, XI + 80, 80)

# ---------------- Capot (octogone) ----------------
# r13 : bossage, logement du surmoulage et ouverture de la prise USB-C (34 ; -27) ajoutes a la piece existante par
# usbc_r13.py (macro d'edition) : a reporter ici si le capot est regenere depuis cette macro.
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
bos = []
for (x, y), (nx, ny) in VIS_T:
    ux, uy = -ny, nx
    P = lambda t, w: (x - nx * t + ux * w, y - ny * t + uy * w)
    bos += loop([P(-0.5, -3.5), P(7.3, -3.5), P(7.3, 3.5), P(-0.5, 3.5)], "xy")
p.sketch("front", bos, "Esquisse_Bossages_Vis_Toles")
p.extrude_z("Bossages_vis_toles", Z_PLATE0, 8.2)
p.sketch("front", [circ(x, y, R_INS2) for x, y in SCREWS], "Esquisse_Inserts_M2_reprise")
p.cut_z("Logements_inserts_M2_reprise", -0.1, H_INS2)                 # les bossages de tole recoupaient H103/H104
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
p.plane_offset("Plan_vis_toles", "front", Z_VIS)
def prof(pt, nrm, tr, name):
    """profil de revolution (t vers l'interieur depuis la face exterieure de la tole, r) + axe"""
    (x, y), (nx, ny) = pt, nrm
    x0, y0 = x + nx * EP_T, y + ny * EP_T          # face exterieure de la tole
    ux, uy = -ny, nx
    Q = lambda t, r: (x0 - nx * t + ux * r, y0 - ny * t + uy * r)
    it = loop([Q(t, r) for t, r in tr], "xy")
    it.append(("CL", (x0 + nx * 2, y0 + ny * 2, 0.0), (x0 - nx * 12, y0 - ny * 12, 0.0)))
    return it
INS_T = [(0.9, 0.0), (0.9, 1.75), (5.4, 1.75), (5.4, 1.3), (6.5, 1.3), (6.5, 0.0)]
for i, (pt, nrm) in enumerate(VIS_T):
    p.sketch("front", prof(pt, nrm, INS_T, ""), f"Esquisse_Insert_Tole_{i+1}", plane_feat="Plan_vis_toles")
    p.revolve(f"Logement_insert_tole_{i+1}", cut=True)
done(p)

# ---------------- Plaque de fond (octogone) ----------------
Z_PL0, Z_PL1 = -5.2, -3.7
Z_APPUI = -T_PCB
# r13 : passage des fils de J106 (rrect 30,4 ; -36,6 -> 41,0 ; -30,9) ajoute par usbc_r13.py (macro d'edition)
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
def countersunk_screw(name, d, L, dk):
    """vis a tete fraisee 90 deg : dessus de tete a z 0, tige vers -z, longueur totale L"""
    q = PartGen(name)
    r = d / 2; k = (dk - d) / 2
    prof_ = loop([(0.0, -L), (r - 0.2, -L), (r, -L + 0.2), (r, -k), (dk / 2, 0.0), (0.0, 0.0)], "xz") + [axis_z()]
    q.sketch("top", prof_, "Esquisse_Profil_Vis")
    q.revolve("Corps_vis")
    q.sketch("front", [("POLY", (0, 0, 0), (0, 1.5 / math.sqrt(3), 0), 6)], "Esquisse_Empreinte")
    q.cut_z("Empreinte_hexagonale", -1.0, 0.0)
    done(q)
button_screw("Vis_M2x8_ISO7380", 2.0, 8.0, 3.5, 1.1, 1.3)
insert("Insert_M2_L3", 3.2, 2.0, 3.0)
countersunk_screw("Vis_F_M2_5x6", 2.5, 6.0, 5.0)
insert("Insert_M2_5_L4", 3.6, 2.5, 4.0)

# ---------------- Demi-tole de fermeture (tolerie SOLIDWORKS) ----------------
import sys
FLIP = "True" if "--flip" in sys.argv else "False"
TREV = "True" if "--trev" in sys.argv else "False"
def tole(nom, vis_d, decoupes=False, encoche=None):
    p = PartGen(nom)
    p.plane_offset("Plan_avant_tole", "front", Z_T0)
    h, c = H, C
    y_j = c - h - JOINT                       # jonction : 10 mm sous la cassure (cote droit) / au-dessus (cote gauche)
    path = [(XI + h, y_j + JEU_T / 2), (XI + h, c - h), (XI + c - h, h), (XI - (c - h), h), (XI - h, c - h), (XI - h, -y_j + JEU_T / 2)]
    items = [("L", (a[0], a[1], 0.0), (b[0], b[1], 0.0)) for a, b in zip(path[:-1], path[1:])]
    p.sketch("front", items, "Esquisse_Profil_Tole", plane_feat="Plan_avant_tole")
    p.raw("Part.ClearSelection2 True")
    p.raw("skf.Select2 False, 0")
    p.raw("Dim cba As Object")
    p.raw("Set cba = FM.CreateCustomBendAllowance")
    p.raw("cba.Type = 2")
    p.raw("cba.KFactor = 0.44")
    p.raw(f"Set fe = Nothing")
    p.raw(f"Set fe = FM.InsertSheetMetalBaseFlange2({EP_T/1000}, {TREV}, {R_PLI/1000}, {L_T/1000}, 0, {FLIP}, 0, 0, 0, cba, True, 1, 0.0001, 0.0005, 0.5, True, False, True, True)")
    p.raw('Call Report(fe, "Tole_de_base")')
    p.plane_offset("Plan_vis_toles", "front", Z_VIS)
    FRAISURE = [(-0.5, 0.0), (-0.5, 3.0), (0.0, 2.5), (1.05, 1.45), (1.6, 1.45), (1.6, 0.0)]
    for i, (pt, nrm) in enumerate(vis_tole()):
        p.sketch("front", prof(pt, nrm, FRAISURE, ""), f"Esquisse_Fraisure_{i+1}", plane_feat="Plan_vis_toles")
        p.revolve(f"Trou_fraise_{i+1}", cut=True)
    p.plane_offset("Plan_vis_fond", "front", abs(Z_VIS_AR), flip=True)
    for i, (pt, nrm) in enumerate(vis_tole()):
        p.sketch("front", prof(pt, nrm, FRAISURE, ""), f"Esquisse_Fraisure_Fond_{i+1}", plane_feat="Plan_vis_fond")
        p.revolve(f"Trou_fraise_fond_{i+1}", cut=True)
    p.plane_offset("Plan_vis_cadre_ventilateur", "front", abs(Z_VIS_CV), flip=True)
    for i, (pt, nrm) in enumerate(vis_tole()):
        p.sketch("front", prof(pt, nrm, FRAISURE, ""), f"Esquisse_Fraisure_Cadre_{i+1}", plane_feat="Plan_vis_cadre_ventilateur")
        p.revolve(f"Trou_fraise_cadre_{i+1}", cut=True)
    # fentes d'air (memes positions dans le repere de construction pour les deux toles) : cotes droits (|y| <= 13,5,
    # loin des vis a y 22,2) et plat du dessus (loin de la vis a dx 15,7) ; admission devant le ventilateur, echappement
    # entre le dissipateur et le fond
    for nom_f, (za, zb) in (("admission", Z_ADM), ("echappement", Z_ECH)):
        it = []
        for yc in (-12.0, -6.0, 0.0, 6.0, 12.0):
            it += loop([(yc - 1.5, za), (yc + 1.5, za), (yc + 1.5, zb), (yc - 1.5, zb)], "yz")
        p.sketch("right", it, f"Esquisse_Fentes_{nom_f}_cotes")
        p.cut_mid(f"Fentes_{nom_f}_cotes", 200.0)
        it = []
        for dx in (-21.0, -15.0, -9.0, -3.0, 3.0, 9.0):
            it += loop([(XI + dx - 1.5, za), (XI + dx + 1.5, za), (XI + dx + 1.5, zb), (XI + dx - 1.5, zb)], "xz")
        p.sketch("top", it, f"Esquisse_Fentes_{nom_f}_plat")
        p.cut_mid(f"Fentes_{nom_f}_plat", 200.0)
    for k, z in enumerate(Z_DIS):
        p.plane_offset(f"Plan_vis_dissipateur_{k+1}", "front", abs(z), flip=True)
        for i, (pt, nrm) in enumerate(vis_d):
            p.sketch("front", prof(pt, nrm, FRAISURE, ""), f"Esquisse_Fraisure_Dissipateur_{k+1}", plane_feat=f"Plan_vis_dissipateur_{k+1}")
            p.revolve(f"Trou_fraise_dissipateur_{k+1}", cut=True)
    if encoche:
        # V5b : encoche en L dans le coin bas-gauche de l'instrument pour loger les embases de phase et leurs fiches
        # coudees (rectangle dans le repere de construction de la tole, coupe suivant z sur la longueur de la rangee)
        (x0, y0, x1, y1), (za, zb) = encoche
        p.sketch("front", rect(x0, y0, x1, y1), "Esquisse_Encoche_Phases")
        p.cut_z("Encoche_embases_phases", zb, za)
    done(p)
_E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))["encoche_phases"]
_ZE = (_E["z0"], _E["z1"])
tole("Tole_Demi_Octo_Haut", VIS_D_HAUT, encoche=((XI + _E["dx0"], _E["y0"], XI + _E["dx1"], _E["y1"]), _ZE))
tole("Tole_Demi_Octo_Bas", VIS_D_BAS, encoche=((XI - _E["dx1"], -_E["y1"], XI - _E["dx0"], -_E["y0"]), _ZE))   # repere tourne de 180 deg

# ---------------- Fond arriere (plastique, octogone) : V5, face arriere de l'instrument ----------------
# DC (2 SurLok 8 mm) en haut, 3 Deutsch en bas, 3 traversees pneumatiques (Pt, TE, Ps) au-dessus des DC (r12, avant :
# 2 prises de pression sur les cotes) ; plus de ventilateur ni de fentes
# (l'air chaud sort par les fentes des toles entre le dissipateur et le fond).
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
p = PartGen("Fond_Arriere_Octo")
p.sketch("front", octo(), "Esquisse_Contour_Fond")
p.extrude_z("Fond", Z_E, Z_FO)
it = []
for _, dx, dy in CX["dc_ar"]:
    x, y = XI + dx, dy
    it += [circ(x, y, 9.2)] + [circ(x + sx * 10.5, y + sy * 10.5, 2.25) for sx in (1, -1) for sy in (1, -1)]
for _, dx, dy, kind in CX["dtm_ar"]:
    hx, hy = (7.0, 13.0) if kind == "long" else (7.0, 9.0)
    it += rect(XI + dx - hx, dy - hy, XI + dx + hx, dy + hy)
for _, dx, dy in CX["pression_ar"]:
    it.append(circ(XI + dx, dy, 2.15))           # r12 : O4,3 pour le filetage M4 des traversees (pneumatique_r12.py)
p.sketch("front", it, "Esquisse_Decoupes_Connecteurs")
p.cut_z("Decoupes_connecteurs_et_prises", Z_E - 1.0, Z_FO + 1.0)
# r09 : logements O5,6 x 5,1 des inserts M4 a chaud sous les platines des embases DC (vis M4x8 ISO 7380 par l'arriere)
p.sketch("front", [circ(XI + dx + sx * 10.5, dy + sy * 10.5, 2.8) for _, dx, dy in CX["dc_ar"] for sx in (1, -1) for sy in (1, -1)], "Esquisse_Inserts_M4_SurLok_DC")
p.cut_z("Logements_inserts_M4_SurLok_DC", Z_E - 0.1, Z_E + 5.1)
p.plane_offset("Plan_vis_fond", "front", abs(Z_VIS_AR), flip=True)
for i, (pt, nrm) in enumerate(VIS_T):
    p.sketch("front", prof(pt, nrm, INS_T, ""), f"Esquisse_Insert_Tole_{i+1}", plane_feat="Plan_vis_fond")
    p.revolve(f"Logement_insert_tole_{i+1}", cut=True)
done(p)

def bande(d0, d1, w):
    it = []
    for sx in (1, -1):
        for sy in (1, -1):
            n = (sx / math.sqrt(2), sy / math.sqrt(2)); u = (-n[1], n[0])
            Q = lambda d, t: (XI + n[0] * d + u[0] * t, n[1] * d + u[1] * t)
            it += loop([Q(d0, -w / 2), Q(d1, -w / 2), Q(d1, w / 2), Q(d0, w / 2)], "xy")
    return it
# ---------------- Cadre du ventilateur (plastique imprime) ----------------
# 10 bossages vises dans les toles (memes positions que la facade et le fond), un cerceau de 2 mm qui epouse la face
# d'entree du ventilateur, 4 crochets dans les coins recoupes qui accrochent sa face de sortie. Entre les bossages,
# l'air entre par les fentes des toles. Les coins (3 mm entre le ventilateur et les pans) restent libres pour la nappe
# facade -> carte de controle et le cable d'antenne, a cote des crochets.
R_CER = 38.0
cf = D_FAN * math.sqrt(2) - H
fan_oct = [(H, cf), (cf, H), (-cf, H), (-H, cf), (-H, -cf), (-cf, -H), (cf, -H), (H, -cf)]
p = PartGen("Cadre_Ventilateur")
p.sketch("front", loop([(XI + a_, b_) for a_, b_ in fan_oct], "xy") + [circ(XI, 0, R_CER)], "Esquisse_Cerceau")
p.extrude_z("Cerceau", Z_VI, Z_VI + 2.0)
bos = []
for (x, y), (nx, ny) in VIS_T:
    ux, uy = -ny, nx
    Pq = lambda t, w: (x - nx * t + ux * w, y - ny * t + uy * w)
    bos += loop([Pq(-0.5, -3.5), Pq(7.3, -3.5), Pq(7.3, 3.5), Pq(-0.5, 3.5)], "xy")
p.sketch("front", bos, "Esquisse_Bossages_Vis_Toles")
p.extrude_z("Bossages_vis_toles", Z_VI, Z_CV0)
p.sketch("front", bande(D_ARM0, D_ARM1, W_ARM), "Esquisse_Bras_Clips")
p.extrude_z("Bras_clips_ventilateur", Z_VO - T_LIP, Z_VI + 2.0)
p.sketch("front", bande(D_LIP, D_ARM0 + 0.01, W_ARM), "Esquisse_Becs_Clips")
p.extrude_z("Becs_clips_ventilateur", Z_VO - T_LIP, Z_VO + 0.6)
p.sketch("front", BIG + octo(), "Esquisse_Detourage_Octogone")
p.cut_z("Detourage_octogone", Z_VO - 5.0, Z_CV0 + 1.0)
p.plane_offset("Plan_vis_cadre", "front", abs(Z_VIS_CV), flip=True)
for i, (pt, nrm) in enumerate(VIS_T):
    p.sketch("front", prof(pt, nrm, INS_T, ""), f"Esquisse_Insert_Tole_{i+1}", plane_feat="Plan_vis_cadre")
    p.revolve(f"Logement_insert_tole_{i+1}", cut=True)
done(p)

# ---------------- Prise de pression (raccord cannele M5, tube 4 mm) : REMPLACEE en r12 par Traversee_Pneumatique ----------------
# (pneumatique_r12.py : embout 5 mm dehors, embout O1,93 dedans, ecrou M4). Gardee pour reconstruire les revisions anterieures.
q = PartGen("Raccord_Pression_M5")
q.sketch("front", [("POLY", (0, 0, 0), (0, 8.0 / math.sqrt(3), 0), 6)], "Esquisse_Six_Pans")
q.extrude_z("Six_pans_8", -4.0, 0.0)
q.sketch("front", [circ(0, 0, 2.5)], "Esquisse_Filetage")
q.extrude_z("Filetage_M5", 0.0, 5.0)
q.sketch("front", [circ(0, 0, 2.0)], "Esquisse_Cannelure")
q.extrude_z("Embout_cannele_4", -14.0, -4.0)
q.sketch("front", [circ(0, 0, 1.0)], "Esquisse_Percage")
q.cut_z("Percage_2", -15.0, 6.0)
done(q)
print(built)
