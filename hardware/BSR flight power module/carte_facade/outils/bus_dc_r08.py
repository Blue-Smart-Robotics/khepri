"""Bus DC r08 : pile (carte de controle + PMP) reculee de 16,45 mm (bord arriere a z -208,4, 0,5 mm devant le bout des goujons M8) vers les connecteurs batterie, PMP retournee.
Pieces dans le repere de l'assemblage (pose avec la transformation identite).
- Epine_DC_{Plus,Moins}_r08 : barrette r05 rallongee (y 21,5 -> 28,54) et pliee vers l'avant en semelle (Cu 3 mm,
  r int 3, y 28,54 -> 31,54, jusqu'a z -195), largeur de la jambe r05. La PMP repose directement sur la semelle :
  ses pastilles JB3 / JB4 (face du dessous) contre le cuivre, vis M4 par le dessus taraudees dans la semelle.
  Encoche dans le pli pour laisser descendre le coude de la carte de controle a cote de l'ecrou M8.
- Coude_Ctrl_{Plus,Moins}_r08 : Cu 2 mm ; patte sur la semelle (derriere la PMP, vis M4 verticale), descente dans la
  bande libre entre l'ecrou M8 et le bord de la jambe, contre la face de l'epine, puis plaque sous la carte de
  controle (y 12,94 -> 14,94) jusqu'a JB1 / JB2.
- Tole_Encoche_Phases_L : 3e tole (1 mm) en L qui ferme l'encoche des embases de phase : aile horizontale entre le
  dessous de la semelle du dissipateur et les platines des embases (trous O13 + 2 x M3 par embase), aile verticale
  contre la paroi de l'encoche, joue arriere a z -212. Les embases et leurs fiches descendent de 1 mm."""
import os, math, json
from swgen import PartGen
from geo import loop, circ
from bus_dc_r07 import plie
OUT = "/mnt/user-data/outputs/macros_busdc_r08"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
XI = 17.33
Y_SEM = 31.54                      # dessus de la semelle = dessous de la PMP
Z_SEM1 = -195.0                    # bout avant de la semelle (la PMP commence a z -208,4)
LEG = {"Plus": (-7.17, 13.33), "Moins": (21.33, 41.83)}
BANDE = {"Plus": (8.6, 13.1), "Moins": (21.5, 26.2)}        # bande libre a cote de l'ecrou M8, devant l'epine
PAD = {"Plus": (3.33, -175.55), "Moins": (45.83, -172.55)}     # JB1 / JB2 de la carte de controle (pile r08)
VIS = {"Plus": (5.0, -215.5), "Moins": (29.0, -215.5)}       # vis M4 patte / semelle
VIS_PMP = {"Plus": (-1.17, -201.55), "Moins": (32.33, -201.55)} # JB3 / JB4 de la PMP
def body(name):
    return PartGen(name, base=BASE)
for pol in ("Plus", "Moins"):
    x0, x1 = LEG[pol]; b0, b1 = BANDE[pol]
    p = body(f"Epine_DC_{pol}_r08")
    p.sketch("right", loop(plie([(21.5, -222.1), (Y_SEM, -222.1), (Y_SEM, Z_SEM1)], 3.0, 3.0), "yz"), "Esquisse_Profil_Plie")
    p.extrude_off("Epine_semelle", x0, x1 - x0)
    p.sketch("top", loop([(b0 - 0.3, -219.1), (b1 + 0.3, -219.1), (b1 + 0.3, -214.5), (b0 - 0.3, -214.5)], "xz"), "Esquisse_Encoche_Coude")
    p.cut_through("Encoche_passage_coude")
    p.sketch("top", [("C", (x, 0.0, z), 1.65) for x, z in (VIS[pol], VIS_PMP[pol])], "Esquisse_Taraudages_M4")
    p.cut_through("Taraudages_M4")
    p.write(OUT)
    # coude de la carte de controle
    p = body(f"Coude_Ctrl_{pol}_r08")
    vx, vz = VIS[pol]
    tx0, tx1 = min(b0, vx - 4.5), max(b1, vx + 4.5)
    p.sketch("top", loop([(tx0, -219.1), (tx1, -219.1), (tx1, -211.5), (tx0, -211.5)], "xz"), "Esquisse_Patte")
    p.extrude_off("Patte_sur_semelle", Y_SEM, 2.0)
    # descente : profil plie (y, z) dans la bande, face arriere contre l'epine (z -219,1)
    prof = plie([(12.94, -208.0), (12.94, -219.1), (Y_SEM + 2.0, -219.1), (Y_SEM + 2.0, -213.0)], 2.0, 2.0)
    p.sketch("right", loop(prof, "yz"), "Esquisse_Descente")
    p.extrude_off("Descente", b0, b1 - b0)
    px, pz = PAD[pol]
    poly = [(b0, -212.0), (b1, -212.0), (b1, pz - 10.0)]
    if px + 4.5 > b1: poly += [(px + 4.5, pz - 10.0), (px + 4.5, pz + 5.5), (min(b0, px - 4.5), pz + 5.5)]
    else: poly += [(max(b1, px + 4.5), pz - 10.0), (max(b1, px + 4.5), pz + 5.5), (px - 4.5, pz + 5.5), (px - 4.5, pz - 10.0), (b0, pz - 10.0)]
    p.sketch("top", loop(poly, "xz"), "Esquisse_Plaque_Sous_Carte")
    p.extrude_off("Plaque_sous_carte", 12.94, 2.0)
    p.sketch("top", [("C", (vx, 0.0, vz), 2.25), ("C", (px, 0.0, pz), 2.25)], "Esquisse_Trous_M4")
    p.cut_through("Trous_M4")
    p.write(OUT)
# ---- 3e tole : L qui ferme l'encoche des embases de phase
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
EN = CX["encoche_phases"]
XW = XI + EN["dx1"]               # paroi de l'encoche (-0,57)
X_COTE = XI - 40.0 + 0.5          # cote interieur de l'octogone (-22,67) + 0,5 de jeu
Y_PL = -12.5                      # dessous de la semelle du dissipateur
Z0, Z1 = EN["z0"], EN["z1"]      # -61,9 ; -212
T, R = 1.0, 1.0
p = PartGen("Tole_Encoche_Phases_L", base=BASE.replace("10_connecteurs\\Colonnes", "02_reconstruction"))
# profil (x, y) : face superieure de l'aile horizontale puis face de la paroi ; epaisseur vers l'interieur de l'encoche
prof = plie([(Y_PL, X_COTE), (Y_PL, XW), (-39.5, XW)], T, R)     # coordonnees (y, x) -> esquisse "front" en (x, y)
prof_xy = [((q[1], q[0]) if not isinstance(q[0], str) else (q[0], (q[1][1], q[1][0]), (q[2][1], q[2][0]))) for q in prof]
p.sketch("front", loop(prof_xy, "xy"), "Esquisse_Profil_L")
p.extrude_z("Tole_L", Z1, Z0)
ph = [(XI + dx, z) for _, z, dx in CX["phases"]]
p.sketch("top", [("C", (x, 0.0, z), 6.6) for x, z in ph] + [("C", (x + s * 6.5, 0.0, z + s * 6.5), 1.7) for x, z in ph for s in (1, -1)],
         "Esquisse_Trous_Embases")
p.cut_through("Trous_embases_et_M3")
p.sketch("front", loop([(X_COTE, -39.5), (XW - T, -39.5), (XW - T, Y_PL - T), (X_COTE, Y_PL - T)], "xy"), "Esquisse_Joue_Arriere")
p.extrude_z("Joue_arriere", Z1, Z1 + T)
p.write(OUT)
print(sorted(os.listdir(OUT)))
