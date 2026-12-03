"""Carte de controle r08 (etape e), apres controle d'interferences avec les vrais modeles 3D de la PMP :
HM1 -> (136,5 ; 143,5), HM2 -> (156,0 ; 124,5) (HM1 tombait sur J8 et un condensateur de la PMP) ; J3C -> (126,0 ; 73,5)
(il touchait un condensateur de 12,8 mm de la PMP)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
NEW = {"HM1": (136.5, 143.5), "HM2": (156.0, 124.5), "J3C": (126.0, 73.5)}
for f in list(b.GetFootprints()):
    r = f.GetReference()
    if r in NEW: f.SetPosition(V(*NEW[r])); print(r, "->", NEW[r])
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT E OK")
