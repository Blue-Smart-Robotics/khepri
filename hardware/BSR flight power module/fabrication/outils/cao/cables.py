# -*- coding: utf-8 -*-
"""Cables et nappes de l'instrument, fil par fil. python3 cables.py [NOM…] : calcule, controle (distance aux pieces, rayon de pliage, longueur) et ecrit cables/*.npz + cables.json"""
import sys, os, json, math, subprocess, numpy as np
sys.path[:0] = ["/home/claude/work/scene", "/home/claude/work/cad3", "/home/claude/work/cad"]
J = json.load(open("/home/claude/work/cad3/cartes.json")); D = "/home/claude/work/cad3/cables/"; os.makedirs(D, exist_ok=True)
v = lambda *a: np.array(a, float); un = lambda a: np.asarray(a, float)/np.linalg.norm(a)
BR = {"facade": (lambda X, Y, h, s: v(X-132.67, 100-Y, -0.09+h if s == "F" else -1.6-h), v(0, 0, 1)), "controle": (lambda X, Y, h, s: v(161.33-X, 16.91+h if s == "F" else 15.4-h, -29.55-Y), v(0, 1, 0)),
      "pmp": (lambda X, Y, h, s: v(161.33-X, 33.51+h if s == "F" else 32.0-h, -29.55-Y), v(0, 1, 0)), "drive": (lambda X, Y, h, s: v(122.3586-Y, -0.5-h if s == "F" else 1.4+h, 17.2511-X), v(0, -1, 0)),
      "rond": (lambda X, Y, h, s: v(X-100, Y-100, 28.15-h if s == "F" else 28.95+h), v(0, 0, -1)), "anneau": (lambda X, Y, h, s: v(X-132.67, 100-Y, 11.9+h if s == "F" else 11-h), v(0, 0, 1))}
BLANC = (.93, .93, .89); NOIR = (.10, .10, .11)
class Conn: pass
def conn(b, ref, typ, e2=None, pins=None):
    """broches, sens de sortie des fils et volumes de la fiche accouplee (repere e1 : broche 1 -> n, e2 : vers les pattes, n : normale)"""
    f = J[b][ref]; s = f["side"]; p, n = BR[b]; n = n if s == "F" else -n; pads = sorted([q for q in f["pads"] if q[0].isdigit() and (pins is None or int(q[0]) in pins)], key=lambda q: int(q[0])); A = np.array([p(q[1], q[2], 0, s) for q in pads])
    c = Conn(); c.ref = f"{b}.{ref}"; e1 = un(A[-1]-A[0]); mp = [p(q[1], q[2], 0, s) for q in f["pads"] if q[0] == "MP" or (q[0] == "" and typ == "PB")]
    if e2 is None and not mp: t = math.radians(f["rot"]); e2 = p(math.sin(t), math.cos(t), 0, s)-p(0, 0, 0, s)          # +y du boitier KiCad
    elif e2 is None: m = np.mean(mp, 0)-A.mean(0); e2 = un(m-m.dot(e1)*e1)
    e2 = v(*e2); O = p(f["x"], f["y"], 0, s) if typ in ("GHV", "GHH", "PHS") else A.mean(0); O = O-(O-A.mean(0)).dot(e1)*e1; of = [(a-O).dot(e1) for a in A]; a = (len(A)-1)*np.linalg.norm(A[1]-A[0])/2; c.boites = []
    T = {"GHV": (-0.4, 7.3, "n", [((-a-1.7, a+1.7), (-1.45, .65), (1.0, 7.3)), ((-min(a+.2, 4.1), min(a+.2, 4.1)), (.65, 1.9), (3.0, 6.4))]),
         "GHH": (5.5, 1.72, "t", [((-a-1.7, a+1.7), (-1.0, 5.5), (.72, 2.75)), ((-min(a+.2, 3.2), min(a+.2, 3.2)), (1.0, 4.6), (2.75, 3.9))]),
         "PHS": (2.1, 8.6, "n", [((-a-1.9, a+1.9), (.7, 3.4), (1.7, 8.6))]), "PHT": (.5, 8.0, "n", [((-a-1.35, a+1.35), (-.95, 2.1), (.8, 8.0))]), "XH": (.5, 9.8, "n", [((-a-1.75, a+1.75), (-1.6, 2.6), (1.0, 9.8))]),
         "EH": (.3, 8.0, "n", [((-a-1.7, a+1.7), (-1.1, 1.75), (.8, 8.0))]), "KKR": (16.1, 2.9, "t", [((-a-1.3, a+1.3), (4.75, 16.1), (.0, 4.8)), ((-2.6, 2.6), (4.75, 14.0), (5.95, 6.9))]), "PB": (8.0, 1.35, "t", [((-a-1.3, a+1.3), (2.2, 8.0), (.15, 3.1))])}[typ]
    te, he, di, bo = T; c.P = np.array([O+e1*o+e2*te+n*he for o in of]); c.d = n if di == "n" else e2; c.e1, c.e2, c.n = e1, e2, n; c.boites = [(O, e1, e2, n, *q) for q in bo]; c.num = [int(q[0]) for q in pads]; c.net = [q[3] for q in pads]; return c
def microfit(b, ref):
    """43025-0600 dans l'embase couchee 43045-0600 : rangee 1-3 a 2,2 mm du circuit, 4-6 a 5,2 mm ; la fiche depasse de 11 mm"""
    f = J[b][ref]; p, n = BR[b]; A = {int(q[0]): p(q[1], q[2], 0, f["side"]) for q in f["pads"] if q[0]}; d = un(A[1]-A[4]); e = un(A[3]-A[1]); z0 = 8.92; pr = 11.0
    c = Conn(); c.ref = f"{b}.{ref}"; c.num = [1, 2, 3, 4, 5, 6]; c.net = [""]*6; c.P = np.array([A[k]+d*(z0+pr)+n*2.3 for k in (1, 2, 3)]+[A[k]+d*(z0+3+pr)+n*5.3 for k in (4, 5, 6)]); c.d = d; c.e1, c.e2, c.n = e, n, d; O = A[2]; c.boites = [(O, e, n, d, (-4.83, 4.83), (.6, 7.0), (z0-7, z0+pr)), (O, e, n, d, (-1.6, 1.6), (7.0, 8.6), (z0, z0+7))]; return c
def libre(P, d, ref="", net=None):
    c = Conn(); c.P = np.array(P, float); c.d = un(d); c.boites = []; c.ref = ref; c.num = list(range(1, len(P)+1)); c.net = net or [""]*len(P); return c
def sec(c, t, w, cols, rows=1, pas=.86, pasr=None, slots=None):
    """section du faisceau : centre, sens, sens de la largeur, rangement cols x rows"""
    c = v(*c); t = un(t); w = v(*w); w = un(w-w.dot(t)*t); h = np.cross(t, w); pasr = pasr or pas
    f = (lambda k, n: c+w*slots[k][0]+h*slots[k][1]) if slots else (lambda k, n: c+w*((k//rows)-(cols-1)/2)*pas+h*((k % rows)-(rows-1)/2)*pasr); return (f, t)
def courbe(pts, tau=1.12, pas=.6):
    """Hermite par morceaux ; pts = [(p, t)]"""
    O = [pts[0][0]]
    for (p, t), (q, u) in zip(pts, pts[1:]):
        L = np.linalg.norm(q-p); m = L*tau; n = max(2, int(math.ceil(L*1.15/pas))); s = np.linspace(0, 1, n+1)[1:, None]; O.extend((2*s**3-3*s**2+1)*p+(s**3-2*s**2+s)*m*t+(-2*s**3+3*s**2)*q+(s**3-s**2)*m*u)
    return np.array(O)
def fil(C0, i, C1, j, S, k, n, lead=(1.6, 1.6), tau=1.12, pre=None, post=None):
    p = [(C0.P[i], C0.d), (C0.P[i]+C0.d*lead[0], C0.d)]+([pre(C0, i, k)] if pre else []); p += [(f(k, n), un(t(k)) if callable(t) else t) for f, t in S]; p += ([post(C1, j, k)] if post else [])+[(C1.P[j]+C1.d*lead[1], -C1.d), (C1.P[j], -C1.d)]; return courbe(p, tau)
def rayon(c):
    a, b = c[1:-1]-c[:-2], c[2:]-c[1:-1]; la, lb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1); an = np.arccos(np.clip((a*b).sum(1)/(la*lb), -1, 1)); r = .5*(la+lb)/np.maximum(an, 1e-6); i = int(np.argmin(r)); return float(r[i]), c[i+1]
def arc(b, R, l=1.2, dl=0.0, dR=0.0, ordre=None):
    """quart de tour au ras de la fiche : les fils partent vers b ; dl, dR : etagement selon l'ordre"""
    b0 = b
    def g(C, i, k): b = un(b0(k) if callable(b0) else b0); o = ordre(C, i, k) if ordre else k; return (C.P[i]+C.d*(l+dl*o+R+dR*o)+b*(R+dR*o), b)
    return g
def retour(g):
    def h(C, i, k): p, t = g(C, i, k); return (p, -t)
    return h
CABLES = {}
def cable(nom, desc, fils, C0, C1, S, **k):
    """fils : [(broche0, broche1, signal, section AWG, diametre, couleur)]"""
    n = len(fils); W = [fil(C0, C0.num.index(a), C1, C1.num.index(b), S, q, n, **k) for q, (a, b, *_) in enumerate(fils)]; CABLES[nom] = dict(desc=desc, fils=fils, W=W, C0=C0, C1=C1)
ROUGE, JAUNE, VERT, BLEU, BLANCF, ORANGE, GRIS, VIOLET, MARRON, ROSE, NOIRF = (.80, .08, .07), (.93, .80, .10), (.10, .55, .20), (.10, .30, .75), (.92, .92, .92), (.93, .48, .08), (.55, .56, .58), (.50, .22, .62), (.42, .24, .12), (.92, .50, .62), (.06, .06, .07)
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1); XC, Q = 17.33, math.sqrt(2)
def coin(cx, cy, u, n, z): return (XC+cx*(n-u)/Q, cy*(n+u)/Q, z)
AUTO = []
def auto(nom, desc, fils, C0, C1, via=(), L0=4.0, L1=4.0, r=None, jeu=.5, **opt):
    """cable dont l'ame est cherchee dans l'espace libre (A* puis lissage), via : points de passage"""
    AUTO.append(dict(nom=nom, desc=desc, fils=fils, C0=C0, C1=C1, via=via, L0=L0, L1=L1, r=r, jeu=jeu, opt=opt))
def hexa(n, p):
    q = sorted(((a*p+b*p/2, b*p*math.sqrt(3)/2) for a in range(-5, 6) for b in range(-5, 6)), key=lambda q: (round((q[0]-.25*p)**2+(q[1]-.14*p)**2, 6), q)); c = np.array(q[:n]); return c-c.mean(0)
def ame(o):
    d = max(f[4] for f in o["fils"]); n = len(o["fils"]); s = hexa(n, d*1.03); return s, float(np.linalg.norm(s, axis=1).max()+d/2)
def planifie(P):
    """trace l'ame de tous les cables 'auto' l'un apres l'autre, puis range les fils (paquet hexagonal, croisements minimises)"""
    import scipy.optimize as so, scene; pas = .7; O = np.array([-24.5, -42, -249]); Dm = np.ceil((np.array([59.5, 42, 38])-O)/pas).astype(int); T = [p["T"] for p in P]+[t for a in AUTO for C in (a["C0"], a["C1"]) for b in C.boites for t in [np.asarray(boite_tri(b), np.float32)]]+[t for _, _, t in fiches()]
    for c in CABLES.values():
        for w in c["W"]: w = w.astype(np.float32); T.append(np.stack([w[:-1], w[1:], w[1:]], 1))
    T = np.concatenate(T).astype("<f4"); m = (T.max(1) > O).all(1) & (T.min(1) < O+Dm*pas).all(1); T = T[m]
    open("/tmp/kg.bin", "wb").write(np.float32([pas, *O]).tobytes()+np.int32([*Dm, len(T)]).tobytes()+T.tobytes()); R = []
    for a in AUTO:
        s, ra = ame(a); a["slots"], a["ra"] = s, ra; r = a["r"] or ra; p0, p1 = a["C0"].P.mean(0), a["C1"].P.mean(0); W = [(*p0, *a["C0"].d)]+[(*q, 0, 0, 0) for q in a["via"]]+[(*p1, *a["C1"].d)]; R.append(f"CABLE {a['nom']} {r:.2f} {a['jeu']} 4 {len(W)} "+" ".join(f"{x:.3f}" for q in W for x in q)+f" {a['L0']} {a['L1']}\nKEEP")
    open("/tmp/kq.txt", "w").write("\n".join(R)+"\n"); subprocess.run(["/home/claude/work/cable/kcable", "/tmp/kg.bin", "/tmp/kq.txt", "/tmp/ks.txt"], check=True); G = {}
    for l in open("/tmp/ks.txt"):
        q = l.split()
        if q[0] == "CABLE": G[q[1]] = np.array(q[6:], float).reshape(-1, 3)
        elif q[0] == "ECHEC": print("!! pas de chemin :", q[1])
    for a in AUTO:
        g = G.get(a["nom"])
        if g is None: g = np.array([a["C0"].P.mean(0), a["C0"].P.mean(0)+a["C0"].d*a["L0"], *a["via"], a["C1"].P.mean(0)+a["C1"].d*a["L1"], a["C1"].P.mean(0)])
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))]; tot = L[-1]; at = lambda X: np.stack([np.interp(X, L, g[:, i]) for i in range(3)], -1); tg = lambda X, e=1.0: un(at(min(tot, X+e))-at(max(0, X-e)))
        i0 = [a["C0"].num.index(f[0]) for f in a["fils"]]; i1 = [a["C1"].num.index(f[1]) for f in a["fils"]]; D = max(f[4] for f in a["fils"]); R0 = a["opt"].get("R0", 2.2)*D; bouts = []
        for e_, C, ii, b in (("0", a["C0"], i0, tg(a["L0"]+4)), ("1", a["C1"], i1, -tg(tot-a["L1"]-4))):
            q = C.P[ii]; b = v(*a["opt"]["b"+e_]) if "b"+e_ in a["opt"] else b; b = b-b.dot(C.d)*C.d; l_ = a["opt"].get("l"+e_, .4)
            if np.linalg.norm(b) < .5: bouts.append((q+C.d*3, C.d, None)); continue
            b = un(b); m = q@b; niv = np.unique(np.round(-m, 1)); o = np.array([np.argmin(abs(niv+x)) for x in m]) if len(niv) > 1 and np.ptp(m) > .6*D else np.zeros(len(m)); dR = 1.05*D if len(niv) > 1 else 0; Rk = R0+o*min(dR, a["opt"].get("dR", 9)); A = q+C.d*(l_+Rk)[:, None]+b*Rk[:, None]; bouts.append((A, b, Rk))
        conv = a["opt"].get("conv", 9); X0, X1 = a["L0"]+conv, tot-a["L1"]-conv; X = np.linspace(X0, X1, max(2, int((X1-X0)/6)+1)) if X1-X0 > 5 else [(tot+a["L0"]-a["L1"])/2]; FR = []; w = a["C0"].P[-1]-a["C0"].P[0]
        for x in X:
            t = tg(x, 1.5); w = w-w.dot(t)*t; w = un(w if np.linalg.norm(w) > .1 else np.cross(t, (0.3, .5, .8))); FR.append((at(x), t, w, np.cross(t, w)))
        pr = lambda Q, F: np.stack([(Q-F[0])@F[2], (Q-F[0])@F[3]], 1); q0, q1 = pr(bouts[0][0], FR[0]), pr(bouts[1][0], FR[-1]); s = a["slots"]; M = ((q0[:, None]-s[None])**2).sum(2)+((q1[:, None]-s[None])**2).sum(2); _, col = so.linear_sum_assignment(M); s = s[col]
        S = [(lambda k, n, F=F: F[0]+F[2]*s_[k][0]+F[3]*s_[k][1], F[1]) for F in FR for s_ in [s]]
        pp = [(lambda C, i, k, A=A, b=b: (A[k], b)) if Rk is not None else None for A, b, Rk in bouts]
        cable(a["nom"], a["desc"], a["fils"], a["C0"], a["C1"], S, lead=(.5, .5), pre=pp[0], post=retour(pp[1]) if pp[1] else None); CABLES[a["nom"]].update({k: v_ for k, v_ in a["opt"].items() if k in ("ancre", "rmin", "fixe", "liens")})
def boite_tri(b):
    """fiche accouplee : boite orientee (O, e1, e2, n, (a0,a1), (b0,b1), (c0,c1)) -> triangles"""
    O, e1, e2, n, A, B, C = b; P = [O+e1*A[i]+e2*B[j]+n*C[k] for k in (0, 1) for j in (0, 1) for i in (0, 1)]; Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; T = np.array([[P[a], P[b_], P[c]] for a, b_, c, d in Q for a, b_, c in ((a, b_, c), (a, c, d))])
    return T[:, ::-1] if np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() < 0 else T
def fiches(noms=None):
    o = []
    for nm, c in CABLES.items():
        for C in (c["C0"], c["C1"]):
            for b in C.boites: o.append((nm, C.ref, np.asarray(boite_tri(b), np.float32)))
    return o
def reech(w, h=.6):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; n = max(4, int(round(s[-1]/h))); q = np.linspace(0, s[-1], n+1); return np.stack([np.interp(q, s, w[:, i]) for i in range(3)], 1)
def relaxe(P, sel, it=900, marge=.12):
    """tous les cables ensemble : pieces de la scene + fiches + fils entre eux"""
    import scene; pl = fiches(); S = P+[dict(nom="fiche/"+r, g=-1, T=T) for _, r, T in pl]; scene.ecrit(S, "/tmp/rs.bin"); B = [np.int32(0).tobytes()]; k = 0; W = []
    for nm in CABLES:
        c = CABLES[nm]
        for q, w in enumerate(c["W"]):
            w = reech(w); n = len(w); s = np.linspace(0, 1, n)*np.linalg.norm(np.diff(w, axis=0), axis=1).sum(); L = s[-1]; l0, l1 = c.get("fixe", (.7, .7)); d = c["fils"][q][4]; li = np.where((s <= l0) | (s >= L-l1), 0, np.where((s < l0+d*1.1) | (s > L-l1-d*1.1), .5, 1)).astype(np.float32) if nm in sel else np.zeros(n, np.float32); an = np.full(n, c.get("ancre", .004), np.float32)
            for (p0, ray, k_) in c.get("liens", []): an = np.maximum(an, np.where(np.linalg.norm(w-v(*p0), axis=1) < ray, k_, 0))
            d = c["fils"][q][4]; B.append(np.int32(n).tobytes()+np.float32([d, c.get("rmin", 4)*d, marge]).tobytes()+np.int32(k).tobytes()+np.concatenate([w, li[:, None], an[:, None].astype(np.float32)], 1).astype("<f4").tobytes()); W.append((nm, q, n)); k += 1
    B[0] = np.int32(k).tobytes(); open("/tmp/rf.bin", "wb").write(b"".join(B)); subprocess.run(["/home/claude/work/cable/relax", "/tmp/rs.bin", "/tmp/rf.bin", "/tmp/ro.bin", str(it), "20", "0.05", "12"], check=True); R = np.fromfile("/tmp/ro.bin", "<f4").reshape(-1, 3).astype(float); o = 0
    for nm, q, n in W: CABLES[nm]["W"][q] = R[o:o+n]; o += n
def controle(P, sel):
    import scene; from scipy.spatial import cKDTree; pl = fiches(); S = P+[dict(nom="fiche/"+r, g=-1, T=T) for _, r, T in pl]; scene.ecrit(S, "/tmp/c.bin"); N = [p["nom"] for p in S]; pts, idx = [], []; tout = []
    for nm in CABLES:
        for q, w in enumerate(CABLES[nm]["W"]):
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; m = (s > 1.2) & (s < s[-1]-1.2); tout.append((nm, q, w[m]))
            if nm in sel: pts.append(w[m]); idx += [(nm, q)]*int(m.sum())
    A = np.concatenate(pts).astype("<f4"); open("/tmp/p.bin", "wb").write(np.int32(len(A)).tobytes()+A.tobytes()); subprocess.run(["/home/claude/work/cable/pdist", "/tmp/c.bin", "/tmp/p.bin", "/tmp/r.bin"], check=True); R = np.fromfile("/tmp/r.bin", dtype=[("d", "<f4"), ("p", "<i4")])
    dia = {nm: [f[4] for f in CABLES[nm]["fils"]] for nm in CABLES}; jeu = np.array([R["d"][i]-dia[a][q]/2 for i, (a, q) in enumerate(idx)]); quoi = np.array([a for a, q in idx])
    QP = np.concatenate([w for *_, w in tout]); QI = np.concatenate([np.full(len(w), i) for i, (*_, w) in enumerate(tout)]); QD = np.array([dia[a][q] for a, q, _ in tout]); tr = cKDTree(QP); pa = tr.query_pairs(2.4, output_type="ndarray"); pa = pa[QI[pa[:, 0]] != QI[pa[:, 1]]]; ec = np.linalg.norm(QP[pa[:, 0]]-QP[pa[:, 1]], axis=1)-(QD[QI[pa[:, 0]]]+QD[QI[pa[:, 1]]])/2
    out = {}
    for nm in sel:
        c = CABLES[nm]; m = np.where(quoi == nm)[0]; L = [float(np.linalg.norm(np.diff(w, axis=0), axis=1).sum()) for w in c["W"]]; r = [rayon(w) for w in c["W"]]; ri = min(range(len(r)), key=lambda i: r[i][0]/c["fils"][i][4]); best = {}
        for i in m:
            if jeu[i] < .06: k = N[R["p"][i]]; best[k] = min(best.get(k, (9,)), (float(jeu[i]), idx[i][1]+1, tuple(float(x) for x in np.round(A[i], 1))))
        e = [(float(x), tout[QI[a]][:2], tout[QI[b]][:2], tuple(float(t) for t in np.round(QP[a], 1))) for x, (a, b) in zip(ec, pa) if nm in (tout[QI[a]][0], tout[QI[b]][0])]; em = min(e, default=(9,)); out[nm] = dict(L=L, jeu=float(jeu[m].min()), rayon=r[ri][0], rD=r[ri][0]/c["fils"][ri][4], entre=em[0])
        print(f"== {nm} : {len(L)} fils, {min(L):.0f}-{max(L):.0f} mm, jeu pieces {jeu[m].min():.2f}, entre fils {em[0]:.2f}, pliage {r[ri][0]:.1f} mm = {r[ri][0]/c['fils'][ri][4]:.1f} D (fil {ri+1}, {np.round(r[ri][1],1)})")
        for k, b in sorted(best.items(), key=lambda q: q[1])[:5]: print(f"     {b[0]:5.2f} fil {b[1]} {b[2]} {k}")
        if em[0] < -.12: print("     fils :", em)
    return out
exec(open("/home/claude/work/cad3/trajets.py").read())
if __name__ == "__main__":
    import scene2, scene, pickle, time; it = 1000
    if sys.argv[1:] and sys.argv[1].isdigit(): it = int(sys.argv.pop(1))
    P = [p for p in scene2.parts(True, False) if len(p["T"])]; t0 = time.time(); planifie(P); print("traces", round(time.time()-t0), "s"); CABLES = dict(sorted(CABLES.items())); sel = [n for n in CABLES if any(n.startswith(a) for a in sys.argv[1:])] or list(CABLES); t0 = time.time()
    if it: relaxe(P, sel, it)
    print("relaxation", round(time.time()-t0), "s"); pickle.dump({n: dict(W=c["W"], fils=c["fils"], desc=c["desc"], r0=c["C0"].ref, r1=c["C1"].ref) for n, c in CABLES.items()}, open("/tmp/cables.pkl", "wb")); controle(P, sel)
