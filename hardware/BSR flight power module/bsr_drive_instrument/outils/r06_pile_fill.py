import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
fp = b.FindFootprintByReference("J30")
print("J30", "B" if fp.IsFlipped() else "F", sorted((int(p.GetNumber()), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in fp.Pads()))
# ---- 3. degagement des remplissages des autres nets (meme methode que r05)
clr = 0.3; ncut = 0
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().CuStack():
        fill = z.GetFilledPolysList(l)
        if fill.OutlineCount() == 0: continue
        hole = pcbnew.SHAPE_POLY_SET(); n = 0
        for p in list(fp.Pads()):
            if p.GetNetCode() == z.GetNetCode(): continue
            pp = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(pp, l, 0, FM(0.01), pcbnew.ERROR_OUTSIDE)
            inter = pcbnew.SHAPE_POLY_SET(fill); inter.Unfracture(); inter.BooleanIntersection(pp)
            if inter.Area() < 1e10: continue
            p.TransformShapeToPolygon(hole, l, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE)
            p.TransformHoleToPolygon(hole, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE); n += 1
        if n:
            new = pcbnew.SHAPE_POLY_SET(fill); new.Unfracture(); new.BooleanSubtract(hole); new.Fracture()
            z.SetFilledPolysList(l, new); ncut += 1
            print(f"  degage {z.GetNetname()} sur {b.GetLayerName(l)} ({n} broches)")
print("remplissages degages", ncut)
# ---- 4. repere
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.7, 0.7)); s.SetTextThickness(FM(0.1))
s.SetText("r06 : XT60 J9 retiree. Pile -> carte de controle : J30 2x10 2,54 (8 PGND, 8 DCBUS, CAN_L/CAN_H, 2 GND) - CAN a router jusqu'a J30")
s.SetPosition(V(150.0, 76.5)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
