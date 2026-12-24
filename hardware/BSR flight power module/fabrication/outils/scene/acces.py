# -*- coding: utf-8 -*-
"""Acces des outils de serrage : douille de 13 sur etabli (ecrous M8), cle six pans a boule de 2,5 sur les vis M4 du bus DC une fois l'ensemble arriere glisse en place"""
import scene2, scene, numpy as np, subprocess, trimesh, sys
def cylindre(p, d, r, L, n=24):
    m = trimesh.creation.cylinder(radius=r, height=L, sections=n); T = trimesh.geometry.align_vectors([0, 0, 1], d); m.apply_translation([0, 0, L/2]); m.apply_transform(T); m.apply_translation(p); return m.triangles.astype(np.float32)
P = [p for p in scene2.parts() if len(p["T"])]; N = lambda p: p["nom"].split("/")[-1]
def touche(K, Q):
    a, b = K.reshape(-1, 3).min(0)-1, K.reshape(-1, 3).max(0)+1; R = [q for q in Q if (q["T"].reshape(-1, 3).max(0) > a).all() and (q["T"].reshape(-1, 3).min(0) < b).all()]
    if not R: return []
    scene.ecrit([dict(nom="OUTIL", T=K, c=(1, 0, 0), g=-9)]+[dict(q, g=-1) for q in R], "o.bin"); subprocess.run(["./interf", "o.bin", "0.02", "o.txt", "2"], capture_output=True); H = []
    for l in open("o.txt"):
        c = l.split(); i, j = int(c[0]), int(c[1])
        if 0 in (i, j): H.append(N(R[max(i, j)-1]))
    return sorted(set(H))
print("--- douille de 13 (D ext. 18,6) puis cliquet, sur etabli : fond + embases + barrettes + cosses")
for s, x in (() if len(sys.argv) > 1 else (("+", .83), ("-", 33.83))):
    Q = [p for p in P if N(p).startswith(("Barrette_DC", "Cosse_M8", "Fond_Arriere", "SLPIRB"))]; print(s, "douille", touche(np.concatenate([cylindre((x, 17, -217.9), (0, 0, 1), 9.3, 25)]), Q), "rallonge D12", touche(cylindre((x, 17, -193), (0, 0, 1), 6, 70), Q))
print("--- cle a boule 2,5 (D 2,9) sur les vis M4 du bus : sans tole du haut, sans PMP, sans tiroir des cellules")
Q = [p for p in P if not (N(p).startswith(("Tole_Demi_Octo_Haut", "Vis_BusDC", "Berceau", "Cellule", "Circuit_PCM", "Vis_M3x6_PMP", "F_", "Fiche_")) or p["src"] == "carte_pmp" or (N(p) == "Vis_M4x6_ISO7380_Pile" and p["T"][..., 1].max() > 30))]
Q = [p for p in Q if (p["T"].reshape(-1, 3).max(0) > [-30, 7, -235]).all() and (p["T"].reshape(-1, 3).min(0) < [62, 60, -185]).all()]; print(len(Q), "pieces autour")
for x, z in ((-2.67, -212.5), (8.83, -212.5), (3.08, -204.5), (25.83, -212.5), (37.33, -212.5), (31.58, -204.5))[3 if len(sys.argv) > 1 else 0:]:
    ok = []
    for t in (0, 15, 18, 20, 25):
        for az in ((0, 15, 345, 180, 165, 195) if t else (0,)):
            d = np.array([np.sin(np.radians(t))*np.cos(np.radians(az)), np.cos(np.radians(t)), np.sin(np.radians(t))*np.sin(np.radians(az))])
            if not touche(cylindre((x, 8.6, z), d, 1.45, 60), Q): ok.append((t, az))
        if len(ok) > 1: break
    v = touche(cylindre((x, 8.6, z), (0, 1, 0), 1.45, 60), Q); print((x, z), "libre (inclinaison, azimut x->z)", ok[:6], "| vertical bute sur", v[:4])
