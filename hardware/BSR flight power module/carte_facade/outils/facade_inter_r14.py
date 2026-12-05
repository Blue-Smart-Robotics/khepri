"""r14 : commandes physiques en facade et USB-C deplacee (implantation choisie par Antoine le 5 decembre 2026).
Inverseurs C&K serie 7000 : 7101 (unipolaire, 2 positions verrouillees), levier verrouillable K12 (tirer pour basculer),
bornes PC verticales AV2 (pas 3,81), soudes cote avant ; l'ecrou est sous le capot, seul le canon et le levier depassent.
- SW101 MARCHE / ARRET de l'instrument et SW102 VOL / SOL en bas a droite (y -30,4 ; x 24,9 et 35,65 repere assemblage).
- SW103 COUPURE PROPULSION en haut a droite (29 ; 32), sous capot rouge (vis de tole du dessus decalee de 33 a 38,5).
- J107 : JST GH 6 vertical CMS, cote arriere, vers J29 de la carte de controle :
  1 SW_COM, 2 SW_MARCHE, 3 SW_VOL, 4 SW_SOL, 5 SW_PROP_MARCHE, 6 SW_PROP_COUPE (SW_COM non relie a la GND facade).
- J105 (USB-C) en bas, (13 ; -34,8) ; D118 a cote cote arriere ; J106 (pastilles du faisceau) en 3 x 2 sous le coin
  bas droit de l'ecran 1,64".
- Place liberee derriere SW101 : J101 decale de 5 mm vers la gauche, driver moteur U102 et ses 7 condensateurs
  (C101, C102, C128 a C132) deplaces sous l'ecran 1,64" (placement grossier a reprendre).
Arguments : carte dossier_lib"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); LIB = sys.argv[2]; FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
KFP = r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints"
K = lambda x, y: (132.67 + x, 100.0 - y)                      # repere assemblage -> KiCad
if b.FindFootprintByReference("SW101") is not None:
    print("RESULT DEJA FAIT"); sys.exit(0)

def net(name):
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return b.FindNet(name)
N = {k: net(k) for k in ("SW_COM", "SW_MARCHE", "SW_VOL", "SW_SOL", "SW_PROP_MARCHE", "SW_PROP_COUPE")}
def seg(f, layer, x0, y0, x1, y1, w=0.1):
    s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetLayer(layer); s.SetWidth(FM(w)); f.Add(s)
def rect(f, layer, x0, y0, x1, y1, w=0.1):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        seg(f, layer, a[0], a[1], c[0], c[1], w)
def text(f, layer, s, x, y, h=0.8):
    t = pcbnew.PCB_TEXT(f); t.SetText(s); t.SetLayer(layer); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(FM(h), FM(h))); t.SetTextThickness(FM(h * 0.15)); f.Add(t)
def fields(f, ref, val, ry, vy, lr=pcbnew.F_Fab, lv=pcbnew.F_Fab, h=0.7):
    f.SetReference(ref); f.SetValue(val)
    f.Reference().SetPosition(V(0, ry)); f.Reference().SetLayer(lr); f.Value().SetPosition(V(0, vy)); f.Value().SetLayer(lv)
    for t in (f.Reference(), f.Value()):
        t.SetTextSize(pcbnew.VECTOR2I(FM(h), FM(h))); t.SetTextThickness(FM(h * 0.14))
new_pads = []
def note_pads(f, tag, r_min=None):
    for p in f.Pads():
        r = max(TM(p.GetSize().x), TM(p.GetSize().y)) / 2
        th = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
        lay = "*" if th else ("B.Cu" if p.IsOnLayer(pcbnew.B_Cu) else "F.Cu")
        new_pads.append((TM(p.GetPosition().x), TM(p.GetPosition().y), r, lay, f"{tag}.{p.GetNumber()}"))

# ---------- inverseur C&K 7101 K12 AV2 (repere : axe du canon ; broches en colonne, 1 en haut) ----------
def build_sw(ref, val):
    f = pcbnew.FOOTPRINT(b); f.SetFPID(pcbnew.LIB_ID("facade", "CK_7101_K12_AV2_Vertical"))
    f.SetPosition(V(0, 0)); f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fields(f, ref, val, -7.6, 7.6)
    for i, y in enumerate((-3.81, 0.0, 3.81), 1):
        p = pcbnew.PAD(f); p.SetNumber(str(i)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_RECT if i == 1 else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(1.8, 1.8)); p.SetDrillSize(V(1.0, 1.0)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(0, y)); f.Add(p)
    rect(f, pcbnew.F_Fab, -3.45, -6.5, 3.45, 6.5)
    c = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_CIRCLE); c.SetCenter(V(0, 0)); c.SetEnd(V(3.18, 0)); c.SetLayer(pcbnew.F_Fab); c.SetWidth(FM(0.1)); f.Add(c)
    rect(f, pcbnew.F_CrtYd, -3.75, -6.8, 3.75, 6.8, 0.05)
    rect(f, pcbnew.F_SilkS, -3.6, -6.65, 3.6, 6.65, 0.12)
    text(f, pcbnew.F_Fab, "C&K 7101 K12", 0, -5.4, 0.5)
    m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KIPRJMOD}/lib/inverseurs.3dshapes/CK_7101_K12_encombrement.step"; f.Add3DModel(m)
    return f
try:
    pcbnew.FootprintSave(LIB, build_sw("SW?", "C&K 7101 K12 AV2")); print("lib inverseur ok")
except Exception as e:
    print("lib inverseur echec", e)
# levier en haut = commun (2) <-> broche du bas (3) ; levier en bas = commun <-> broche du haut (1)
SW = [("SW101", "MARCHE/ARRET  C&K 7101 K12 AV2", (24.9, -30.4), {"1": None, "2": "SW_COM", "3": "SW_MARCHE"}),
      ("SW102", "VOL/SOL  C&K 7101 K12 AV2", (35.65, -30.4), {"1": "SW_SOL", "2": "SW_COM", "3": "SW_VOL"}),
      ("SW103", "COUPURE PROPULSION  C&K 7101 K12 AV2 + capot rouge", (29.0, 32.0), {"1": "SW_PROP_MARCHE", "2": "SW_COM", "3": "SW_PROP_COUPE"})]
for ref, val, at, nets in SW:
    f = build_sw(ref, val); b.Add(f); f.SetPosition(V(*K(*at)))
    for p in f.Pads():
        n = nets[p.GetNumber()]
        if n: p.SetNet(N[n])
    note_pads(f, ref); print(ref, "en", K(*at))

# ---------- J107 GH 6 vertical, cote arriere ----------
j = pcbnew.FootprintLoad(KFP + r"\Connector_JST.pretty", "JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical")
j.SetFPID(pcbnew.LIB_ID("Connector_JST", "JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical"))
j.SetReference("J107"); j.SetValue("INVERSEURS vers J29 controle (GH 6)")
b.Add(j); j.SetPosition(V(150.0, 126.5)); j.Flip(j.GetPosition(), TB)
J107 = {"1": "SW_COM", "2": "SW_MARCHE", "3": "SW_VOL", "4": "SW_SOL", "5": "SW_PROP_MARCHE", "6": "SW_PROP_COUPE"}
for p in j.Pads():
    if p.GetNumber() in J107: p.SetNet(N[J107[p.GetNumber()]])
note_pads(j, "J107")

# ---------- USB-C : J105 en bas, D118, J106 en 3 x 2 ----------
J105_AT = K(13.0, -34.8)
f = b.FindFootprintByReference("J105"); f.SetPosition(V(*J105_AT)); print("J105 ->", J105_AT)
d = b.FindFootprintByReference("D118"); d.SetPosition(V(141.5, 128.0)); note_pads(d, "D118")
old = b.FindFootprintByReference("J106"); oldnets = {p.GetNumber(): p.GetNetname() for p in old.Pads()}; b.Remove(old)
# decalages vus de l'avant, origine = pastille 1 ; en bibliotheque (vue cote fils) : y -> -y
P6 = [("1", 0.0, 0.0, 2.2, 1.2, True), ("2", 2.8, 0.0, 2.2, 1.2, False), ("3", 0.0, 2.8, 1.5, 0.8, False),
      ("4", 2.8, 2.8, 1.5, 0.8, False), ("5", 0.0, 5.6, 1.5, 0.8, False), ("6", 2.8, 5.6, 1.5, 0.8, False)]
def build_j106(with_nets):
    g = pcbnew.FOOTPRINT(b); g.SetFPID(pcbnew.LIB_ID("facade", "Pastilles_Faisceau_USB_C_3x2"))
    g.SetPosition(V(0, 0)); g.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fields(g, "J106", "Faisceau USB-C vers PMP", -8.0, -9.0, pcbnew.F_SilkS, pcbnew.F_Fab, 0.8)
    for num, dx, dy, size, drill, sq in P6:
        p = pcbnew.PAD(g); p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_RECT if sq else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(size, size)); p.SetDrillSize(V(drill, drill)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(dx, -dy))
        if with_nets: p.SetNet(b.FindNet(oldnets[num]))
        g.Add(p)
    rect(g, pcbnew.F_CrtYd, -1.35, -6.6, 4.15, 1.35, 0.05)
    rect(g, pcbnew.F_Fab, -1.1, -6.35, 3.9, 1.1, 0.1)
    text(g, pcbnew.F_Fab, "1 VBUS 2 GND 3 CC1 4 CC2 5 D+ 6 D-", 1.4, 2.4, 0.5)
    return g
g = build_j106(True); b.Add(g); g.SetPosition(V(171.2, 125.0)); g.Flip(g.GetPosition(), TB); note_pads(g, "J106")
print("J106 ->", [(p.GetNumber(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in g.Pads()])

# ---------- place derriere SW101 : J101 et le driver moteur U102 ----------
j101 = b.FindFootprintByReference("J101"); j101.SetPosition(V(145.0, 134.5)); note_pads(j101, "J101")
MOVE = {"U102": (173.2, 108.0), "C128": (178.2, 108.0), "C131": (180.6, 108.6), "C132": (180.0, 104.2),
        "C129": (176.5, 103.8), "C130": (173.2, 103.8), "C101": (173.2, 112.6), "C102": (177.0, 112.6)}
for r, at in MOVE.items():
    m = b.FindFootprintByReference(r); print(r, (round(TM(m.GetPosition().x), 2), round(TM(m.GetPosition().y), 2)), "->", at)
    m.SetPosition(V(*at)); note_pads(m, r)

# ---------- vias de couture et pistes sous les nouvelles pastilles ----------
def dist_seg(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L2))
    return math.hypot(px - x0 - t * dx, py - y0 - t * dy)
retire = []
for t in list(b.GetTracks()):
    nn = t.GetNetname()
    if t.Type() == pcbnew.PCB_VIA_T:
        vx, vy = TM(t.GetPosition().x), TM(t.GetPosition().y); vr = TM(t.GetWidth(pcbnew.F_Cu)) / 2
        for px, py, pr, lay, who in new_pads:
            if math.hypot(vx - px, vy - py) - vr - pr < 0.4:
                retire.append((t, f"via {nn} ({vx:.2f};{vy:.2f}) sous {who}")); break
        continue
    x0, y0, x1, y1 = TM(t.GetStart().x), TM(t.GetStart().y), TM(t.GetEnd().x), TM(t.GetEnd().y); w = TM(t.GetWidth()) / 2
    tl = t.GetLayerName()
    for px, py, pr, lay, who in new_pads:
        if lay != "*" and lay != tl: continue
        if dist_seg(px, py, x0, y0, x1, y1) - w - pr < 0.15:
            retire.append((t, f"piste {nn} {tl} ({x0:.2f};{y0:.2f})-({x1:.2f};{y1:.2f}) sous {who}")); break
for t, why in retire:
    b.Remove(t); print("retire", why)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", len(retire), "elements retires", flush=True)
