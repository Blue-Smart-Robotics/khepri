"""r13 : prise USB-C de facade (PD 240 W vers la PMP) sur la carte facade.
- J105 : GCT USB4725 verticale CMS, IP67, 5 A / 48 V. Plan GCT incomplet -> empreinte PROVISOIRE sans pastilles
  (contour 11,4 x 7,5, coque 8,94 x 3,26, modele 3D d'encombrement). A remplacer par l'empreinte GCT.
- D118 : TVS SOD-123F sur VBUS_USB (SMF54A provisoire, a confirmer avec la protection de la PMP).
- J106 : pastilles du faisceau vers la PMP (fils soudes, inseres par l'arriere) : 1 VBUS 2 GND (AWG20, trous 1,2),
  3 CC1 4 CC2 5 D+ 6 D- (AWG26, trous 0,8). Bloc place entre J105, D103 et les pistes RXD/TXD de J3.
- Masse separee GND_USB (coque + broches GND de la prise), non reliee a la GND de la facade.
Arguments : carte [dossier_lib]"""
import pcbnew, sys, os, math
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
LIB = sys.argv[2] if len(sys.argv) > 2 else None
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
KFP = r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints"

refs = {f.GetReference() for f in b.GetFootprints()}
for r in ("J105", "J106", "D118"):
    if r in refs:
        print("RESULT DEJA FAIT", r); sys.exit(0)

def net(name):
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return b.FindNet(name)
NETS = {k: net(k) for k in ("VBUS_USB", "GND_USB", "USB_CC1", "USB_CC2", "USB_DP", "USB_DN")}

def seg(f, layer, x0, y0, x1, y1, w=0.1):
    s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1))
    s.SetLayer(layer); s.SetWidth(FM(w)); f.Add(s)
def rect(f, layer, x0, y0, x1, y1, w=0.1):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        seg(f, layer, a[0], a[1], c[0], c[1], w)
def text(f, layer, s, x, y, h=0.8, mirror=False):
    t = pcbnew.PCB_TEXT(f); t.SetText(s); t.SetLayer(layer); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(FM(h), FM(h))); t.SetTextThickness(FM(h * 0.15))
    if mirror: t.SetMirrored(True)
    f.Add(t); return t
def fields(f, ref, val, ry, vy, layer_ref=pcbnew.F_SilkS, layer_val=pcbnew.F_Fab):
    f.SetReference(ref); f.SetValue(val)
    f.Reference().SetPosition(V(0, ry)); f.Reference().SetLayer(layer_ref)
    f.Value().SetPosition(V(0, vy)); f.Value().SetLayer(layer_val)
    for t in (f.Reference(), f.Value()):
        t.SetTextSize(pcbnew.VECTOR2I(FM(0.8), FM(0.8))); t.SetTextThickness(FM(0.12))

# ---------- J105 : prise USB-C verticale (empreinte provisoire, repere au centre, a l'origine) ----------
def build_j105():
    f = pcbnew.FOOTPRINT(b); f.SetFPID(pcbnew.LIB_ID("facade", "GCT_USB4725_Verticale_PROVISOIRE"))
    f.SetPosition(V(0, 0)); f.SetAttributes(pcbnew.FP_SMD)
    fields(f, "J105", "GCT USB4725 (provisoire)", -4.6, 4.6)
    rect(f, pcbnew.F_Fab, -5.7, -3.75, 5.7, 3.75)
    a, r = 8.94 / 2 - 1.63, 1.63                       # coque : oblong 8,94 x 3,26
    seg(f, pcbnew.F_Fab, -a, -r, a, -r); seg(f, pcbnew.F_Fab, -a, r, a, r)
    for sx in (1, -1):
        arc = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_ARC)
        arc.SetArcGeometry(V(sx * a, -r), V(sx * (a + r), 0), V(sx * a, r)); arc.SetLayer(pcbnew.F_Fab); arc.SetWidth(FM(0.1)); f.Add(arc)
    rect(f, pcbnew.F_CrtYd, -6.0, -4.05, 6.0, 4.05, 0.05)
    for sx in (1, -1):                                  # coins de serigraphie
        for sy in (1, -1):
            seg(f, pcbnew.F_SilkS, sx * 5.85, sy * 3.9, sx * 4.35, sy * 3.9, 0.12)
            seg(f, pcbnew.F_SilkS, sx * 5.85, sy * 3.9, sx * 5.85, sy * 2.6, 0.12)
    text(f, pcbnew.F_Fab, "EMPREINTE PROVISOIRE", 0, -2.4, 0.6)
    text(f, pcbnew.F_Fab, "importer l'empreinte GCT", 0, 2.4, 0.6)
    m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KIPRJMOD}/lib/usbc.3dshapes/GCT_USB4725_encombrement.step"; f.Add3DModel(m)
    return f

# ---------- J106 : pastilles du faisceau (bibliotheque : vue cote fils = face composants) ----------
# decalages vus de l'avant (repere carte), origine = pastille 1 ; en bibliotheque le bloc est en miroir (y -> -y)
J106_PADS = [("1", 0.0, 0.0, 2.2, 1.2, "VBUS_USB", True), ("2", 2.8, 0.0, 2.2, 1.2, "GND_USB", False),
             ("3", 5.4, 0.0, 1.5, 0.8, "USB_CC1", False), ("4", 0.0, 2.6, 1.5, 0.8, "USB_CC2", False),
             ("5", 2.6, 2.6, 1.5, 0.8, "USB_DP", False), ("6", -2.6, 0.0, 1.5, 0.8, "USB_DN", False)]
LBL = {"1": "+", "2": "-", "3": "C1", "4": "C2", "5": "D+", "6": "D-"}
def build_j106(with_nets):
    f = pcbnew.FOOTPRINT(b); f.SetFPID(pcbnew.LIB_ID("facade", "Pastilles_Faisceau_USB_C_6"))
    f.SetPosition(V(0, 0)); f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fields(f, "J106", "Faisceau USB-C vers PMP", 4.3, -2.3)
    for num, dx, dy, size, drill, nn, sq in J106_PADS:
        p = pcbnew.PAD(f); p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(size, size)); p.SetDrillSize(V(drill, drill)); p.SetLayerSet(pcbnew.PAD.PTHMask())
        p.SetPosition(V(dx, -dy))
        if with_nets: p.SetNet(NETS[nn])
        f.Add(p)
    rect(f, pcbnew.F_CrtYd, -3.6, -3.6, 6.4, 1.35, 0.05)
    rect(f, pcbnew.F_Fab, -3.35, -3.35, 6.15, 1.1, 0.1)
    for num, dx, dy, size, drill, nn, sq in J106_PADS:
        if num in ("1", "2"):
            text(f, pcbnew.F_SilkS, LBL[num], dx, -dy + 1.95, 0.8)
    text(f, pcbnew.F_Fab, "1 VBUS 2 GND 3 CC1 4 CC2 5 D+ 6 D-", 1.4, 2.6, 0.5)
    text(f, pcbnew.F_Fab, "AWG20 : 1-2   AWG26 : 3-6", 1.4, 3.4, 0.5)
    return f

def save_lib(f):
    if not LIB: return "pas de bibliotheque"
    try:
        pcbnew.FootprintSave(LIB, f); return "ok"
    except Exception as e:
        try:
            io = pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP); io.FootprintSave(LIB, f); return "ok2"
        except Exception as e2:
            return f"echec {e} / {e2}"

# bibliotheque (a l'origine, face avant)
print("lib J105", save_lib(build_j105()))
print("lib J106", save_lib(build_j106(False)))

# ---------- placement ----------
J105_AT = (166.67, 127.0)
J106_AT = (166.9, 132.4)
D118_AT = (165.5, 120.5)
f = build_j105(); b.Add(f); f.SetPosition(V(*J105_AT))
g = build_j106(True); b.Add(g); g.SetPosition(V(*J106_AT)); g.Flip(g.GetPosition(), TB)
d = pcbnew.FootprintLoad(KFP + r"\Diode_SMD.pretty", "D_SOD-123F")
d.SetFPID(pcbnew.LIB_ID("Diode_SMD", "D_SOD-123F")); d.SetReference("D118"); d.SetValue("SMF54A (a confirmer)")
b.Add(d); d.SetPosition(V(*D118_AT)); d.Flip(d.GetPosition(), TB)
for p in d.Pads():
    p.SetNet(NETS["VBUS_USB"] if p.GetNumber() == "1" else NETS["GND_USB"])
newpads = list(g.Pads()) + list(d.Pads())
for p in newpads:
    pos = p.GetPosition(); print("pad", p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetNetname(),
                                 round(TM(pos.x), 3), round(TM(pos.y), 3), [round(TM(v), 2) for v in (p.GetSize().x, p.GetSize().y)])

# ---------- vias de couture GND trop proches des nouvelles pastilles ----------
tracks = list(b.GetTracks())
supp = []
for t in tracks:
    if t.Type() != pcbnew.PCB_VIA_T or t.GetNetname() != "GND": continue
    vx, vy = TM(t.GetPosition().x), TM(t.GetPosition().y); vr = TM(t.GetWidth(pcbnew.F_Cu)) / 2
    for p in newpads:
        px, py = TM(p.GetPosition().x), TM(p.GetPosition().y)
        half = max(TM(p.GetSize().x), TM(p.GetSize().y)) / 2
        reach = half * (math.sqrt(2) if p.GetShape() == pcbnew.PAD_SHAPE_RECT else 1.0)
        if math.hypot(vx - px, vy - py) - vr - reach < 0.45:
            supp.append((t, vx, vy)); break
for t, vx, vy in supp:
    b.Remove(t); print("via GND retiree", vx, vy)

f2 = pcbnew.ZONE_FILLER(b); f2.Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
print("RESULT OK nets", {k: v.GetNetCode() for k, v in NETS.items()}, "vias retirees", len(supp))
