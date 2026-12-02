import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
bb = b.GetBoardEdgesBoundingBox()
print("bord", pcbnew.ToMM(bb.GetX()), pcbnew.ToMM(bb.GetY()), pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight()))
ds = b.GetDesignSettings(); print("epaisseur", pcbnew.ToMM(ds.GetBoardThickness()))
for f in b.GetFootprints():
    r = f.GetReference()
    if r.startswith("J") or r.startswith("H") or "M3" in f.GetFPIDAsString():
        pads = [(p.GetNumber(), p.GetNetname()) for p in f.Pads()][:3]
        print(r, f.GetFPIDAsString(), [round(v,2) for v in pcbnew.ToMM(f.GetPosition())], "dessous" if f.IsFlipped() else "dessus", pads, f.GetValue())
for z in b.Zones():
    print("zone", z.GetNetname(), b.GetLayerName(z.GetLayer()), z.GetZoneName(), [round(v,1) for v in (pcbnew.ToMM(z.GetBoundingBox().GetX()),pcbnew.ToMM(z.GetBoundingBox().GetY()),pcbnew.ToMM(z.GetBoundingBox().GetWidth()),pcbnew.ToMM(z.GetBoundingBox().GetHeight()))])
m = [f.Models() for f in b.GetFootprints()]
n = sum(len(x) for x in m); print("modeles 3D", n, [x[0].m_Filename for x in m if len(x)][:5])
print("RESULT OK")
