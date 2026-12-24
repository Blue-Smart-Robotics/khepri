# -*- coding: utf-8 -*-
"""Insertion de l'ensemble arriere (fond, embases DC, barrettes, cosses M8) par translation selon z : collisions a chaque position"""
import scene2, scene, numpy as np, subprocess
P = [p for p in scene2.parts() if len(p["T"])]; N = lambda p: p["nom"].split("/")[-1]
M = [p for p in P if N(p).startswith(("Fond_Arriere", "SLPIRB", "Barrette_DC", "Ecrou_M8", "Cosse_M8", "Traversee", "Ecrou_M4_Mince", "Joint_Traversee"))]
F = [p for p in P if not (p in M if False else any(p is q for q in M)) and p["src"] != "carte_pmp" and not N(p).startswith(("Tole_Demi_Octo_Haut", "Vis_BusDC", "Berceau", "Cellule", "Circuit_PCM", "Vis_M3x6_PMP", "F_", "Fiche_", "Cosse_M4", "Rondelles_JB", "DTM", "Bride_DTM", "Insert_M3", "Vis_M3x10", "Vis_F_M2_5", "Insert_M2_5", "Insert_M4", "Vis_M4x8", "Vis_M4x6_ISO7380_Pile", "Collier", "Raccord_T"))]
F = [p for p in F if (p["T"].reshape(-1, 3).min(0) < [62, 60, -150]).all()]; print(len(M), "mobiles", len(F), "fixes")
for dz in (0, -3, -6, -10, -15, -20, -25, -30, -40, -50, -60):
    Q = [dict(q, T=q["T"]+np.float32([0, 0, dz]), g=-9) for q in M]+[dict(q, g=-1) for q in F]; scene.ecrit(Q, "o.bin"); subprocess.run(["./interf", "o.bin", "0.05", "o.txt", "2"], capture_output=True); H = {}
    for l in open("o.txt"):
        c = l.split(); i, j = int(c[0]), int(c[1])
        if (i < len(M)) != (j < len(M)): k = tuple(sorted((N(Q[i]), N(Q[j])))); H[k] = max(H.get(k, 0), float(c[2]))
    print(dz, {k: round(v, 2) for k, v in sorted(H.items(), key=lambda q: -q[1])[:8]})
