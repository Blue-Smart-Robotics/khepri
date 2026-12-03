"""Carte de controle - etape b : aligne J17 (2x8) sur les broches de J30 (2x10) de la BSR Drive r06
(repere : x_ctrl = 249,0286 - Y_drive ; y_ctrl = 238,0511 - X_drive, verifie sur les 4 trous communs) et affecte les nets."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
M = lambda X, Y: (249.0286 - Y, 238.0511 - X)
T17 = {}
DRV = {0: ("GND", "GND"), 1: ("CANL", "CANH")}
for c in range(2):
    for r in range(10):
        net = DRV[r][c] if r in DRV else ("+36V" if r <= 5 else "GND")   # J30 : r 2-5 DCBUS, r 6-9 PGND
        T17[M(80.706 + 2.54 * c, 126.36 - 2.54 * r)] = net
def aligne(ref, targets):
    f = b.FindFootprintByReference(ref)
    tp = list(targets.keys())
    tcx = sum(p[0] for p in tp) / len(tp); tcy = sum(p[1] for p in tp) / len(tp)
    for rot in (0, 90, 180, 270):
        pads = [(TM(p.GetPosition().x), TM(p.GetPosition().y)) for p in f.Pads()]
        cx = sum(p[0] for p in pads) / len(pads); cy = sum(p[1] for p in pads) / len(pads)
        f.Move(V(tcx - cx, tcy - cy))
        pads = [(TM(p.GetPosition().x), TM(p.GetPosition().y)) for p in f.Pads()]
        if all(min(math.dist(q, t) for t in tp) < 0.02 for q in pads):
            print(ref, "aligne, rotation supplementaire", rot); return f
        f.Rotate(f.GetPosition(), pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
    raise SystemExit(ref + " : alignement impossible")
f17 = aligne("J17", T17)
for p in f17.Pads():
    q = (TM(p.GetPosition().x), TM(p.GetPosition().y)); t = min(T17, key=lambda t: math.dist(q, t))
    p.SetNet(b.FindNet(T17[t]))
print("J17", sorted((int(p.GetNumber()), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in f17.Pads()))
print("cote J17", "B" if f17.IsFlipped() else "F")
# obstacles : composants (deux faces, broches traversantes) et pistes sous les nouvelles broches
for f in (f17,):
    bb = f.GetBoundingBox(False)
    for g in b.GetFootprints():
        if g.GetReference() == "J17": continue
        if g.GetBoundingBox(False).Intersects(bb): print("  ", f.GetReference(), "chevauche", g.GetReference(), g.GetValue(), "B" if g.IsFlipped() else "F")
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.8, 0.8)); s.SetTextThickness(FM(0.12))
s.SetText("Pile BSR Drive r06 : XT60 J17 remplacee par J17 femelle 2x10 2,54 (+36V x8, GND x8, CANL/CANH, GND x2) - CAN a router")
s.SetPosition(V(144.0, 26.5)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT B OK")
