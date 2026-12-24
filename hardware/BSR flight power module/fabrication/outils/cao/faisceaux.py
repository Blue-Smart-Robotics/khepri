# -*- coding: utf-8 -*-
"""Faisceaux complets : fils relaches (/tmp/cables.pkl), fiches, colliers, embases adhesives, nappe de la dalle ronde.
Ecrit ajouts/F_*.brep (+ maillage), les lignes cable=True de ajouts/liste.json, cables/faisceaux.json et cables/faisceaux.csv"""
import sys, os, json, math, pickle, csv, numpy as np
exec(open("/home/claude/work/cad3/cables.py").read().split('if __name__ == "__main__":')[0])
from base import *
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace; from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell; from OCP.gp import gp_Circ, gp_Ax2, gp_Pnt, gp_Dir
A = "/home/claude/work/cad3/ajouts/"; C = pickle.load(open("/tmp/cables.pkl", "rb")); L = [q for q in json.load(open(A+"liste.json")) if not q.get("cable")]
T3 = lambda a: tuple(float(x) for x in a)
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
STAT = {}
def loft(w, r, pas, regle):
    w = reech(w, pas); t = np.gradient(w, axis=0); t[0] = w[1]-w[0]; t[-1] = w[-1]-w[-2]; t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t[0], (.31, .52, .79)); l = BRepOffsetAPI_ThruSections(True, regle, 1e-3)
    for i in range(len(w)): u = u-u.dot(t[i])*t[i]; u /= np.linalg.norm(u); l.AddWire(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*T3(w[i])), gp_Dir(*T3(t[i])), gp_Dir(*T3(u))), float(r))).Edge()).Wire())
    l.CheckCompatibility(False); l.Build(); return l.Shape()
def ecart_trace(s, w, r):
    """plus grand ecart entre la surface et le rayon du fil, mesure depuis la ligne moyenne (une surface lisse peut deborder entre deux cercles)"""
    from scipy.spatial import cKDTree; d = cKDTree(reech(w, .12)).query(mesh(s, .04, .25).reshape(-1, 3))[0]; return float(max(d.max()-r, 0))
def tube_brep(w, r):
    """fil : surface lisse passant par des cercles tous les 2 a 3 mm ; volume controle, sinon troncons regles de 1 mm"""
    vt = math.pi*r*r*float(np.linalg.norm(np.diff(w, axis=0), axis=1).sum())
    for pas, regle in ((2.4, False), (2.0, False), (2.9, False), (1.6, False), (3.4, False), (1.0, True), (.7, True)):
        s = loft(w, r, pas, regle)
        if len(solids(s)) == 1 and abs(volume(s)/vt-1) < (.05 if regle else .025) and valide(s) and ecart_trace(s, w, r) < (.18 if regle else .10): STAT[regle] = STAT.get(regle, 0)+1; return s
    print("!! fil non conforme", volume(s)/vt); return s
def tube_mesh(w, r, n=10, pas=.9):
    w = reech(w, pas); t = np.gradient(w, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t[0], (0.31, .52, .79)); u /= np.linalg.norm(u); R = []
    for i in range(len(w)): u = u-u.dot(t[i])*t[i]; u /= np.linalg.norm(u); s = np.cross(t[i], u); a = np.arange(n)*2*np.pi/n; R.append(w[i]+r*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*s))
    R = np.array(R); T = []
    for i in range(len(w)-1):
        for k in range(n): a, b, c, d = R[i, k], R[i, (k+1) % n], R[i+1, (k+1) % n], R[i+1, k]; T += [(a, b, c), (a, c, d)]
    for k in range(n): T += [(w[0], R[0, (k+1) % n], R[0, k]), (w[-1], R[-1, k], R[-1, (k+1) % n])]
    return np.asarray(T, np.float32)
def ob(b):
    O, e1, e2, n, X, Y, Z_ = b; q = lambda i, j: T3(O+e1*X[i]+e2*Y[j]+n*Z_[0]); return prism([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], T3(n*(Z_[1]-Z_[0])))
def fiche(c, dia):
    s = None
    for b in c.boites: s = ob(b) if s is None else fuse(s, ob(b))
    for p, k in zip(c.P, c.num): s = cut(s, cyl(T3(p+c.d*.1), T3(-c.d), dia.get(k, 1.0)/2+.12, 3.1))
    return s
def ecris(nom, s, c, T=None, g=-1, **k):
    BRepTools.Write_s(s, A+nom+".brep"); np.save(A+nom+".brep.npy", mesh(s, .05, .3).astype(np.float32) if T is None else T); os.utime(A+nom+".brep.npy"); L.append(dict(nom=nom, fichier=nom+".brep", c=list(c), cable=True, g=g, **k))
for f in os.listdir(A):
    if f.startswith(("F_", "Collier_", "Embase_adhesive", "Nappe_Dalle_175")): os.remove(A+f)
FJ = []; NCOUL = {ROUGE: "rouge", JAUNE: "jaune", VERT: "vert", BLEU: "bleu", BLANCF: "blanc", ORANGE: "orange", GRIS: "gris", VIOLET: "violet", MARRON: "marron", ROSE: "rose", NOIRF: "noir"}
for a in AUTO: CABLES[a["nom"]] = dict(C0=a["C0"], C1=a["C1"])
for ic, nm in enumerate(sorted(C)):
    q = C[nm]; k = CABLES[nm]; g = 1000+ic; Ls = []; tb = nm.startswith("T")
    for i, (w, f) in enumerate(zip(q["W"], q["fils"])):
        w = w.copy()
        if tb:            # le tube coiffe les embouts
            for e, (r0, r1) in ((0, (0, 1)), (-1, (-1, -2))):
                t = un(w[r0]-w[r1]); m_ = 4.45 if "HSC" in (q["r0"], q["r1"])[-e] else 5.0; w = np.vstack([w[0]+t*m_, w]) if e == 0 else np.vstack([w, w[-1]+t*m_])
            w = reech(w, .6)
        Ls.append(float(np.linalg.norm(np.diff(w, axis=0), axis=1).sum())); n = f"F_{nm}_{'tube' if tb else 'fil%02d' % (i+1)}"; s = tube_brep(w, f[4]/2)
        if tb:
            t0, t1 = un(w[0]-w[1]), un(w[-1]-w[-2]); s = cut(s, cyl(T3(w[0]+t0*.1), T3(-t0), 1.12, 5.2), cyl(T3(w[-1]+t1*.1), T3(-t1), 1.12, 5.2))
        ecris(n, s, f[5], None if tb else tube_mesh(w, f[4]/2), g, transp=.35 if tb else 0)
    dia0 = {f[0]: f[4] for f in q["fils"]}; dia1 = {f[1]: f[4] for f in q["fils"]}
    for C_, dia, e in ((k["C0"], dia0, 0), (k["C1"], dia1, 1)):
        if getattr(C_, "boites", None) and not (nm.startswith("W18") and e): ecris(f"F_{nm}_fiche_{C_.ref.split('.')[-1]}", fiche(C_, dia), BLANC if "J26" not in C_.ref else NOIR, None, g)
    FJ.append(dict(nom=nm, desc=q["desc"], de=q["r0"], vers=q["r1"], fils=[dict(b0=f[0], b1=f[1], signal=f[2], awg=f[3], d=f[4], couleur=NCOUL.get(tuple(f[5]), ""), L=round(l, 1)) for f, l in zip(q["fils"], Ls)]))
# --- colliers et embases adhesives
def collier(nom, p, n, r, noms):
    from shapely.geometry import Point; from shapely.ops import unary_union
    p, n = v(*p), un(n); u = un(np.cross(n, (.3, .5, .8))); w_ = np.cross(n, u); D = []
    for nm in noms:
        for w, f in zip(C[nm]["W"], C[nm]["fils"]):
            s = (w-p)@n; i = np.where((s[:-1]*s[1:] <= 0) & (np.linalg.norm(w[:-1]-p, axis=1) < r))[0]
            if len(i): a = s[i[0]]/(s[i[0]]-s[i[0]+1]+1e-12); x = w[i[0]]*(1-a)+w[i[0]+1]*a; D.append(Point((x-p)@u, (x-p)@w_).buffer(f[4]/2+.05))
    h = unary_union(D).convex_hull; o = h.buffer(1.0); to = lambda g: [T3(p+u*x+w_*y-n*1.25) for x, y in list(g.simplify(.03).exterior.coords)[:-1]]; c = np.array(o.centroid.coords[0])
    ecris(nom, cut(prism(to(o), T3(n*2.5)), prism([T3(np.array(q)-n*.1) for q in to(h)], T3(n*2.8))), (.13, .13, .14)); print(nom, len(D), "fils", [round(x, 1) for x in o.bounds]); return p+u*c[0]+w_*c[1], o
NG = ("W01_Facade_Controle_GH14", "W02_Facade_Controle_GH6")
for i, y in enumerate((-14.4, -3.1)):          # colliers du guide de gauche : passent dans les fentes, sous les nappes
    q = lambda k: [T3(p) for p in ((-20.93-k, y-1.25, -50.42-k), (-13.07+k, y-1.25, -50.42-k), (-13.07+k, y-1.25, -47.5), (-14.2+.4*k, y-1.25, -46.42+k), (-19.8-.4*k, y-1.25, -46.42+k), (-20.93-k, y-1.25, -47.5))]
    ecris(f"Collier_{i+1}", cut(prism(q(.95), (0, 2.5, 0)), prism([(x, y_-.1, z) for x, y_, z in q(0)], (0, 2.7, 0))), (.86, .86, .83))
# --- nappe de la dalle ronde 1,75 po : bord haut de la dalle -> J3 (FH26-31S, 0,3 mm), par-dessus la carte microSD
from shapely.geometry import LineString
py = [(21.2, 32.86), (17, 32.84), (12, 32.72), (8.4, 32.35), (5.6, 31.62), (3.9, 30.72), (2.7, 29.95), (1.7, 29.6), (.8, 29.55), (-.7, 29.55)]; c_ = courbe([(v(0, *p), un(v(0, *(np.array(py[min(i+1, len(py)-1)])-np.array(py[max(i-1, 0)]))))) for i, p in enumerate(py)], 1.0, .25)
g_ = LineString([(p[1], p[2]) for p in c_]).buffer(.1, cap_style=2); ecris("Nappe_Dalle_175", poly([(round(a, 4), round(b, 4)) for a, b in list(g_.exterior.coords)[:-1]], "x", 3.39-4.95, 3.39+4.95), (.80, .50, .12))
FJ.append(dict(nom="N1_Nappe_dalle_175", desc="nappe de la dalle ronde (fournie avec la dalle) -> J3 ecran rond, 31 voies au pas de 0,3 mm", de="dalle 1,75", vers="rond.J3", fils=[], nappe=True, L=round(float(np.linalg.norm(np.diff(c_, axis=0), axis=1).sum()), 1)))
hp = next(q for q in FJ if q["nom"].startswith("W14")); FJ.remove(hp); w3 = next(q for q in FJ if q["nom"].startswith("W03"))          # W14 (haut-parleur) partage la fiche GH 8 de W03 : un seul faisceau en Y
w3["nom"] = "W03_Facade_Ecran_rond"; w3["desc"] = "J102 façade et haut-parleur -> J2 écran rond (dans l'arbre)"; w3["fils"] += [dict(f, de="haut-parleur") for f in hp["fils"]]
json.dump(L, open(A+"liste.json", "w"), indent=0); json.dump(FJ, open("/home/claude/work/cad3/cables/faisceaux.json", "w"), indent=1, ensure_ascii=False)
print(len([q for q in L if q.get("cable")]), "solides de faisceau ; surfaces lisses / reglees :", STAT)
