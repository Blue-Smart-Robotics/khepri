"""r15 : reperes de la nappe de la dalle 1,64" sur la carte facade (couche F.Fab, sans effet sur le cuivre).
- zone survolee par la nappe (bande de sortie, zone a composants, queue sur J9) : rien de plus haut que la cale sous la
  zone a composants, la nappe passe a z 4,6 au-dessus de la carte et descend sur J9 ;
- cale mousse de 4,5 mm collee sur la carte sous la zone a composants.
Arguments : carte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
K = lambda x, y: (132.67 + x, 100.0 - y)
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.F_Fab and isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith(("NAPPE ECRAN 1,64", "CALE MOUSSE")):
        b.Remove(d)
    elif d.GetLayer() == pcbnew.F_Fab and isinstance(d, pcbnew.PCB_SHAPE) and abs(pcbnew.ToMM(d.GetWidth()) - 0.12) < 1e-6:
        b.Remove(d)
def rect(x0, y0, x1, y1):
    (X0, Y0), (X1, Y1) = K(x0, y1), K(x1, y0)
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); s.SetStart(V(X0, Y0)); s.SetEnd(V(X1, Y1))
    s.SetLayer(pcbnew.F_Fab); s.SetWidth(FM(0.12)); b.Add(s)
def texte(x, y, t, h=0.8):
    tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetPosition(V(*K(x, y))); tx.SetLayer(pcbnew.F_Fab)
    tx.SetTextSize(V(h, h)); tx.SetTextThickness(FM(0.12)); b.Add(tx)
rect(29.86, -20.30, 45.17, -15.40)          # bande de sortie
rect(27.40, -15.40, 47.84, 1.24)            # zone a composants
rect(34.37, -0.53, 42.97, 4.27)             # queue + raidisseur sur J9
rect(31.17, -12.00, 46.17, -2.00)           # cale mousse
texte(37.6, -17.9, "NAPPE ECRAN 1,64 (z 4,6 a 5,75)")
texte(38.7, -7.0, "CALE MOUSSE 4,5 mm")
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
