# -*- coding: utf-8 -*-
"""PMP r18 : J8 -1,25 mm (degage l'entretoise HM1), J3 (en-tete de mise au point) non monte"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1]); f = k.fp("J8"); old = {p.GetNumber(): (ToMM(p.GetPosition().x), ToMM(p.GetPosition().y)) for p in f.Pads() if p.GetNumber() != "MP"}
f2 = lambda v: (round(ToMM(v.x), 3), round(ToMM(v.y), 3)); D = 1.25; names = {p.GetNumber(): str(p.GetNetname()) for p in f.Pads()}
k.move("J8", 136.5, 133.0-D)
for t in list(k.b.GetTracks()):
    for n, (x, y) in old.items():
        if str(t.GetNetname()) != names[n] or n == "1": continue
        pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
        for q in pts:
            X, Y = f2(q)
            if 133.2 <= X <= 139.2 and abs(Y-y) <= 0.75: print("raccord", names[n], t.GetClass(), k.b.GetLayerName(t.GetLayer()), X, Y); k.tr(names[n], "B", 0.2, (X, Y), (min(X, 138.4), y-D))
d = k.fp("J3"); d.SetDNP(True); d.SetExcludedFromPosFiles(True); k.save(sys.argv[2])
