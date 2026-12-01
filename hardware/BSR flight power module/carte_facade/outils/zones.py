mm=pcbnew.FromMM
X0,Y0,X1,Y1=110,60,190,140
def zone(layer,net,prio):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net))
    o=z.Outline(); o.NewOutline()
    for x,y in [(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]: o.Append(mm(x),mm(y))
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
    z.SetAssignedPriority(prio); z.SetIsFilled(False); b.Add(z)
if not any(zz.GetLayer()==pcbnew.F_Cu for zz in b.Zones()):
    zone(pcbnew.F_Cu,'GND',0); zone(pcbnew.B_Cu,'GND',0)
