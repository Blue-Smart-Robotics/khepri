# -*- coding: utf-8 -*-
"""Petit cache rouge de la coupure SW103 (r28) : charniere EN HAUT, il bascule au-dessus du tableau de bord ; levier simple, sans verrou.
Repere local : origine = axe du canon sur la face du capot de facade ; x a droite, y vers le haut, z vers le pilote.
La face avant du couvercle est un cylindre centre sur la charniere : elle ne peut pas accrocher le levier en s'ouvrant, et ferme elle ne laisse de place
qu'au levier en haut (MARCHE). Inverseur C&K 7101SYC : corps 12,7 x 6,86 x 8,89, canon 1/4-40 de 8,89, levier de 10,67 au-dessus du canon (cotes publiees).
SUPPOSE : pivot du levier au ras du corps, course +-12,5 deg ; essaye de 10 a 15 deg."""
import sys; sys.path.insert(0, "/home/claude/work/cad3")
from base import *
import numpy as np, shapely.geometry as sg, shapely.affinity as sa
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec; from OCP.TopLoc import TopLoc_Location
from garde import texte, fleche, solide, MC
XC = 17.33; P0 = (29.63, 32.0, 12.0); X_ = (1, 0, 0); Z_ = (0, 0, 1)
HY, HZ, RN = 9.6, 2.9, 2.6                          # charniere, rayon de l'oeil
RI, EP, XI = 15.9, 1.4, 5.2                         # rayon interieur de la face avant, paroi, demi-largeur interieure
ROUGE, NOIR, INOX, GRIS, BLANC = (.78, .07, .07), (.12, .12, .13), (.80, .81, .83), (.72, .73, .75), (.96, .96, .95)
TH, PIV, HL, RL = 12.5, -12+8.89, 19.56, 1.42       # levier : demi-course, pivot, longueur depuis le pivot, rayon du bout
def rot2(g, t): return sa.rotate(g, -t, origin=(HY, HZ))
def lev2d(a, m=0.):
    """silhouette (y, z) du levier, a > 0 vers le haut (MARCHE)"""
    p = sg.Polygon([(-1.05-m, 8), (1.05+m, 8), (RL+m, HL-RL), (-RL-m, HL-RL)]).union(sg.Point(0, HL-RL).buffer(RL+m, 24)); return sa.translate(sa.rotate(p, -a, origin=(0, 0)), 0, PIV)
def cavite():
    d = sg.Point(HY, HZ).buffer(RI, 180); return d.intersection(sg.Polygon([(-20, -1), (HY-3.4, -1), (HY-3.4, HZ+RN+.5), (HY-1.35, HZ+RN+.5), (6.4, 30), (-20, 30)]))
def dehors():
    d = sg.Point(HY, HZ).buffer(RI+EP, 180); return d.intersection(sg.Polygon([(-20, .3), (HY, .3), (HY+.2, HZ+RN), (6.4+EP, 30), (-20, 30)])).union(sg.Point(HY, HZ).buffer(RN, 48))
def px(p, x0, x1): return prism([(x0, float(y), float(z)) for y, z in list(p.simplify(.004).exterior.coords)[:-1]], (x1-x0, 0, 0))
def couvercle():
    s = px(dehors(), -XI-EP, XI+EP); s = cut(s, px(cavite(), -XI, XI))
    s = cut(s, px(sg.Point(HY, HZ).buffer(RN+.45, 48).union(sg.box(HY-6, -2, HY+6, HZ)), -XI, XI))          # place du bloc de charniere de l'embase
    s = cut(s, cyl((-20, HY, HZ), X_, 1.05, 40), box(-1.9, -9, 0, 1.9, -4.5, 1.6))                          # passage de la patte de l'ergot
    a = np.radians(163); u = np.array([np.cos(a), np.sin(a)]); q = np.array([HY, HZ])+u*(RI+EP-.3); n = np.array([-u[1], u[0]])       # languette pour l'ongle, sur la face avant
    s = fuse(s, px(sg.Polygon([tuple(q-n*1.9), tuple(q+u*2.0-n*.5), tuple(q+u*2.0+n*.7), tuple(q+n*.8)]), -4.0, 4.0)); return unify(s)
def embase():
    """plaque de 1,5 mm serree par l'ecrou du canon, ergot dans le trou de detrompage, bloc de charniere perce pour la vis M2"""
    s = box(-4.9, -5.2, 0, 4.9, 7.4, 1.5); s = fuse(s, box(-1.6, -8.4, 0, 1.6, -5.0, 1.2), cyl((0, -7.2, .2), (0, 0, -1), 1.1, 1.5))
    s = fuse(s, px(sg.Polygon([(6.6, 0), (HY+1.2, 0), (HY+RN, HZ), (HY, HZ+.01), (6.6, 1.5)]).union(sg.Point(HY, HZ).buffer(RN, 48)).intersection(sg.box(0, .0, 30, 30)), -4.95, 4.95))
    s = cut(s, cyl((0, 0, -1), Z_, 3.25, 4), cyl((-20, HY, HZ), X_, 1.05, 40)); s = cut(s, box(-10, 5.6, -1, 10, 30, .25)); return unify(s)       # 0,25 de jeu au-dessus du tableau
def vis():
    x = XI+EP; s = fuse(cyl((x, HY, HZ), (-1, 0, 0), 1.0, 16), common(cyl((x, HY, HZ), X_, 1.75, 1.3), sphere((x-.55, HY, HZ), 1.85))); return cut(s, cyl((x+1.4, HY, HZ), (-1, 0, 0), .65, .8))
def ecrou():
    x = -XI-EP; h = [(x, HY+2.31*math.cos(math.radians(60*i)), HZ+2.31*math.sin(math.radians(60*i))) for i in range(6)]; return cut(prism(h, (-2.6, 0, 0)), cyl((x+1, HY, HZ), (-1, 0, 0), 1.0, 9))
def ecrou_canon():
    h = [(4.58*math.cos(math.radians(60*i+30)), 4.58*math.sin(math.radians(60*i+30)), 1.5) for i in range(6)]; return cut(prism(h, (0, 0, 2.0)), cyl((0, 0, 0), Z_, 3.18, 9))
def corps(pas=4.70):
    """repere carte (z = 0 sur la carte, axe du canon en 0, broche 1 vers -y KiCad)"""
    s = fuse(box(-3.43, -6.35, .05, 3.43, 6.35, 8.89), cyl((0, 0, 8.8), Z_, 3.175, 8.98)); s = cut(s, cyl((0, 0, 14.0), Z_, 1.9, 9))
    for u in (-pas, 0, pas): s = fuse(s, box(-.38, u-.6, -3.6, .38, u+.6, .1))
    return s
def levier(a=TH):
    """repere carte ; a > 0 : bout vers +y"""
    s = fuse(cone((0, 0, 8), Z_, 1.05, RL, HL-RL-8), sphere((0, 0, HL-RL), RL)); return move(rot(s, X_, -a), 0, 0, 8.89)
def monde(s, angle=0.):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(*P0))
    if angle: r = gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(0, HY, HZ), gp_Dir(1, 0, 0)), -np.radians(angle)); t = t.Multiplied(r)
    return s.Moved(TopLoc_Location(t))
def levier_monde(a=TH): return move(levier(a), P0[0], P0[1], 0)
ML = [("MARCHE", 20.4, 36.3, 1.7, "d"), ("COUPURE", 20.4, 31.6, 1.7, "d"), ("GÉNÉRALE", 20.4, 28.9, 1.7, "d")]
def tri(x, y, h, d): return sg.Polygon([(x-h*.55, y-d*h*.45), (x+h*.55, y-d*h*.45), (x, y+d*h*.45)])
def marques():
    return [g for t, x, y, h, a in ML+MC for g in texte(t, x, y, h, 0, 0, a)[0]]+[tri(21.9, 36.3, 1.7, 1), tri(21.9, 31.6, 1.7, -1)]
def capot(s, grave=True):
    for q in solide(marques(), 11.6, 12.1) if grave else []: s = cut(s, q)
    return s
def cinematique():
    m = dehors().difference(cavite()); R = {}
    for th in (10, 12.5, 15):
        R[th] = dict(ouverture=[t for t in range(0, 101) if rot2(m, t).intersection(lev2d(th)).area > 1e-3], ferme_jeu=round(m.distance(lev2d(th)), 2), centre=round(m.intersection(lev2d(0)).area, 2), coupure=round(m.intersection(lev2d(-th)).area, 2),
                     coupure_bloque_a=max(t for t in range(0, 101) if rot2(m, t).intersection(lev2d(-th)).area > 1e-3), retenu_a=next(a/4 for a in range(int(th*4), -60, -1) if m.intersection(lev2d(a/4)).area > 1e-3))
    return R, "panneau : ouverture ou le couvercle touche", next((t for t in range(1, 180) if rot2(dehors(), t).bounds[1] < 0), None)
if __name__ == "__main__":
    R = cinematique(); [print(k, v) for k, v in R[0].items()]; print(R[1:])
    for n in ("embase", "couvercle", "vis", "ecrou", "ecrou_canon"): s = monde(globals()[n]()); print(n, len(solids(s)), valide(s), round(volume(s), 1), [round(v, 2) for v in bbox(s)])
    s = levier_monde(); print("levier", [round(v, 2) for v in bbox(s)]); s = corps(); print("corps", valide(s), [round(v, 2) for v in bbox(s)])
    q = sg.Point(XC, 0).buffer(39.8, 200).difference(sg.Point(0, 0).buffer(28.0, 90)); M = marques(); print(len(M), "signes ; dans la face", all(q.contains(g) for g in M), [round(v, 1) for v in sg.MultiPolygon(M).bounds])
    c = couvercle(); e = embase()
    for t in range(0, 101, 10): print(t, "recouvrement embase/couvercle", round(sum(volume(x) for x in solids(common(monde(c, t), monde(e)))), 3), end=" ; ")
