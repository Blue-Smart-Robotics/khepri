"""r15b : reperes de la nappe de la dalle 1,64" sur la carte facade (couche F.Fab, sans effet sur le cuivre).
Remplace les reperes r15 (nappe depliee, cale mousse) : seule la queue en Z (7,2 mm de large, raidisseur 8,6 mm) descend
de la dalle sur J9 ; elle survole la carte entre y -1,5 et 13,2 (repere assemblage).
Arguments : carte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
K = lambda x, y: (132.67 + x, 100.0 - y)
n = 0
for d in list(b.GetDrawings()):
    if d.GetLayer() != pcbnew.F_Fab: continue
    if isinstance(d, pcbnew.PCB_TEXT) and d.GetText().startswith(("NAPPE ECRAN 1,64", "CALE MOUSSE")):
        b.Remove(d); n += 1
    elif isinstance(d, pcbnew.PCB_SHAPE) and abs(pcbnew.ToMM(d.GetWidth()) - 0.12) < 1e-6:
        b.Remove(d); n += 1
print("reperes r15 retires", n)
(X0, Y0), (X1, Y1) = K(34.37, 13.3), K(42.97, -1.5)
s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); s.SetStart(V(X0, Y0)); s.SetEnd(V(X1, Y1))
s.SetLayer(pcbnew.F_Fab); s.SetWidth(FM(0.12)); b.Add(s)
tx = pcbnew.PCB_TEXT(b); tx.SetText("NAPPE ECRAN 1,64 EN Z (queue -> J9)"); tx.SetPosition(V(*K(38.67, 14.4)))
tx.SetLayer(pcbnew.F_Fab); tx.SetTextSize(V(0.8, 0.8)); tx.SetTextThickness(FM(0.12)); b.Add(tx)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
