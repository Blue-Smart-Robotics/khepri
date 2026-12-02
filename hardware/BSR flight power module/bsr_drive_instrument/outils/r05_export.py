"""r05 etape 1 : exporte la geometrie cuivre de la carte en JSON (pastilles, pistes, vias, remplissages de zones,
empreintes, trous de fixation) pour chercher hors de KiCad des deplacements sans collision."""
import pcbnew, sys, json, math
b = pcbnew.LoadBoard(sys.argv[1])
TM = pcbnew.ToMM
def pt(v): return [round(TM(v.x), 4), round(TM(v.y), 4)]
def chain(c): return [pt(c.CPoint(i)) for i in range(c.PointCount())]
def polyset(ps):
    out = []
    for i in range(ps.OutlineCount()):
        out.append({"o": chain(ps.Outline(i)), "h": [chain(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]})
    return out
CU = {pcbnew.F_Cu: "F.Cu", pcbnew.B_Cu: "B.Cu"}
for lid in b.GetEnabledLayers().CuStack():
    CU[lid] = b.GetLayerName(lid)
D = {"pads": [], "tracks": [], "vias": [], "zones": [], "fps": [], "holes": {}, "layers": list(CU.values())}
for f in b.GetFootprints():
    ref = f.GetReference()
    pads_bb = None
    for p in f.Pads():
        lay = [CU[l] for l in p.GetLayerSet().CuStack() if l in CU]
        polys = {}
        for l in p.GetLayerSet().CuStack():
            if l not in CU: continue
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, l, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
            polys[CU[l]] = polyset(ps)
        bb = p.GetBoundingBox()
        D["pads"].append({"ref": ref, "num": p.GetNumber(), "net": p.GetNetname(), "pos": pt(p.GetPosition()), "layers": lay,
                          "pth": p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH, "drill": round(TM(p.GetDrillSize().x), 3), "poly": polys})
        r = [TM(bb.GetLeft()), TM(bb.GetTop()), TM(bb.GetRight()), TM(bb.GetBottom())]
        pads_bb = r if pads_bb is None else [min(pads_bb[0], r[0]), min(pads_bb[1], r[1]), max(pads_bb[2], r[2]), max(pads_bb[3], r[3])]
    fb = f.GetBoundingBox(False)
    D["fps"].append({"ref": ref, "val": f.GetValue(), "fpid": str(f.GetFPID().GetLibItemName()), "side": "B" if f.IsFlipped() else "F",
                     "pos": pt(f.GetPosition()), "rot": f.GetOrientationDegrees(), "pads_bb": pads_bb,
                     "bb": [TM(fb.GetLeft()), TM(fb.GetTop()), TM(fb.GetRight()), TM(fb.GetBottom())], "dnp": bool(f.IsDNP())})
    if ref.startswith("H"): D["holes"][ref] = pt(f.GetPosition())
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        D["vias"].append({"pos": pt(t.GetPosition()), "d": round(TM(t.GetWidth(pcbnew.F_Cu)), 3), "net": t.GetNetname()})
    elif t.GetClass() == "PCB_ARC":
        D["tracks"].append({"a": pt(t.GetStart()), "m": pt(t.GetMid()), "b": pt(t.GetEnd()), "w": round(TM(t.GetWidth()), 3),
                            "layer": CU.get(t.GetLayer(), "?"), "net": t.GetNetname()})
    else:
        D["tracks"].append({"a": pt(t.GetStart()), "b": pt(t.GetEnd()), "w": round(TM(t.GetWidth()), 3),
                            "layer": CU.get(t.GetLayer(), "?"), "net": t.GetNetname()})
for z in b.Zones():
    if z.GetIsRuleArea():
        D["zones"].append({"rule": True, "name": z.GetZoneName(), "layers": [b.GetLayerName(l) for l in z.GetLayerSet().Seq()],
                           "outline": polyset(z.Outline())})
        continue
    for l in z.GetLayerSet().Seq():
        if l not in CU: continue
        D["zones"].append({"rule": False, "name": z.GetZoneName(), "net": z.GetNetname(), "layer": CU[l],
                           "fill": polyset(z.GetFilledPolysList(l)), "prio": z.GetAssignedPriority()})
edge = []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts: edge.append({"shape": int(d.GetShape()), "a": pt(d.GetStart()), "b": pt(d.GetEnd())})
D["edge"] = edge
json.dump(D, open("geom_r04.json", "w"))
print(len(D["pads"]), "pastilles", len(D["tracks"]), "pistes", len(D["vias"]), "vias", len(D["zones"]), "zones")
print("RESULT OK")
