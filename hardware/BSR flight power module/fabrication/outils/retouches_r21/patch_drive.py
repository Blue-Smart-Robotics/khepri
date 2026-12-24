import pcbnew, math
from pcbnew import FromMM as C, ToMM as mm, VECTOR2I
R="/home/claude/khepri/hardware/BSR flight power module/bsr_drive_instrument/bsr_drive_instrument.kicad_pcb"
a=pcbnew.LoadBoard(R); src=[t for t in a.GetTracks() if t.GetClass()=="PCB_VIA" and t.GetNetname()=="SP2_3" and abs(mm(t.GetPosition().x)-92.05)<.02 and abs(mm(t.GetPosition().y)-104.03)<.02][0]
dia,dr=src.GetWidth(pcbnew.F_Cu),src.GetDrillValue(); print("via",mm(dia),mm(dr))
b=pcbnew.LoadBoard("/home/claude/work/portee/drive.b.kicad_pcb"); f=b.FindFootprintByReference("H12"); c=f.GetPosition()
for z in list(b.Zones()):
    if z.GetIsRuleArea() and str(z.GetZoneName())=="Portee_H12_B":
        o=z.Outline(); o.RemoveAllContours(); o.NewOutline()
        for k in range(48): o.Append(int(c.x+C(3.0)*math.cos(2*math.pi*k/48)),int(c.y+C(3.0)*math.sin(2*math.pi*k/48)))
v=pcbnew.PCB_VIA(b); v.SetPosition(VECTOR2I(C(92.05),C(104.03))); v.SetWidth(dia); v.SetDrill(dr); v.SetNet(b.FindNet("SP2_3")); b.Add(v)
b.Save("/home/claude/work/portee/drive.c0.kicad_pcb")
