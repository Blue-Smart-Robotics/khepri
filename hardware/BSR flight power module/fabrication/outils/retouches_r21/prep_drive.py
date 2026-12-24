# -*- coding: utf-8 -*-
"""Drive en cuivre 70 um : vias 0,5 -> 0,6/0,3 (couronne 0,15), via SP1_3 ecarte de la pastille PGND du point de Kelvin, via GND de J8 remonte, zones internes a 0,2 mm"""
import pcbnew, sys
from pcbnew import FromMM, ToMM as mm, VECTOR2I
b = pcbnew.LoadBoard(sys.argv[1]); n = 0
near = lambda p, x, y: abs(mm(p.x)-x) < .02 and abs(mm(p.y)-y) < .02
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_VIA":
        if near(t.GetPosition(), 108.634, 107.107):
            t.SetPosition(VECTOR2I(FromMM(108.634), FromMM(107.46))); t.SetWidth(FromMM(0.6)); t.SetDrill(FromMM(0.3))
            for l in (pcbnew.F_Cu, pcbnew.B_Cu):
                q = pcbnew.PCB_TRACK(b); q.SetStart(VECTOR2I(FromMM(108.634), FromMM(107.107))); q.SetEnd(VECTOR2I(FromMM(108.634), FromMM(107.46))); q.SetWidth(FromMM(0.2)); q.SetLayer(l); q.SetNetCode(t.GetNetCode()); b.Add(q)
            continue
        w, h = mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue())
        if (w-h)/2 < .149 and not near(t.GetPosition(), 184.7, 95.4): t.SetWidth(FromMM(0.6)); t.SetDrill(FromMM(0.3)); n += 1
        if near(t.GetPosition(), 193.85, 80.85): t.SetPosition(VECTOR2I(FromMM(193.85), FromMM(80.62)))
    else:
        if mm(t.GetWidth()) < .19: t.SetWidth(FromMM(0.2))
        for g, s in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
            if near(g(), 193.85, 80.85): s(VECTOR2I(FromMM(193.85), FromMM(80.62)))
            if near(g(), 193.89, 80.80): s(VECTOR2I(FromMM(193.89), FromMM(80.62)))
        if str(t.GetNetname()) == "GND" and t.GetLayer() != pcbnew.F_Cu and mm(t.GetWidth()) > .26 and any(near(q, x, y) for q in (t.GetStart(), t.GetEnd()) for x, y in ((193.85, 80.62), (195.85, 80.73))): t.SetWidth(FromMM(0.25))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    if z.GetLocalClearance() is not None and z.GetLocalClearance() < FromMM(0.2): z.SetLocalClearance(FromMM(0.2))
    if z.GetMinThickness() < FromMM(0.2): z.SetMinThickness(FromMM(0.2))
print("vias agrandis", n); b.Save(sys.argv[2])
