# bord.py carte.kicad_pcb dmax : objets cuivre a moins de dmax du contour (hors zones)
import pcbnew, sys
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import polygonize, unary_union
b = pcbnew.LoadBoard(sys.argv[1]); D = float(sys.argv[2]); mm = pcbnew.ToMM
ps = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps)
polys = []
for i in range(ps.OutlineCount()):
    o = ps.Outline(i); ext = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
    h = []
    for j in range(ps.HoleCount(i)):
        q = ps.Hole(i, j); h.append([(mm(q.CPoint(k).x), mm(q.CPoint(k).y)) for k in range(q.PointCount())])
    polys.append(Polygon(ext, h)); print("contour", polys[-1].bounds, "trous", len(h))
E = polys[0].exterior
def d(x, y): return E.distance(Point(x, y))
n = {}
for t in b.GetTracks():
    s, e, w = t.GetStart(), t.GetEnd(), mm(t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth())/2
    g = E.distance(LineString([(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)+1e-6)]))-w
    if g < D: print(f"{t.GetClass()} {t.GetNetname()} {b.GetLayerName(t.GetLayer())} ({mm(s.x):.2f};{mm(s.y):.2f})->({mm(e.x):.2f};{mm(e.y):.2f}) w{2*w:.2f} bord {g:.3f}")
for f in b.GetFootprints():
    for p in f.Pads():
        L = [l for l in p.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)]
        if not L: continue
        bb = p.GetBoundingBox(); q = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
        g = E.distance(q)
        if g < D: print(f"PAD {f.GetReference()}.{p.GetNumber()} {p.GetNetname()} ({mm(p.GetPosition().x):.2f};{mm(p.GetPosition().y):.2f}) bord {g:.3f}")
