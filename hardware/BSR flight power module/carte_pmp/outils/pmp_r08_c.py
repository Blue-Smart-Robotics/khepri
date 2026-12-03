"""PMP r08 (etape c) : JB3 (BAT) en (157,5 ; 172,0) sur la barrette + (12 mm de large), J8 en (136,5 ; 145,0) entre
les deux barrettes."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
ALL = list(b.GetFootprints())
for f in ALL:
    r = f.GetReference()
    if r == "JB3":
        f.SetPosition(V(157.5, 172.0)); print("JB3 -> (157,5 ; 172,0)", [(p.GetNetname(), round(TM(p.GetPosition().x), 2)) for p in f.Pads()])
    if r == "J8":
        f.SetPosition(V(136.5, 145.0)); print("J8 -> (136,5 ; 145,0)")
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT C OK")
