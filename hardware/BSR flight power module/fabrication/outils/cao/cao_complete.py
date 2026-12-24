# -*- coding: utf-8 -*-
"""Formes CAO (OpenCascade) de tout l'instrument r21, dans le repere de l'assemblage. pieces() -> liste de dict(nom, s, c, grp, src)"""
import sys, os, json, glob; sys.path[:0] = ["/home/claude/work/cad3", "/home/claude/work/cad", "/home/claude/work/scene", "/home/claude/work/asm"]
from base import *
import lib3d, scene, numpy as np
from OCP.BRep import BRep_Builder; from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec; from OCP.TopLoc import TopLoc_Location
N, A = "/home/claude/work/cad3/new/", "/home/claude/work/cad3/ajouts/"
OTER = {"Vis_M2_92095A451", "Barrette_DC_Plus_r10", "Barrette_DC_Moins_r10", "Ecrou_M8_Laiton_r05"}
def lis(f): s = TopoDS_Shape(); BRepTools.Read_s(s, f, BRep_Builder()); return s
def place(s, X):
    t = gp_Trsf(); t.SetValues(*[float(v) for r in X for v in r]); return s.Moved(TopLoc_Location(t))
def depl(s, x, y, z): t = gp_Trsf(); t.SetTranslation(gp_Vec(x, y, z)); return s.Moved(TopLoc_Location(t))
def tour(s, p, d, a): t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(*p), gp_Dir(*d)), np.radians(a)); return s.Moved(TopLoc_Location(t))
def vis(d, l, dk, k, s, p, u):
    a, u = np.array(p, float), np.array(u, float); R = dk*dk/8/k; h = common(cyl(a, -u, dk/2, k), sphere(a+u*(R-k/2), R+k/2)); return fuse(cyl(a, u, d/2, l), cut(h, cyl(a-u*(k*.35), -u, s/2, k)))
def pieces(cartes=True):
    R = {os.path.basename(f)[:-5]: f for f in glob.glob(N+"*.brep")}; O = []; vus = set()
    for m in lib3d.load("/home/claude/work/asm/instr"):
        p = m["path"]; top = scene.nm(p[1])
        if top in scene.RETIRES or (len(p) > 2 and scene.nm(p[2]).startswith("PCB_ecran_rond")): continue
        nom = top if len(p) == 2 else top+"/"+scene.nm(p[-1]); b = nom.split("/")[-1]; s = m["shape"]; c = m["color"]; src = "r16"
        if b in R: s = lis(R[b]); vus.add(b); src = "repris"
        bb = bbox(s)
        if src == "r16" and (b in OTER or b == "Vis_M3x6_ISO7380" and bb[1] > 26): continue
        if b == "Stator": s = tour(s, (0, 0, 0), (0, 0, 1), -60)
        if b in ("Insert_M2_5_L4", "Vis_F_M2_5x6") and bb[4] < -34 and abs((bb[0]+bb[3])/2-1.66) < 1 and -14 < bb[2] < -8: s = depl(s, -6.26, 0, 0)
        if b == "Vis_M4x6_ISO7380" and "Tableau" in nom: s = vis(4, 8, 7.6, 2.2, 2.5, ((bb[0]+bb[3])/2, (bb[1]+bb[4])/2, 12.0), (0, 0, -1)); b = "Vis_M4x8_ISO7380"; nom = nom.replace("M4x6", "M4x8")
        if b == "Vis_M4x6_ISO7380_Pile" and bb[1] < 20: s = depl(s, 0, .5, 0)
        if b.startswith("DTM"):
            x0 = {"DTM04-08PA-E005": -4.67, "DTM04-6P-E005": 17.33, "DTM04-08PB-E005": 39.33}[b]; s = tour(s, (x0, 0, (-235.0+bb[2])/2), (0, 1, 0), 180)
        O.append(dict(nom=nom, s=s, c=c, src=src))
    for b, f in R.items():
        if b not in vus: O.append(dict(nom=b, s=lis(f), c=(.78, .42, .20) if b.startswith("Barrette") else (.13, .13, .14), src="repris"))
    for q in json.load(open(A+"liste.json")):
        f = A+q["fichier"]
        if os.path.exists(f): O.append(dict(nom=q["nom"], s=lis(f), c=q["c"], src="ajout", cable=q.get("cable", False)))
    if cartes:
        for k, (f, X) in scene.CARTES.items():
            for m in lib3d.load(scene.S+f): O.append(dict(nom=k+"/"+scene.nm(m["path"][-1]), ref=scene.nm(m["path"][-1]) if not isinstance(m["path"][-1], (list, tuple)) else m["path"][-1][0], s=place(m["shape"], X), c=m["color"], src=k))
    return O
if __name__ == "__main__":
    # controle : memes boites que la scene maillee
    import scene2; from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib
    P = [p for p in scene2.parts() if len(p["T"])]; O = pieces(); print(len(P), len(O)); import collections
    def cle(n, b): return (n.split("/")[-1], tuple(np.round(b, 0)))
    def bb(s): b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, True, False); return b.Get() if not hasattr(b, "CornerMin") else (b.CornerMin().X(), b.CornerMin().Y(), b.CornerMin().Z(), b.CornerMax().X(), b.CornerMax().Y(), b.CornerMax().Z())
    M = collections.defaultdict(list)
    for p in P: a = p["T"].reshape(-1, 3); M[p["nom"].split("/")[-1]].append(np.r_[a.min(0), a.max(0)])
    k = 0
    for o in O:
        if o["s"].IsNull(): continue
        b = np.array(bb(o["s"])); L = M.get(o["nom"].split("/")[-1], []); d = min((np.abs(b-q).max() for q in L), default=99)
        if d > .15: k += 1; print("ecart", o["nom"], round(float(d), 2), b.round(1)) if k < 25 else None
    print("ecarts", k)
