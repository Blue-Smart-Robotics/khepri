"""r05 : deplacements des composants qui empietent sur les zones d'exclusion des vis de la Drive.
Exclusion nominale : cote F r 4,0 (rondelle isolante M3x7x1, r 3,5, + 0,5), cote B r 3,25 (tete de vis M3 + 0,5).
Exclusion minimale acceptee : F r 3,7 (rondelle + 0,2), B r 3,0 (tete + 0,25).
Pour chaque composant, on prend le deplacement de cout minimal parmi :
  strict (nominale, aucun cuivre d'un autre net touche)          cout = d
  reduit (minimale, aucun cuivre touche)                         cout = d + 0,8
  pistes (nominale ou minimale, recouvre des pistes d'autres nets, a reprendre au routage)  cout = d + 1,5 + 0,6/net
  cascade (le voisin qui gene est pousse dans la meme direction) cout = d + d_voisin + 1,0
Les composants sont traites du plus facile au plus difficile ; chaque deplacement retenu devient un obstacle.
Les pistes d'origine ne sont pas touchees. Sortie : deplacements_r05.json"""
import json, math, sys
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import translate, rotate
from shapely.ops import unary_union

D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "geom_r04.json"))
CLR, GAP = 0.20, 0.15
R_NOM = {"F": 4.0, "B": 3.25}; R_MIN = {"F": 3.7, "B": 3.0}
VIS = {h: c for h, c in D["holes"].items() if h != "H1"}
BOARD = box(78.2511 + 0.5, 80.0036 + 0.5, 232.7511 - 0.5, 130.0036 - 0.5)
FP = {f["ref"]: f for f in D["fps"]}
PADS = {}
for p in D["pads"]: PADS.setdefault(p["ref"], []).append(p)
def corps0(f):
    if f["ref"] == "J1": return box(77.96, 91.4991 - 4.47, 86.2, 91.4991 + 4.47)   # coque USB-C 8,94 mm
    x0, y0, x1, y1 = f["pads_bb"]; return box(x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1)
def poly(ps):
    gs = [Polygon(p["o"], p["h"]) for p in ps if len(p["o"]) >= 3]
    return unary_union([g if g.is_valid else g.buffer(0) for g in gs]) if gs else None
OB = {l: [] for l in D["layers"]}
for t in D["tracks"]:
    if t["layer"] in OB:
        pts = [t["a"], t["m"], t["b"]] if "m" in t else [t["a"], t["b"]]
        OB[t["layer"]].append((LineString(pts).buffer(t["w"] / 2, 8), t["net"], "piste"))
for v in D["vias"]:
    g = Point(v["pos"]).buffer(v["d"] / 2, 16)
    for l in OB: OB[l].append((g, v["net"], "via"))
for z in D["zones"]:
    if not z["rule"] and z["layer"] in OB:
        g = poly(z["fill"])
        if g is not None and not g.is_empty: OB[z["layer"]].append((g, z["net"], "zone"))
from shapely.strtree import STRtree
TREE = {l: STRtree([g for g, _, _ in v]) for l, v in OB.items()}
def OBQ(l, g): return [OB[l][i] for i in TREE[l].query(g)]
PG0 = {}
for ref, ps in PADS.items():
    for p in ps:
        for l, pp in p["poly"].items():
            g = poly(pp)
            if g is not None: PG0.setdefault(ref, []).append((l, g, p["net"], p["num"]))
STATE = {r: (0.0, 0.0, 0) for r in FP}
NEAR = {r: [q for q in FP if q != r and FP[q]["pads_bb"] and corps0(FP[q]).distance(corps0(FP[r])) < 14] for r in FP if FP[r]["pads_bb"]}           # deplacement courant de chaque composant
def place(g, f, dx, dy, rot):
    if rot: g = rotate(g, rot, origin=tuple(f["pos"]))
    return translate(g, dx, dy)
def corps(ref, mv=None):
    dx, dy, rot = mv or STATE[ref]; return place(corps0(FP[ref]), FP[ref], dx, dy, rot)
def pads(ref, mv=None):
    dx, dy, rot = mv or STATE[ref]; return [(l, place(g, FP[ref], dx, dy, rot), n, k) for l, g, n, k in PG0.get(ref, [])]
def ko(ref, mv, R):
    c = corps(ref, mv); r = R[FP[ref]["side"]]
    return [h for h, (x, y) in VIS.items() if c.distance(Point(x, y)) < r + 0.02]
def verif(ref, mv, R, pistes_ok, ignore=(), zones=None):
    """-> (None|raison, pistes_autres_nets, corps_genants)"""
    f = FP[ref]
    if ko(ref, mv, R): return "exclusion", [], []
    c = corps(ref, mv)
    if ref != "J1" and not BOARD.contains(c): return "bord", [], []
    gen = [r for r in NEAR[ref] if r != ref and r not in ignore and FP[r]["side"] == f["side"] and FP[r]["pads_bb"]
           and not r.startswith("H") and corps(r).distance(c) < GAP]
    pl = set()
    for l, g, net, num in pads(ref, mv):
        gg = g.buffer(CLR, 8)
        for og, onet, src in OBQ(l, gg):
            if (onet != net or not net) and gg.intersects(og):
                if pistes_ok and src == "piste": pl.add((onet, l)); continue
                if zones is not None and src == "zone": zones.add((onet, l)); continue
                return f"{src} {onet}", [], gen
        for r in NEAR[ref]:
            if r in ignore: continue
            for l2, g2, n2, k2 in pads(r):
                if l2 == l and (n2 != net or not net) and gg.intersects(g2): return f"pastille {r}", [], gen
    return (None if not gen else "corps"), sorted(pl), gen
def candidats(ref, dmax):
    f = FP[ref]; cx, cy = corps0(f).centroid.coords[0]
    h = min(VIS, key=lambda k: Point(VIS[k]).distance(corps0(f))); hx, hy = VIS[h]
    a0 = math.atan2(cy - hy, cx - hx)
    dirs = [math.pi / 2] if ref == "J1" else [a0 + math.radians(d) for d in (0, 20, -20, 40, -40, 60, -60, 90, -90)] + [0, math.pi / 2, math.pi, -math.pi / 2]
    rots = [0] if ref == "J1" else [0, 90]
    for k in range(1, int(dmax / 0.1) + 1):
        d = k * 0.1
        for rot in rots:
            for a in dirs:
                yield d, a, a0, rot, (round(d * math.cos(a), 2), round(d * math.sin(a), 2), rot)
NIVEAUX = [(R_NOM, 0.0, False, False, "nominale"), (R_NOM, 0.0, True, False, "nominale"), (R_MIN, 0.8, False, False, "minimale"),
           (R_MIN, 0.8, True, False, "minimale"), (R_NOM, 0.0, True, True, "nominale"), (R_MIN, 0.8, True, True, "minimale")]
def pousse(v, a, R, pistes_ok, zones_ok, contre, prof):
    """pousse le voisin v dans la direction a jusqu'a ce qu'il libere `contre` (liste de (ref, mv)) ; -> {ref: (mv, d, pistes, zones)} ou None"""
    old = STATE[v]
    for k in range(1, 41):
        dv = k * 0.1
        mvv = (round(old[0] + dv * math.cos(a), 2), round(old[1] + dv * math.sin(a), 2), old[2])
        if any(corps(v, mvv).distance(corps(r, m)) < GAP for r, m in contre): continue
        zl = set() if zones_ok else None
        rv, plv, genv = verif(v, mvv, R, pistes_ok, ignore=tuple(r for r, _ in contre), zones=zl)
        if rv is None: return {v: (mvv, dv, plv, sorted(zl or []))}
        if rv == "corps" and prof > 0 and len(genv) <= 2:
            res = {v: (mvv, dv, plv, sorted(zl or []))}
            for w in genv:
                sub = pousse(w, a, R, pistes_ok, zones_ok, contre + [(v, mvv)], prof - 1)
                if not sub: res = None; break
                res.update(sub)
            if res: return res
    return None
def meilleur(ref, cascade=True, dmax=6.0):
    best = None
    for d, a, a0, rot, mv in candidats(ref, dmax):
        if ref == "J1" and d < 2.5: continue                  # marge pour le surmoulage de la fiche (12,4 mm)
        if best and d > best["cout"]: break
        dev = 0.15 * abs(math.remainder(a - a0, 2 * math.pi)) + (0.8 if rot else 0)
        for R, pen_r, pistes_ok, zones_ok, nom_r in NIVEAUX:
            zl = set() if zones_ok else None
            r, pl, gen = verif(ref, mv, R, pistes_ok, zones=zl)
            zl = sorted(zl or [])
            cout = d + dev + pen_r + (1.5 + 0.6 * len(pl) if pl else 0) + (2.5 + 0.5 * len(zl) if zl else 0)
            if r is None:
                if not best or cout < best["cout"]: best = dict(cout=cout, mv=mv, d=d, excl=nom_r, pistes=pl, zones=zl, voisins={})
            elif r == "corps" and cascade and len(gen) <= 2:
                vois = {}
                for v in gen:
                    sub = pousse(v, a, R, pistes_ok, zones_ok, [(ref, mv)], 2)
                    if not sub: vois = None; break
                    vois.update(sub)
                if vois:
                    pl2 = sorted(set(pl) | {x for o in vois.values() for x in o[2]})
                    zl2 = sorted(set(zl) | {x for o in vois.values() for x in o[3]})
                    cout2 = d + dev + pen_r + sum(o[1] for o in vois.values()) + 1.0 * len(vois) + (1.5 + 0.6 * len(pl2) if pl2 else 0) + (2.5 + 0.5 * len(zl2) if zl2 else 0)
                    if not best or cout2 < best["cout"]:
                        best = dict(cout=cout2, mv=mv, d=d, excl=nom_r, pistes=pl2, zones=zl2, voisins={v: o[0] for v, o in vois.items()})
    return best
CIBLES = [r for r, f in FP.items() if f["pads_bb"] and not r.startswith(("H", "JDC")) and ko(r, (0, 0, 0), R_NOM)]
if "J1" not in CIBLES: CIBLES.append("J1")
print("dans les exclusions :", CIBLES)
# ordre : du plus facile (deplacement strict le plus court) au plus difficile
pre = {}
for r in CIBLES:
    b = meilleur(r, cascade=False); pre[r] = b["cout"] if b else 99
ordre = sorted(CIBLES, key=lambda r: pre[r])
MOVES, ECHECS = {}, []
for r in ordre:
    b = meilleur(r) or meilleur(r, dmax=8.0)
    if not b: ECHECS.append(r); print(f"{r}: aucun emplacement"); continue
    STATE[r] = b["mv"]
    for v, mvv in b["voisins"].items(): STATE[v] = mvv
    MOVES[r] = b
    f = FP[r]
    print(f"{r:6s} {f['side']} {f['val'][:12]:12s} -> dx {b['mv'][0]:+.2f} dy {b['mv'][1]:+.2f} rot {b['mv'][2]:3d}  "
          f"excl {b['excl']}  pistes {b['pistes'] or '-'}  zones {b['zones'] or '-'}  voisins {list(b['voisins']) or '-'}")
OUT = {}
for r, mv in STATE.items():
    if mv != (0.0, 0.0, 0):
        f = FP[r]; b = MOVES.get(r)
        OUT[r] = {"dx": mv[0], "dy": mv[1], "rot": mv[2], "d": round(math.hypot(mv[0], mv[1]), 2), "side": f["side"], "val": f["val"],
                  "excl": b["excl"] if b else "nominale", "pistes_autres_nets": (b["pistes"] if b else []), "zones_a_remplir": (b["zones"] if b else []),
                  "pousse_par": next((k for k, m in MOVES.items() if r in m["voisins"]), None),
                  "trous": [h for h, (x, y) in VIS.items() if corps0(f).distance(Point(x, y)) < R_NOM[f["side"]] + 0.02],
                  "nets": sorted({p["net"] for p in PADS[r] if p["net"]})}
json.dump(OUT, open("deplacements_r05.json", "w"), indent=1)
print(len(OUT), "composants deplaces ; echecs :", ECHECS)
# controle final : plus rien dans les exclusions minimales
print("reste dans l'exclusion minimale :", [r for r in FP if FP[r]["pads_bb"] and not r.startswith(("H", "JDC")) and ko(r, STATE[r], R_MIN)])
print("reste dans l'exclusion nominale :", [r for r in FP if FP[r]["pads_bb"] and not r.startswith(("H", "JDC")) and ko(r, STATE[r], R_NOM)])
