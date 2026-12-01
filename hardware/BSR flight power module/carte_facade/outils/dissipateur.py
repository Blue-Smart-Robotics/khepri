"""Dissipateur a ailettes 80 x 38,5 mm, longueur 200 mm (plan fournisseur) :
semelle 11 mm, 2 parois exterieures, 17 ailettes de 1,4 mm, 18 fentes de 2,85 mm, profondeur des fentes 27,5 mm.
Origine : milieu du bas de la semelle, profil dans le plan de face, extrusion de 200 mm suivant +z.
Deux pieces :
- Dissipateur_80x38_5_L200 : la piece brute achetee (reference pour les ordres d'usinage) ;
- Dissipateur_Instrument : la meme piece + les usinages (CNC) faits pour l'instrument, ajoutes au fil des etapes.
  Usinage 1 : pans coupes a 45 deg du cote des ailettes pour suivre l'octogone de l'instrument (0,5 mm de jeu).
  Usinage 2 : 6 taraudages M2,5 (3 par flanc, dans la semelle) pour le visser a travers les toles."""
import math
from swgen import PartGen
from geo import loop
W, H, E = 80.0, 38.5, 11.0
FIN, SLOT, N = 1.4, 2.85, 18
WALL = (W - N * SLOT - (N - 1) * FIN) / 2       # 2,45 : paroi exterieure (2,5 au plan, 80 +- 0,3 au total)
L = 200.0
# position dans l'instrument (repere de l'assemblage, origine = axe du bouton) : ailettes vers le bas,
# semelle a cheval sur y 0 (bout des ailettes a y -35,5, 4,5 mm au-dessus de la tole du bas) pour que les vis
# des flancs soient a mi-hauteur de l'instrument ; face avant a z -20, vers l'arriere.
XI, Y_TIP, Z_AV = 17.33, -35.5, -20.0
C_OCT = 47.5 * math.sqrt(2)                      # |dx| + |dy| <= C_OCT : pans coupes interieurs de la tole
JEU = 0.5
OUT = "/mnt/user-data/outputs/macros_v4"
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
# piece retournee (rotation de 180 deg autour de x) : y_assemblage = (Y_TIP + H) - y, soit |y_ass| = y + 1,5 ;
# l'octogone impose |x| + |y_ass| <= C_OCT - jeu, donc on enleve la matiere ou |x| + y > K
K = C_OCT - JEU * math.sqrt(2) + (Y_TIP + H)
items = []
for s in (1, -1):
    a = (s * (K - H), H); b = (s * (W / 2), K - W / 2)
    items += loop([a, b, (s * (W / 2 + 5), K - W / 2), (s * (W / 2 + 5), H + 5), (s * (K - H), H + 5)], "xy")
p.sketch("front", items, "Esquisse_Pans_Coupes")
p.cut_through("Usinage_1_pans_coupes_octogone")
# Usinage 2 : taraudages M2,5 profondeur 6,5 dans les flancs, a y_ass 0 soit y = Y_TIP + H, a 50, 100 et 150 mm de l'avant
Y_T = Y_TIP + H
for k, zl in enumerate((50.0, 100.0, 150.0)):
    p.plane_offset(f"Plan_taraudage_{k+1}", "front", zl)
    it = []
    for s_ in (1, -1):
        x0 = s_ * W / 2
        it = loop([(x0 + s_ * 0.5, Y_T), (x0 + s_ * 0.5, Y_T + 1.6), (x0, Y_T + 1.6), (x0 - s_ * 0.35, Y_T + 1.25), (x0 - s_ * 6.5, Y_T + 1.25), (x0 - s_ * 6.5, Y_T)], "xy")   # chanfrein 0,35 x 45
        it.append(("CL", (x0 + s_ * 3, Y_T, 0.0), (x0 - s_ * 10, Y_T, 0.0)))
        nm = f"{k+1}_{'droit' if s_ > 0 else 'gauche'}"
        p.sketch("front", it, f"Esquisse_Taraudage_{nm}", plane_feat=f"Plan_taraudage_{k+1}")
        p.revolve(f"Usinage_2_taraudage_M2_5_{nm}", cut=True)
p.write(OUT)
print("paroi", WALL, "K", K, "pans: de x =", K - H, "a y =", K - W / 2)
