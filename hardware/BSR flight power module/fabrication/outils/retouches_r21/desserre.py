# -*- coding: utf-8 -*-
"""desserre.py in.kicad_pcb out.kicad_pcb cible [dep_max] : ecarte pistes et vias (jamais les pastilles) pour atteindre l'isolement cible.
   Les noeuds (extremites de pistes et vias d'un meme net au meme endroit) bougent ensemble ; un noeud sur une pastille ou au milieu d'une autre piste reste fixe."""
import pcbnew, sys, math, collections
from pcbnew import ToMM as mm, FromMM, VECTOR2I
src, dst, CIB = sys.argv[1], sys.argv[2], float(sys.argv[3]); DMAX = float(sys.argv[4]) if len(sys.argv) > 4 else 0.12
b = pcbnew.LoadBoard(src); CU = [l for l in b.GetEnabledLayers().CuStack()]
V = []; T = []; nodes = {}; nl = []
def noeud(net, p):
    k = (net, p.x, p.y)
    if k not in nodes: nodes[k] = len(nl); nl.append([mm(p.x), mm(p.y), mm(p.x), mm(p.y), False, 0])   # x y x0 y0 fixe nb
    nl[nodes[k]][5] += 1; return nodes[k]
for t in b.GetTracks():
    n = t.GetNetCode()
    if t.GetClass() == "PCB_VIA": V.append((t, noeud(n, t.GetPosition()), mm(t.GetWidth(pcbnew.F_Cu))/2, n, mm(t.GetDrillValue())/2))
    else: T.append((t, noeud(n, t.GetStart()), noeud(n, t.GetEnd()), mm(t.GetWidth())/2, n, t.GetLayer()))
# pastilles : polygones par couche
PADS = []; TROUS = []
for f in b.GetFootprints():
    for p in f.Pads():
        bb = p.GetBoundingBox(); npth = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
        if p.GetDrillSizeX() > 0: q = p.GetPosition(); TROUS.append((mm(q.x), mm(q.y), max(mm(p.GetDrillSizeX()), mm(p.GetDrillSizeY()))/2, p.GetNetCode(), npth))
        if npth: continue
        for l in CU:
            if not p.IsOnLayer(l): continue
            ps = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, l, 0, FromMM(0.003), pcbnew.ERROR_INSIDE)
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i); PADS.append(([(mm(o.CPoint(j).x), mm(o.CPoint(j).y)) for j in range(o.PointCount())], l, p.GetNetCode(), f.GetReference()+"."+p.GetNumber(), p))
# noeuds fixes : dans une pastille du net, ou au milieu d'une piste du net
def dps(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy; u = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L)); qx, qy = ax+u*dx, ay+u*dy
    return math.hypot(px-qx, py-qy), qx, qy, u
def dans(px, py, poly):
    c = False; j = len(poly)-1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > py) != (yj > py) and px < (xj-xi)*(py-yi)/(yj-yi)+xi: c = not c
        j = i
    return c
net_of = {}
for (n, x, y), i in nodes.items(): net_of[i] = n
parnet = collections.defaultdict(list)
for i, n in net_of.items(): parnet[n].append(i)
G = collections.defaultdict(list)
for q in PADS:
    xs = [p[0] for p in q[0]]; ys = [p[1] for p in q[0]]
    for i in parnet[q[2]]:
        x, y = nl[i][:2]
        if min(xs)-.01 <= x <= max(xs)+.01 and min(ys)-.01 <= y <= max(ys)+.01: nl[i][4] = True
for t in T:
    ax, ay = nl[t[1]][:2]; bx, by = nl[t[2]][:2]
    for i in parnet[t[4]]:
        if i in (t[1], t[2]) or nl[i][4]: continue
        x, y = nl[i][:2]
        if min(ax, bx)-.3 <= x <= max(ax, bx)+.3 and min(ay, by)-.3 <= y <= max(ay, by)+.3 and dps(x, y, ax, ay, bx, by)[0] < t[3]: nl[i][4] = True
print("noeuds", len(nl), "fixes", sum(1 for q in nl if q[4]), "vias", len(V), "pistes", len(T), "pastilles", len(PADS))
# objets generiques : (type, donnees, rayon, net, couches) ; type S = segment entre deux noeuds (via : meme noeud), P = polygone fixe, C = cercle fixe
O = []
for v in V: O.append(("S", v[1], v[1], v[2], v[3], None))
for t in T: O.append(("S", t[1], t[2], t[3], t[4], t[5]))
for q in PADS: O.append(("P", q[0], None, 0.0, q[2], q[1]))
for h in TROUS: O.append(("C", (h[0], h[1]), None, h[2], h[3] if not h[4] else -1, None))
def bbox(o, m=0):
    if o[0] == "S": a, c = nl[o[1]], nl[o[2]]; return min(a[0], c[0])-o[3]-m, min(a[1], c[1])-o[3]-m, max(a[0], c[0])+o[3]+m, max(a[1], c[1])+o[3]+m
    if o[0] == "P": xs = [p[0] for p in o[1]]; ys = [p[1] for p in o[1]]; return min(xs)-m, min(ys)-m, max(xs)+m, max(ys)+m
    return o[1][0]-o[3]-m, o[1][1]-o[3]-m, o[1][0]+o[3]+m, o[1][1]+o[3]+m
C = 1.0; grille = collections.defaultdict(list)
for i, o in enumerate(O):
    x0, y0, x1, y1 = bbox(o, CIB/2+DMAX+.02)
    for gx in range(int(x0//C), int(x1//C)+1):
        for gy in range(int(y0//C), int(y1//C)+1): grille[gx, gy].append(i)
paires = set()
for L in grille.values():
    for a in range(len(L)):
        for c in range(a+1, len(L)):
            i, j = L[a], L[c]; p, q = O[i], O[j]
            if p[4] == q[4] or (p[0] != "S" and q[0] != "S"): continue
            if p[5] is not None and q[5] is not None and p[5] != q[5]: continue
            paires.add((min(i, j), max(i, j)))
# vias entre eux et vias / trous : ecart de percage 0,25 (tous nets)
def proche_ss(a, b_, c, d):
    """points les plus proches entre deux segments : (dist, ua, uc, px, py, qx, qy)"""
    best = None
    def essai(D, ua, uc, px, py, qx, qy):
        nonlocal best
        if best is None or D < best[0]: best = (D, ua, uc, px, py, qx, qy)
    d1 = (b_[0]-a[0], b_[1]-a[1]); d2 = (d[0]-c[0], d[1]-c[1]); den = d1[0]*d2[1]-d1[1]*d2[0]
    if abs(den) > 1e-12:
        u = ((c[0]-a[0])*d2[1]-(c[1]-a[1])*d2[0])/den; w = ((c[0]-a[0])*d1[1]-(c[1]-a[1])*d1[0])/den
        if 0 <= u <= 1 and 0 <= w <= 1: x, y = a[0]+u*d1[0], a[1]+u*d1[1]; return (0.0, u, w, x, y, x, y)
    for (p, u) in ((a, 0.0), (b_, 1.0)): D, qx, qy, w = dps(p[0], p[1], c[0], c[1], d[0], d[1]); essai(D, u, w, p[0], p[1], qx, qy)
    for (p, w) in ((c, 0.0), (d, 1.0)): D, qx, qy, u = dps(p[0], p[1], a[0], a[1], b_[0], b_[1]); essai(D, u, w, qx, qy, p[0], p[1])
    return best
def ecart(i, j):
    p, q = O[i], O[j]
    if p[0] != "S": p, q, i, j = q, p, j, i
    a, c = nl[p[1]], nl[p[2]]
    if q[0] == "S": r = proche_ss(a, c, nl[q[1]], nl[q[2]]); return r[0]-p[3]-q[3], r, i, j
    if q[0] == "C": D, qx, qy, u = dps(q[1][0], q[1][1], a[0], a[1], c[0], c[1]); return D-p[3]-q[3], (D, u, 0, qx, qy, q[1][0], q[1][1]), i, j
    P = q[1]; best = None
    if dans(a[0], a[1], P): return -p[3], (0, 0, 0, a[0], a[1], a[0], a[1]), i, j
    for k in range(len(P)):
        r = proche_ss(a, c, P[k-1], P[k])
        if best is None or r[0] < best[0]: best = r
    return best[0]-p[3], best, i, j
def cible(p, q): return CIB+(0.05 if "C" in (p[0], q[0]) else 0)   # cuivre / trou : un peu plus
d0 = {k: ecart(*k)[0] for k in paires}
def bilan(tag):
    c = [ecart(*k)[0] for k in paires]; print(tag, "paires", len(c), "<cible", sum(1 for x in c if x < CIB-1e-4), "<0.16", sum(1 for x in c if x < .1599), "<0.15", sum(1 for x in c if x < .1499), "mini", round(min(c), 4))
RN = collections.defaultdict(float)
for o in O:
    if o[0] == "S": RN[o[1]] = max(RN[o[1]], o[3]); RN[o[2]] = max(RN[o[2]], o[3])
BB = b.GetBoardEdgesBoundingBox(); BB = (mm(BB.GetX())+.025, mm(BB.GetY())+.025, mm(BB.GetRight())-.025, mm(BB.GetBottom())-.025)   # carte rectangulaire
bilan("avant"); it = 0
actives = {k for k in paires if d0[k] < CIB+2*DMAX}
for it in range(400):
    dep = collections.defaultdict(lambda: [0.0, 0.0, 0.0]); nv = 0
    for k in actives:
        e, r, i, j = ecart(*k); p, q = O[i], O[j]; ma = cible(p, q)+0.002-e
        if ma <= 0: continue
        if d0[k] < -0.001: continue   # recouvrement d'origine (net-ties)
        nv += 1; D, ua, uc, px, py, qx, qy = r
        if D < 1e-9: continue
        nx, ny = (px-qx)/D, (py-qy)/D
        W = [(p[1], 1-ua, 1), (p[2], ua, 1)] if p[1] != p[2] else [(p[1], 1.0, 1)]
        if q[0] == "S": W += [(q[1], 1-uc, -1), (q[2], uc, -1)] if q[1] != q[2] else [(q[1], 1.0, -1)]
        W = [(n, w, s) for n, w, s in W if not nl[n][4] and w > 0.02]; S = sum(w*w for n, w, s in W)
        if S < 1e-6: continue
        for n, w, s in W: g = dep[n]; g[0] += s*nx*ma*w/S; g[1] += s*ny*ma*w/S; g[2] += 1
    if not nv: break
    for n, (dx, dy, c) in dep.items():
        q = nl[n]; x, y = q[0]+0.5*dx/max(1, c**.5), q[1]+0.5*dy/max(1, c**.5); ex, ey = x-q[2], y-q[3]; L = math.hypot(ex, ey)
        if L > DMAX: ex *= DMAX/L; ey *= DMAX/L
        q[0], q[1] = q[2]+ex, q[3]+ey; m = 0.262+RN[n]
        q[0] = max(min(q[2], BB[0]+m), min(max(q[2], BB[2]-m), q[0])); q[1] = max(min(q[3], BB[1]+m), min(max(q[3], BB[3]-m), q[1]))
bilan(f"apres {it+1} it"); m = 0
for (n, x, y), i in nodes.items():
    if math.hypot(nl[i][0]-nl[i][2], nl[i][1]-nl[i][3]) > 1e-5: m += 1
pt = lambda i: VECTOR2I(FromMM(round(nl[i][0], 4)), FromMM(round(nl[i][1], 4)))
for v in V:
    if v[0].GetPosition() != pt(v[1]): v[0].SetPosition(pt(v[1]))
for t in T:
    if t[0].GetStart() != pt(t[1]): t[0].SetStart(pt(t[1]))
    if t[0].GetEnd() != pt(t[2]): t[0].SetEnd(pt(t[2]))
rest = sorted((ecart(*k)[0], k) for k in paires if ecart(*k)[0] < CIB-1e-4)
nom = lambda o: ("via" if o[0] == "S" and o[1] == o[2] else "piste" if o[0] == "S" else "pastille" if o[0] == "P" else "trou")+":"+str(b.GetNetInfo().GetNetItem(o[4]).GetNetname() if o[4] >= 0 else "NPTH")
for e, k in rest[:40]: p, q = O[k[0]], O[k[1]]; r = ecart(*k)[1]; print(round(e, 4), nom(p), nom(q), round(r[3], 2), round(r[4], 2))
print("noeuds deplaces", m); b.Save(dst)
