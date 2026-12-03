"""PMP r07 (etape a) - carte tournee de 180 deg avec la carte de controle (meme repere KiCad).
- J7 (XT60 2+4) retiree : la puissance arrive par des coudes du bus DC.
- JB3 (BAT) et JB4 (GND) : trou metallise 4,5 mm, pastille 9 mm ; coude du bus DC sur le dessus de la PMP,
  vis M4 tete basse par-dessous (la tete reste dans les 12 mm entre carte de controle et PMP, hors des composants hauts).
- H11 n'a plus d'entretoise en face (H5 retire de la carte de controle) : il reste libre."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
f = b.FindFootprintByReference("J7")
if f: print("J7 retiree", [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]); b.Remove(f)
for ref, net, xy in (("JB3", "BAT", (168.0, 146.0)), ("JB4", "GND", (135.0, 173.5))):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue("Entree bus DC " + net + " (coude cuivre dessus, vis M4)")
    f.SetFPID(pcbnew.LIB_ID("KHEPRI", "BusDC_M4_PTH4.5_D9")); f.SetPosition(V(*xy))
    p = pcbnew.PAD(f); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(9, 9)); p.SetDrillSize(V(4.5, 4.5)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(*xy)); p.SetNet(b.FindNet(net))
    f.Add(p); b.Add(f); print(ref, net, xy, "net trouve" if b.FindNet(net) else "NET ABSENT")
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.8, 0.8)); s.SetTextThickness(FM(0.12))
s.SetText("r07 : PMP tournee de 180 deg avec la carte de controle. XT60 J7 retiree ; puissance par JB3 BAT / JB4 GND (coudes du bus DC dessus). H11 libre.")
s.SetPosition(V(144.0, 25.5)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT A OK")
