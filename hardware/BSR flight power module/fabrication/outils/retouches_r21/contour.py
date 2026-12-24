# -*- coding: utf-8 -*-
"""contour.py carte.kicad_pcb sortie mode : facade = octogone rentre de 0,2 mm sur tout le tour ; controle = largeur 80 -> 79,6 mm (flancs)"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1]); mode = sys.argv[3]; E = [g for g in k.b.GetDrawings() if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == pcbnew.Edge_Cuts]
f = lambda v: (round(ToMM(v.x), 4), round(ToMM(v.y), 4))
print(len(E), [(g.GetShapeStr(), f(g.GetStart()), f(g.GetEnd())) for g in E][:40])
if mode == "facade":
    m = {}
    for g in E:
        if g.GetShape() == pcbnew.SHAPE_T_ARC:
            c = f(g.GetCenter()); r = math.hypot(f(g.GetStart())[0]-c[0], f(g.GetStart())[1]-c[1]); q = (r-0.2)/r
            n = lambda p: (c[0]+(p[0]-c[0])*q, c[1]+(p[1]-c[1])*q)
            s, mi, e = f(g.GetStart()), f(g.GetArcMid()), f(g.GetEnd()); m[s] = n(s); m[e] = n(e); g.SetArcGeometry(P(*n(s)), P(*n(mi)), P(*n(e))); print("arc", c, round(r, 3))
    for g in E:
        if g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            a, b = f(g.GetStart()), f(g.GetEnd()); F = lambda p: m.get(p) or min(((math.hypot(p[0]-x[0], p[1]-x[1]), y) for x, y in m.items()))[1]
            g.SetStart(P(*F(a))); g.SetEnd(P(*F(b)))
    # TXD : la via du bas (0,35 mm du bord) remonte de 0,1 mm et passe en 0,45/0,3
    for t in list(k.b.GetTracks()):
        if str(t.GetNetname()) != "TXD": continue
        if t.GetClass() == "PCB_VIA":
            p = f(t.GetPosition())
            if abs(p[1]-139.4) < 0.01: k.b.Delete(t)
            continue
        a, b = f(t.GetStart()), f(t.GetEnd())
        if a == (166.9, 139.4) and b == (144.7, 139.4): t.SetEnd(P(145.2, 139.4))
        elif b == (166.9, 139.4) and a == (144.7, 139.4): t.SetStart(P(145.2, 139.4))
        elif a == (144.7, 139.4) and b == (144.6, 139.3): t.SetStart(P(144.7, 139.3))
    k.tr("TXD", "F", 0.2, (145.2, 139.4), (145.1, 139.3), (144.7, 139.3)); k.via("TXD", 144.7, 139.3, 0.45, 0.25)
else:
    for g in E:
        for get, st in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
            if g.GetShape() == pcbnew.SHAPE_T_ARC: continue
            x, y = f(get())
            if abs(x-104) < 0.01: st(P(104.2, y))
            if abs(x-184) < 0.01: st(P(183.8, y))
k.b.Save(sys.argv[2])
