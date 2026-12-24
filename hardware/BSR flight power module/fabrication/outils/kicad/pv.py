"""pv.py dump.json out.png layer x0 y0 x1 y1 [--nets A,B,...] [--refs] [--pins] [--all] : vue du cuivre d'une couche, nets choisis en couleur"""
import json, sys, argparse
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Circle
from matplotlib.collections import PatchCollection, LineCollection
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("layer"); ap.add_argument("box", nargs=4, type=float)
ap.add_argument("--nets", default=""); ap.add_argument("--refs", action="store_true"); ap.add_argument("--pins", action="store_true"); ap.add_argument("--w", type=float, default=14); ap.add_argument("--auto", action="store_true"); ap.add_argument("--grid", type=float, default=5); ap.add_argument("--names", action="store_true")
a = ap.parse_args(); D = json.load(open(a.dump)); x0, y0, x1, y1 = a.box
fig = plt.figure(figsize=(a.w, a.w*(y1-y0)/(x1-x0))); ax = fig.add_axes([0.03, 0.03, 0.96, 0.96]); ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect("equal")
pal = plt.get_cmap("tab20").colors + plt.get_cmap("tab20b").colors + plt.get_cmap("Set3").colors
want = [n for n in a.nets.split(",") if n]; cmap = {n: pal[(2*i) % 20 if i < 10 else 20+i % 20] for i, n in enumerate(want)}
import zlib
def col(n):
    if n in cmap: return cmap[n], 0.85
    if a.auto and n: return pal[zlib.crc32(n.encode()) % len(pal)], 0.75
    return (0.8, 0.8, 0.8) if n != "GND" else (0.86, 0.9, 0.86), 0.7
def path(pts, holes=[]):
    v, c = [], []
    for r in [pts]+holes:
        if len(r) < 3: continue
        v += list(r)+[r[0]]; c += [Path.MOVETO]+[Path.LINETO]*(len(r)-1)+[Path.CLOSEPOLY]
    return Path(v, c)
def inb(pts): 
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; return not (max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1)
for z in D["zones"]:
    if z["rule"]: 
        if a.layer in z["layers"]:
            for p, h in z["outline"]: ax.add_patch(PathPatch(path(p, h), fill=False, ec="red", lw=0.8, ls="--"))
        continue
    for p, h in z["fill"].get(a.layer, []):
        if inb(p): c, al = col(z["net"]); ax.add_patch(PathPatch(path(p, h), fc=c, ec="none", alpha=0.45 if z["net"] in cmap or a.auto else 0.35))
for t in D["tracks"]:
    if t[6] == a.layer and inb([t[:2], t[2:4]]):
        c, al = col(t[5]); L = np.hypot(t[2]-t[0], t[3]-t[1])
        pts = 72*a.w*0.96/(x1-x0); ax.plot([t[0], t[2]], [t[1], t[3]], color=c, lw=t[4]*pts, solid_capstyle="round", alpha=al)
for p in D["pads"]:
    if a.layer in p["layers"]:
        for q, h in p["poly"]:
            if inb(q): 
                c, al = col(p["net"]); ax.add_patch(PathPatch(path(q, h), fc=c, ec="k", lw=0.4, alpha=0.95))
        if p["drill"] and x0 < p["x"] < x1 and y0 < p["y"] < y1: ax.add_patch(Circle((p["x"], p["y"]), p["drill"]/2, fc="w", ec="k", lw=0.4))
        if a.pins and x0 < p["x"] < x1 and y0 < p["y"] < y1: ax.text(p["x"], p["y"], f'{p["n"]}' + (f'\n{p["net"][-12:]}' if a.names else ""), fontsize=5, ha="center", va="center", clip_on=True)
for v in D["vias"]:
    if x0 < v[0] < x1 and y0 < v[1] < y1: c, al = col(v[4]); ax.add_patch(Circle((v[0], v[1]), v[2]/2, fc=c, ec="k", lw=0.3)); ax.add_patch(Circle((v[0], v[1]), v[3]/2, fc="w", ec="none"))
for p, h in D["edges"]: ax.add_patch(PathPatch(path(p, h), fill=False, ec="blue", lw=1.5))
side = "F" if a.layer == D["layers"][0] else ("B" if a.layer == D["layers"][-1] else "")
if a.refs:
    for f in D["fps"]:
        if (not side or f["side"] == side) and x0 < f["x"] < x1 and y0 < f["y"] < y1:
            for q, h in f["cy"]: ax.add_patch(PathPatch(path(q, h), fill=False, ec=(0.6, 0, 0.6), lw=0.5))
            ax.text(f["x"], f["y"], f["ref"], fontsize=7, color="darkred" if not f["dnp"] else "gray", ha="center", va="center", clip_on=True, weight="bold")
ax.set_xticks(np.arange(np.ceil(x0/a.grid)*a.grid, x1+0.01, a.grid)); ax.set_yticks(np.arange(np.ceil(y0/a.grid)*a.grid, y1+0.01, a.grid)); ax.grid(lw=0.3, color="0.6"); ax.tick_params(labelsize=7)
if want: ax.legend(handles=[plt.Line2D([0], [0], color=cmap[n], lw=5, label=n) for n in want], fontsize=7, loc="upper right")
fig.savefig(a.out, dpi=100); print(a.out)
