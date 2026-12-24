# -*- coding: utf-8 -*-
"""kpy renfort.py dump.json entree.kicad_pcb sortie.kicad_pcb conf.json : double / triple les vias des nets de puissance et ajoute la couture de masse.
conf : {"power": {net: nb total de vias par changement de couche}, "stitch": {"net": "GND", "pas": 4, "d": 0.5, "h": 0.25}, "clr": 0.2, "edge": 0.4, "zones": [nets des zones a respecter]}"""
import pcbnew, sys, json, math, fnmatch
from pcbnew import FromMM, VECTOR2I
from shapely.geometry import Polygon, LineString, Point, box
from shapely.strtree import STRtree
D = json.load(open(sys.argv[1])); C = json.load(open(sys.argv[4])); b = pcbnew.LoadBoard(sys.argv[2]); clr = C.get("clr", 0.2); lay = D["layers"]; P = lambda x, y: VECTOR2I(FromMM(float(x)), FromMM(float(y)))
cu = [l for l in b.GetEnabledLayers().CuStack()]
G = []; H = []                      # (geometrie, net, couches), trous
for p in D["pads"]:
    if p["drill"]: H.append((p["x"], p["y"], max(p["drill"], p["drilly"])/2))
    for q, h in p["poly"]:
        if len(q) > 2 and p["layers"]: G.append((Polygon(q).buffer(0), p["net"], set(p["layers"]), bool(p["drill"]) is False))
for t in D["tracks"]: G.append((LineString([(t[0], t[1]), (t[2], t[3]+1e-6)]).buffer(t[4]/2), t[5], {t[6]}, False))
for v in D["vias"]: G.append((Point(v[0], v[1]).buffer(v[2]/2), v[4], set(lay), False)); H.append((v[0], v[1], v[3]/2))
for z in D["zones"]:
    if z["rule"]:
        if z["no"][1]:
            for q, h in z["outline"]: G.append((Polygon(q).buffer(0), "<exclusion>", set(z["layers"]), False))
    else:
        for l, f in z["fill"].items():
            if not any(fnmatch.fnmatchcase(z["net"], m.split("@")[0]) and ("@" not in m or m.split("@")[1] == l) for m in C.get("zones", [])): continue
            for q, h in f:
                if len(q) > 2: G.append((Polygon(q, h).buffer(0), z["net"], {l}, False))
E = D["edges"][0]; bord = Polygon(E[0], [h for h in E[1] if len(h) > 2]).buffer(0); T = STRtree([g[0] for g in G]); new = []
def libre(x, y, net, d, h):
    q = Point(x, y)
    if not bord.contains(q.buffer(d/2+C.get("edge", 0.4))): return False
    if any(math.hypot(x-a, y-c) < r+h/2+0.27 for a, c, r in H): return False
    for k in T.query(q.buffer(d/2+clr)):
        g, n, L, smd = G[k]; e = g.distance(q)
        if n != net and e < d/2+clr: return False
        if n == net and smd and e < d/2+0.03: return False
    return all(math.hypot(x-a, y-c) >= (d+dd)/2+(clr if n != net else 0.0) or n == net for a, c, dd, n in new)
def bout(a, c, w, net, l):          # un raccord de largeur w est-il permis sur la couche l ?
    s = LineString([a, c]).buffer(w/2)
    return all(not (G[k][1] != net and l in G[k][2] and G[k][0].distance(s) < 0.15) for k in T.query(s.buffer(0.16)))
def via(net, x, y, d, h):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetDrill(FromMM(h)); v.SetWidth(FromMM(d)); v.SetNetCode(b.FindNet(net).GetNetCode()); b.Add(v); H.append((x, y, h/2)); new.append((x, y, d, net))
def tr(net, a, c, w, l):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(FromMM(w)); t.SetLayer(cu[lay.index(l)]); t.SetNetCode(b.FindNet(net).GetNetCode()); b.Add(t)
tot = {}; manque = {}
for n, nb in C.get("power", {}).items():
    for v in [v for v in D["vias"] if v[4] == n]:
        x, y, d, h = v[:4]; L = [(t[6], t[4]) for t in D["tracks"] if t[5] == n and min(math.hypot(t[0]-x, t[1]-y), math.hypot(t[2]-x, t[3]-y)) < 0.05]
        if not L or max(w for _, w in L) < 0.45: continue
        deja = sum(1 for a in D["vias"] if a[4] == n and 0 < math.hypot(a[0]-x, a[1]-y) < 1.0)+sum(1 for a in new if a[3] == n and math.hypot(a[0]-x, a[1]-y) < 1.0)
        k = nb-1-deja; ls = {l for l, _ in L}
        for r in (0.58, 0.68, 0.8, 0.95):
            for i in range(16):
                if k <= 0: break
                a = i*math.pi/8; px, py = x+r*math.cos(a), y+r*math.sin(a)
                if libre(px, py, n, d, h) and all(bout((x, y), (px, py), 0.5, n, l) for l in ls):
                    via(n, px, py, d, h); k -= 1; tot[n] = tot.get(n, 0)+1
                    for l in ls: tr(n, (x, y), (px, py), 0.5, l)
        if k > 0: manque.setdefault(n, []).append((round(x, 1), round(y, 1), k))
S = C.get("stitch")
if S:
    n = S["net"]; F = {}
    for z in D["zones"]:
        if z["net"] == n and not z["rule"]:
            for l, f in z["fill"].items(): F.setdefault(l, []).extend(Polygon(q, h).buffer(0) for q, h in f if len(q) > 2)
    x0, y0, x1, y1 = bord.bounds; k = 0; pas = S["pas"]; ii = int((x1-x0)/pas)+1; jj = int((y1-y0)/pas)+1; ext = [lay[0], lay[-1]]
    for i in range(ii):
        for j in range(jj):
            ok = False
            for dx, dy in ((0, 0), (0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                x, y = x0+pas/2+i*pas+dx, y0+pas/2+j*pas+dy; q = Point(x, y).buffer(S["d"]/2+0.05)
                if sum(any(g.contains(q) for g in F.get(l, [])) for l in ext) >= S.get("faces", 1) and libre(x, y, n, S["d"], S["h"]): via(n, x, y, S["d"], S["h"]); k += 1; break
    tot["couture "+n] = k
b.Save(sys.argv[3]); print("vias ajoutes :", tot); print("changements de couche restes a un via :", manque)
