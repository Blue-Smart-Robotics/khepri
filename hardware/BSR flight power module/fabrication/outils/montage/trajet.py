# -*- coding: utf-8 -*-
"""trajet.py : une piece (ou un ensemble) peut-elle entrer ? Balayage exact, FCL pour trouver les paires puis volume commun OpenCascade.
   essai(mobiles, fixes, positions) ; position = (dx, dy, dz) ou (dx, dy, dz, axe, point, angle en degres)"""
import sys, re, numpy as np, fcl, warnings; warnings.filterwarnings("ignore")
sys.path[:0] = ["/home/claude/work/cad3", "/home/claude/work/web"]
from cao_complete import pieces; from mesure import maillage
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec; from OCP.TopLoc import TopLoc_Location
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common; from OCP.GProp import GProp_GProps; from OCP.BRepGProp import BRepGProp; from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib
P = [p for p in pieces() if not p["s"].IsNull()]
for i, p in enumerate(P): p["i"] = i; p["court"] = p["nom"].split("/")[-1]
_b = {}
def boite(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False)
    c, d = b.CornerMin(), b.CornerMax(); return np.array([c.X(), c.Y(), c.Z(), d.X(), d.Y(), d.Z()])
def mdl(p):
    if p["i"] not in _b:
        V, T = maillage(p["s"], .04, .25)
        if len(T) == 0: _b[p["i"]] = None; return None
        m = fcl.BVHModel(); m.beginModel(len(T), len(V)); m.addSubModel(V, T); m.endModel(); _b[p["i"]] = (m, V.min(0), V.max(0))
    return _b[p["i"]]
def g(*motifs, src=None, sauf=()):
    """pieces dont le nom (complet ou court) correspond a un des motifs (expression reguliere, au debut)"""
    o = [p for p in P if (src is None or p["src"] in ((src,) if isinstance(src, str) else src)) and (not motifs or any(re.match(m, p["court"]) or re.match(m, p["nom"]) for m in motifs)) and not any(re.match(m, p["court"]) or re.match(m, p["nom"]) for m in sauf)]
    assert o, motifs; return o
def tr(pos):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(*[float(v) for v in pos[:3]]))
    if len(pos) > 3: r = gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(*[float(v) for v in pos[4]]), gp_Dir(*[float(v) for v in pos[3]])), np.radians(float(pos[5]))); t = t.Multiplied(r)
    return t
def mat(t): return np.array([[t.Value(i, j) for j in range(1, 5)] for i in range(1, 4)])
def commun(a, b, t):
    c = BRepAlgoAPI_Common(a["s"].Moved(TopLoc_Location(t)), b["s"]); s = c.Shape()
    if s.IsNull(): return 0, None
    q = GProp_GProps(); BRepGProp.VolumeProperties_s(s, q); v = abs(q.Mass())
    return v, (boite(s) if v > 1e-4 else None)
def essai(mob, fix, positions, seuil=.03, tait=False, ignore=()):
    """seuil : volume commun (mm3) au-dela duquel on parle de blocage"""
    fix = [f for f in fix if f not in mob and mdl(f)]; mob = [m for m in mob if mdl(m)]; R = {}
    co = {m["i"]: fcl.CollisionObject(mdl(m)[0]) for m in mob}; cf = {f["i"]: fcl.CollisionObject(mdl(f)[0]) for f in fix}; FB = np.array([np.r_[mdl(f)[1], mdl(f)[2]] for f in fix])
    for pos in positions:
        t = tr(pos); M = mat(t)
        for m in mob:
            _, a, b = mdl(m); C = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])@M[:, :3].T+M[:, 3]; lo, hi = C.min(0), C.max(0)
            for k in np.nonzero((FB[:, :3] <= hi).all(1) & (FB[:, 3:] >= lo).all(1))[0]:
                f = fix[k]; cle = (m["court"], f["nom"])
                if cle in R and R[cle][0] > 5*seuil and R[cle][3] > 3: continue
                if any(re.match(x, m["court"]) and re.match(y, f["court"]) for x, y in ignore): continue
                o = co[m["i"]]; o.setTransform(fcl.Transform(M[:, :3], M[:, 3]))
                if not fcl.collide(o, cf[f["i"]], fcl.CollisionRequest(), fcl.CollisionResult()): continue
                try: v, bb = commun(m, f, t)
                except Exception as e: v, bb = -1, None
                if abs(v) > seuil:
                    a0 = R.get(cle, (0, None, None, 0)); R[cle] = (max(v, a0[0]), pos if v > a0[0] else a0[1], bb if v > a0[0] else a0[2], a0[3]+1)
    if not tait:
        if not R: print("   libre")
        for (m, f), (v, pos, bb, n) in sorted(R.items(), key=lambda x: -x[1][0])[:14]: print(f"   BLOQUE {m} / {f} : {v:.2f} mm3 a {tuple(np.round(np.array(pos[:3], float), 1))}"+(f" boite {np.round(bb[3:]-bb[:3], 2)} autour de {np.round((bb[3:]+bb[:3])/2, 1)}" if bb is not None else "")+f" ({n} pos.)")
    return R
def droit(d, L, pas=.5, debut=.25): d = np.array(d, float); return [tuple(d*s) for s in np.arange(debut, L+pas/2, pas)]
