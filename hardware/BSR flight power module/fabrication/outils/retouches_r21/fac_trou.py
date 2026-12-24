# -*- coding: utf-8 -*-
"""facade r21 : passage O3,2 des 3 fils du moteur (H108), dans la fenetre du socle ; LED_D0 devie"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1]); X, Y = 127.42, 90.9
for t in list(k.b.GetTracks()):
    s, e = t.GetStart(), t.GetEnd(); n = str(t.GetNetname()); p = [(round(ToMM(q.x), 2), round(ToMM(q.y), 2)) for q in (s, e)]
    if n == "GND" and t.GetClass() == "PCB_VIA" and p[0] == (127.5, 90.0): k.b.Delete(t)
    elif n == "LED_D0" and t.GetClass() != "PCB_VIA" and k.b.GetLayerName(t.GetLayer()) == "F.Cu" and (127.6, 90.6) in p: k.b.Delete(t)
k.tr("LED_D0", "F", 0.2, (131.2, 90.6), (129.2, 88.6), (126.2, 88.6), (115.2, 99.6), (115.2, 102.2), (115.6, 102.6))
if k.fp("H108") is None:
    f = k.add("MountingHole", "MountingHole_3.2mm_M3", "H108", "Passage des 3 fils du moteur", X, Y, 0, {}); f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    for p in f.Pads(): p.SetLocalClearance(FromMM(0.3))
    for g in f.GraphicalItems():
        if g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_CIRCLE and g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd): g.SetRadius(FromMM(1.9))
k.save(sys.argv[2])
