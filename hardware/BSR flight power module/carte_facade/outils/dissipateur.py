"""Dissipateur a ailettes 80 x 38,5 mm, longueur 200 mm (plan fournisseur) :
semelle 11 mm, 2 parois exterieures, 17 ailettes de 1,4 mm, 18 fentes de 2,85 mm, profondeur des fentes 27,5 mm.
Origine : milieu du bas de la semelle, profil dans le plan de face, extrusion de 200 mm suivant +z.
Deux pieces :
- Dissipateur_80x38_5_L200 : la piece brute achetee (reference pour les ordres d'usinage) ;
- Dissipateur_Instrument : la meme piece + les usinages (CNC) faits pour l'instrument, ajoutes au fil des etapes.
  Usinage 0 : mise a longueur 157 mm au bout des oreilles de la plaque ODrive (21,5 mm de chaque bout).
  Usinage 1 : pans coupes a 45 deg du cote des ailettes pour suivre l'octogone de l'instrument (0,5 mm de jeu).
  Usinage 2 : 6 taraudages M2,5 (3 par flanc, dans la semelle) pour le visser a travers les toles.
  Usinage 4 : passages des liaisons de puissance (colonnes cuivre vers la BSR Drive) et fentes des faisceaux Deutsch.
  Usinage 3 : sur la face du haut de la semelle, le relief de la plaque dissipatrice ODrive de l'E-dolly
  (157 x 51 x 6,5 : plateau des MOSFET, poches, 10 bossages perces pour l'ODrive), dessus des bossages = semelle brute."""
import math, json, os
from swgen import PartGen
from geo import loop
W, H, E = 80.0, 38.5, 11.0
FIN, SLOT, N = 1.4, 2.85, 18
WALL = (W - N * SLOT - (N - 1) * FIN) / 2       # 2,45 : paroi exterieure (2,5 au plan, 80 +- 0,3 au total)
L = 200.0
# position dans l'instrument (repere de l'assemblage, origine = axe du bouton) : ailettes vers le bas,
# ailettes contre la tole du bas (y -40) ; semelle brute de y -12,5 a -1,5, fraisee a -5 (usinage 3) ;
# vis des flancs au milieu de la semelle fraisee (y -8,75) ; face avant a z -20, vers l'arriere.
XI, Y_TIP, Z_AV = 17.33, -40.0, -20.0
C_OCT = 47.5 * math.sqrt(2)                      # |dx| + |dy| <= C_OCT : pans coupes interieurs de la tole
JEU = 0.5
OUT = "/mnt/user-data/outputs/macros_v5"
def profil(p):
    x0 = -W / 2
    pts = [(x0, 0.0), (-x0, 0.0), (-x0, H)]
    x = -x0 - WALL
    for i in range(N):
        pts += [(x, H), (x, E), (x - SLOT, E), (x - SLOT, H)]
        x -= SLOT + FIN
    pts += [(x0, H)]
    p.sketch("front", loop(pts, "xy"), "Esquisse_Profil_Dissipateur")
p = PartGen("Dissipateur_80x38_5_L200", base=r"C:\Users\amass\Desktop\Smart Knob Facade\Dissipateur")
profil(p); p.extrude_z("Extrusion_200", 0.0, L); p.write(OUT)
# ---- piece usinee pour l'instrument ----
p = PartGen("Dissipateur_Instrument", base=r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction")
profil(p); p.extrude_z("Brut_extrusion_200", 0.0, L)
L_I = 157.0                                       # longueur de la plaque ODrive, oreilles comprises
Z_C0, Z_C1 = (L - L_I) / 2, (L + L_I) / 2         # 21,5 -> 178,5
p.sketch("front", [("L", (x0_, y0_, 0.0), (x1_, y1_, 0.0)) for (x0_, y0_), (x1_, y1_) in
                   (((-50, -10), (50, -10)), ((50, -10), (50, 50)), ((50, 50), (-50, 50)), ((-50, 50), (-50, -10)))], "Esquisse_Mise_a_longueur")
p.cut_z("Usinage_0_mise_a_longueur_avant", -1.0, Z_C0)
p.plane_offset("Plan_bout_arriere", "front", Z_C1)
p.sketch("front", [("L", (x0_, y0_, 0.0), (x1_, y1_, 0.0)) for (x0_, y0_), (x1_, y1_) in
                   (((-50, -10), (50, -10)), ((50, -10), (50, 50)), ((50, 50), (-50, 50)), ((-50, 50), (-50, -10)))], "Esquisse_Mise_a_longueur_arriere", plane_feat="Plan_bout_arriere")
p.cut_dir("Usinage_0_mise_a_longueur_arriere", 30.0, flip=True)
# piece retournee (rotation de 180 deg autour de x) : y_assemblage = (Y_TIP + H) - y ;
# l'octogone impose |x| + |y_ass| <= C_OCT - jeu, donc on enleve la matiere ou |x| + y > K
K = C_OCT - JEU * math.sqrt(2) + (Y_TIP + H)
items = []
for s in (1, -1):
    a = (s * (K - H), H); b = (s * (W / 2), K - W / 2)
    items += loop([a, b, (s * (W / 2 + 5), K - W / 2), (s * (W / 2 + 5), H + 5), (s * (K - H), H + 5)], "xy")
p.sketch("front", items, "Esquisse_Pans_Coupes")
p.cut_through("Usinage_1_pans_coupes_octogone")
# Usinage 2 : taraudages M2,5 profondeur 6,5 dans les flancs, a y_ass -8,75 (milieu de la semelle fraisee), au milieu et aux quarts de la longueur
Y_T = (Y_TIP + H) + 8.75
_CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
for k, zl in enumerate([1.5 + _CX.get("DZ", 0.0) - z for z in _CX["z_vis_dissipateur"]]):   # V5b : entre les embases de phase
    p.plane_offset(f"Plan_taraudage_{k+1}", "front", zl)
    it = []
    for s_ in (1, -1):
        x0 = s_ * W / 2
        it = loop([(x0 + s_ * 0.5, Y_T), (x0 + s_ * 0.5, Y_T + 1.6), (x0, Y_T + 1.6), (x0 - s_ * 0.35, Y_T + 1.25), (x0 - s_ * 6.5, Y_T + 1.25), (x0 - s_ * 6.5, Y_T)], "xy")   # chanfrein 0,35 x 45
        it.append(("CL", (x0 + s_ * 3, Y_T, 0.0), (x0 - s_ * 10, Y_T, 0.0)))
        nm = f"{k+1}_{'droit' if s_ > 0 else 'gauche'}"
        p.sketch("front", it, f"Esquisse_Taraudage_{nm}", plane_feat=f"Plan_taraudage_{k+1}")
        p.revolve(f"Usinage_2_taraudage_M2_5_{nm}", cut=True)
# Usinage 3 : relief de la plaque ODrive (reference E-dolly, plaque_odrive_niveaux.json = contours de chaque niveau).
# Repere plaque (xr, yr, zr) : zr vers l'ODrive. Ici zr -> vers le haut de l'instrument (-y local), xr -> vers l'arriere
# (+z local), yr -> -x local (rotation, pas de symetrie). Niveau zr -> profondeur 6,5 - zr sous la semelle brute.
NIV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plaque_odrive_niveaux.json")))
Z_PL = L / 2                                     # plaque centree sur la longueur du dissipateur
H_PL = 6.5
DX_PL = 1.33                                     # decalage lateral : centre la carte de controle (80 mm) entre les toles
def M3(pt): return (-pt[1] + DX_PL, 0.0, Z_PL + pt[0])
def conv(items):
    out = []
    for it in items:
        if it[0] == "L": out.append(("L", M3(it[1]), M3(it[2])))
        elif it[0] == "A": out.append(("A", M3(it[1]), M3(it[2]), M3(it[3])))
        elif it[0] == "C": out.append(("C", M3(it[1]), it[2]))
    return out
def faces(z): return [f for f in NIV if abs(f["z"] - z) < 1e-3]
def loops(fs, outer_only=False):
    it = []
    for f in fs:
        for lp in f["loops"]:
            if outer_only and not lp["outer"]: continue
            it += conv(lp["items"])
    return it
XS = [pt[k][0] for f in NIV for lp in f["loops"] for pt in [it[1:] for it in lp["items"]] for k in range(len(pt)) if isinstance(pt[k], list)]
YS = [pt[k][1] for f in NIV for lp in f["loops"] for pt in [it[1:] for it in lp["items"]] for k in range(len(pt)) if isinstance(pt[k], list)]
x0, x1, y0, y1 = min(XS), max(XS), min(YS), max(YS)
# la plaque de base de la piece E-dolly (niveaux 0 a 3) est le dissipateur lui-meme : la fraise s'arrete au niveau 3
# sur toute la face du haut ; ne depassent que le plateau des MOSFET et les bossages ; poches et percages gardes.
Z_STOP = 3.0
box = [("L", a_, b_) for a_, b_ in (((-W / 2 - 5, 0.0, Z_C0 - 5), (W / 2 + 5, 0.0, Z_C0 - 5)), ((W / 2 + 5, 0.0, Z_C0 - 5), (W / 2 + 5, 0.0, Z_C1 + 5)),
                                   ((W / 2 + 5, 0.0, Z_C1 + 5), (-W / 2 - 5, 0.0, Z_C1 + 5)), ((-W / 2 - 5, 0.0, Z_C1 + 5), (-W / 2 - 5, 0.0, Z_C0 - 5)))]
p.sketch("top", box, "Esquisse_Usinage_3_surfacage")
p.cut_dir("Usinage_3a_surfacage_face_haut", H_PL - Z_STOP, flip=True)
p.plane_offset("Plan_plaque_niveau_3", "top", H_PL - Z_STOP)
p.sketch("top", loops(faces(5.0)), "Esquisse_Plaque_plateau", plane_feat="Plan_plaque_niveau_3")
p.extrude_dir("Usinage_3b_plateau_MOSFET", 2.0, flip=True)
p.sketch("top", loops(faces(6.5), outer_only=True), "Esquisse_Plaque_bossages", plane_feat="Plan_plaque_niveau_3")
p.extrude_dir("Usinage_3c_bossages_ODrive", 3.5, flip=True)
p.sketch("top", loops(faces(1.0)), "Esquisse_Plaque_poches")
p.cut_dir("Usinage_3d_poches", H_PL - 1.0, flip=True)
p.sketch("top", loops([f for f in faces(3.0) if f["area"] < 50]), "Esquisse_Plaque_percages")
p.cut_dir("Usinage_3e_taraudages_M3_prof6", 6.0, flip=True)   # zone filetee M3 (D3 au modele) sur 6 mm : vis M3x8 de la Drive, 5,1 mm en prise
CENT_M3 = [(-58, 20.8), (-58, -2.8), (63, -2.8), (63, 20.8), (-15.5, 20.8), (-15.5, -2.8), (23, -2.8), (23, 20.8), (67.5, -21.2), (-68, -21.2)]
p.sketch("top", [("C", M3(c), 1.25) for c in CENT_M3], "Esquisse_Avant_trous_M3")
p.cut_dir("Usinage_3h_avant_trous_M3_D2_5", 8.5, flip=True)   # avant-trou D2,5 jusqu'a 8,5 mm
# Usinage 3f : degagements pour la BSR Drive v3.7 (la plaque d'origine etait faite pour l'ODrive v3.6) :
# deux composants de 6,8 x 6 x 2,65 mm (un par axe) debordent de 2,5 mm de leurs encoches dans le plateau,
# et un petit composant de 0,6 mm tombe sous le bord d'un bossage. Reperes plaque, marge 0,5 mm.
def rr_pl(x0, y0, x1, y1, r):
    c_ = r * (1 - math.sqrt(0.5))
    pts = [(x0 + r, y0), (x1 - r, y0), ("A", (x1 - c_, y0 + c_), (x1, y0 + r)), (x1, y1 - r), ("A", (x1 - c_, y1 - c_), (x1 - r, y1)),
           (x0 + r, y1), ("A", (x0 + c_, y1 - c_), (x0, y1 - r)), (x0, y0 + r), ("A", (x0 + c_, y0 + c_), (x0 + r, y0))]
    out = []; cur = pts[0]
    for q in pts[1:] + [pts[0]]:
        if q[0] == "A": out.append(("A", M3(cur), M3(q[1]), M3(q[2]))); cur = q[2]
        else: out.append(("L", M3(cur), M3(q))); cur = q
    return out
p.sketch("top", rr_pl(-53.1, -1.5, -44.1, 5.5, 2.0) + rr_pl(9.8, -1.5, 18.8, 5.8, 2.0), "Esquisse_Degagements_BSR_v3_7")
p.cut_dir("Usinage_3f_degagements_composants_BSR_Drive", H_PL - 3.0, flip=True)
p.sketch("top", [("C", M3((25.95, -4.45)), 1.4)], "Esquisse_Degagement_bossage")
p.cut_dir("Usinage_3g_degagement_sous_bossage", 0.9, flip=True)
# Usinage 4 : passages verticaux (axe y) pour les colonnes de cuivre phases / DC, lamages cote ailettes pour le corps
# des embases SurLok, fentes oblongues pour les faisceaux Deutsch qui remontent a cote du bord de la Drive.
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
zl = lambda za: 1.5 + CX.get("DZ", 0.0) - za             # z assemblage -> z local (V5 : face avant du brut a z_ass 1,5 + DZ)
ph = [(dx, zl(z)) for _, z, dx in CX["phases"]]
# V5b : encoche en L sous la semelle (ailettes enlevees) pour les embases et leurs fiches coudees ; embases plaquees
# sous la semelle (y_ass -12,5), corps arriere dans un alesage Ø13 qui traverse la semelle, 2 taraudages M3 par platine.
EN = CX["encoche_phases"]; Y_SEM = -1.5 - EN["y1"]                       # 11 : dessous de la semelle (repere local)
p.plane_offset("Plan_dessous_semelle", "top", Y_SEM)
p.sketch("top", loop([(EN["dx0"], zl(EN["z0"])), (EN["dx1"], zl(EN["z0"])), (EN["dx1"], zl(EN["z1"])), (EN["dx0"], zl(EN["z1"]))], "xz"),
         "Esquisse_Encoche_Phases", plane_feat="Plan_dessous_semelle")
p.cut_dir("Usinage_4a_encoche_embases_phases", 35.0, flip=True)
p.sketch("top", [("C", (x, 0.0, z), 6.5) for x, z in ph], "Esquisse_Alesages_Embases")
p.cut_through("Usinage_4b_alesages_corps_embases")
# r09 : le repere du dissipateur est tourne de 180 deg autour de x (z local = -31,5 - z assemblage) : pour tomber sous les
# percages des platines (x +- 6,5 ; z +- 6,5 dans l'assemblage) il faut (x +- 6,5 ; z local -+ 6,5). Avant r09 les avant-trous
# etaient sur l'autre diagonale (corrige dans la piece par sw_usinages_r09.py : Usinage_4c supprime, Usinage_4c2).
# r11 : platines 3,6 mm elargies a 21 x 21, trous a +- 7,5 (tetes M3 hors du corps avant O14 des embases) -> Usinage_4c3
# (fait dans la piece par sw_usinages_r11.py : Usinage_4c2 supprime). Encoche elargie jusqu'a x_ass 1,53 (Usinage_4e,
# sw_diss_r11c / r11e.py) : le bord tombe de la tole du bas (paroi, ex-piece Tole_Encoche_Phases_L) occupe x_ass
# -0,37 -> 0,43 (conge de pli jusqu'a 1,03) et traversait une ailette (3 166 mm3) ; 0,5 mm de jeu.
R_PL, X_PAROI = 7.5, 1.53
p.sketch("top", [("C", (x + sx * R_PL, 0.0, z - sx * R_PL), 1.25) for x, z in ph for sx in (1, -1)], "Esquisse_Taraudages_Platines", plane_feat="Plan_dessous_semelle")
p.cut_dir("Usinage_4c3_taraudages_M3_platines", 6.5)
xe0, xe1 = EN["dx1"] - 0.2, X_PAROI - CX["XI"]
p.sketch("top", loop([(xe0, zl(EN["z0"])), (xe1, zl(EN["z0"])), (xe1, zl(EN["z1"])), (xe0, zl(EN["z1"]))], "xz"),
         "Esquisse_Encoche_Paroi_Tole", plane_feat="Plan_dessous_semelle")
p.cut_dir("Usinage_4e_encoche_paroi_tole", 35.0, flip=True)
# V5 : DC et Deutsch passent sur le fond arriere -> plus de poches DC ni de fentes de faisceaux dans les ailettes

print("plaque bbox", x0, x1, y0, y1, "faces z1", len(faces(1.0)), "trous", len([f for f in faces(3.0) if f["area"] < 50]))
p.write(OUT)
print("paroi", WALL, "K", K, "pans: de x =", K - H, "a y =", K - W / 2)
