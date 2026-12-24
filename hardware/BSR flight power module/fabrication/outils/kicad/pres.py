# pres.py carte.kicad_pcb x y r : tout ce qui est a moins de r de (x;y), par couche
import pcbnew, sys
from shapely.geometry import LineString, Polygon, Point
b = pcbnew.LoadBoard(sys.argv[1]); X, Y, R = map(float, sys.argv[2:5]); mm = pcbnew.ToMM; P = Point(X, Y); L = []
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd(); w = mm(t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth())/2
    g = P.distance(LineString([(mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)+1e-6)]))-w
    if g < R: L.append((g, f"{t.GetClass()[4:]} {t.GetNetname()} {b.GetLayerName(t.GetLayer())} ({mm(s.x):.2f};{mm(s.y):.2f})->({mm(e.x):.2f};{mm(e.y):.2f}) w{2*w:.2f}"))
for f in b.GetFootprints():
    for p in f.Pads():
        ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, p.GetPrincipalLayer() if hasattr(p, "GetPrincipalLayer") else p.GetLayer(), 0, 5000, pcbnew.ERROR_INSIDE)
        if ps.OutlineCount() == 0: continue
        o = ps.Outline(0); q = Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]); g = q.distance(P)
        if g < R: L.append((g, f"PAD {f.GetReference()}.{p.GetNumber()} {p.GetNetname()} {'B' if f.IsFlipped() else 'F'} ({mm(p.GetPosition().x):.2f};{mm(p.GetPosition().y):.2f})"))
for g, t in sorted(L): print(f"{g:6.3f} {t}")
