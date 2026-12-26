# -*- coding: utf-8 -*-
"""Garde MS25224-1 de la coupure (r27), redessinee d'apres les cotes publiees (modele du fabricant sous connexion).
Publie : longueur 46,0 (1.812 in), largeur 19,05 au plus (.750), hauteur fermee 27,8 au plus (1.093), trou 12,07 (.475), tole 1,6, axe de charniere a 4,2.
SUPPOSE, a mesurer sur la garde recue : F = 13,5 mm entre l'axe du trou et le bout libre (14,5 au plus avant de toucher le bouton).
Repere local : origine = axe du canon sur le dessus du socle ; u vers la charniere (a droite, +x), v vers le haut, z vers le pilote."""
import sys; sys.path.insert(0, "/home/claude/work/cad3")
from base import *
import numpy as np, shapely.geometry as sg, shapely.affinity as sa
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec; from OCP.TopLoc import TopLoc_Location
XS, YS, ZC = 33.5, 29.0, 12.0; EP = 2.5; P0 = (XS, YS, ZC+EP); F, L = 13.5, 46.0
HU, HZ, RH = L-F-3.6, 4.2, 3.6                                    # charniere
EXT = [(-F, .4), (-F, 23.6), (-F+3.2, 27.7), (-.6, 27.7), (HU-1.5, HZ+RH+1.2), (HU, HZ+RH), (HU, .7), (HU-4, .4)]
ROUGE, NOIR, ACIER, BLANC = (.78, .07, .07), (.07, .07, .075), (.72, .73, .75), (.96, .96, .95)
TH, PIV, HL = 12.5, -2.5, 28.85                                   # levier C&K 7000 option T : +-12,5 deg, pivot, longueur depuis le pivot
def lev2d(a, m=0.):
    """silhouette du levier (u, z), a > 0 vers la charniere"""
    p = sg.Polygon([(-1.8-m, 9), (1.8+m, 9), (3.05+m, HL-3.05), (-3.05-m, HL-3.05)]).union(sg.Point(0, HL-3.05).buffer(3.05+m)); return sa.translate(sa.rotate(p, -a, origin=(0, 0)), 0, PIV)
def ext2d(): return sg.Polygon(EXT).union(sg.Point(HU, HZ).buffer(RH, 48))
def int2d(): return sg.Polygon(EXT).buffer(-1.6, join_style=2).union(sg.box(-F+1.6, -5, HU-RH-2.2, 6)).union(sg.box(-F-2, -5, -F+3, 15.8))      # bout libre ouvert en bas : sinon il accrocherait le levier en s'ouvrant
def poly2(p, v0, v1):
    f = lambda r: prism([(float(x), v0, float(z)) for x, z in list(r.coords)[:-1]], (0, v1-v0, 0)); s = f(p.exterior); return s
def couvercle():
    s = poly2(ext2d(), -9.5, 9.5); s = cut(s, poly2(sg.Polygon(EXT).buffer(-1.6, join_style=2).union(sg.box(-F+1.6, -5, HU-RH-2.2, 6)), -8.3, 8.3))
    s = cut(s, box(HU-RH-2.3, -8.3, -2, HU+RH+1, 8.3, HZ+RH+.6), box(-F-2, -8.3, -2, -F+3, 8.3, 15.8)); s = cut(s, cyl((HU, -20, HZ), (0, 1, 0), 1.05, 40))
    return unify(s)
def embase():
    """etrier acier noir : plaque percee, deux oreilles de charniere, ergot de detrompage oppose a la charniere"""
    s = box(-F+1.75, -8.1, 0, HU+1.0, 8.1, 1.6)
    for sg_ in (-1, 1): s = fuse(s, box(HU-3.0, min(sg_*8.1, sg_*6.6), 0, HU+1, max(sg_*8.1, sg_*6.6), HZ), cyl((HU, min(sg_*8.1, sg_*6.6), HZ), (0, 1, 0), 2.6, 1.5))
    s = cut(s, cyl((0, 0, -1), (0, 0, 1), 6.035, 4)); s = cut(s, cyl((HU, -20, HZ), (0, 1, 0), 1.0, 40)); s = cut(s, box(-20, -20, -5, 60, 20, 0)); return unify(s)
def axe(): return cyl((HU, -9.3, HZ), (0, 1, 0), .98, 18.6)
def ecrou():
    h = [(8.25*math.cos(math.radians(60*i+30)), 8.25*math.sin(math.radians(60*i+30)), 1.6) for i in range(6)]; return cut(prism(h, (0, 0, 2.4)), cyl((0, 0, 0), (0, 0, 1), 5.97, 9))
def corps():
    """C&K 7101 option T : boitier 13,2 x 6,9 x 8,9, canon 15/32-32 de 11,38, 3 cosses pliees sous le boitier"""
    z = -EP; s = fuse(box(-6.6, -3.45, z-8.9, 6.6, 3.45, z), cyl((0, 0, z), (0, 0, 1), 5.95, 11.38)); s = cut(s, cyl((0, 0, z+8.2), (0, 0, 1), 5.0, 9))
    for u in (-4.7, 0, 4.7): s = fuse(s, box(u-1, -1.6, z-9.7, u+1, 1.6, z-8.85))
    return s
def levier(a=-TH):
    c = cyl((0, 0, 9), (0, 0, 1), 1.8, .5); s = fuse(cone((0, 0, 9), (0, 0, 1), 1.8, 3.05, HL-3.05-9), sphere((0, 0, HL-3.05), 3.05)); return move(rot(s, (0, 1, 0), a), 0, 0, PIV)
def ang(P, x, y): return (P[0]+x, P[1]+y)
def texte(t, x, y, h, z0, z1, ali="c"):
    """lettres en relief (hauteur de capitale h)"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; from shapely.ops import unary_union
    fp = FontProperties(fname="/usr/share/fonts/opentype/inter/Inter-Bold.otf"); k = h/7.27; R = [sg.Polygon(q) for q in TextPath((0, 0), t, size=10, prop=fp).to_polygons() if len(q) > 3]; R.sort(key=lambda p: -p.area); A = None
    for p in (q.buffer(0) for q in R): A = p if A is None else (A.difference(p) if A.contains(p.representative_point()) else A.union(p))
    b = A.bounds; dx = {"c": -(b[0]+b[2])/2, "g": -b[0], "d": -b[2]}[ali]; A = sa.scale(sa.translate(A, dx, 0), k, k, origin=(0, 0)); A = sa.translate(A, x, y-h/2); return [g.simplify(.02) for g in (A.geoms if hasattr(A, "geoms") else [A])], z0, z1
def fleche(x, y, h, d): return ([sg.Polygon([(x-d*h*.45, y-h/2), (x-d*h*.45, y+h/2), (x+d*h*.45, y)])], None, None)
def solide(L, z0, z1):
    S = []
    for g in L:
        s = prism([(x, y, z0) for x, y in list(g.exterior.coords)[:-1]], (0, 0, z1-z0))
        for r in g.interiors: s = cut(s, prism([(x, y, z0-1) for x, y in list(r.coords)[:-1]], (0, 0, z1-z0+2)))
        S.append(s)
    return S
# --- marquage blanc, grave de 0,4 mm et rempli de peinture
MS = [("MARCHE", 24.2, 42.3, 2.6, "g"), ("COUPURE", 45.4, 44.1, 2.1, "g"), ("GÉNÉRALE", 45.4, 40.6, 2.1, "g")]
MC = [("VOL", 30.3, -24.9, 1.5, "c"), ("MAINT", 35.2, -29.6, 1.5, "g"), ("ARRÊT", 24.3, -36.0, 1.6, "c"), ("USB", 13.0, -28.5, 1.6, "c")]
def lettres(M): return [g for t, x, y, h, a in M for g in texte(t, x, y, h, 0, 0, a)[0]]
def marques_socle(): return lettres(MS)+fleche(21.9, 42.3, 2.6, -1)[0]+fleche(63.9, 42.3, 2.6, 1)[0]
def marques_capot(): return lettres(MC)
def socle2d():
    p = sg.box(18.5, 20.7, 67.0, 46.2).buffer(-2.0).buffer(2.0, 24).difference(sg.Point(0, 0).buffer(28.2, 160)); return p.buffer(-.6).buffer(.6, 12)
def socle(grave=True):
    p = socle2d(); s = prism([(float(x), float(y), ZC) for x, y in list(p.simplify(.005).exterior.coords)[:-1]], (0, 0, EP)); Z = (0, 0, 1)
    s = cut(s, cyl((XS, YS, ZC-1), Z, 6.1, 9), cyl((48.82, 31.5, ZC-1), Z, 4.3, 9), cyl((VX, VY, ZC-1), Z, 1.4, 9), cone((VX, VY, ZC+EP-1.25), Z, 1.4, 2.65, 1.26))
    if grave:
        for q in solide(marques_socle(), ZC+EP-.4, ZC+EP+.1): s = cut(s, q)
    return s
VX, VY = 43.3, 25.0
def capot(s, grave=True):
    """reprise du capot de facade : ancien trou de levier bouche, fenetre du boitier, avant-trou de la vis M2,5, lettres gravees"""
    Z = (0, 0, 1); s = fuse(s, common(box(25.0, 23.6, 8.0, 41.6, 37.6, 12.0), cyl((17.33, 0, 0), Z, 39.8, 12))); s = cut(s, box(XS-6.9, YS-3.75, -1, XS+6.9, YS+3.75, 13), cyl((XS, YS, 4), Z, 6.15, 9)); s = cut(s, cyl((VX, VY, 8.1), Z, 1.03, 5))
    s = cut(s, box(26.2, 25.2, -1, 40.4, 38.0, 4.2))                     # place des 3 fils sous le boitier
    for q in solide(marques_capot(), 11.6, 12.1) if grave else []: s = cut(s, q)
    return s
def monde(s, angle=0.):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(*P0))
    if angle: r = gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(HU, 0, HZ), gp_Dir(0, 1, 0)), np.radians(angle)); t = t.Multiplied(r)
    return s.Moved(TopLoc_Location(t))
def cinematique():
    """en refermant, jusqu'ou le couvercle pousse-t-il le levier parti de COUPURE ? et le levier bouge-t-il a l'ouverture ?"""
    m = ext2d().difference(int2d()); H = (HU, HZ); a = TH; out = []
    for th in range(100, -1, -1):
        c = sa.rotate(m, -th, origin=H)
        while a > -TH and c.intersection(lev2d(a)).area > 1e-3: a -= .25
        if a < 0 and not out: out.append(("le levier bascule vers MARCHE a", th, "deg d'ouverture"))
    out.append(("ouverture, levier MARCHE : contact a", [t for t in range(1, 101) if sa.rotate(m, -t, origin=H).intersection(lev2d(-TH)).area > 1e-3], "levier COUPURE, garde a partir de 60 deg", [t for t in range(60, 101) if sa.rotate(m, -t, origin=H).intersection(lev2d(TH)).area > 1e-3]))
    libre = m.intersection(lev2d(-TH)).area; bl = m.intersection(lev2d(TH)).area
    return out, "ferme : chevauchement avec MARCHE", round(libre, 3), "avec COUPURE", round(bl, 1), "jeu ferme", round(m.distance(lev2d(-TH)), 2), "levier a mi-course ferme", round(m.intersection(lev2d(0)).area, 2)
if __name__ == "__main__":
    print(cinematique())
    for n in ("embase", "couvercle", "axe", "ecrou", "corps", "levier"): s = monde(globals()[n]()); print(n, len(solids(s)), valide(s), round(volume(s), 1), [round(v, 2) for v in bbox(s)])
    s = socle(); print("socle", len(solids(s)), valide(s), [round(v, 2) for v in bbox(s)])
    for n, m in (("socle", marques_socle()), ("capot", marques_capot())): print(n, len(m), "signes", [round(v, 1) for v in sg.MultiPolygon(m).bounds])
    q = sg.Point(17.33, 0).buffer(39.8, 200); print("lettres du capot dans la face", all(q.contains(g) for g in marques_capot()), "socle contient ses lettres", all(socle2d().contains(g) for g in marques_socle()))
