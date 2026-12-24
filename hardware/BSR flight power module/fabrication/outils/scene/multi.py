# multi.py axe v1,v2,... sortie u0 u1 v0 v1 [motif a garder] [colonnes]
import scene2 as scene, sys; from coupe import *
from PIL import Image
a = sys.argv; P = scene.parts(); keep = a[8].split("|") if len(a) > 8 and a[8] else None; nc = int(a[9]) if len(a) > 9 else 3
if keep: P = [p for p in P if any(k in p["nom"] for k in keep)]
L = []; lim = tuple(map(float, a[4:8]))
for v in a[2].split(","): coupe(P, "xyz".index(a[1]), float(v), "/tmp/m.png", lim, w=int(2000/nc)); L.append(Image.open("/tmp/m.png").convert("RGB").copy())
w, h = max(i.width for i in L), max(i.height for i in L); nl = -(-len(L)//nc); c = Image.new("RGB", (nc*w, nl*h), "white")
for i, im in enumerate(L): c.paste(im, ((i % nc)*w, (i//nc)*h))
c.save(a[3]); print(c.size)
