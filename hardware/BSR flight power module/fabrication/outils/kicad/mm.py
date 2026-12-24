import pcbnew,sys,collections
b=pcbnew.LoadBoard(sys.argv[1]); c=collections.Counter()
for f in b.GetFootprints():
    for p in f.Pads():
        m=p.GetLocalSolderMaskMargin(); c[None if m is None else round(pcbnew.ToMM(m),3)]+=1
ds=b.GetDesignSettings(); print(c.most_common(6), pcbnew.ToMM(ds.m_SolderMaskExpansion), pcbnew.ToMM(ds.m_SolderMaskMinWidth))
