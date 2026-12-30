# -*- coding: utf-8 -*-
"""web_stl.py : maillages legers (cartes, composants achetes, cables) -> stl/NOM.stl et stl/liste.json"""
import sys, os, json, pickle, collections, numpy as np, trimesh, fast_simplification; sys.path[:0] = ["/home/claude/work/scene", "/home/claude/work/cad3"]
import scene, scene2; from shapely.geometry import Polygon, Point; from shapely.ops import unary_union
W = "/home/claude/work/web/stl/"; os.makedirs(W, exist_ok=True); [os.remove(W+f) for f in os.listdir(W)]; LISTE = []; P = [p for p in scene2.parts() if len(p["T"])]
def tri(m): return np.asarray(m.vertices)[np.asarray(m.faces)]
def allege(T, n):
    m = trimesh.Trimesh(*trimesh.triangles.to_kwargs(np.asarray(T, float)).values()); m.merge_vertices()
    if len(m.faces) <= n: return tri(m)
    v, f = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.int32), target_reduction=1-n/len(m.faces), agg=4); return v[f]
def boite(T): a = T.reshape(-1, 3); b = trimesh.creation.box(bounds=[a.min(0), a.max(0)]); return tri(b)
def sauve(nom, titre, couleur, L, mat, **k):
    T = np.concatenate([np.asarray(t, np.float32).reshape(-1, 3, 3) for t in L]); m = trimesh.Trimesh(vertices=T.reshape(-1, 3), faces=np.arange(len(T)*3).reshape(-1, 3), process=False); m.export(W+nom+".stl"); LISTE.append(dict(nom=nom, titre=titre, c=[round(float(q), 3) for q in couleur], mat=mat, tri=len(T), **k))
# --- cartes
PAL = {"noir": (.085, .087, .095), "gris": (.27, .28, .30), "metal": (.74, .75, .77), "ivoire": (.89, .86, .76), "ceramique": (.70, .58, .40), "blanc": (.95, .95, .92), "laiton": (.80, .64, .30)}
import re
REG = [(r"^(\d|FRAME|Texas Logo|Vishay|TDK|Murata|On-Semi|Logo|repere|b-?[\d.]+$|pt-?4|Pieza|p\d+$|value|step_temp$|Top$|uid__|ep$|terminal$)", None), (r"^(C_\d|C0\d|C2012|C\d{4}X)", "ceramique"), (r"^(CP_Elec|coque|Shield|ESP32-WROOM|ESP32-S3-WROOM|REDCUBE|microSD|USB|bornes|contacts|pins|Pins|broches|capuchon|languette|langue|lock|pattes|LEAD|Termination|SOLID|step_temp_2|BatteryHolder|ipx3)", "metal"), (r"^(JST|B6B)", "ivoire"), (r"^(SK6812|LED)", "blanc"), (r"^(L_|bobine|ferrite|noyau|MCZ|BLM|CK_|Honeywell)", "gris"), (r"", "noir")]
def classe(n):
    for m, c in REG:
        if re.match(m, n): return c
CJ = {"carte_facade": ("carte_facade/carte_facade", "façade"), "carte_controle": ("carte_controle/khepri_carte_controle", "contrôle"), "carte_pmp": ("carte_pmp/pmp_khepri", "charge PMP"), "bsr_drive": ("bsr_drive_instrument/bsr_drive_instrument", "BSR Drive"), "ecran_rond": ("ecran_rond_1.75/ecran_rond_1.75", "écran rond"), "carte_led_anneau": ("carte_led_anneau/carte_led_anneau", "anneau LED")}
EP = {"carte_facade": 1.51, "carte_controle": 1.51, "carte_pmp": 1.51, "bsr_drive": 1.9, "ecran_rond": .8, "carte_led_anneau": .91}
for k, (f, titre) in CJ.items():
    D = json.load(open(f"/home/claude/work/web/{k}.json")); E = D["edges"][0]; g = Polygon(E[0], [h for h in E[1] if len(h) > 2]).buffer(0); H = [Point(p["x"], p["y"]).buffer(max(p["drill"], p["drilly"])/2, 10) for p in D["pads"] if max(p["drill"], p["drilly"]) >= 1.9]
    g = g.difference(unary_union(H)) if H else g; g = Polygon([(x, -y) for x, y in g.exterior.coords], [[(x, -y) for x, y in h.coords] for h in g.interiors]).simplify(.01); m = trimesh.creation.extrude_polygon(g, EP[k]); X = np.array(scene.CARTES[k][1], float); z = .0 if k in ("carte_facade",) else 0
    v = np.asarray(m.vertices)@X[:, :3].T+X[:, 3]; sauve(k+"_pcb", f"Circuit {titre}", (.05, .20, .12), [v[np.asarray(m.faces)]], "FR4", carte=k); C = collections.defaultdict(list); t0 = 0
    for p in P:
        if k == "bsr_drive" and p["nom"].split("/")[-1].startswith(("REDCUBE_7466005R", "REDCUBE_746600430_CMS")): C["metal"].append(allege(p["T"], 260)); continue          # bornes soudees
        if p["src"] != k or "PCB" in p["nom"].split("/")[-1].upper(): continue
        d = np.sort(np.ptp(p["T"].reshape(-1, 3), axis=0)); c = classe(p["nom"].split("/")[-1]) if d[2] > .95 else None
        if c is None: continue
        if d[2] < 3.4 or len(p["T"]) <= 12: C[c].append(boite(p["T"]))
        else: C[c].append(allege(p["T"], int(min(700, max(60, 20*d[2]+6*d[1])))))
    for c in [c for c in C if c != "noir" and sum(len(t) for t in C[c]) < 170]: C["noir"] += C.pop(c)
    for c, L in C.items(): sauve(f"{k}_{c}", f"Composants {titre}, {c}", PAL[c], L, "Electronics", carte=k)
# --- composants achetes complexes
for m, n, t, c, q in (("Ventilateur", "ventilateur", "Ventilateur", (.13, .13, .14), 3800), ("DTM04-08PA", "deutsch_08pa", "Boîtier Deutsch moteur gauche", (.62, .63, .64), 2400), ("DTM04-08PB", "deutsch_08pb", "Boîtier Deutsch moteur droit", (.14, .14, .15), 2400), ("DTM04-6P", "deutsch_6p", "Boîtier Deutsch chaussettes", (.62, .63, .64), 2400), ("MS-DO0164", "dalle_164", 'Dalle AMOLED 1,64"', (.035, .04, .05), 1200)):
    L = [allege(p["T"], q) for p in P if p["nom"].split("/")[-1].startswith(m)]; assert L, m; sauve(n, t, c, L, "PBT")
# --- cables
from cad3_tube import tube_mesh
CB = pickle.load(open("/tmp/cables.pkl", "rb")); NC = {(.80, .08, .07): "rouge", (.93, .80, .10): "jaune", (.10, .55, .20): "vert", (.10, .30, .75): "bleu", (.92, .92, .92): "blanc", (.93, .48, .08): "orange", (.55, .56, .58): "gris", (.50, .22, .62): "violet", (.42, .24, .12): "marron", (.92, .50, .62): "rose", (.06, .06, .07): "noir"}
TI = {r[0]: r[1] for r in __import__("csv").reader(open("/home/claude/work/fab/sortie/cables/table_des_faisceaux.csv", encoding="utf-8-sig"), delimiter=";")}
FILS = []
from scipy.interpolate import CubicSpline
def points(w, tol=.13):
    """peu de points, dont la courbe lisse reste a moins de tol du trace"""
    w = np.asarray(w, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; k = np.r_[True, np.diff(s) > 1e-6]; w, s = w[k], s[k]; u = np.linspace(0, s[-1], 400); W0 = np.stack([np.interp(u, s, w[:, i]) for i in range(3)], 1)
    for n in range(4, 90):
        t = np.linspace(0, s[-1], n); q = np.stack([np.interp(t, s, w[:, i]) for i in range(3)], 1); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; f = CubicSpline(c, q)(np.linspace(0, c[-1], 400))
        if np.linalg.norm(f-W0, axis=1).max() < tol*(1 if n < 40 else 2): return q
    return q
for nm in []:
    q = CB[nm]; cle = nm.split("_")[0]; G = collections.defaultdict(list); tb = nm.startswith("T")
    for w, f in zip(q["W"], q["fils"]): G[tuple(f[5])].append(tube_mesh(np.asarray(w, float), f[4]/2, 10 if f[4] > 1.6 else 7, 2.0 if f[4] > 1.6 else 1.9))
    for c, L in G.items(): n = NC.get(c, "gaine"); sauve(f"{cle.lower()}_{n}", f"{'Tube' if tb else 'Faisceau'} {cle}"+("" if tb or len(G) == 1 else f", {n}"), c, L, "Silicone" if tb else "PTFE", cable=cle)
    F = [p for p in P if p["nom"].startswith(f"F_{nm}_fiche")]
    if F: sauve(f"{cle.lower()}_fiches", f"Fiches {cle}", F[0]["c"], [p["T"] for p in F], "PBT", cable=cle)
json.dump([], open(W+"fils.json", "w"))
for m, t in (("Nappe_Dalle_164", 'Nappe de la dalle 1,64"'),):
    F = [p for p in P if p["nom"].split("/")[-1].startswith(m)]
    if F: sauve(m.strip("_").lower().replace("è", "e"), t, F[0]["c"], [allege(p["T"], 700) for p in F], "Nylon PA12")
json.dump(LISTE, open(W+"liste.json", "w"), ensure_ascii=False, indent=0); print(len(LISTE), "maillages", sum(q["tri"] for q in LISTE), "triangles", sum(os.path.getsize(W+f) for f in os.listdir(W))//1000, "ko")
for q in sorted(LISTE, key=lambda q: -q["tri"])[:14]: print(q["tri"], q["nom"], q["titre"])
