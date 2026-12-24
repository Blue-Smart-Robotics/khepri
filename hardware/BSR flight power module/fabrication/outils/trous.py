# -*- coding: utf-8 -*-
"""Table des percages d'une piece : cylindres concaves (diametre, axe, position, etendue), cones associes"""
import sys; sys.path[:0] = ["/home/claude/work/fab/outils"]
from orientation import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Cone
from OCP.BRepGProp import BRepGProp_Face
from OCP.gp import gp_Pnt, gp_Vec
def percages(s, dmax=12.0, couv=300):
    """-> liste (diametre, axe, (point sur l'axe projete), t0, t1, couverture angulaire)"""
    e = TopExp_Explorer(s, TopAbs_FACE); G = {}
    while e.More():
        f = TopoDS.Face(e.Current()); a = BRepAdaptor_Surface(f); e.Next()
        if a.GetType() != GeomAbs_Cylinder: continue
        c = a.Cylinder(); R = c.Radius()
        if 2*R > dmax: continue
        d = c.Axis().Direction(); o = c.Axis().Location(); D = np.array([d.X(), d.Y(), d.Z()]); O_ = np.array([o.X(), o.Y(), o.Z()]); k = int(np.argmax(abs(D))); D = D*np.sign(D[k])
        u0, u1, v0, v1 = a.FirstUParameter(), a.LastUParameter(), a.FirstVParameter(), a.LastVParameter(); g = BRepGProp_Face(f); p, n = gp_Pnt(), gp_Vec(); g.Normal((u0+u1)/2, (v0+v1)/2, p, n); P = np.array([p.X(), p.Y(), p.Z()]); n = np.array([n.X(), n.Y(), n.Z()])
        r = P-O_; r = r-(r@D)*D
        if r@n > 0: continue       # convexe
        s0 = np.array([a.Value(u0, v).X() for v in (v0, v1)]), np.array([a.Value(u0, v).Y() for v in (v0, v1)]), np.array([a.Value(u0, v).Z() for v in (v0, v1)]); t = sorted(float(np.array([s0[0][i], s0[1][i], s0[2][i]])@D) for i in (0, 1)); B = O_-(O_@D)*D
        G.setdefault((round(2*R, 2), tuple(np.round(D, 3)+0.0), tuple(np.round(B, 2)+0.0)), []).append((t[0], t[1], np.degrees(u1-u0)))
    R_ = []
    for (d, D, B), L in G.items():
        L.sort(); seg = []
        for t0, t1, a in L:
            for q in seg:
                if t0 <= q[1]+.02 and t1 >= q[0]-.02: q[0] = min(q[0], t0); q[1] = max(q[1], t1); q[2] += a*(t1-t0); break
            else: seg.append([t0, t1, a*(t1-t0)])
        for t0, t1, a in seg:
            if t1-t0 > .05 and a/(t1-t0) > couv: R_.append((d, D, B, round(t0, 2), round(t1, 2)))
    return sorted(R_)
if __name__ == "__main__":
    for n in sys.argv[1:]:
        s, d = lire(n); print("==", n, d, [round(v, 2) for v in bbox(s)])
        for q in percages(s): print("  D", q[0], "axe", [float(v) for v in q[1]], "en", [float(v) for v in q[2]], "de", q[3], "a", q[4])
