"""r07 (etape b, commune carte de controle / PMP) : releve des nouvelles pastilles, des pistes et vias d'autres nets qu'elles
coupent (a reprendre au routage), et degagement local des remplissages des autres nets (pas de remplissage complet)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
REFS = ("J3B", "J3C", "JB1", "JB2", "JB3", "JB4", "H2", "H7", "H8", "HD2", "HD4", "HD7", "HCAV", "HP3", "HP6", "HPAV", "HM1", "HM2", "J25", "J8")
CLR = 0.25
NEW = [f for f in b.GetFootprints() if f.GetReference() in REFS]
PADS = [p for f in NEW for p in f.Pads()]
for f in NEW:
    print(f.GetReference(), "B" if f.IsFlipped() else "F", sorted((p.GetNumber(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in f.Pads()))
CU = list(b.GetEnabledLayers().CuStack())
def ppoly(p, l, clr):
    s = pcbnew.SHAPE_POLY_SET()
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: p.TransformHoleToPolygon(s, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE)
    else: p.TransformHoleToPolygon(s, FM(clr) + (max(p.GetSize().x, p.GetSize().y) - p.GetDrillSize().x) // 2, FM(0.01), pcbnew.ERROR_OUTSIDE)   # PTH : disque de la pastille sur toutes les couches (y compris internes)
    return s
conf = set()
for t in b.GetTracks():
    tl = [l for l in CU if t.IsOnLayer(l)]
    for p in PADS:
        if p.GetNetCode() == t.GetNetCode() and p.GetNetCode() > 0: continue
        if p.GetParentFootprint().GetReference() == "J25" and t.GetNetCode() == p.GetNetCode(): continue
        for l in tl:
            a = ppoly(p, l, CLR); s = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(s, l, 0, FM(0.01), pcbnew.ERROR_OUTSIDE)
            a.BooleanIntersection(s)
            if a.Area() > 1e8:
                conf.add((p.GetParentFootprint().GetReference(), "via" if t.GetClass() == "PCB_VIA" else "piste", t.GetNetname(), b.GetLayerName(l)))
for c in sorted(conf): print("  COUPE", c)
ncut = 0
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().CuStack():
        fill = z.GetFilledPolysList(l)
        if fill.OutlineCount() == 0: continue
        hole = pcbnew.SHAPE_POLY_SET(); n = 0
        for p in PADS:
            if p.GetNetCode() == z.GetNetCode() and p.GetNetCode() > 0: continue
            inter = pcbnew.SHAPE_POLY_SET(fill); inter.Unfracture(); inter.BooleanIntersection(ppoly(p, l, 0.0))
            if inter.Area() < 1e8: continue
            hole.Append(ppoly(p, l, 0.3)); n += 1
        if n:
            new = pcbnew.SHAPE_POLY_SET(fill); new.Unfracture(); hole.Simplify(); new.BooleanSubtract(hole); new.Fracture()
            z.SetFilledPolysList(l, new); ncut += 1
            print(f"  degage {z.GetNetname()} sur {b.GetLayerName(l)} ({n} pastilles)")
print("remplissages degages", ncut)
for f in NEW:
    bb = f.GetBoundingBox(False)
    for g in b.GetFootprints():
        if g is f or g.GetReference() in REFS: continue
        if g.IsFlipped() == f.IsFlipped() and g.GetBoundingBox(False).Intersects(bb):
            print("  CHEVAUCHE", f.GetReference(), g.GetReference(), g.GetValue())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT B OK")
