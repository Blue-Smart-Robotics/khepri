import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
for d in b.GetDrawings():
    if d.IsOnLayer(pcbnew.B_Mask) or d.IsOnLayer(pcbnew.F_Mask):
        bb=d.GetBoundingBox(); print(d.GetClass(), d.GetShapeStr() if hasattr(d,"GetShapeStr") else "", b.GetLayerName(d.GetLayer()), [round(mm(v),2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())])
