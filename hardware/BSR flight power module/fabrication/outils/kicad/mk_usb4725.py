# -*- coding: utf-8 -*-
"""Empreinte GCT USB4725-03-C d'apres le plan GCT « USB4725 » rev. A3 (05/11/26), vue « Recommended PCB Layout » (cotes +/-0,05) :
24 pastilles 0,30 x 0,90 au pas de 0,50, rangees de 5,50 d'entraxe extreme, 2,60 hors tout ; 4 pattes de blindage : trou oblong 0,85 x 0,60, pastille 1,35 x 1,10, entraxes 4,80 x 4,30 ;
2 pions plastique : trou 0,55 a gauche, oblong 0,75 x 0,55 a droite, entraxe 7,50 ; contour 11,40 x 5,60. A1 en haut a gauche, B1 en bas a droite (vue de dessus)."""
import sys, uuid
out = sys.argv[1]; u = lambda: str(uuid.uuid4()); L = []
p = L.append
p('(footprint "GCT_USB4725-03-C_24P_Verticale"\n\t(version 20241229)\n\t(generator "khepri")\n\t(generator_version "9.0")\n\t(layer "F.Cu")')
p('\t(descr "Prise USB-C 24 contacts verticale CMS, IP67, 5 A / 48 V / 240 W, GCT USB4725 (https://gct.co/files/drawings/usb4725.pdf)")\n\t(tags "USB C Type-C vertical IP67 EPR 240W")')
for k, v, y, lay, hide in (("Reference", "REF**", -4.1, "F.SilkS", 0), ("Value", "GCT_USB4725-03-C_24P_Verticale", 4.1, "F.Fab", 0), ("Datasheet", "https://gct.co/files/drawings/usb4725.pdf", 0, "F.Fab", 1), ("Description", "", 0, "F.Fab", 1)):
    p(f'\t(property "{k}" "{v}"\n\t\t(at 0 {y} 0)\n\t\t(layer "{lay}")'+('\n\t\t(hide yes)' if hide else '')+f'\n\t\t(uuid "{u()}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 0.8 0.8)\n\t\t\t\t(thickness 0.12)\n\t\t\t)\n\t\t)\n\t)')
p('\t(attr smd)')
def line(a, b, lay, w): p(f'\t(fp_line\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{lay}")\n\t\t(uuid "{u()}")\n\t)')
def rect(x, y, lay, w):
    q = [(-x, -y), (x, -y), (x, y), (-x, y)]
    for a, b in zip(q, q[1:]+q[:1]): line(a, b, lay, w)
rect(5.7, 2.8, "F.Fab", 0.1); rect(4.47, 1.58, "F.Fab", 0.1); rect(5.95, 3.05, "F.CrtYd", 0.05)
for s in (-1, 1):
    line((s*5.82, -2.92), (s*5.82, 2.92), "F.SilkS", 0.12)
    for t in (-1, 1): line((s*5.82, t*2.92), (s*3.3, t*2.92), "F.SilkS", 0.12)
line((-1.5, 2.92), (1.5, 2.92), "F.SilkS", 0.12); line((-1.5, -2.92), (1.5, -2.92), "F.SilkS", 0.12)
p(f'\t(fp_circle\n\t\t(center -6.2 -2.4)\n\t\t(end -6.05 -2.4)\n\t\t(stroke\n\t\t\t(width 0.12)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u()}")\n\t)')
for i in range(12):
    x = round(-2.75+0.5*i, 3)
    for n, y in ((f"A{i+1}", -0.85), (f"B{12-i}", 0.85)):
        p(f'\t(pad "{n}" smd rect\n\t\t(at {x} {y})\n\t\t(size 0.3 0.9)\n\t\t(layers "F.Cu" "F.Mask" "F.Paste")\n\t\t(solder_mask_margin 0.05)\n\t\t(uuid "{u()}")\n\t)')
for x in (-2.4, 2.4):
    for y in (-2.15, 2.15):
        p(f'\t(pad "S1" thru_hole oval\n\t\t(at {x} {y})\n\t\t(size 1.35 1.1)\n\t\t(drill oval 0.85 0.6)\n\t\t(layers "*.Cu" "*.Mask" "F.Paste")\n\t\t(remove_unused_layers no)\n\t\t(uuid "{u()}")\n\t)')
p(f'\t(pad "" np_thru_hole circle\n\t\t(at -3.75 0)\n\t\t(size 0.55 0.55)\n\t\t(drill 0.55)\n\t\t(layers "*.Cu" "*.Mask")\n\t\t(uuid "{u()}")\n\t)')
p(f'\t(pad "" np_thru_hole oval\n\t\t(at 3.75 0)\n\t\t(size 0.75 0.55)\n\t\t(drill oval 0.75 0.55)\n\t\t(layers "*.Cu" "*.Mask")\n\t\t(uuid "{u()}")\n\t)')
p('\t(embedded_fonts no)\n\t(model "${KIPRJMOD}/lib/usbc.3dshapes/GCT_USB4725_encombrement.step"\n\t\t(offset\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n\t\t(rotate\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t)\n)')
open(out, "w").write("\n".join(L)+"\n")
