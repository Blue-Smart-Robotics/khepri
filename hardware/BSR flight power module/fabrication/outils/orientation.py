# -*- coding: utf-8 -*-
"""Pour chaque piece imprimee : 6 orientations, aire posee, aire en surplomb > 45 deg, hauteur"""
import sys, os, numpy as np; sys.path[:0] = ["/home/claude/work/cad3", "/home/claude/work/cad"]
import trimesh
from base import *
from OCP.BRep import BRep_Builder
C = "/home/claude/work/cad3/"
def lire(n):
    for d in ("new", "ajouts", "orig"):
        f = f"{C}{d}/{n}.brep"
        if os.path.exists(f): s = TopoDS_Shape(); BRepTools.Read_s(s, f, BRep_Builder()); return s, d
    raise SystemExit("absent "+n)
P = ["MountBase", "Support_Ecran_175", "Entretoise_Ecran_175", "RotorSpacer_TDB", "Bague_Rotative_175_TDB", "Capot_Facade_Octo", "Plaque_Fond_Octo", "Cadre_Ventilateur", "Fond_Arriere_Octo", "Montant_Avant", "Berceau_Cellules", "Bride_DTM_haute", "Bride_DTM_basse", "Guide_Nappe_Gauche", "Joue_Encoche_Avant", "Joue_Encoche_Arriere", "Capot_Rouge_Embase", "Capot_Rouge_Couvercle", "Bande_LED", "Cloche_MS5611_TE", "Cloche_MS5611_Statique", "Traversee_Pneumatique"]
O = {"+z": np.eye(3), "-z": np.diag([1., -1, -1]), "+x": np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]), "-x": np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]), "+y": np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]), "-y": np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])}   # axe de la piece tourne vers le haut
def tri(s, d=0.02, a=0.2):
    T = mesh(s, d, a); m = trimesh.Trimesh(vertices=T.reshape(-1, 3), faces=np.arange(len(T)*3).reshape(-1, 3), process=True); m.merge_vertices(); return m
if __name__ == "__main__":
    for n in P:
        s, d = lire(n); m = tri(s, 0.05, 0.3); N = m.face_normals; A = m.area_faces; r = []
        for k, M in O.items():
            z = m.triangles@M.T; zz = z[:, :, 2]; z0 = zz.min(); nz = (N@M.T)[:, 2]; pose = (zz.max(1) < z0+0.05) & (nz < -0.9); sur = (nz < -np.cos(np.radians(46))) & ~pose
            r.append((k, round(A[pose].sum()), round(A[sur].sum()), round(zz.max()-z0, 1)))
        b = m.bounds; print(n, d, "vol", round(m.volume/1000, 1), "cm3 etanche", m.is_watertight, "solides", len(m.split(only_watertight=False)), "dim", [round(v, 1) for v in b[1]-b[0]], r)
