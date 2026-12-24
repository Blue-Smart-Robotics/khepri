# -*- coding: utf-8 -*-
"""web_cables.py : cables.step, un solide leger par fil (nom du faisceau, couleur du fil) et les fiches"""
import sys, pickle; from web_step import *; import csv
from scipy.spatial import cKDTree
src = open("/home/claude/work/cad3/faisceaux.py").read(); i = src.index("def loft("); j = src.index("def tube_brep("); from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire; from OCP.gp import gp_Circ, gp_Ax2; T3 = lambda a: tuple(float(x) for x in a)
def reech(w, h):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; n = max(3, int(np.ceil(s[-1]/h))+1); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, w[:, k]) for k in range(3)], 1)
exec(src[i:j])
STAT = collections.Counter()
def fil(w, r):
    for pas, regle, tol in ((6, False, .22), (5, False, .22), (4, False, .25), (3.2, False, .25), (2.4, False, .25), (2.6, True, .45), (1.8, True, .4)):
        try: s = loft(w, r, pas, regle)
        except Exception: continue
        if len(solids(s)) == 1 and valide(s) and ecart_trace(s, w, r) < tol: STAT[(pas, regle)] += 1; return s
    STAT["echec"] += 1; return s
CB = pickle.load(open("/tmp/cables.pkl", "rb")); L = []; O = [p for p in pieces(False) if p.get("cable")]
TI = {r[0]: r[1] for r in csv.reader(open("/home/claude/work/fab/sortie/cables/table_des_faisceaux.csv", encoding="utf-8-sig"), delimiter=";")}
for nm in sorted(CB):
    q = CB[nm]; cle = nm.split("_")[0]; tb = nm.startswith("T")
    for w, f in zip(q["W"], q["fils"]): L.append(dict(nom=("Tube " if tb else "Faisceau ")+cle, s=fil(np.asarray(w, float), f[4]/2), c=f[5]))
    for p in O:
        if p["nom"].startswith(f"F_{nm}_fiche"): L.append(dict(nom=f"Fiches {cle}", s=p["s"], c=p["c"]))
for m, n in (("Collier_", "Collier du guide"), ("Nappe_Dalle_175", "Nappe de la dalle ronde")):
    for p in O:
        if p["nom"].startswith(m): L.append(dict(nom=n, s=p["s"], c=p["c"]))
print(len(L), dict(STAT)); print(ecrire_plat(L, W+"cables.step"), os.path.getsize(W+"cables.step")//1000, "ko")
