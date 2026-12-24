# -*- coding: utf-8 -*-
"""rond_r21b.py <carte.kicad_pcb> : degage le passage de la fiche de J2 (cable W03).
L1 passe en 2520 (4,7 uH), D2 (TVS VBUS) quitte le devant de J2 pour la place laissee libre par les pattes de J5."""
import gc; gc.disable()
import pcbnew, sys, math
F = sys.argv[1]; b = pcbnew.LoadBoard(F); MM = pcbnew.FromMM; mm = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y)); LF = pcbnew.F_Cu
TOUS = {f.GetReference(): f for f in b.GetFootprints()}; fp = lambda r: TOUS[r]; net = lambda n: b.FindNet(n)
JETER = []
def remplace(ref, lib, nom, chemin, x, y, rot, valeur=None, desc=None):
    a = fp(ref); nets = {p.GetNumber(): p.GetNet() for p in a.Pads() if p.GetNetname()}; n = pcbnew.FootprintLoad(chemin, nom); n.SetFPID(pcbnew.LIB_ID(lib, nom))
    n.SetReference(ref); n.SetValue(valeur or a.GetValue()); n.SetPath(a.GetPath()); n.SetSheetname(a.GetSheetname()); n.SetSheetfile(a.GetSheetfile())
    n.SetAttributes(a.GetAttributes()); b.Add(n); n.SetPosition(V(x, y)); n.SetOrientationDegrees(rot)
    for p in n.Pads():
        if p.GetNumber() in nets: p.SetNet(nets[p.GetNumber()])
    if desc is not None: n.SetField("Description", desc)
    n.Reference().SetVisible(a.Reference().IsVisible()); n.Value().SetVisible(a.Value().IsVisible()); n.Reference().SetLayer(a.Reference().GetLayer()); JETER.append(a); return n
SYS = "/usr/share/kicad/footprints/"
remplace("L1", "Inductor_SMD", "L_1008_2520Metric", SYS+"Inductor_SMD.pretty", 111.0, 103.6, 180, "4.7uH", "Self buck 4,7 µH 2520, sat. ≥ 1,5 A")
import os; PR = os.path.join(sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(F), "lib/ecran_rond.pretty"); remplace("J5", "ecran_rond", "Pastilles_HP_1x02_P1.25mm", PR, 113.23, 89.82, 0)
d = fp("D2"); d.SetPosition(V(110.45, 90.9)); d.SetOrientationDegrees(270)
def piste(n, L, w, lay=LF):
    for (x0, y0), (x1, y1) in zip(L, L[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1)); t.SetWidth(MM(w)); t.SetLayer(lay); t.SetNet(net(n)); b.Add(t)
def via(n, x, y, dia=.45, tr=.2):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(MM(dia)); v.SetDrill(MM(tr)); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net(n)); b.Add(v)
# ancien bout de masse de D2, devenu inutile
for t in list(b.GetTracks()):
    if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == "GND" and t.GetLayer() == LF and all(abs(mm(p.x)-116.55) < .1 and abs(mm(p.y)-106.55) < .1 for p in (t.GetStart(), t.GetEnd())): JETER.append(t)
for p in fp("D2").Pads(): print("D2", p.GetNumber(), p.GetNetname(), round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2))
piste("VBUS", [(110.45, 89.5), (111.0, 88.95)], .8); piste("GND", [(110.45, 92.3), (110.45, 91.1)], .4); via("GND", 110.45, 91.1)
for z in b.Zones():
    if z.GetZoneName() == "noeud SW":
        o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
        for x, y in ((113.95, 98.95), (113.95, 98.4), (112.95, 98.4), (112.95, 98.95), (111.6, 98.95), (111.6, 99.6), (112.95, 99.6), (112.95, 102.5), (111.45, 102.5), (111.45, 104.7), (113.0, 104.7), (113.0, 104.0), (113.95, 102.5), (113.95, 99.6)): o.Append(MM(x), MM(y))
        z.HatchBorder()
for a in JETER: b.Remove(a)
b.Save(F); print("ok", flush=True); os._exit(0)
