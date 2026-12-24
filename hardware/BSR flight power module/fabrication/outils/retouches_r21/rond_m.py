# -*- coding: utf-8 -*-
"""ecran rond r21 -> trous H1 et H3 degages du lecteur microSD (BT1, J6), C45 pres du quartz"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1])
k.move("H1", 109.2, 117.55); k.move("H3", 107.35, 81.75)
def tue(net, cls, x, y):
    for t in list(k.b.GetTracks()):
        if str(t.GetNetname()) == net and t.GetClass() == cls:
            for q in ((t.GetStart(),) if cls == "PCB_VIA" else (t.GetStart(), t.GetEnd())):
                if abs(ToMM(q.x)-x) < 0.03 and abs(ToMM(q.y)-y) < 0.03: k.b.Delete(t); return
    print("introuvable", net, cls, x, y)
for x, y in ((110.6, 117.0), (107.9, 117.0), (107.9, 81.8), (109.0, 81.1), (104.2, 81.8)): tue("GND", "PCB_VIA", x, y)
tue("GND", "PCB_TRACK", 109.2, 81.3); tue("RTC_OSCO", "PCB_TRACK", 109.15, 82.3); tue("RTC_OSCO", "PCB_TRACK", 106.8, 79.95)
k.move("C45", 104.35, 81.3, 270); print([(p.GetNumber(), str(p.GetNetname()), ToMM(p.GetPosition().x), ToMM(p.GetPosition().y)) for p in k.fp("C45").Pads()])
k.tr("RTC_OSCO", "F", 0.2, (104.3, 79.95), (104.35, 80.82))
k.via("GND", 104.35, 82.75, 0.45, 0.2); k.tr("GND", "F", 0.25, (104.35, 81.78), (104.35, 82.75)); k.via("GND", 111.6, 118.2, 0.45, 0.2); k.via("GND", 109.9, 80.2, 0.45, 0.2)
for f in k.b.GetFootprints():
    if f.GetReference() in ("H1", "H2", "H3"):
        for g in f.GraphicalItems():   # emprise = tete de vis O3,5 et bossage O4 du support
            if g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_CIRCLE and g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd): g.SetRadius(FromMM(2.0))
        for p in f.Pads(): p.SetLocalClearance(FromMM(0.3))
k.save(sys.argv[2])
