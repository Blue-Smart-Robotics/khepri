# -*- coding: utf-8 -*-
"""carte de controle r22 : capteur HSC (U26) retourne de 180 deg, embouts vers l'arriere (tubes droits vers les traversees du fond) ; pistes a refaire : I2C_PRES_SDA / SCL, +3V3_PITOT"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
from shapely.geometry import LineString, box as B_
k = K(sys.argv[1]); mm = ToMM; f = k.fp("U26"); f.SetOrientationDegrees(180); N = {"I2C_PRES_SDA", "I2C_PRES_SCL", "/Capteurs pression/+3V3_PITOT", "GND"}
pads = {p.GetNumber(): (round(mm(p.GetPosition().x), 3), round(mm(p.GetPosition().y), 3), str(p.GetNetname())) for p in f.Pads()}; print(pads)
z = [B_(x-1.05, y-.6, x+1.05, y+.6) for n, (x, y, _) in pads.items()]; zg = B_(150.2, 33.7, 153.0, 43.4)
for t in list(k.b.GetTracks()):
    n = str(t.GetNetname())
    if n not in N: continue
    s, e = t.GetStart(), t.GetEnd(); a, c = (mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)); via = t.GetClass() == "PCB_VIA"; g = LineString([a, (c[0], c[1]+1e-6)]).buffer(.225 if via else mm(t.GetWidth())/2); F = via or t.GetLayer() == k.lay("F")
    if F and any(g.distance(q) < .15 and pads[m][2] != n for q, m in zip(z, pads)) or (n.endswith("PITOT") and F and g.intersects(zg)):
        print("retire", n, t.GetClass(), [round(v, 2) for v in (*a, *c)]); k.b.Delete(t)
pcbnew.SaveBoard(sys.argv[2], k.b)
