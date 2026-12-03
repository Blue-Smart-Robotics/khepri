"""PMP r08 (etape e) : HM1 -> (136,5 ; 143,5), HM2 -> (156,0 ; 124,5), en face des trous de la carte de controle."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
NEW = {"HM1": (136.5, 143.5), "HM2": (156.0, 124.5)}
for f in list(b.GetFootprints()):
    r = f.GetReference()
    if r in NEW: f.SetPosition(V(*NEW[r])); print(r, "->", NEW[r])
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT E OK")
