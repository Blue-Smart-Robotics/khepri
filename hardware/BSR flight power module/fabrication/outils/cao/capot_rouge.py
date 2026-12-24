# -*- coding: utf-8 -*-
"""Capot rouge de SW103 (r21) : embase serree par l'ecrou avant de l'inverseur, couvercle a charniere, axe O1,5.
Repere local : origine = axe du canon sur la face du capot de facade ; x a droite, y vers le haut, z vers le pilote.
Charniere a DROITE : en bas, le couvercle ouvert buterait sur la bague du bouton. Ferme, il ne laisse de place qu'au levier en haut (MARCHE)."""
import sys; sys.path.insert(0, "/home/claude/work/cad3")
from base import *
import numpy as np, shapely.geometry as sg
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec; from OCP.TopLoc import TopLoc_Location
P0 = (29.63, 32.0, 12.0); AX, AZ = 8.1, 2.2; RN = 1.9            # position, axe de charniere, rayon des noeuds
YB = ((-4.6, -1.5), (4.2, 7.3)); YC = (-1.2, 3.9)                 # noeuds de l'embase, noeud du couvercle
CAV = [(-5.5, -1.0), (-5.5, 4.0), (-2.6, 6.2), (3.6, 22.5), (8.2, 22.5), (8.2, -1.0)]      # cavite (y, z) : suit le levier en haut
XI, EP = 5.2, 1.3
def px(pts, x0, x1): return prism([(x0, float(y), float(z)) for y, z in pts], (x1-x0, 0, 0))
def embase():
    """plaque de 1,5 mm, trou O6,5, ergot O2,2 dans le trou de detrompage a 7,2 mm sous l'axe, deux noeuds de charniere"""
    s = box(-4.9, -5.2, 0, 4.9, 7.9, 1.5)
    s = fuse(s, box(-1.6, -8.6, 0, 1.6, -5.0, 1.2), cyl((0, -7.2, 0.2), (0, 0, -1), 1.1, 1.5))
    for y0, y1 in YB: s = fuse(s, box(4.5, y0, 0, AX, y1, 1.5), prism([(AX-RN-.9, y0, 1.4), (AX, y0, 1.4), (AX, y0, AZ), (AX-RN+.05, y0, AZ)], (0, y1-y0, 0)), cyl((AX, y0, AZ), (0, 1, 0), RN, y1-y0))
    s = cut(s, box(AX-3, -9, -3, AX+3, 9, 0))                                                    # noeuds arases a la face
    s = cut(s, cyl((0, 0, -1), (0, 0, 1), 3.25, 4)); s = cut(s, cyl((AX, YB[0][0]+.8, AZ), (0, 1, 0), .76, 20))       # axe borgne en bas : il ne peut pas tomber
    s = cut(s, box(-6, 7.45, -1, 3.0, 9, .95))                                                    # gorge du cran, sous le bord haut
    s = cut(s, prism([(4.35, -10, 1.51), (4.95, -10, 1.51), (4.95, -10, .85)], (0, 20, 0)))        # bord droit chanfreine : passage du couvercle
    return unify(s)
def couvercle():
    """arceau de 1,3 mm ouvert a gauche (sinon il accrocherait le levier en tournant) : deux flancs, un toit, une charniere.
    Le flanc bas suit le levier : ferme seulement levier en haut. Cran : bec de 0,3 mm sous le bord haut de l'embase"""
    g = sg.Polygon(CAV); ext = g.buffer(EP, join_style=2, mitre_limit=3); e = [(y, z) for y, z in list(ext.exterior.coords)[:-1]]
    s = px(e, -XI-EP, XI+EP); s = cut(s, px(CAV, -XI, XI)); s = cut(s, box(-20, -20, -10, 20, 20, .3))
    s = cut(s, px([(y, z) for y, z in CAV if z < 21]+[], -XI-EP-1, -XI+.01) if False else px([(-5.5, -1), (-5.5, 4.0), (-2.6, 6.2), (2.45, 19.5), (8.2, 19.5), (8.2, -1)], -XI-EP-1, -XI+.01))
    s = cut(s, box(-2.1, -9, 0, 2.1, -5.0, 1.6))                                                  # passage de la patte de l'ergot
    # noeud du couvercle et son voile
    s = fuse(s, cyl((AX, YC[0], AZ), (0, 1, 0), RN, YC[1]-YC[0]), box(XI+.2, YC[0], AZ-1.2, AX, YC[1], AZ+RN)); s = cut(s, cyl((AX, YC[0]-1, AZ), (0, 1, 0), .85, 8))
    for y0, y1 in YB: s = cut(s, box(XI-.1, y0-.35, 0, AX+4, y1+.35, AZ+RN+.55))                     # degagements des noeuds de l'embase
    s = cut(s, box(XI-1.5, YC[0]-.01, 0, XI+.21, YC[1]+.01, .3))
    s = fuse(s, prism([(-3.5, 8.25, .35), (-3.5, 7.6, .35), (-3.5, 7.6, .60), (-3.5, 8.2, 1.15), (-3.5, 8.25, 1.15)], (5.0, 0, 0)))      # bec du cran
    s = fuse(s, prism([(-XI-EP+.05, 9.45, 11.0), (-XI-EP+.05, 10.7, 12.2), (-XI-EP+.05, 10.7, 13.0), (-XI-EP+.05, 9.45, 13.0)], (7.0, 0, 0)))   # languette pour l'ongle, cote haut
    return unify(s)
def axe(): return cyl((AX, YB[0][0]+.85, AZ), (0, 1, 0), .75, 11.0)
def monde(s, angle=0.):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(*P0))
    if angle: r = gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(AX, 0, AZ), gp_Dir(0, 1, 0)), np.radians(angle)); t = t.Multiplied(r)
    return s.Moved(TopLoc_Location(t))
if __name__ == "__main__":
    for n, s in (("embase", embase()), ("couvercle", couvercle()), ("axe", axe())): print(n, len(solids(s)), valide(s), round(volume(s), 1), [round(v, 2) for v in bbox(monde(s))])
