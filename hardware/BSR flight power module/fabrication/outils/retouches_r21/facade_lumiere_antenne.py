# -*- coding: utf-8 -*-
"""Facade : U106 (VEML7700) et C158 deplaces dans la zone visible (dans le cercle O80), trou NPTH O3,5 pour le coaxial d'antenne"""
import pcbnew
from pcbnew import FromMM as C, ToMM as mm, VECTOR2I
R="/home/claude/khepri/hardware/BSR flight power module/carte_facade/carte_facade.kicad_pcb"
b=pcbnew.LoadBoard(R)
u=b.FindFootprintByReference("U106"); c=b.FindFootprintByReference("C158"); d=VECTOR2I(C(138.87)-u.GetPosition().x+0, 0); 
import math
px=[p.GetPosition() for p in u.Pads()]; cx=sum(p.x for p in px)/4; print("centre pastilles",mm(cx),mm(px[0].y),"pos",mm(u.GetPosition().x),mm(u.GetPosition().y))
dx,dy=C(138.87)-u.GetPosition().x, C(66.6)-u.GetPosition().y
for t in list(b.GetTracks()):
    a,e=t.GetStart(),t.GetEnd(); n=t.GetNetname(); q=lambda p,x,y:abs(mm(p.x)-x)<.03 and abs(mm(p.y)-y)<.03
    if n in("I2C1_SCL","I2C1_SDA") and t.GetLayer()==pcbnew.F_Cu and (q(a,118.8,72.1) or q(e,118.8,72.1) or q(a,122.6,72.1) or q(e,122.6,72.1) or q(a,122.6,73.8) or q(e,122.6,73.8)): b.Delete(t); continue
    if n in("3V3","GND") and any(q(p,x,y) for p in(a,e) for x,y in((120.7,70.6),(120.7,70.3),(119.5,70.6),(119.5,70.3),(121.7,68.0),(121.7,68.2),(121.8,68.3),(123.4,68.25),(123.4,67.95))): b.Delete(t)
for f in (u,c): f.SetPosition(VECTOR2I(f.GetPosition().x+dx,f.GetPosition().y+dy))
# trou
h=pcbnew.FOOTPRINT(b); h.SetReference("H109"); h.SetValue("Passage du coaxial d'antenne"); h.SetFPID(pcbnew.LIB_ID("MountingHole","MountingHole_3.5mm")); h.SetAttributes(pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_EXCLUDE_FROM_BOM); p=pcbnew.PAD(h); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetSize(VECTOR2I(C(3.5),C(3.5))); p.SetDrillSize(VECTOR2I(C(3.5),C(3.5))); ls=pcbnew.LSET(); [ls.AddLayer(l) for l in(pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.F_Mask,pcbnew.B_Mask)]; p.SetLayerSet(ls); h.Add(p)
h.SetPosition(VECTOR2I(C(146.0),C(80.0))); b.Add(h)
h108=b.FindFootprintByReference("H108")
for f in(h.Reference(),h.Value()): f.SetVisible(False)
r=h.Reference(); r.SetVisible(h108.Reference().IsVisible()); r.SetTextSize(h108.Reference().GetTextSize()); r.SetTextThickness(h108.Reference().GetTextThickness()); r.SetPosition(VECTOR2I(C(146.0),C(82.4)))
print("nouveau",mm(u.GetPosition().x),mm(u.GetPosition().y),"C158",mm(c.GetPosition().x),mm(c.GetPosition().y)); b.Save("/home/claude/work/lumiere/f0.kicad_pcb")
