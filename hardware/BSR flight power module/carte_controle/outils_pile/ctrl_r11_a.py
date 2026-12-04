"""r11 : encoches O8,5 dans le bord arriere de la carte de controle au droit des vis JDC6 (X 158,25) et JDC3 (X 129,75) de
la Drive (Y 174,95) : ces deux vis sont sous la carte de controle (barrettes et pile au-dessus) ; on les serre a la cle male par
le trou d'acces O4,5 de la barrette et l'encoche (la vis passe dans l'encoche, tete O7,6).
Composants deplaces hors des encoches : C3 (-5.81, -15.97), C4 (-0.94, 2.58), C23 (-14.36, -12.05), C13 (-4.4, -3.7), C11 (3.42, -9.4).
Pistes et vias qui traversaient les encoches supprimes (a re-router : voir README / liste pour Halil)."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM; TM = pcbnew.ToMM; V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
FPS = list(b.GetFootprints()); TRK = list(b.GetTracks()); DRW = list(b.GetDrawings())
MOVES = {"C3": [-5.81, -15.97], "C4": [-0.94, 2.58], "C23": [-14.36, -12.05], "C13": [-4.4, -3.7], "C11": [3.42, -9.4]}
ENC = [158.25, 129.75]; YC, RE, YB = 174.95, 4.25, 178.85
for f in FPS:
    r = f.GetReference()
    if r in MOVES and MOVES[r]:
        p = f.GetPosition(); f.SetPosition(pcbnew.VECTOR2I(p.x + FM(MOVES[r][0]), p.y + FM(MOVES[r][1]))); print("deplace", r, MOVES[r])
def dans(x, y, m=0.6):
    for xc in ENC:
        if abs(x - xc) <= RE + m and YC <= y <= YB + 1: return True
        if math.hypot(x - xc, y - YC) <= RE + m: return True
    return False
n = 0
for t in TRK:
    pts = []
    a, e = t.GetStart(), t.GetEnd()
    for k in range(21):
        pts.append((TM(a.x + (e.x - a.x) * k / 20), TM(a.y + (e.y - a.y) * k / 20)))
    w = TM(t.GetWidth()) / 2 if t.GetClass() != "PCB_VIA" else 0.4
    if any(dans(x, y, 0.6 + w) for x, y in pts):
        print("supprime", t.GetClass(), t.GetNetname(), b.GetLayerName(t.GetLayer()), [round(v, 2) for v in pts[0]], [round(v, 2) for v in pts[-1]]); b.Remove(t); n += 1
print("pistes / vias supprimes", n)
# contour : rectangle -> polyligne avec deux encoches
for d in DRW:
    if d.GetLayer() == pcbnew.Edge_Cuts: print("contour retire", d.GetShapeStr()); b.Remove(d)
def seg(a, c):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FM(0.05)); b.Add(s)
def arc(a, m, c):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(*a), V(*m), V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FM(0.05)); b.Add(s)
X0, Y0, X1 = 104.0, 28.85, 184.0
seg((X0, Y0), (X1, Y0)); seg((X1, Y0), (X1, YB))
x = X1
for xc in ENC:                                   # de droite a gauche
    seg((x, YB), (xc + RE, YB)); seg((xc + RE, YB), (xc + RE, YC)); arc((xc + RE, YC), (xc, YC - RE), (xc - RE, YC)); seg((xc - RE, YC), (xc - RE, YB)); x = xc - RE
seg((x, YB), (X0, YB)); seg((X0, YB), (X0, Y0))
try:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); print("zones remplies")
except Exception as ex: print("zones", ex)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT R11A OK")
