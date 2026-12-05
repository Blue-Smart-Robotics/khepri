"""r14c : reprises apres DRC de r14b.
- J106 (pastilles du faisceau USB-C) remonte au-dessus de SW102, pastille 1 en (169,0 ; 116,0) KiCad = (36,33 ; -16,0)
  assemblage : en (173,4 ; 122,4) elle coupait la piste RXD F.Cu et touchait les trous NPTH de J3 (Tag-Connect).
- vias de couture GND sous les nouvelles pastilles de J106 retires ; les deux vias de couture que J106 avait
  "recouverts" en r14b ((176 ; 122) et (176 ; 126), passes en GND_USB / USB_CC2) remis en GND.
- SW103 a x 162,3 KiCad (29,63 assemblage) : courtyard tangent a celui de J102 (0,1 mm), 0,75 mm des pattes de U4.
Arguments : carte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
j = b.FindFootprintByReference("J106"); j.SetPosition(V(169.0, 116.0))
j.Reference().SetLayer(pcbnew.B_Fab)
b.FindFootprintByReference("SW103").SetPosition(V(162.3, 68.0))
gnd = b.FindNet("GND")
for t in list(b.GetTracks()):
    if t.Type() != pcbnew.PCB_VIA_T: continue
    x, y = TM(t.GetPosition().x), TM(t.GetPosition().y)
    if 167.5 <= x <= 173.3 and 114.5 <= y <= 123.0 and t.GetNetname() == "GND":
        b.Remove(t); print("via retire", x, y)
    elif (abs(x - 176.0) < 1e-3 and abs(y - 122.0) < 1e-3) or (abs(x - 176.0) < 1e-3 and abs(y - 126.0) < 1e-3):
        print("via", x, y, t.GetNetname(), "-> GND"); t.SetNet(gnd)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
