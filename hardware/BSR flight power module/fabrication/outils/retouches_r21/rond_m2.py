# -*- coding: utf-8 -*-
"""ecran rond r21 : place devant J2 pour la fiche GH (3 mm de saillie) : J2 +0,9 mm, C5 et R2 dessous, D2 -1,05 mm, H1 suit"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1]); f2 = lambda v: (round(ToMM(v.x), 2), round(ToMM(v.y), 2))
def tue(net, lay, a, b=None):
    n = 0
    for t in list(k.b.GetTracks()):
        if str(t.GetNetname()) != net: continue
        if t.GetClass() == "PCB_VIA":
            if b is None and lay == "via" and f2(t.GetPosition()) == a: k.b.Delete(t); n += 1
        elif lay != "via" and k.b.GetLayerName(t.GetLayer()) == lay and {f2(t.GetStart()), f2(t.GetEnd())} == {a, b}: k.b.Delete(t); n += 1
    if not n: print("introuvable", net, lay, a, b)
F, B, I2 = "F.Cu", "B.Cu", "In2.Cu"
k.move("J2", 112.4, 113.25); k.move("H1", 109.0, 117.9)
for a, b in (((117.0, 113.45), (115.8, 113.45)), ((119.4, 111.05), (117.0, 113.45)), ((115.25, 114.95), (114.85, 115.35)), ((114.85, 115.35), (100.35, 115.35))): tue("USB_N", F, a, b)
for a, b in (((114.15, 113.25), (114.15, 113.35)), ((114.0, 113.1), (114.15, 113.25))): tue("USB_P", F, a, b)
k.tr("USB_P", "F", 0.2, (114.0, 113.1), (114.275, 113.375), (114.275, 114.9))
k.tr("+5V_IN", "F", 0.6, (113.15, 113.35), (113.05, 114.3)); k.tr("+5V_IN", "F", 0.5, (113.05, 114.3), (113.025, 114.9))
for a, b in (((108.6, 112.85), (109.65, 112.85)), ((105.3, 113.2), (108.2, 113.2)), ((109.65, 112.85), (110.25, 113.45)), ((108.5, 112.9), (108.55, 112.9)), ((108.55, 112.9), (108.6, 112.85)), ((108.2, 113.2), (108.5, 112.9))): tue("IHM_TX", F, a, b)
k.tr("IHM_RX", "F", 0.15, (109.0, 113.65), (109.275, 113.925), (109.275, 114.9)); tue("GND", F, (111.55, 113.4), (111.35, 113.2)); k.tr("GND", "F", 0.25, (111.35, 113.2), (111.775, 113.625), (111.775, 114.9))
# C5 dessous
k.move("C5", 109.3, 110.1, None, "B")
for r in (0, 180):
    k.fp("C5").SetOrientationDegrees(r)
    if [p for p in k.fp("C5").Pads() if str(p.GetNetname()) == "+3V3"][0].GetPosition().x > FromMM(109.3): break
print("C5", [(str(p.GetNetname()), f2(p.GetPosition())) for p in k.fp("C5").Pads()])
tue("GND", F, (110.5, 108.35), (110.3, 108.55)); tue("GND", "via", (108.4, 110.6)); tue("GND", "via", (110.6, 110.6)); k.via("+3V3", 111.25, 109.75, 0.45, 0.2); k.via("+3V3", 111.25, 110.45, 0.45, 0.2); k.tr("+3V3", "B", 0.5, (110.25, 110.1), (111.25, 110.1)); k.tr("+3V3", "B", 0.4, (111.25, 109.75), (111.25, 110.45)); k.via("GND", 108.4, 111.6, 0.45, 0.2); k.tr("GND", "B", 0.3, (108.35, 110.6), (108.4, 111.6))
tue("+3V3", "via", (113.6, 106.75)); tue("+3V3", B, (113.4, 106.55), (113.6, 106.75))
# D2 remonte, R2 dessous
k.move("D2", 115.7, 106.8); k.tr("VBUS", "F", 0.8, (114.65, 107.35), (113.95, 108.05), (113.8, 108.05))
for a, b in (((116.8, 107.35), (116.75, 107.3)), ((116.75, 107.3), (116.75, 106.5)), ((116.5, 106.45), (116.3, 106.65))): tue("GND", F, a, b)
k.move("R2", 117.9, 110.6, 0, "B"); print("R2", [(str(p.GetNetname()), f2(p.GetPosition())) for p in k.fp("R2").Pads()])
for a, b in (((115.8, 109.1), (116.15, 109.45)), ((115.8, 106.5), (115.8, 109.1))): tue("CC2", F, a, b)
tue("CC2", "via", (116.15, 109.45)); tue("CC2", B, (116.15, 109.45), (118.9, 109.45))
tue("PA_INN_AC", "via", (117.3, 106.8)); tue("PA_INN_AC", B, (116.65, 106.15), (117.3, 106.8)); tue("PA_INN_AC", I2, (117.3, 106.8), (117.7, 106.4)); tue("PA_INN_AC", B, (115.85, 106.15), (116.65, 106.15))
for f in k.b.GetFootprints():
    if f.GetReference() == "H1":
        for g in f.GraphicalItems():
            if g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_CIRCLE and g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd): g.SetRadius(FromMM(1.4))
k.save(sys.argv[2])
