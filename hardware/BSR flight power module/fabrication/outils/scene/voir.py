# voir.py nom[,nom2] sortie vx vy vz [taille cx cy cz] : rend une ou plusieurs pieces de l'assemblage
import sys, scene2 as scene, warnings; warnings.filterwarnings("ignore"); from rendu import image
P = [p for p in scene.parts() if any(n in p["nom"] for n in sys.argv[1].split(","))]; a = list(map(float, sys.argv[3:]))
C = [(.62, .68, .78), (.85, .6, .35), (.5, .75, .5), (.8, .5, .5)]
for i, p in enumerate(P): p["c"] = C[i % 4] if len(P) < 12 else p["c"]
image(P, sys.argv[2], a[:3], (0, 1, 0), 1500, 1200, a[4:7] if len(a) >= 7 else None, a[3] if len(a) >= 4 else None)
