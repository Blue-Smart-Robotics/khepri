"""PMP r08 (etape a) : carte retournee (composants dessous, face a la carte de controle) et recentree.
- Tout le routage et tous les composants sont retournes autour de x = 144 (miroir gauche-droite, couches F<->B,
  In1<->In2) puis decales de +18 mm en x : bloc PMP x 124,7 -> 171,5.
- Contour reduit a x 123,2 -> 173,0 (y inchange) : la carte tient dans l'octogone de la tole avec son dessus a y 33,05.
- Retires : JB3, JB4 (reposes a l'etape b), H11 a H15 (nouveaux trous a l'etape b)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
LR = pcbnew.FLIP_DIRECTION_LEFT_RIGHT
DX = 18.0; C = V(144.0, 0.0)
FPS = list(b.GetFootprints()); DRW = list(b.GetDrawings()); TRK = list(b.GetTracks()); ZON = list(b.Zones())
OUT = ("JB3", "JB4", "H11", "H12", "H13", "H14", "H15")
FPS_K = [f for f in FPS if f.GetReference() not in OUT]; DRW_K = [d for d in DRW if d.GetLayer() != pcbnew.Edge_Cuts]
for f in FPS:
    if f.GetReference() in OUT: print(f.GetReference(), "retire"); b.Remove(f)
for d in DRW:
    if d.GetLayer() == pcbnew.Edge_Cuts: b.Remove(d)
n = [0, 0, 0, 0]
for f in FPS_K:
    f.Flip(C, LR); f.Move(V(DX, 0)); n[0] += 1
for t in TRK:
    t.Flip(C, LR); t.Move(V(DX, 0)); n[1] += 1
for z in ZON:
    z.Flip(C, LR); z.Move(V(DX, 0)); n[2] += 1
for d in DRW_K:
    d.Flip(C, LR); d.Move(V(DX, 0)); n[3] += 1
print("retournes : empreintes, pistes/vias, zones, dessins", n)
x0, y0, x1, y1 = 123.2, 28.85, 173.0, 178.85
for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FM(0.1))
    s.SetStart(V(*a)); s.SetEnd(V(*c)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT A OK")
