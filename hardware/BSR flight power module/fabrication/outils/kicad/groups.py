"""groups.py dump.json NET : groupes de cuivre relies (zones remplies comprises)"""
import json, sys, collections
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
D=json.load(open(sys.argv[1])); n=sys.argv[2]; G=[];Y=[];T=[]
for p in D["pads"]:
    if p["net"]==n:
        for q,h in p["poly"]: G.append(Polygon(q).buffer(0)); Y.append(set(p["layers"])); T.append(f'{p["ref"]}.{p["n"]}')
for t in D["tracks"]:
    if t[5]==n: G.append(LineString([(t[0],t[1]),(t[2],t[3]+1e-6)]).buffer(t[4]/2)); Y.append({t[6]}); T.append(f'piste({t[0]:.2f},{t[1]:.2f})')
for v in D["vias"]:
    if v[4]==n: G.append(Point(v[0],v[1]).buffer(v[2]/2)); Y.append(set(D["layers"])); T.append(f'via({v[0]:.2f},{v[1]:.2f})')
for z in D["zones"]:
    if z["net"]==n and not z["rule"]:
        for l,F in z["fill"].items():
            for q,h in F: g=Polygon(q,h).buffer(0); G.append(g); Y.append({l}); c=g.representative_point(); T.append(f'zone{z["i"]}[{l[:8]}]({c.x:.1f},{c.y:.1f};{g.area:.0f}mm2)')
par=list(range(len(G)))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
tr=STRtree(G)
for a in range(len(G)):
    for b in tr.query(G[a],predicate="intersects"):
        if b>a and Y[a]&Y[b]: par[f(a)]=f(b)
c=collections.defaultdict(list)
for i in range(len(G)): c[f(i)].append(i)
for g in sorted(c.values(),key=len,reverse=True)[:int(sys.argv[3]) if len(sys.argv)>3 else 12]: print(len(g),[T[i] for i in g if not T[i].startswith(("via","piste"))][:14],[T[i] for i in g if T[i].startswith(("via","piste"))][:6])
