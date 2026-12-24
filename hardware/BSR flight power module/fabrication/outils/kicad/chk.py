import pcbnew,sys
f=pcbnew.FootprintLoad(sys.argv[1],sys.argv[2]); print(f is not None and [(p.GetNumber(),pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y),pcbnew.ToMM(p.GetDrillSize().x)) for p in f.Pads()][:4], f and len(list(f.Pads())))
