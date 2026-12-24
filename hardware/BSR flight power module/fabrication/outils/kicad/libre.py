"""libre.py dump.json net x y rayon [diam=0.5] [isol=0.2] [couche_du_plan] : positions libres pour un via, la plus proche d'abord"""
import json, sys, math
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
D = json.load(open(sys.argv[1])); net = sys.argv[2]; x, y, R = map(float, sys.argv[3:6]); d = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5; c = float(sys.argv[7]) if len(sys.argv) > 7 else 0.2; pl = sys.argv[8] if len(sys.argv) > 8 else None
G = []; H = []
for p in D["pads"]:
    if p["drill"]: H.append((p["x"], p["y"], max(p["drill"], p["drilly"])/2))
    for q, h in p["poly"]:
        if len(q) > 2 and p["layers"]: G.append((Polygon(q).buffer(0), p["net"], True))
for t in D["tracks"]: G.append((LineString([(t[0], t[1]), (t[2], t[3]+1e-6)]).buffer(t[4]/2), t[5], False))
for v in D["vias"]: G.append((Point(v[0], v[1]).buffer(v[2]/2), v[4], False)); H.append((v[0], v[1], v[3]/2))
T = STRtree([g for g, *_ in G]); F = [Polygon(q, h).buffer(0) for z in D["zones"] if z["net"] == net and not z["rule"] for l, f in z["fill"].items() if pl is None or l == pl for q, h in f if len(q) > 2]
O = []
for i in range(-int(R/0.05), int(R/0.05)+1):
    for j in range(-int(R/0.05), int(R/0.05)+1):
        px, py = x+i*0.05, y+j*0.05; r = math.hypot(px-x, py-y)
        if r > R: continue
        P = Point(px, py); ok = all(math.hypot(px-a, py-b) >= rr+d/4+0.25 for a, b, rr in H if abs(a-px) < 3 and abs(b-py) < 3)
        if not ok: continue
        for k in T.query(P.buffer(d/2+c)):
            g, n, smd = G[k]; e = g.distance(P)
            if (n != net and e < d/2+c) or (n == net and smd and e < d/2): ok = False; break
        if ok and pl and not any(f.contains(P.buffer(d/2)) for f in F): ok = False
        if ok: O.append((round(r, 2), round(px, 2), round(py, 2)))
O.sort(); out = []
for o in O:
    if all(math.hypot(o[1]-a[1], o[2]-a[2]) > 0.4 for a in out): out.append(o)
    if len(out) >= 8: break
print(out)
