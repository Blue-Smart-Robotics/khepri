"""kc python3 fulldump.py board.kicad_pcb out.json : cuivre complet (pistes, vias, zones remplies, pastilles, contours, textes de ref)"""
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
def poly(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i); pts = [(round(mm(o.CPoint(k).x), 4), round(mm(o.CPoint(k).y), 4)) for k in range(o.PointCount())]
        holes = []
        for h in range(ps.HoleCount(i)):
            hh = ps.Hole(i, h); holes.append([(round(mm(hh.CPoint(k).x), 4), round(mm(hh.CPoint(k).y), 4)) for k in range(hh.PointCount())])
        out.append([pts, holes])
    return out
D = {"tracks": [], "vias": [], "zones": [], "pads": [], "edges": [], "fps": [], "keepouts": []}
cu = [l for l in b.GetEnabledLayers().CuStack()]; D["layers"] = [b.GetLayerName(l) for l in cu]
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        D["vias"].append([mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue()), str(t.GetNetname()), b.GetLayerName(t.TopLayer()), b.GetLayerName(t.BottomLayer()), t.m_Uuid.AsString()])
    elif t.GetClass() == "PCB_ARC":
        D["tracks"].append([mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()), str(t.GetNetname()), b.GetLayerName(t.GetLayer()), t.m_Uuid.AsString(), mm(t.GetMid().x), mm(t.GetMid().y)])
    else:
        D["tracks"].append([mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()), str(t.GetNetname()), b.GetLayerName(t.GetLayer()), t.m_Uuid.AsString()])
for i, z in enumerate(list(b.Zones())+[q for f in b.GetFootprints() for q in f.Zones()]):
    lay = [l for l in z.GetLayerSet().Seq()]
    e = {"i": i, "net": str(z.GetNetname()), "rule": z.GetIsRuleArea(), "prio": z.GetAssignedPriority(), "layers": [b.GetLayerName(l) for l in lay], "outline": poly(z.Outline()), "fill": {}, "name": z.GetZoneName(), "clr": mm(z.GetLocalClearance() or 0), "minw": mm(z.GetMinThickness()), "uuid": z.m_Uuid.AsString()}
    if not e["rule"]:
        for l in lay:
            if z.HasFilledPolysForLayer(l): e["fill"][b.GetLayerName(l)] = poly(z.GetFilledPolysList(l))
    else: e["no"] = [z.GetDoNotAllowTracks(), z.GetDoNotAllowVias(), z.GetDoNotAllowPads(), z.GetDoNotAllowZoneFills() if hasattr(z, "GetDoNotAllowZoneFills") else z.GetDoNotAllowCopperPour(), z.GetDoNotAllowFootprints()]
    D["zones"].append(e)
for f in b.GetFootprints():
    p = f.GetPosition(); cy = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    D["fps"].append({"ref": f.GetReference(), "val": f.GetValue(), "x": mm(p.x), "y": mm(p.y), "rot": f.GetOrientationDegrees(), "side": "B" if f.IsFlipped() else "F", "dnp": f.IsDNP(), "fp": str(f.GetFPID().GetUniStringLibId()), "cy": poly(cy)})
    for q in f.Pads():
        ly = [b.GetLayerName(l) for l in cu if q.IsOnLayer(l)]
        ps = pcbnew.SHAPE_POLY_SET(); q.TransformShapeToPolygon(ps, cu[0] if q.IsOnLayer(cu[0]) else (cu[-1] if q.IsOnLayer(cu[-1]) else pcbnew.F_Cu), 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        D["pads"].append({"ref": f.GetReference(), "n": q.GetNumber(), "net": str(q.GetNetname()), "layers": ly, "poly": poly(ps) if ly else [], "x": mm(q.GetPosition().x), "y": mm(q.GetPosition().y), "drill": mm(q.GetDrillSize().x), "drilly": mm(q.GetDrillSize().y), "attr": q.GetAttribute(), "uuid": q.m_Uuid.AsString()})
ps = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps); D["edges"] = poly(ps)
json.dump(D, open(sys.argv[2], "w")); print(len(D["tracks"]), "pistes", len(D["vias"]), "vias", len(D["zones"]), "zones", len(D["pads"]), "pastilles", D["layers"])
