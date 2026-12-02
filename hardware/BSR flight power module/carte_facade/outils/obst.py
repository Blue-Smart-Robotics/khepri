import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
NIV = json.load(open("plaque_odrive_niveaux.json"))
Z_PL, DX_PL = 100.0, 1.33
def M3(pt): return (-pt[1] + DX_PL, Z_PL + pt[0])
def arcpts(a, m, b, n=12):
    (x1,y1),(x2,y2),(x3,y3)=a,m,b
    d=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
    if abs(d)<1e-9: return [a,b]
    ux=((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/d
    uy=((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/d
    r=math.hypot(x1-ux,y1-uy); t1=math.atan2(y1-uy,x1-ux); t2=math.atan2(y2-uy,x2-ux); t3=math.atan2(y3-uy,x3-ux)
    nrm=lambda t:t%(2*math.pi); ccw=nrm(t2-t1)<nrm(t3-t1); span=nrm(t3-t1) if ccw else -nrm(t1-t3)
    return [(ux+r*math.cos(t1+span*k/n), uy+r*math.sin(t1+span*k/n)) for k in range(n+1)]
def poly(items):
    pts=[]
    for it in items:
        if it[0]=="L": pts+=[M3(it[1]),M3(it[2])]
        elif it[0]=="A": pts+=arcpts(M3(it[1]),M3(it[2]),M3(it[3]))
    return Polygon(pts).buffer(0)
obs=[]
for f in NIV:
    if abs(f["z"]-5.0)<1e-3:
        g=unary_union([poly(lp["items"]) for lp in f["loops"] if lp["outer"]])
        for lp in f["loops"]:
            if not lp["outer"]: g=g.difference(poly(lp["items"]))
        obs.append(g)
    if abs(f["z"]-6.5)<1e-3: obs += [poly(lp["items"]) for lp in f["loops"] if lp["outer"]]
RAW=unary_union(obs)
zl=lambda za: -31.5-za
def chk(x, zs, r=6.5): return [round(RAW.distance(Point(x, zl(z)))-r,2) for z in zs]
if __name__=="__main__":
    print("bounds", RAW.bounds)
    print("V5b", chk(-30, [-71.5-24*k for k in range(6)]))
    print("r03", chk(-30, [-74,-96.5,-119,-152.5,-175,-197.5]))
