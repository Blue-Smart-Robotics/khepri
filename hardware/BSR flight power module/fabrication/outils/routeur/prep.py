"""prep.py dump.json conf.json sortie.txt : prepare l'entree de kroute.
conf : pitch, rule[edge,hole,h2h,viaR,viaH,viaClr,viaCost], layers[cout par couche, 0 = interdit], classes[[largeur,isolement],…], default [indices],
 nets {motif: {"cls":[…],"via":[d,h],"prio":x}}, only [motifs] / skip [motifs], power_zones [nets des zones a proteger], planes {net:[couches]}, usefill [nets], ripnets [nets dont les pistes sont refaites], keepout [[masque couches, flags, [pts]]], box [x0,y0,x1,y1]"""
import json, sys, fnmatch, math, collections
from shapely.geometry import Polygon, LineString, Point, box
from shapely.strtree import STRtree
D = json.load(open(sys.argv[1])); K = json.load(open(sys.argv[2])); out = open(sys.argv[3], "w")
P = K.get("pitch", 0.05); lay = D["layers"]; li = {n: i for i, n in enumerate(lay)}
E = D["edges"][0]; xs = [p[0] for p in E[0]]; ys = [p[1] for p in E[0]]
bx = K.get("box") or [min(xs), min(ys), max(xs), max(ys)]
X0, Y0 = math.floor(bx[0]/P)*P, math.floor(bx[1]/P)*P; NX, NY = int(round((bx[2]-X0)/P))+1, int(round((bx[3]-Y0)/P))+1
w = lambda *a: out.write(" ".join(str(x) for x in a)+"\n")
pts = lambda q: " ".join(f"{x:.4f} {y:.4f}" for x, y in q)
w("GRID", P, X0, Y0, NX, NY, len(lay)); w("RULE", *K["rule"]); w("LAY", *K["layers"])
for c in K["classes"]: w("CLS", c[0]/2, c[1])
nets = sorted({p["net"] for p in D["pads"] if p["net"]} | {t[5] for t in D["tracks"] if t[5]} | {z["net"] for z in D["zones"] if z["net"]}); nid = {n: i+1 for i, n in enumerate(nets)}
match = lambda n, L: any(fnmatch.fnmatchcase(n, m) for m in L)
rip = K.get("ripnets", [])
hv = {n: c for n, c in K.get("clr", {}).items()}          # isolement propre a un net
clr = lambda n: max([c for m, c in hv.items() if n and fnmatch.fnmatchcase(n, m)] or [0])
shapes = []; geoms = []                                     # (net, layers) alignes
def add(line, net, layers, g): out.write(line+"\n"); shapes.append((net, layers)); geoms.append(g)
mask = lambda L: sum(1 << li[l] for l in L)
for p in D["pads"]:
    if p["drill"]: w("HOLE", f'{p["x"]:.4f}', f'{p["y"]:.4f}', max(p["drill"], p["drilly"])/2, nid.get(p["net"], -1))
    if not p["layers"]: continue
    for q, h in p["poly"]:
        if len(q) < 3: continue
        g = Polygon(q).buffer(0); ep = g.area > 4
        smd = 1 if not p["drill"] and not ep else 0
        add(f'POL {mask(p["layers"])} {nid.get(p["net"], -1)} {clr(p["net"])} {smd} {len(q)} {pts(q)}', p["net"] or None, p["layers"], g)
for t in D["tracks"]:
    if match(t[5], rip): continue
    if len(t) > 8:                                           # arc : 8 cordes
        ax, ay, bxx, by, mx, my = t[0], t[1], t[2], t[3], t[8], t[9]; pl = [(ax, ay), (mx, my), (bxx, by)]
    else: pl = [(t[0], t[1]), (t[2], t[3])]
    for a, b in zip(pl, pl[1:]):
        add(f'CAP {1 << li[t[6]]} {nid.get(t[5], -1)} {t[4]/2:.4f} {clr(t[5])} 0 {a[0]:.4f} {a[1]:.4f} {b[0]:.4f} {b[1]:.4f}', t[5] or None, [t[6]], LineString([a, (b[0], b[1]+1e-6)]).buffer(t[4]/2))
for v in D["vias"]:
    if match(v[4], rip): continue
    w("HOLE", f"{v[0]:.4f}", f"{v[1]:.4f}", v[3]/2, nid.get(v[4], -1))
    add(f'CAP {(1 << len(lay))-1} {nid.get(v[4], -1)} {v[2]/2:.4f} {clr(v[4])} 0 {v[0]:.4f} {v[1]:.4f} {v[0]:.4f} {v[1]:.4f}', v[4] or None, lay, Point(v[0], v[1]).buffer(v[2]/2))
planes = {n: [li[l] for l in L] for n, L in K.get("planes", {}).items()}
usefill = K.get("usefill", []); fills = []
for z in D["zones"]:
    if z["rule"]:
        no = z["no"]
        for q, h in z["outline"]:
            m = mask([l for l in z["layers"] if l in li]); w("KO", m, (1 if no[0] else 0) | (2 if no[1] else 0), len(q), pts(q))
        continue
    pz = K.get("power_zones", [])
    if any(q.split("@")[0] == z["net"] and ("@" not in q or q.split("@")[1] in z["layers"]) for q in pz):
        for l in z["layers"]:
            for q, h in z["fill"].get(l, []): 
                g = Polygon(q).buffer(-0.02); g = g if g.geom_type == "Polygon" else max(g.geoms, key=lambda a: a.area) if not g.is_empty else None
                if g is not None and not g.is_empty: 
                    q2 = list(g.simplify(0.01).exterior.coords)[:-1]; add(f'POL {1 << li[l]} {nid[z["net"]]} {clr(z["net"])} 0 {len(q2)} {pts(q2)}', z["net"], [l], Polygon(q2).buffer(0))
    elif match(z["net"], usefill):
        for l in z["layers"]:
            for q, h in z["fill"].get(l, []): fills.append((z["net"], l, Polygon(q, h).buffer(0)))
    if z["net"] in planes:
        for l in z["layers"]:
            if li[l] in planes[z["net"]]:
                for q, h in z["outline"]: w("PLANE", nid[z["net"]], li[l], len(q), pts(q))
for z in D["zones"]:                                     # zones ou les pistes sont interdites mais pas les vias
    if not z["rule"]:
        for q in K.get("notrack_zones", []):
            a, _, l = q.partition("@")
            if a == z["net"]:
                for ll in z["layers"]:
                    if not l or l == ll:
                        for o, h in z["outline"]: w("KO", 1 << li[ll], 1, len(o), pts(o))
for m, fl, q in K.get("keepout", []): w("KO", m, fl, len(q), pts(q))
w("EDGE", len(E[0]), pts(E[0]))
for h in E[1]: w("EHOLE", len(h), pts(h))
# ilots par net
by = collections.defaultdict(list)
for i, (n, L) in enumerate(shapes):
    if n: by[n].append(i)
npads = collections.Counter(p["net"] for p in D["pads"] if p["net"]); todo = []
for n, L in by.items():
    if npads[n] < 2: continue
    if K.get("only") and not match(n, K["only"]): continue
    if match(n, K.get("skip", [])): continue
    par = {i: i for i in L}
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    ex = [(f"F{k}", l, g) for k, (m, l, g) in enumerate(fills) if m == n]
    for e in ex: par[e[0]] = e[0]
    G = [geoms[i] for i in L]+[e[2] for e in ex]; Kk = list(L)+[e[0] for e in ex]; LY = [set(shapes[i][1]) for i in L]+[{e[1]} for e in ex]; tr = STRtree(G)
    for a in range(len(G)):
        for b in tr.query(G[a], predicate="intersects"):
            if b > a and LY[a] & LY[b]: par[find(Kk[a])] = find(Kk[b])
    comp = collections.defaultdict(list)
    for i in Kk: comp[find(i)].append(i)
    isl = [[i for i in c if not isinstance(i, str)] for c in comp.values()]; isl = [c for c in isl if c]
    pm = 0
    if n in planes:
        thr = [c for c in isl if any(len(shapes[i][1]) > 1 for i in c)]; pm = sum(1 << l for l in planes[n])
        main = [i for c in thr for i in c]; isl = [main]+[c for c in isl if c not in thr] if thr else [[isl[0][0]]]+isl if False else ([main] if main else [])+[c for c in isl if c not in thr]
        if not main: isl = [[]]+isl
    if len(isl) < 2: continue
    # ilots sans pastille (bouts de piste) ignores
    keep = []
    for k, c in enumerate(isl):
        keep.append(c)
    conf = next((v for m, v in K.get("nets", {}).items() if fnmatch.fnmatchcase(n, m)), {})
    b = [geoms[i].bounds for c in keep for i in c]; span = max(q[2] for q in b)-min(q[0] for q in b)+max(q[3] for q in b)-min(q[1] for q in b)
    todo.append((n, keep, conf, conf.get("prio", span), pm))
for n, isl, conf, prio, pm in todo:
    cl = conf.get("cls", K["default"]); vd = conf.get("via", [K["rule"][3]*2, K["rule"][4]*2])
    out.write(f'NET {nid[n]} {prio:.3f} {vd[0]/2} {vd[1]/2} {len(cl)} {" ".join(map(str, cl))} {len(isl)}')
    for k, c in enumerate(isl): out.write(f' {pm if k == 0 else 0} {len(c)} {" ".join(map(str, c))}')
    out.write(" "+n.replace(" ", "_")+"\n")
    if "neck" in conf: w("NECK", nid[n], conf["neck"][-1], len(conf["neck"])-1, *conf["neck"][:-1])
out.close(); json.dump({str(v): k for k, v in nid.items()}, open(sys.argv[3]+".nets.json", "w")); print(len(shapes), "formes ;", len(todo), "nets a relier,", sum(len(t[1])-1 for t in todo), "liaisons")
