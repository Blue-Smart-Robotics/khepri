"""r05 (a partir de r04) :
1. deplace les composants qui empietent sur les zones d'exclusion des vis / rondelles (deplacements_r05.json, calcules
   par deplacements2.py) ; le ROUTAGE D'ORIGINE EST CONSERVE tel quel (pistes et vias non touches) pour la reprise ;
   sur la couche User.Comments (groupe "r05_deplacements") : contour des anciennes pastilles, fleche ancienne -> nouvelle
   position et etiquette ; les remplissages des autres nets sont degages autour des pastilles deplacees (sans refaire le
   remplissage complet, qui casse la connectivite des plans importes d'Altium) ;
2. bus DC : languette portee a 16 mm ; par polarite 3 bornes CMS Wurth REDCUBE WP-SMBU 746600430 (M4, D7, h 3, 50 A,
   la meme reference que les phases) en triangle, cote B : 2 vers le bout de la carte, 1 vers l'interieur ;
   pastille CMS D8 + trou metallise D4,5 au centre (passage de la vis, liaison des couches) ; vias de couture dans la
   languette ; C79 (10 uF PGND/DCBUS) repose sur la languette cote F a l'entree du bus."""
import pcbnew, sys, json, math
b = pcbnew.LoadBoard(sys.argv[1])
FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
M = json.load(open("deplacements_r05.json"))
CMT = pcbnew.Cmts_User
grp = pcbnew.PCB_GROUP(b); grp.SetName("r05_deplacements"); b.Add(grp)
def trait(x0, y0, x1, y1, w=0.08):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(CMT); s.SetWidth(FM(w))
    s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); b.Add(s); grp.AddItem(s)
def texte(x, y, t, h=0.55):
    s = pcbnew.PCB_TEXT(b); s.SetLayer(CMT); s.SetText(t); s.SetPosition(V(x, y)); s.SetTextSize(V(h, h)); s.SetTextThickness(FM(h * 0.13))
    b.Add(s); grp.AddItem(s)
def contour(ps):
    for i in range(ps.OutlineCount()):
        c = ps.Outline(i); n = c.PointCount()
        for k in range(n):
            a, e = c.CPoint(k), c.CPoint((k + 1) % n)
            trait(TM(a.x), TM(a.y), TM(e.x), TM(e.y), 0.05)
FPS = {f.GetReference(): f for f in b.GetFootprints()}
# ---------- 1. deplacements
moved_pads = []
for ref, m in sorted(M.items()):
    f = FPS[ref]
    old = f.GetPosition(); ox, oy = TM(old.x), TM(old.y)
    for p in f.Pads():                                       # contour des anciennes pastilles
        for l in (pcbnew.F_Cu, pcbnew.B_Cu):
            if p.IsOnLayer(l):
                ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, l, 0, FM(0.01), pcbnew.ERROR_INSIDE); contour(ps); break
    if m["rot"]: f.Rotate(old, pcbnew.EDA_ANGLE(-m["rot"], pcbnew.DEGREES_T))   # shapely (y vers le bas) -> KiCad : signe oppose
    f.SetPosition(V(ox + m["dx"], oy + m["dy"]))
    nx, ny = ox + m["dx"], oy + m["dy"]; L = math.hypot(m["dx"], m["dy"])
    if L > 0.05:                                             # fleche ancienne -> nouvelle position
        ux, uy = m["dx"] / L, m["dy"] / L
        trait(ox, oy, nx, ny, 0.1)
        for s in (1, -1):
            trait(nx, ny, nx - 0.5 * ux + s * 0.3 * uy, ny - 0.5 * uy - s * 0.3 * ux, 0.1)
    face = "F" if m["side"] == "F" else "B"
    txt = f"{ref} r05 : {L:.1f} mm".replace(".", ",") + (f", rot {m['rot']}" if m["rot"] else "") + (" (pousse)" if m.get("pousse_par") else "")
    if ref == "C79": txt = "C79 r05 : sur la languette (entree bus DC)"
    if ref == "J1": txt = "J1 USB-C r05 : +2,5 mm (vis H10) - VBUS A4/B9 sans net"
    texte(ox, oy - 1.4, txt)
    for p in f.Pads(): moved_pads.append(p)
    print(f"{ref:5s} {face} ({ox:.2f},{oy:.2f}) -> ({nx:.2f},{ny:.2f}) rot {m['rot']}  pads", [(p.GetNumber(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2)) for p in f.Pads()][:3])
# degagement des remplissages des autres nets autour des pastilles deplacees (pas de remplissage complet)
LANG = ("Languette_PGND", "Languette_DCBUS", "Languette_PGND_int", "Languette_DCBUS_int")
ncut = 0
for z in b.Zones():
    if z.GetIsRuleArea() or z.GetZoneName() in LANG: continue
    for l in z.GetLayerSet().CuStack():
        fill = z.GetFilledPolysList(l)
        if fill.OutlineCount() == 0: continue
        clr = 0.3
        hole = pcbnew.SHAPE_POLY_SET(); n = 0
        for p in moved_pads:
            # seulement les vrais courts-circuits : pastille d'un autre net (avec net) posee DANS le remplissage
            if not p.IsOnLayer(l) or p.GetNetCode() <= 0 or p.GetNetCode() == z.GetNetCode(): continue
            pp = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(pp, l, 0, FM(0.01), pcbnew.ERROR_OUTSIDE)
            inter = pcbnew.SHAPE_POLY_SET(fill); inter.Unfracture(); inter.BooleanIntersection(pp)
            if inter.Area() < 1e10: continue                     # < 0,01 mm2 : simple defaut d'isolement, laisse au DRC
            p.TransformShapeToPolygon(hole, l, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE); n += 1
            if p.GetDrillSize().x > 0:
                p.TransformHoleToPolygon(hole, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE)
        if n:
            before = fill.Area()
            new = pcbnew.SHAPE_POLY_SET(fill); new.Unfracture(); new.BooleanSubtract(hole); new.Fracture()   # sans Unfracture, les fentes du remplissage se referment
            if abs(new.Area() - before) > 1:
                z.SetFilledPolysList(l, new); ncut += 1
                print(f"  remplissage degage : {z.GetNetname()} sur {b.GetLayerName(l)} ({(before - new.Area()) / 1e12:.2f} mm2)")
print("remplissages degages :", ncut)
# ---------- 2. bus DC : languette de 16 mm, 6 bornes M4 en triangle
for ref in ("JDC1", "JDC2", "JDC3", "JDC4"):
    if ref in FPS: b.Remove(FPS[ref])
for z in list(b.Zones()):
    if z.GetZoneName() in LANG: b.Remove(z)
X_OLD, X1 = 232.7511, 234.7511
for d in b.GetDrawings():
    if isinstance(d, pcbnew.PCB_SHAPE) and d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
        s, e = d.GetStart(), d.GetEnd()
        if TM(s.x) > X_OLD - 0.1: d.SetStart(V(X1, TM(s.y)))
        if TM(e.x) > X_OLD - 0.1: d.SetEnd(V(X1, TM(e.y)))
NEW = []
def zone(net, layer, pts, prio, name):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net)); z.SetAssignedPriority(prio); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(FM(x), FM(y))
    z.SetLocalClearance(FM(0.5)); z.SetMinThickness(FM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    b.Add(z); NEW.append(z)
L_GND, L_PWR = b.GetLayerID("Layer GND"), b.GetLayerID("Layer Power")
xa, xb = 218.0, X1 - 0.5
for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
    zone("PGND", lay, [(xa + 1.0, 80.5), (xb, 80.5), (xb, 105.6), (xa, 105.6), (xa, 102.6), (xa + 1.0, 102.6)], 1, "Languette_PGND")
    zone("DCBUS", lay, [(xa, 106.6), (xb, 106.6), (xb, 129.5), (xa, 129.5)], 1, "Languette_DCBUS")
zone("PGND", L_GND, [(xa, 103.2), (xa, 129.5), (xb, 129.5), (xb, 80.5), (xa + 1.0, 80.5), (xa + 1.0, 103.2)], 2, "Languette_PGND_int")
zone("DCBUS", L_PWR, [(xa, 103.9), (xa, 129.5), (xb, 129.5), (xb, 80.5), (xa + 1.0, 80.5), (xa + 1.0, 103.9)], 2, "Languette_DCBUS_int")
BORNES = [("JDC1", "PGND", 229.75, 85.03), ("JDC2", "PGND", 229.75, 96.53), ("JDC3", "PGND", 221.75, 90.78),
          ("JDC4", "DCBUS", 229.75, 113.53), ("JDC5", "DCBUS", 229.75, 125.03), ("JDC6", "DCBUS", 221.75, 119.28)]
for ref, net, x, y in BORNES:
    n = pcbnew.FOOTPRINT(b); n.SetFPID(pcbnew.LIB_ID("BSR_Instrument", "REDCUBE_WP-SMBU_M4_D7_SMT")); n.SetReference(ref); n.SetValue("746600430")
    pos = V(x, y); n.SetPosition(pos)
    p = pcbnew.PAD(n); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(8.0, 8.0))
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Paste); ls.AddLayer(pcbnew.F_Mask); p.SetLayerSet(ls)
    p.SetPosition(pos); n.Add(p); p.SetNet(b.FindNet(net))
    q = pcbnew.PAD(n); q.SetNumber("1"); q.SetAttribute(pcbnew.PAD_ATTRIB_PTH); q.SetShape(pcbnew.PAD_SHAPE_CIRCLE); q.SetSize(V(5.2, 5.2))
    q.SetDrillSize(V(4.5, 4.5)); q.SetLayerSet(pcbnew.PAD.PTHMask()); q.SetPosition(pos); n.Add(q); q.SetNet(b.FindNet(net))
    for k in range(8):                                     # contour du boitier (D7) sur F.Fab, repere une fois retourne
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        s = pcbnew.PCB_SHAPE(n); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.F_Fab); s.SetWidth(FM(0.1))
        s.SetStart(V(x + 3.5 * math.cos(a0), y + 3.5 * math.sin(a0))); s.SetEnd(V(x + 3.5 * math.cos(a1), y + 3.5 * math.sin(a1))); n.Add(s)
    b.Add(n); n.Flip(pos, pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False)
    print("borne", ref, net, (x, y), "cote", "B" if n.IsFlipped() else "F")
# vias de couture (D0,8 / 0,4) dans la languette, hors bornes et hors C79
C79 = FPS["C79"]; c79 = [(TM(p.GetPosition().x), TM(p.GetPosition().y)) for p in C79.Pads()]
nv = 0
for net, y0, y1 in (("PGND", 81.6, 104.6), ("DCBUS", 107.6, 128.4)):
    yy = y0
    while yy <= y1 + 1e-6:
        xx = 219.8
        while xx <= X1 - 1.2:
            ok = all(math.hypot(xx - x, yy - y) > 4.0 + 0.9 for _, _, x, y in BORNES) and all(math.hypot(xx - x, yy - y) > 2.2 for x, y in c79)
            if ok:
                v = pcbnew.PCB_VIA(b); v.SetPosition(V(xx, yy)); v.SetDrill(FM(0.4)); v.SetWidth(FM(0.8)); v.SetNet(b.FindNet(net)); b.Add(v); nv += 1
            xx += 1.5
        yy += 1.5
print("vias de couture", nv)
pcbnew.ZONE_FILLER(b).Fill(NEW)
texte(150.0, 77.5, "r05 : composants deplaces hors des exclusions des vis/rondelles - contour = ancienne position, fleche = deplacement ; "
                   "le routage d'origine est conserve : pistes a reprendre vers les nouvelles positions (chevelu)", 0.8)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
