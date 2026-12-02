"""r03 : les 6 pastilles de phase a cosse M3 (J11-J13, J16-J18, trou metallise traversant) deviennent des bornes CMS
Wurth REDCUBE WP-SMBU 746600430 (M4, D7, h 3, 50 A) sur la couche B.Cu, cote pile (la couche F.Cu, cote MOSFET, est
tournee vers le dissipateur). Empreinte provisoire : pastille D8 a trou metallise D4,5 (passage de la vis, liaison aux plans
internes du meme net) (a confirmer sur le dessin de pastille Wurth). Meme net ; bornes decalees de 1 mm vers l'interieur
(y Altium 4,5 -> 5,5) pour garder 1,5 mm entre la couronne et le bord de carte."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
REF = ("J11", "J12", "J13", "J16", "J17", "J18")
lib = pcbnew.LIB_ID("BSR_Instrument", "REDCUBE_WP-SMBU_M4_D7")
for f in list(b.GetFootprints()):
    r = f.GetReference()
    if r not in REF: continue
    pos = f.GetPosition() + pcbnew.VECTOR2I(0, pcbnew.FromMM(-1.0)); net = [p for p in f.Pads() if p.GetNumber() == "1"][0].GetNet()
    b.Remove(f)
    n = pcbnew.FOOTPRINT(b); n.SetFPID(lib); n.SetReference(r); n.SetValue("746600430")
    n.SetPosition(pos)
    p = pcbnew.PAD(n); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(8.0), pcbnew.FromMM(8.0))); p.SetDrillSize(pcbnew.VECTOR2I(pcbnew.FromMM(4.5), pcbnew.FromMM(4.5)))
    p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(pos); n.Add(p); p.SetNet(net)
    c = pcbnew.PCB_SHAPE(n, pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.F_CrtYd); c.SetCenter(pos)
    c.SetEnd(pos + pcbnew.VECTOR2I(pcbnew.FromMM(4.25), 0)); c.SetWidth(pcbnew.FromMM(0.05)); n.Add(c)
    b.Add(n)
    n.Flip(pos, pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False)
    print(r, net.GetNetname(), pcbnew.ToMM(n.GetPosition()), "dessous" if n.IsFlipped() else "dessus")
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
