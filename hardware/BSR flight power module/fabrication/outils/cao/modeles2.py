# -*- coding: utf-8 -*-
"""Modeles 3D manquants de la bibliotheque KHEPRI. Repere : x, -y (KiCad), z ; z = 0 sur la carte."""
import sys; sys.path.insert(0, "/home/claude/work/cad")
from cad import *
OUT = sys.argv[1]; IVOIRE = (0.90, 0.88, 0.80); ETAIN = (0.80, 0.80, 0.82); NOIR = (0.10, 0.10, 0.11)
def w(n, L): print(n, write_step(L, f"{OUT}/{n}.step"))
def ph_sm4(n):   # JST B(n)B-PH-SM4-TB : corps 5,0 x 6,6 ; broches carrees 0,5 ; sorties a plat cote pastilles (KiCad y+ => y-)
    a = (n-1)*1.0+2.975; c = cut(box(-a, -0.75, 0, a, 4.25, 6.6), box(-a+0.7, 0.55, 1.6, a-0.7, 3.55, 6.7), box(-a+1.9, 3.4, 2.6, -a+2.9, 4.4, 6.7), box(a-2.9, 3.4, 2.6, a-1.9, 4.4, 6.7))
    P_ = [fuse(box(-(n-1)+2*i-0.25, 2.25, 0.4, -(n-1)+2*i+0.25, 2.75, 5.4), box(-(n-1)+2*i-0.25, -2.6, 0.0, -(n-1)+2*i+0.25, 2.75, 0.45)) for i in range(n)]
    m = [box(s*(a-0.45)-0.75, 0.5, 0, s*(a-0.45)+0.75, 3.1, 0.35) for s in (-1, 1)]
    w(f"JST_B{n}B-PH-SM4-TB", [("corps", c, IVOIRE), ("broches", compound(P_), ETAIN), ("pattes", compound(m), ETAIN)])
for n in (2, 4, 6): ph_sm4(n)
# Molex Micro-Fit 43045-0600 couche : corps x -3,58..9,57, y KiCad -8,92..0,99, h 7,4 ; logement ouvert vers KiCad y-
c = cut(box(-3.575, -0.99, 0, 9.575, 8.92, 7.4), box(-2.4, 1.8, 0.7, 8.4, 9.1, 6.7), box(1.4, 3.5, 6.0, 4.6, 9.1, 7.6))
b = []
for i in range(3):
    x = 3.0*i
    for z, y0 in ((2.2, 0.0), (5.2, -3.0)): b.append(fuse(box(x-0.32, y0-0.32, -3.0, x+0.32, y0+0.32, z+0.32), box(x-0.32, y0-0.32, z-0.32, x+0.32, 7.4, z+0.32)))
w("Molex_43045-0600", [("corps", c, NOIR), ("broches", compound(b), ETAIN), ("ergot", cyl((3.0, 4.32, -2.6), (0, 0, 1), 1.45, 2.7), NOIR)])
def ci(n, bx, by, h, e, pas, nb, qfn=False, lead=None, ep=None):
    corps = box(-bx/2, -by/2, 0.05 if qfn else 0.1, bx/2, by/2, h); L = []
    if qfn:
        k = nb//4
        for i in range(k):
            t = (i-(k-1)/2)*pas
            for s in (-1, 1): L.append(box(s*(bx/2-0.4), t-0.12, 0, s*(bx/2+0.01), t+0.12, 0.2)); L.append(box(t-0.12, s*(by/2-0.4), 0, t+0.12, s*(by/2+0.01), 0.2))
    else:
        for i in range(nb//2):
            t = (i-(nb/2-1)/2)*pas
            for s in (-1, 1): L.append(fuse(box(s*bx/2, t-0.13, h*0.45, s*(bx/2+0.45), t+0.13, h*0.45+0.16), box(s*(bx/2+0.3), t-0.13, 0, s*(bx/2+0.46), t+0.13, h*0.45+0.16), box(s*(bx/2+0.3), t-0.13, 0, s*lead/2, t+0.13, 0.16)))
    w(n, [("boitier", corps, NOIR), ("broches", compound(L), ETAIN)]+([("pastille", box(-ep/2, -ep/2, 0, ep/2, ep/2, 0.1), ETAIN)] if ep else [])+[("repere", cyl((-bx/2+0.6 if bx > 2 else -bx/2+0.35, by/2-0.6 if by > 2 else by/2-0.35, h-0.01), (0, 0, 1), 0.2, 0.02), (0.6, 0.6, 0.6))])
ci("UFQFPN-48_7x7", 7, 7, 0.6, 0, 0.5, 48, True, ep=5.6); ci("HVSSOP-8_3x3", 3, 3, 1.1, 0, 0.65, 8, False, 4.9, 1.6); ci("SOT-23-8_DDF", 1.6, 2.9, 1.1, 0, 0.65, 8, False, 2.8)
# Bourns SRR6038 : 6,8 x 6,8 x 3,8
f = fillet(box(-3.4, -3.4, 0.3, 3.4, 3.4, 3.8), 1.2, lambda b: abs(b[5]-b[2]) > 3); w("Bourns_SRR6038", [("noyau", f, (0.16, 0.16, 0.17)), ("bornes", compound([box(-3.4, s*2.0-1.0*(s < 0), 0, 3.4, s*2.0+1.0*(s > 0), 0.35) for s in (-1, 1)]), ETAIN)])
