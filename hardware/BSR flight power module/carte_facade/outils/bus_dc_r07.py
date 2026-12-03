"""Bus DC r07 : epine du bus DC prolongee vers le haut + coudes en cuivre vers la carte de controle et la PMP
(cartes tournees de 180 deg). Pieces dessinees dans le repere de l'assemblage (pose avec la transformation identite).
- Epine_DC_{Plus,Moins}_r07 : prolongement de la jambe verticale des barrettes r05 (z -222,1 -> -219,1, haut a y 26)
  (piece unique a fabriquer : barrette r05 rallongee) jusqu a y 30,05, plie vers l'avant en semelle horizontale (y 27,05 -> 30,05, jusqu'a z -207), Cu 3 mm, r int 3.
  La semelle recoit les coudes par-dessus, vis M4 verticales (taraudage M4 dans les 3 mm de la semelle).
- Coude_Ctrl_{Plus,Moins}_r07 : Cu 2 mm, r int 2 : pose sur la semelle (y 30,05 -> 32,05), descend devant les
  ecrous M8 (z -205 -> -203) puis passe sous la carte de controle (y 12,94 -> 14,94) jusqu'a JB1 / JB2.
- Coude_PMP_{Plus,Moins}_r07 : Cu 2 mm, plat : pose sur la semelle et sur la PMP (y 30,05 -> 32,05) jusqu'a JB3 / JB4.
Contrainte octogone (tole) : |x - 17,33| + y <= 67,18 et y <= 40."""
import os, math
from swgen import PartGen
from geo import loop, circ
OUT = "/mnt/user-data/outputs/macros_busdc_r07"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
XI = 17.33
def plie(pts, t, rin):
    """contour ferme (y, z) d'une tole pliee : pts = sommets (segments paralleles aux axes) d'une face ; l'epaisseur t
    est a gauche du sens de parcours ; rayon interieur rin, exterieur rin + t."""
    P = [tuple(map(float, p)) for p in pts]
    def unit(a, b):
        d = (b[0] - a[0], b[1] - a[1]); n = math.hypot(*d); return (d[0] / n, d[1] / n)
    left = lambda d: (-d[1], d[0])
    def side(o):
        out = []
        for i, p in enumerate(P):
            if i in (0, len(P) - 1):
                d = unit(P[0], P[1]) if i == 0 else unit(P[-2], P[-1]); l = left(d)
                out.append((p[0] + o * l[0], p[1] + o * l[1])); continue
            di, do = unit(P[i - 1], p), unit(p, P[i + 1]); li, lo = left(di), left(do)
            turn = di[0] * do[1] - di[1] * do[0]
            V = (p[0] + o * (li[0] + lo[0]), p[1] + o * (li[1] + lo[1]))
            inside = (o > 0) == (turn > 0)
            r = rin if inside else rin + t
            n = li if turn > 0 else (-li[0], -li[1])
            T1 = (V[0] - di[0] * r, V[1] - di[1] * r); T2 = (V[0] + do[0] * r, V[1] + do[1] * r)
            C = (T1[0] + n[0] * r, T1[1] + n[1] * r)
            u = (V[0] - C[0], V[1] - C[1]); k = math.hypot(*u); mid = (C[0] + u[0] / k * r, C[1] + u[1] / k * r)
            out.append(("ARC", T1, mid, T2))
        return out
    pts_out = []
    def emit(seq, rev):
        for it in (reversed(seq) if rev else seq):
            if isinstance(it[0], str):
                _, st, mid, en = it
                if rev: st, en = en, st
                pts_out.append(st); pts_out.append(("A", mid, en))
            else:
                pts_out.append(it)
    emit(side(0.0), False); emit(side(t), True)
    return pts_out
def pose(name, prof, x0, x1, holes_top=(), holes_front=()):
    p = PartGen(name, base=BASE)
    p.sketch("right", loop(prof, "yz"), "Esquisse_Profil_Plie")
    p.extrude_off("Tole_pliee", x0, x1 - x0)
    if holes_top:
        p.sketch("top", [("C", (x, 0.0, z), 2.25) for x, z in holes_top], "Esquisse_Trous_M4"); p.cut_through("Trous_M4")
    p.write(OUT)
Y_SEM = 30.05            # dessus de la semelle = dessus de la PMP
Z_DROP = -205.0          # face arriere de la descente des coudes de la carte de controle
# epines (Cu 3, r int 3) : face exterieure de parcours = face arriere (z -222,1) puis dessus de semelle
for pol, x0, x1 in (("Plus", -11.17, 13.33), ("Moins", 21.33, 49.83)):
    # parcours sur la face arriere / superieure : epaisseur vers la gauche = vers +z puis vers -y
    prof = plie([(21.5, -222.1), (Y_SEM, -222.1), (Y_SEM, -207.0)], 3.0, 3.0)   # recouvre le haut de la jambe r05 (y 21,5 -> 26, au-dessus du goujon M8 : y <= 21) : une seule piece a fabriquer
    pose(f"Epine_DC_{pol}_r07", prof, x0, x1)
# coudes carte de controle (Cu 2) : parcours sur la face du dessus / arriere, epaisseur vers l'interieur
VIS = {"Plus": (3.33, -213.0), "Moins": (41.83, -213.0)}
for pol, x0, x1, zend in (("Plus", -1.67, 8.33, -153.6), ("Moins", 33.83, 49.83, -150.6)):
    prof = plie([(Y_SEM + 2.0, -220.0), (Y_SEM + 2.0, Z_DROP + 2.0), (14.94, Z_DROP + 2.0), (14.94, zend)], 2.0, 2.0)
    pose(f"Coude_Ctrl_{pol}_r07", prof, x0, x1, holes_top=[VIS[pol], ((x0 + x1) / 2, zend + 5.5)])
for pol, x0, x1, zend, zpad in (("Plus", -11.17, -2.17, -154.1, -159.1), ("Moins", 21.33, 31.33, -181.6, -186.6)):
    prof = [(Y_SEM, -220.0), (Y_SEM, zend), (Y_SEM + 2.0, zend), (Y_SEM + 2.0, -220.0)]
    pose(f"Coude_PMP_{pol}_r07", prof, x0, x1, holes_top=[((x0 + x1) / 2, -213.0), ((x0 + x1) / 2, zpad)])
print(sorted(os.listdir(OUT)))
