# -*- coding: utf-8 -*-
"""Deplie une piece pliee (tole ou barrette) : faces planes reliees par des plis cylindriques. deplie(shape, graine) -> dict(contour, trous, fraisures, plis)"""
import sys, math, numpy as np; sys.path[:0] = ["/home/claude/work/cad3", "/home/claude/work/cad"]
from base import *
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Cone, GeomAbs_Line, GeomAbs_Circle
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.TopAbs import TopAbs_WIRE
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
v = lambda p: np.array([p.X(), p.Y(), p.Z()]); un = lambda a: a/np.linalg.norm(a)
def faces(s):
    e = TopExp_Explorer(s, TopAbs_FACE); O = []
    while e.More(): O.append(TopoDS.Face(e.Current())); e.Next()
    return O
def aretes(f):
    """fils de la face : liste de listes (type, p0, p1, points, centre, rayon)"""
    out = []; w = TopExp_Explorer(f, TopAbs_WIRE); ext = BRepTools.OuterWire_s(f)
    while w.More():
        W = TopoDS.Wire(w.Current()); L = []; e = TopExp_Explorer(W, TopAbs_EDGE)
        while e.More():
            c = BRepAdaptor_Curve(TopoDS.Edge(e.Current())); a, b = c.FirstParameter(), c.LastParameter(); t = c.GetType(); n = 2 if t == GeomAbs_Line else max(6, int(abs(b-a)/math.radians(6))+2)
            P = np.array([v(c.Value(a+(b-a)*i/(n-1))) for i in range(n)]); C, R = (v(c.Circle().Location()), c.Circle().Radius()) if t == GeomAbs_Circle else (None, None); L.append(dict(t="L" if t == GeomAbs_Line else "C" if t == GeomAbs_Circle else "?", P=P, C=C, R=R, ang=abs(b-a))); e.Next()
        out.append((W.IsSame(ext), L)); w.Next()
    return sorted(out, key=lambda q: not q[0])
def boucle(L):
    """chaine les aretes en polygone 3D"""
    R = [q["P"] for q in L]; O = list(R.pop(0)); 
    while R:
        k = min(range(len(R)), key=lambda i: min(np.linalg.norm(R[i][0]-O[-1]), np.linalg.norm(R[i][-1]-O[-1]))); q = R.pop(k); O += list(q[1:] if np.linalg.norm(q[0]-O[-1]) < np.linalg.norm(q[-1]-O[-1]) else q[::-1][1:])
    return np.array(O)
def deplie(s, graine, t, K=0.40, verbeux=True):
    """graine : fonction (normale, centre, aire) -> score, la meilleure face plane sert de depart"""
    F = []
    for f in faces(s):
        a = BRepAdaptor_Surface(f); ty = a.GetType(); d = dict(f=f, w=aretes(f))
        if ty == GeomAbs_Plane:
            n = v(a.Plane().Axis().Direction()); n = -n if f.Orientation() == TopAbs_REVERSED else n
            if (a.Plane().Position().Direct()) is False: n = -n
            P = boucle(d["w"][0][1]); d.update(k="P", n=n, c=P.mean(0)); u = un(P[1]-P[0]) if np.linalg.norm(P[1]-P[0]) > 1e-6 else un(P[2]-P[0]); w = np.cross(n, u); d["A"] = Polygon([((p-P[0])@u, (p-P[0])@w) for p in P]).buffer(0).area
        elif ty == GeomAbs_Cylinder: c = a.Cylinder(); d.update(k="C", ax=v(c.Axis().Direction()), o=v(c.Axis().Location()), R=c.Radius())
        elif ty == GeomAbs_Cone: d.update(k="K")
        else: d.update(k="?")
        F.append(d)
    key = lambda P: tuple(sorted((tuple(np.round(P[0], 2)), tuple(np.round(P[-1], 2))))); E = {}
    for i, d in enumerate(F):
        for ext, L in d["w"]:
            for q in L:
                if q["t"] == "L": E.setdefault(key(q["P"]), []).append(i)
    i0 = max((i for i in range(len(F)) if F[i]["k"] == "P"), key=lambda i: graine(F[i]["n"], F[i]["c"], F[i]["A"])); n = F[i0]["n"]
    ax = [d["ax"] for d in F if d["k"] == "C" and abs(d["ax"]@n) < 1e-3 and d["R"] < 12]; a3 = un(ax[0]) if ax else un(np.cross(n, (0.0, 0.0, 1.0)) if abs(n[2]) < .9 else np.array([1., 0, 0])); m = {i0: (np.zeros(3), a3, np.cross(n, a3), np.zeros(2), np.array([1., 0]), np.array([0, 1.]))}; pile = [i0]; plis = []; vus = set()
    pt = lambda T, p: T[3]+T[4]*((p-T[0])@T[1])+T[5]*((p-T[0])@T[2])
    while pile:
        i = pile.pop(); T = m[i]
        for ext, L in F[i]["w"]:
            for q in L:
                if q["t"] != "L": continue
                for c in E[key(q["P"])]:
                    C = F[c]
                    if c == i or C["k"] != "C" or c in vus: continue
                    e = un(q["P"][1]-q["P"][0])
                    if abs(abs(C["ax"]@e)-1) > 1e-3: continue
                    # tangence
                    r = q["P"][0]-C["o"]; r = r-(r@e)*e
                    if abs(abs(un(r)@F[i]["n"])-1) > 1e-2: continue
                    for ex2, L2 in C["w"]:
                        for q2 in L2:
                            if q2["t"] != "L" or key(q2["P"]) == key(q["P"]) or abs(abs(un(q2["P"][1]-q2["P"][0])@e)-1) > 1e-3: continue
                            for j in E[key(q2["P"])]:
                                if j == c or F[j]["k"] != "P" or j in m: continue
                                r2 = q2["P"][0]-C["o"]; r2 = r2-(r2@e)*e
                                if abs(un(r2)@F[j]["n"]-un(r)@F[i]["n"]) > 1e-2: continue          # tangente et meme peau
                                th = math.acos(np.clip(F[i]["n"]@F[j]["n"], -1, 1)); conv = un(r)@F[i]["n"] > 0; Ri = C["R"]-t if conv else C["R"]; BA = th*(Ri+K*t); mid = F[i]["c"]
                                nn = np.cross(F[i]["n"], e); nn = nn if (q["P"][0]-mid)@nn > 0 else -nn; mm3 = np.cross(F[j]["n"], e); mm3 = mm3 if (F[j]["c"]-q2["P"][0])@mm3 > 0 else -mm3
                                e2 = T[4]*(e@T[1])+T[5]*(e@T[2]); n2 = T[4]*(nn@T[1])+T[5]*(nn@T[2]); p3 = q2["P"][0]; b2 = pt(T, q["P"][0])+e2*((p3-q["P"][0])@e)+n2*BA; m[j] = (p3, e, mm3, b2, e2, n2); pile.append(j); vus.add(c)
                                g0, g1 = pt(T, q["P"][0]), pt(T, q["P"][1]); plis.append(dict(bande=Polygon([g0, g1, g1+n2*BA, g0+n2*BA]), a=(g0+n2*BA/2), b=(g1+n2*BA/2), angle=math.degrees(th), Ri=Ri, sens="haut" if not conv else "bas", BA=BA))
    pol, trous = [], []
    for i, T in m.items():
        for ext, L in F[i]["w"]:
            P = np.array([pt(T, p) for p in boucle(L)])
            if ext: pol.append(Polygon(P).buffer(0))
            elif all(q["t"] == "C" for q in L) and max(np.linalg.norm(q["C"]-L[0]["C"]) for q in L) < 1e-3: trous.append(("cercle", pt(T, L[0]["C"]), L[0]["R"]))
            else: trous.append(("contour", P, [(q["t"], np.array([pt(T, p) for p in q["P"]]), None if q["C"] is None else pt(T, q["C"]), q["R"]) for q in L]))
    # fraisures : cones dont le grand cercle est sur la peau deplicee
    fr = []
    for d in F:
        if d["k"] != "K": continue
        R = sorted({(round(q["R"], 3), tuple(np.round(q["C"], 3))) for ex, L in d["w"] for q in L if q["t"] == "C"})
        if len(R) < 2: continue
        (r0, c0), (r1, c1) = R[0], R[-1]
        for h in trous:
            if h[0] != "cercle": continue
            for i, T in m.items():
                if abs((np.array(c1)-F[i]["c"])@F[i]["n"]) < 1e-2 and np.linalg.norm(pt(T, np.array(c1))-h[1]) < .02: fr.append((h[1], r0, r1)); break
            else: continue
            break
    cont = unary_union([p.buffer(1e-4) for p in pol]+[p["bande"].buffer(1e-3) for p in plis]).buffer(-1e-4)
    if verbeux: print("faces", len(m), "plis", [(round(p["angle"], 1), round(p["Ri"], 2), p["sens"], round(np.linalg.norm(p["b"]-p["a"]), 1)) for p in plis], "trous", len(trous), "fraisures", len(fr), cont.geom_type, [round(x, 2) for x in cont.bounds])
    return dict(contour=cont, trous=trous, fraisures=fr, plis=plis, t=t, K=K)
if __name__ == "__main__":
    import os
    lire = lambda n: orig(n)
    from pieces import PIECES
    for n, g, t in (("Tole_Demi_Octo_Haut", lambda n, c, A: n[1]*A, 1.0), ("Tole_Demi_Octo_Bas", lambda n, c, A: -n[1]*A, 1.0), ("Barrette_DC_Plus_r10", lambda n, c, A: A, 3.0), ("Barrette_DC_Moins_r10", lambda n, c, A: A, 3.0)):
        s = orig(n); print(n); deplie(s, g, t)
