import scene, sys; from coupe import *
from PIL import Image
P = [p for p in scene.parts() if "Ventilateur" in p["nom"] or "Tole_Demi" in p["nom"]]; L = []
for z in (-39.7, -39.2, -38.5):
    for lim in ((-24, -4, 22, 42), (38.7, 58.7, 22, 42), (-24, -4, -42, -22), (38.7, 58.7, -42, -22)):
        coupe(P, 2, z, "/tmp/m.png", lim, w=500); L.append(Image.open("/tmp/m.png").convert("RGB").copy())
w, h = L[0].size; c = Image.new("RGB", (4*w, 3*h), "white")
for i, a in enumerate(L): c.paste(a.resize((w, h)), ((i % 4)*w, (i//4)*h))
c.save("t1.png"); print(c.size)
