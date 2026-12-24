# -*- coding: utf-8 -*-
"""ouvre le col du plan GND interne pres de C107 : la diagonale M1_ENC_Z_1 (Layer GND) est ecartee de 0,14 mm"""
import pcbnew, sys
from pcbnew import FromMM, ToMM as mm, VECTOR2I
P = lambda x, y: VECTOR2I(FromMM(x), FromMM(y)); b = pcbnew.LoadBoard(sys.argv[1]); nc = None; n = 0; fin = None; deb = None
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_VIA" or str(t.GetNetname()) != "M1_ENC_Z_1" or b.GetLayerName(t.GetLayer()) != "Layer GND": continue
    a, c = [(mm(q.x), mm(q.y)) for q in (t.GetStart(), t.GetEnd())]
    if min(a[0], c[0]) > 172.8 and max(a[0], c[0]) < 176.3 and max(a[1], c[1]) < 86.4:
        for q in (a, c):
            if deb is None or q[0] < deb[0]: deb = q
            if fin is None or q[0] > fin[0]: fin = q
        nc = t.GetNetCode(); l = t.GetLayer(); b.Delete(t); n += 1
print("retires", n, deb, fin)
x0 = deb[0]-0.2
for t in b.GetTracks():   # la piste horizontale s'arrete a x0
    if t.GetClass() != "PCB_VIA" and t.GetNetCode() == nc and t.GetLayer() == l:
        for g, q in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
            if abs(mm(g().x)-deb[0]) < .002 and abs(mm(g().y)-deb[1]) < .002: q(P(x0, deb[1]))
k = 84.8-deb[1]; pts = [(x0, deb[1]), (x0+k, 84.8), (x0+k+0.25, 84.9), (x0+k+0.25+fin[1]-84.9, fin[1]), fin]
for u, v in zip(pts, pts[1:]):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(*u)); t.SetEnd(P(*v)); t.SetWidth(FromMM(0.2)); t.SetLayer(l); t.SetNetCode(nc); b.Add(t)
b.Save(sys.argv[1])
