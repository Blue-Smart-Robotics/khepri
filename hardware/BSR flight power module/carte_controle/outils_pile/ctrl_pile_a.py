"""Carte de controle - liaison de pile sans XT60 (etape a) : retire J17 (XT60 2+4 femelle), pose J17 = barrette
femelle 2 x 10 au pas de 2,54 (puissance et CAN, en face de J30 de la BSR Drive r06), cote B.
Placement grossier ici ; l'etape b aligne les broches sur la BSR Drive et affecte les nets."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
old = b.FindFootprintByReference("J17")
if old is not None and "XT60" in str(old.GetFPID().GetLibItemName()):
    print("J17 XT60 retiree", [(p.GetNumber(), p.GetNetname()) for p in old.Pads()]); b.Remove(old)
def socket(ref, val, cols, rows, lib, name, pos):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(val); f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetPosition(V(*pos))
    n = 0
    for r in range(rows):
        for c in range(cols):
            n += 1
            p = pcbnew.PAD(f); p.SetNumber(str(n)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
            p.SetShape(pcbnew.PAD_SHAPE_RECT if n == 1 else pcbnew.PAD_SHAPE_OVAL); p.SetSize(V(1.7, 1.7)); p.SetDrillSize(V(1.0, 1.0))
            p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(pos[0] - 2.54 * c, pos[1] + 2.54 * r)); f.Add(p)   # librairie PinSocket : 2e colonne en -x
    m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KICAD9_3DMODEL_DIR}/" + lib + ".3dshapes/" + name + ".wrl"; f.Add3DModel(m)
    b.Add(f); f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False)
    return f
socket("J17", "PILE 2x10 femelle 2,54 (haute) : +36V, GND, CAN", 2, 10, "Connector_PinSocket_2.54mm", "PinSocket_2x10_P2.54mm_Vertical", (134.0, 156.0))
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT A OK")
