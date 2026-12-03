"""Carte de controle r08 (etape c) : barrettes du bus DC en boucle continue (epine -> sous la PMP -> descente -> pied
sur la carte de controle). Les pieds se vissent sur des bornes CMS Wurth REDCUBE 746600430 (M4, h 3) :
- JB1 (+36V) reste en (158,0 ; 146,0) (pastille traversante O9 : la borne CMS se brase dessus) ;
- JB2 (GND) passe en (127,5 ; 160,0), pastille CMS O8 sur F.Cu (zone GND_TOP), dans la bande PGND de l'epine."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
ALL = list(b.GetFootprints())
for f in [g for g in ALL if g.GetReference() == "JB2"]: b.Remove(f); print("JB2 (115,5 ; 143,0) retire")
f = pcbnew.FOOTPRINT(b); f.SetReference("JB2"); f.SetValue("REDCUBE 746600430 CMS M4 (GND, pied de la barrette du bus DC)")
f.SetFPID(pcbnew.LIB_ID("KHEPRI", "REDCUBE_746600430_SMD")); f.SetPosition(V(127.5, 160.0))
p = pcbnew.PAD(f); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
p.SetSize(V(8.0, 8.0)); p.SetLayerSet(pcbnew.PAD.SMDMask()); p.SetPosition(V(127.5, 160.0)); p.SetNet(b.FindNet("GND")); f.Add(p); b.Add(f)
print("JB2 GND (127,5 ; 160,0) CMS O8")
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.6, 0.6)); s.SetTextThickness(FM(0.1))
s.SetText("JB1 / JB2 : bornes REDCUBE 746600430 CMS M4 h3, pieds des barrettes du bus DC (JB2 deplace depuis 115,5 ; 143,0)"); s.SetPosition(V(144.0, 22.0)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT C OK")
