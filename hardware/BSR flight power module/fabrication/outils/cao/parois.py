# parois.py seuil [noms] : zones plus minces que le seuil sur les pieces imprimees
import sys; sys.path[:0] = ["/home/claude/work/scene", "/home/claude/work/cad3"]
import scene2, scene, numpy as np, subprocess
from scipy.spatial import cKDTree
IMP = ["MountBase", "Support_Ecran_175", "Entretoise_Ecran_175", "RotorSpacer_TDB", "Bague_Rotative_175_TDB", "Capot_Facade_Octo", "Plaque_Fond_Octo", "Cadre_Ventilateur", "Fond_Arriere_Octo", "Montant_Avant", "Berceau_Cellules", "Bride_DTM_haute", "Bride_DTM_basse", "Cloche_MS5611_Statique", "Cloche_MS5611_TE", "Guide_Nappe_Gauche", "Capot_Rouge_Embase", "Capot_Rouge_Couvercle", "Bande_LED", "Joue_Encoche_Avant", "Joue_Encoche_Arriere", "Traversee_Pneumatique"]
S = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8; sel = sys.argv[2:] or IMP; P = []; vu = set()
for p in scene2.parts(True, False):
    b = p["nom"].split("/")[-1]
    if b in sel and b not in vu: vu.add(b); P.append(p)
scene.ecrit(P, "/tmp/e.bin"); subprocess.run(["/home/claude/work/cable/epais", "/tmp/e.bin", "/tmp/eo.bin", "0.5"], check=True); R = np.fromfile("/tmp/eo.bin", dtype=[("i", "<i4"), ("p", "<f4", 3), ("n", "<f4", 3), ("e", "<f4")])
for i, p in enumerate(P):
    r = R[R["i"] == i]; m = r["e"] < S; T = p["T"].reshape(-1, 3); L = []
    if m.any():
        q = r[m]; t = cKDTree(q["p"]); vu_ = np.zeros(len(q), bool)
        for k in np.argsort(q["e"]):
            if vu_[k]: continue
            v = t.query_ball_point(q["p"][k], 3.0); v = [a for a in v if not vu_[a]]; vu_[v] = True
            if len(v) >= 6: L.append((round(float(np.median(q["e"][v])), 2), len(v), np.round(np.median(q["p"][v], 0), 1).tolist()))
    L.sort(key=lambda a: -a[1]); print(f"{p['nom'].split('/')[-1]:26s} {np.round(T.max(0)-T.min(0),1).tolist()} zones < {S} : {L[:9]}")
print("absents", set(sel)-vu)
