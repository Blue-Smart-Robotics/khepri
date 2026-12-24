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
sys.path.insert(0, "/home/claude/work/cad3"); import harnais; G = {}
for nm in sorted(CB):
    q = CB[nm]; cle = harnais.cle("F_"+nm); tb = nm.startswith("T"); g = G.setdefault(cle, [])
    for w, f in zip(q["W"], q["fils"]): g.append((fil(np.asarray(w, float), f[4]/2), f[5]))
    for p in O:
        if p["nom"].startswith(f"F_{nm}_fiche"): g.append((p["s"], p["c"]))
for m, n in (("Collier_", "Collier du guide"), ("Nappe_Dalle_175", "Nappe de la dalle ronde")):
    for p in O:
        if p["nom"].startswith(m): G.setdefault(n+p["nom"][-1:] if m == "Collier_" else n, []).append((p["s"], p["c"]))
# une piece par faisceau : tous les fils et les fiches dans un seul produit, couleur par corps
app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(X_("XmlXCAF")); app.NewDocument(X_("MDTV-XCAF"), doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
r = st.NewShape(); TDataStd_Name.Set_s(r, X_("Faisceaux"))
for k, L_ in G.items(): harnais.ajoute_xcaf(st, ct, ("Tube " if k[0] == "T" and k[1].isdigit() else "Faisceau " if k[0] == "W" else "")+k, L_, r)
st.UpdateAssemblies(); STEPCAFControl_Writer(); Interface_Static.SetIVal_s("write.surfacecurve.mode", 0); w_ = STEPCAFControl_Writer(); w_.SetNameMode(True); w_.SetColorMode(True); w_.Transfer(doc, STEPControl_AsIs); print(len(G), dict(STAT), w_.Write(W+"cables.step"), os.path.getsize(W+"cables.step")//1000, "ko")
