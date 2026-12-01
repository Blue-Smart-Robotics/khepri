mm=pcbnew.FromMM
import math as _m
_CX,_CY,_H,_C=150.0,100.0,40.0,47.5*_m.sqrt(2)
_V=[(_H,_C-_H),(_C-_H,_H),(-(_C-_H),_H),(-_H,_C-_H),(-_H,-(_C-_H)),(-(_C-_H),-_H),(_C-_H,-_H),(_H,-(_C-_H))]
def zone(layer,net,prio):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net))
    o=z.Outline(); o.NewOutline()
    for x,y in _V: o.Append(mm(_CX+x),mm(_CY+y))
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
    z.SetAssignedPriority(prio); z.SetIsFilled(False); b.Add(z)
if not any(zz.GetLayer()==pcbnew.F_Cu for zz in b.Zones()):
    zone(pcbnew.F_Cu,'GND',0); zone(pcbnew.B_Cu,'GND',0)
