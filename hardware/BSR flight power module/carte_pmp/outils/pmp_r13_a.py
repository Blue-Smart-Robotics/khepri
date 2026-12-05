"""PMP r13 : l'USB-C passe en facade (J105 de la carte facade). Sur la PMP :
- J10 : 6 pastilles de fils (faisceau depuis la facade, fils inseres par-dessous, soudure sur le dessus), coin avant
  droit (bande avant libre, Y 17 -> 24) : 1 VBUS_C 2 GND (AWG20, trous 1,2) / 3 C_CC1 4 C_CC2 5 PD_D_P 6 PD_D_N
  (AWG26, trous 0,8). A router par Halil vers C3-C5 / L1 (VBUS_C), U2 (C_CC1, C_CC2), R17 / R19 (PD_D_P / PD_D_N).
- J1 (USB-C d'origine) : non monte (DNP), empreinte conservee.
Arguments : carte [dossier_lib]"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
LIB = sys.argv[2] if len(sys.argv) > 2 else None
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
if b.FindFootprintByReference("J10") is not None:
    print("RESULT DEJA FAIT"); sys.exit(0)
# decalages vus du dessus (repere carte), origine = pastille 1 ; en bibliotheque (face composants = dessous) : y -> -y
PADS = [("1", 0.0, 0.0, 2.2, 1.2, "VBUS_C", True), ("2", 2.8, 0.0, 2.2, 1.2, "GND", False),
        ("3", 5.4, 0.0, 1.5, 0.8, "C_CC1", False), ("4", 0.0, 2.8, 1.5, 0.8, "C_CC2", False),
        ("5", 2.6, 2.8, 1.5, 0.8, "PD_D_P", False), ("6", 5.2, 2.8, 1.5, 0.8, "PD_D_N", False)]
AT = (125.0, 18.7)
def seg(f, layer, a, c, w):
    s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(layer); s.SetWidth(FM(w)); f.Add(s)
def rect(f, layer, x0, y0, x1, y1, w):
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4): seg(f, layer, P[i], P[(i + 1) % 4], w)
def text(f, layer, s, x, y, h):
    t = pcbnew.PCB_TEXT(f); t.SetText(s); t.SetLayer(layer); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(FM(h), FM(h))); t.SetTextThickness(FM(h * 0.15)); f.Add(t)
def build(with_nets):
    f = pcbnew.FOOTPRINT(b); f.SetFPID(pcbnew.LIB_ID("KHEPRI", "Pastilles_Faisceau_USB_C_2x3"))
    f.SetPosition(V(0, 0)); f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    f.SetReference("J10"); f.SetValue("Faisceau USB-C (facade J106)")
    f.Reference().SetPosition(V(2.6, -4.6)); f.Reference().SetLayer(pcbnew.F_SilkS)
    f.Value().SetPosition(V(2.6, -5.6)); f.Value().SetLayer(pcbnew.F_Fab)
    for t in (f.Reference(), f.Value()):
        t.SetTextSize(pcbnew.VECTOR2I(FM(0.8), FM(0.8))); t.SetTextThickness(FM(0.12))
    for num, dx, dy, size, drill, nn, sq in PADS:
        p = pcbnew.PAD(f); p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(size, size)); p.SetDrillSize(V(drill, drill)); p.SetLayerSet(pcbnew.PAD.PTHMask())
        p.SetPosition(V(dx, -dy))
        if with_nets: p.SetNet(b.FindNet(nn))
        f.Add(p)
    rect(f, pcbnew.F_CrtYd, -1.35, -3.8, 6.4, 1.35, 0.05)
    rect(f, pcbnew.F_Fab, -1.1, -3.55, 6.15, 1.1, 0.1)
    text(f, pcbnew.F_Fab, "1 VBUS 2 GND 3 CC1 4 CC2 5 D+ 6 D-", 2.6, -6.5, 0.5)
    return f
if LIB:
    try: pcbnew.FootprintSave(LIB, build(False)); print("lib ok")
    except Exception as e: print("lib echec", e)
f = build(True); b.Add(f); f.SetPosition(V(*AT)); f.Flip(f.GetPosition(), TB)
for p in f.Pads():
    print("pad", p.GetNumber(), p.GetNetname(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2))
j1 = b.FindFootprintByReference("J1")
j1.SetAttributes(j1.GetAttributes() | pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM)
print("J1 attributs", j1.GetAttributes())
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
