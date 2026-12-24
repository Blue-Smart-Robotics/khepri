import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for r in sys.argv[3:]:
    f = b.FindFootprintByReference(r); f.SetAttributes(f.GetAttributes() | pcbnew.FP_ALLOW_SOLDERMASK_BRIDGES)
b.Save(sys.argv[2])
