import scene, sys; from coupe import *
from PIL import Image
P = scene.parts(); L = []
for z in (-12.9, -14, -16.5, -28, -38, -41.5):
    coupe(P, 2, z, f"c{z}.png", (-24.5, -4, 24, 42), w=700); L.append(Image.open(f"c{z}.png").convert("RGB"))
w, h = L[0].size; c = Image.new("RGB", (3*w, 2*h), "white")
for i, a in enumerate(L): c.paste(a.resize((w, h)), ((i % 3)*w, (i//3)*h))
c.save("t1.png"); print(c.size)
