"""Dissipateur a ailettes 80 x 38,5 mm, longueur 200 mm (plan fournisseur) :
semelle 11 mm, 2 parois exterieures, 17 ailettes de 1,4 mm, 18 fentes de 2,85 mm, profondeur des fentes 27,5 mm.
Origine : milieu du bas de la semelle, profil dans le plan de face, extrusion de 200 mm suivant +z.
Deux pieces :
- Dissipateur_80x38_5_L200 : la piece brute achetee (reference pour les ordres d'usinage) ;
- Dissipateur_Instrument : la meme piece + les usinages (CNC) faits pour l'instrument, ajoutes au fil des etapes.
  Usinage 1 : pans coupes a 45 deg du cote des ailettes pour suivre l'octogone de l'instrument (0,5 mm de jeu)."""
import math
from swgen import PartGen
from geo import loop
W, H, E = 80.0, 38.5, 11.0
FIN, SLOT, N = 1.4, 2.85, 18
WALL = (W - N * SLOT - (N - 1) * FIN) / 2       # 2,45 : paroi exterieure (2,5 au plan, 80 +- 0,3 au total)
L = 200.0
# position dans l'instrument (repere de l'assemblage, origine = axe du bouton) : ailettes vers le bas,
# bout des ailettes sur la face interieure du bas de la tole (y -40), face avant a z -20, vers l'arriere.
XI, Y_TIP, Z_AV = 17.33, -40.0, -20.0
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
p.write(OUT)
print("paroi", WALL, "K", K, "pans: de x =", K - H, "a y =", K - W / 2)
