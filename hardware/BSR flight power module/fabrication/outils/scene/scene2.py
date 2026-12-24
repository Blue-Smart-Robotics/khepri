# -*- coding: utf-8 -*-
"""Scene r21 : scene.py + pieces corrigees (cad3/new) + pieces ajoutees (cad3/ajouts/*.brep et liste.json)"""
import sys, os, json, glob, numpy as np; sys.path[:0] = ["/home/claude/work/scene", "/home/claude/work/cad3", "/home/claude/work/cad"]
import scene
N = "/home/claude/work/cad3/new/"; A = "/home/claude/work/cad3/ajouts/"
def maille(path, d=0.06, a=0.3):
    c = path+".npy"
    if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(path): return np.load(c)
    from base import BRepTools, TopoDS_Shape, mesh; from OCP.BRep import BRep_Builder
    s = TopoDS_Shape(); BRepTools.Read_s(s, path, BRep_Builder()); T = mesh(s, d, a).astype(np.float32); np.save(c, T); return T
OTER = {"Vis_M2_92095A451", "Barrette_DC_Plus_r10", "Barrette_DC_Moins_r10", "Ecrou_M8_Laiton_r05"}      # remplacees dans ajouts
def parts(ajouts=True, cables=True):
    R = {os.path.basename(f)[:-5]: maille(f) for f in glob.glob(N+"*.brep")}; P = []
    for p in scene.parts(R):
        b = p["nom"].split("/")[-1]
        if p["src"] == "r16" and (b in OTER or b == "Vis_M3x6_ISO7380" and p["T"][:, :, 1].min() > 26): continue
        if b == "Stator":
            c, s = np.cos(np.radians(-60)), np.sin(np.radians(-60)); p = dict(p, T=(p["T"]@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])).astype(np.float32))
        if b in ("Insert_M2_5_L4", "Vis_F_M2_5x6"):    # vis du bas du cadre ventilateur deplacee
            q = p["T"].reshape(-1, 3); 
            if q[:, 1].max() < -34 and abs(q[:, 0].mean()-1.66) < 1 and -14 < q[:, 2].min() < -8: p = dict(p, T=p["T"]+np.float32([-6.26, 0, 0]))
        if b == "Vis_M4x6_ISO7380" and "Tableau" in p["nom"]:      # vis du tableau : M4x8, 5 mm en prise dans le capot
            T = p["T"].copy(); T[..., 2] = np.where(T[..., 2] < 8, T[..., 2]-2.0, T[..., 2]); p = dict(p, nom=p["nom"].replace("M4x6", "M4x8"), T=T)
        if b == "Vis_M4x6_ISO7380_Pile" and p["T"][..., 1].min() < 20: p = dict(p, T=p["T"]+np.float32([0, .5, 0]))      # vis de JB1 / JB2 : cosse et rondelles (3,5 mm) a la place de la languette
        if b.startswith("DTM"):       # receptacles retournes : cote fils contre le fond, prise vers l'exterieur
            x0 = {"DTM04-08PA-E005": -4.67, "DTM04-6P-E005": 17.33, "DTM04-08PB-E005": 39.33}[b]; T = p["T"].reshape(-1, 3).copy(); z0 = T[:, 2].min(); T[:, 0] = 2*x0-T[:, 0]; T[:, 2] = -235.0-(T[:, 2]-z0); p = dict(p, T=T.reshape(-1, 3, 3))
        P.append(p)
    vus = {p["nom"].split("/")[-1] for p in P}
    for b in R:                    # NEUVES : pieces sans equivalent dans l'assemblage d'origine
        if b not in vus: P.append(dict(nom=b, g=-1, c=(.78, .42, .20) if b.startswith("Barrette") else (.13, .13, .14), T=R[b].astype(np.float32), src="repris"))
    if ajouts and os.path.exists(A+"liste.json"):
        for q in json.load(open(A+"liste.json")):
            if not cables and q.get("cable"): continue
            f = A+q["fichier"]
            if os.path.exists(f): P.append(dict(nom=q["nom"], g=q.get("g", -1), c=q["c"], T=maille(f, q.get("d", 0.06), q.get("a", 0.3)), src="ajout", cable=q.get("cable", False)))
    return P
