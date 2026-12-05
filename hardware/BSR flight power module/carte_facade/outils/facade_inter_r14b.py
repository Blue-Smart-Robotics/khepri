"""r14b : reprises apres DRC de r14.
- SW103 a x 29,4 (repere assemblage) : son courtyard touchait celui de J102.
- J106 decale (pastille 1 en (173,4 ; 122,4)) : ses soudures cote avant tombaient sous le corps de SW102.
- bouts de pistes VCC sous les pattes de J107 et bout TMC_VL contre SW101 retires.
- references des condensateurs deplaces en couche Fab (chevauchements de serigraphie, a replacer au routage).
- empreinte facade:Pastilles_Faisceau_USB_C_3x2 enregistree dans la bibliotheque.
Arguments : carte dossier_lib"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); LIB = sys.argv[2]; FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
def seg(f, layer, x0, y0, x1, y1, w=0.1):
    s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(layer); s.SetWidth(FM(w)); f.Add(s)
def rect(f, layer, x0, y0, x1, y1, w=0.1):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        seg(f, layer, a[0], a[1], c[0], c[1], w)
# bibliotheque : J106 3 x 2 (vue cote fils = miroir y)
P6 = [("1", 0.0, 0.0, 2.2, 1.2, True), ("2", 2.8, 0.0, 2.2, 1.2, False), ("3", 0.0, 2.8, 1.5, 0.8, False),
      ("4", 2.8, 2.8, 1.5, 0.8, False), ("5", 0.0, 5.6, 1.5, 0.8, False), ("6", 2.8, 5.6, 1.5, 0.8, False)]
g = pcbnew.FOOTPRINT(b); g.SetFPID(pcbnew.LIB_ID("facade", "Pastilles_Faisceau_USB_C_3x2"))
g.SetPosition(V(0, 0)); g.SetAttributes(pcbnew.FP_THROUGH_HOLE); g.SetReference("J106"); g.SetValue("Faisceau USB-C vers PMP")
g.Reference().SetPosition(V(0, -8.0)); g.Value().SetPosition(V(0, -9.0)); g.Value().SetLayer(pcbnew.F_Fab)
for num, dx, dy, size, drill, sq in P6:
    p = pcbnew.PAD(g); p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(size, size)); p.SetDrillSize(V(drill, drill)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(dx, -dy)); g.Add(p)
rect(g, pcbnew.F_CrtYd, -1.35, -6.6, 4.15, 1.35, 0.05); rect(g, pcbnew.F_Fab, -1.1, -6.35, 3.9, 1.1, 0.1)
try:
    pcbnew.FootprintSave(LIB, g); print("lib J106 3x2 ok")
except Exception as e:
    print("lib J106 echec", e)
K = lambda x, y: (132.67 + x, 100.0 - y)
b.FindFootprintByReference("SW103").SetPosition(V(*K(29.4, 32.0)))
b.FindFootprintByReference("J106").SetPosition(V(173.4, 122.4))
for r in ("C101", "C102", "C128", "C129", "C130", "C131", "C132"):
    b.FindFootprintByReference(r).Reference().SetLayer(pcbnew.B_Fab)
tue = []
for t in list(b.GetTracks()):
    if t.Type() == pcbnew.PCB_VIA_T: continue
    x0, y0, x1, y1 = TM(t.GetStart().x), TM(t.GetStart().y), TM(t.GetEnd().x), TM(t.GetEnd().y)
    inb = lambda x, y: 143.5 <= x <= 156.5 and 122.7 <= y <= 130.3
    if t.GetNetname() == "VCC" and t.GetLayerName() == "B.Cu" and inb(x0, y0) and inb(x1, y1):
        tue.append((t, f"VCC ({x0:.2f};{y0:.2f})-({x1:.2f};{y1:.2f})"))
    elif t.GetNetname() == "TMC_VL" and min(math.hypot(x - 157.57, y - 126.59) for x, y in ((x0, y0), (x1, y1))) < 2.0:
        tue.append((t, f"TMC_VL ({x0:.2f};{y0:.2f})-({x1:.2f};{y1:.2f})"))
for t, w in tue:
    b.Remove(t); print("retire", w)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
