# -*- coding: utf-8 -*-
"""Degage le cuivre (pistes, vias, plans) sous les pieces metalliques serrees sur les cartes. usage : portees_fix.py carte entree.kicad_pcb sortie.kicad_pcb"""
import pcbnew, sys, math
from pcbnew import FromMM as C, ToMM as mm, VECTOR2I
Q = {"controle": [("HD2", "FB", 3.45), ("HD4", "FB", 3.45), ("HD7", "FB", 3.45), ("HM1", "F", 3.45), ("HM2", "F", 3.45), ("HM1", "B", 3.15), ("HM2", "B", 3.15)], "pmp": [("HM1", "B", 3.45), ("HM2", "B", 3.45)],
     "drive": [(f"H{i}", "B", 3.45 if i in (2, 4, 7) else 3.15) for i in (2, 3, 4, 5, 6, 7, 8, 9, 10, 12)], "facade": [(r, "B", 1.85) for r in ("H105", "H106", "H107")]}[sys.argv[1]]
b = pcbnew.LoadBoard(sys.argv[2]); LAY = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}; GND = {"GND", "PGND", "AGND", ""}
for z in list(b.Zones()):
    if z.GetIsRuleArea() and "tete_vis" in str(z.GetZoneName()): b.Delete(z)
rip = {}
for r, sides, ray in Q:
    f = b.FindFootprintByReference(r); c = f.GetPosition()
    for s in sides:
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); ls = pcbnew.LSET(); ls.AddLayer(LAY[s]); z.SetLayerSet(ls); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(True); z.SetDoNotAllowCopperPour(True); z.SetZoneName(f"Portee_{r}_{s}"); z.Outline().NewOutline()
        for k in range(48): z.Outline().Append(int(c.x+C(ray)*math.cos(2*math.pi*k/48)), int(c.y+C(ray)*math.sin(2*math.pi*k/48)))
        b.Add(z)
        for t in list(b.GetTracks()):
            v = t.GetClass() == "PCB_VIA"
            if not v and t.GetLayer() != LAY[s]: continue
            a, e = t.GetStart(), t.GetEnd(); dx, dy = e.x-a.x, e.y-a.y; L = dx*dx+dy*dy; u = 0 if L == 0 else max(0, min(1, ((c.x-a.x)*dx+(c.y-a.y)*dy)/L)); d = math.hypot(a.x+u*dx-c.x, a.y+u*dy-c.y); w = (t.GetWidth(pcbnew.F_Cu) if v else t.GetWidth())/2
            if d < C(ray)+w+C(.01): rip.setdefault(str(t.GetNetname()), []).append(("via" if v else "piste", round(mm(a.x), 2), round(mm(a.y), 2), round(mm(e.x), 2), round(mm(e.y), 2))); b.Delete(t)
print(sys.argv[1], "nets a refaire", {k: len(v) for k, v in rip.items()}); b.Save(sys.argv[3])
