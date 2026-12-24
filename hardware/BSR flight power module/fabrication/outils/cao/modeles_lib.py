# -*- coding: utf-8 -*-
"""Modeles 3D de la bibliotheque KHEPRI (cotes des fiches constructeur) : fusible Schurter UMT-H, prise GCT USB4725-03-C."""
import sys; sys.path.insert(0, "/home/claude/work/cad")
from cad import *
OUT = sys.argv[1]
# ---- Schurter UMT-H : ceramique 16,2 x 5,35 x 5,6 ; empreinte : axe long selon Y, pastilles 1 (y-) et 2 (y+)
c = box(-2.55, -5.6, 0.12, 2.55, 5.6, 5.5); a = [fillet(box(-2.675, s*8.1, 0, 2.675, s*5.2, 5.6), 0.35, lambda b: abs(b[4]-b[1]) > 2.5) for s in (-1, 1)]
print(write_step([("corps", c, (0.93, 0.91, 0.85)), ("capuchon_1", a[0], (0.80, 0.80, 0.82)), ("capuchon_2", a[1], (0.80, 0.80, 0.82))], OUT+"/Fusible_Schurter_UMT-H.step"))
# ---- GCT USB4725-03-C : embase 11,40 x 5,60 ; corps 10,55 x 5,05 jusqu'a 5,15 ; coque 8,94 x 3,16 jusqu'a 6,55 ; cavite 8,34 x 2,56, languette 6,69 x 0,70
slb = slab
def slab(w, h, r, z0, z1): return slb(-w/2, -h/2, w/2, h/2, r, z0, z1)
corps = cut(fuse(slab(11.4, 5.6, 1.2, 0.0, 1.55), slab(10.55, 5.05, 1.6, 1.5, 5.15)), slab(8.94, 3.16, 1.57, 1.0, 5.3))
coque = cut(slab(8.94, 3.16, 1.57, 0.6, 6.55), slab(8.34, 2.56, 1.27, 2.0, 6.7)); lang = fillet(box(-3.345, -0.35, 1.9, 3.345, 0.35, 6.45), 0.12, lambda b: abs(b[2]-6.45) < 1e-3 and abs(b[5]-6.45) < 1e-3)
pt = []
for i in range(12):
    x = -2.75+0.5*i
    for y in (-1, 1): pt.append(box(x-0.1, y*0.5, 0.0, x+0.1, y*1.28, 0.2)); pt.append(box(-2.75+0.5*i-0.1, y*0.35, 2.4, -2.75+0.5*i+0.1, y*0.39, 6.1))
pat = [box(x-0.35, y*2.15-0.15, -0.85, x+0.35, y*2.15+0.15, 0.4) for x in (-2.4, 2.4) for y in (-1, 1)]; ergot = [cyl((x, 0, -0.85), (0, 0, 1), 0.2, 1.0) for x in (-3.75, 3.75)]
joint = cut(slab(10.9, 5.3, 1.75, 5.15, 6.45), slab(8.94, 3.16, 1.57, 5.0, 6.6))
print(write_step([("corps", corps, (0.09, 0.09, 0.10)), ("coque", coque, (0.78, 0.78, 0.80)), ("languette", lang, (0.13, 0.13, 0.14)), ("contacts", compound(pt), (0.90, 0.75, 0.35)), ("pattes", compound(pat), (0.78, 0.78, 0.80)), ("ergots", compound(ergot), (0.09, 0.09, 0.10)), ("joint_USBTJ-04", joint, (0.32, 0.33, 0.35))], OUT+"/GCT_USB4725-03-C.step"))
