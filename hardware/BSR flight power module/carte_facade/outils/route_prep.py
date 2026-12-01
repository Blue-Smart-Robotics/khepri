import pcbnew,sys
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
P=PRJ+r"\carte_facade.kicad_pcb"
b=pcbnew.LoadBoard(P)
mm=pcbnew.FromMM
for z in list(b.Zones()): b.Remove(z)
X0,Y0,X1,Y1=110,60,190,140
def zone(layer,net,prio):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net))
    o=z.Outline(); o.NewOutline()
    for x,y in [(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]: o.Append(mm(x),mm(y))
    z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
    z.SetAssignedPriority(prio); z.SetIsFilled(False); b.Add(z)
zone(pcbnew.In1_Cu,'GND',0); zone(pcbnew.In2_Cu,'3V3',0)
b.SetLayerType(pcbnew.In1_Cu,pcbnew.LT_POWER); b.SetLayerType(pcbnew.In2_Cu,pcbnew.LT_POWER)
b.Save(P)
ok=pcbnew.ExportSpecctraDSN(b,PRJ+r"\outils\carte_facade.dsn")
print('dsn',ok, 'nets',b.GetNetCount())
