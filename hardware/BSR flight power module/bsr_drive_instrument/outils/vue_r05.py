import json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MP, Rectangle
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate
D = json.load(open("geom_r04.json")); M = json.load(open("deplacements_r05.json"))
FP = {f["ref"]: f for f in D["fps"]}
BOR = [("JDC1", 229.75, 85.03), ("JDC2", 229.75, 96.53), ("JDC3", 221.75, 90.78), ("JDC4", 229.75, 113.53), ("JDC5", 229.75, 125.03), ("JDC6", 221.75, 119.28)]
fig, axs = plt.subplots(2, 1, figsize=(19, 14.5))
for ax, side, L, R in ((axs[0], "F", "Top Layer", 4.0), (axs[1], "B", "Bottom Layer", 3.25)):
    ax.add_patch(Rectangle((78.25, 80.0), 156.5, 50.0, fc="#f4f1e8", ec="k", lw=1.2))
    ax.add_patch(Rectangle((218.78, 80.0), 16.0, 50.0, fc="#e3efe3", ec="none"))
    for t in D["tracks"]:
        if t["layer"] == L: ax.plot([t["a"][0], t["b"][0]], [t["a"][1], t["b"][1]], lw=max(t["w"] * 3, .4), color="#d9b9b0", solid_capstyle="round", zorder=1)
    for p in D["pads"]:
        if L in p["poly"] and not p["ref"].startswith("JDC"):
            m = M.get(p["ref"])
            for q in p["poly"][L]:
                g = Polygon(q["o"])
                ax.add_patch(MP(list(g.exterior.coords), closed=True, fc="none" if m else "#9aa3b5", ec="#c0392b" if m else "none", lw=.8, ls="--" if m else "-", zorder=2))
                if m:
                    f = FP[p["ref"]]
                    if m["rot"]: g = rotate(g, m["rot"], origin=tuple(f["pos"]))
                    g = translate(g, m["dx"], m["dy"])
                    ax.add_patch(MP(list(g.exterior.coords), closed=True, fc="#27ae60", ec="#145a32", lw=.6, zorder=3))
    for r, m in M.items():
        if m["side"] != side: continue
        f = FP[r]; x, y = f["pos"]
        ax.annotate("", xy=(x + m["dx"], y + m["dy"]), xytext=(x, y), arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.3), zorder=4)
        ax.text(x + m["dx"], y + m["dy"] - 1.7, r, fontsize=8, color="#145a32", ha="center", weight="bold", zorder=5)
    for h, (x, y) in D["holes"].items():
        if h == "H1": continue
        ax.add_patch(Circle((x, y), R, fc="#f5b7b1", ec="#943126", alpha=.35, zorder=0.5)); ax.add_patch(Circle((x, y), 1.6, color="#555"))
        ax.text(x, y + R + 1.1, h, fontsize=8, ha="center", color="#943126")
    if side == "B":
        for r, x, y in BOR:
            ax.add_patch(Circle((x, y), 4.0, fc="#e67e22", ec="#873600", zorder=3)); ax.add_patch(Circle((x, y), 2.25, fc="white", zorder=4))
            ax.text(x, y + 5.2, r, fontsize=8, ha="center", color="#873600")
        ax.text(226.8, 105.3, "PGND  ^  /  v  DCBUS", fontsize=8, ha="center")
    ax.set_xlim(76, 237); ax.set_ylim(132, 78); ax.set_aspect(1)
    ax.set_title(f"BSR Drive instrument r05 - face {side} ({'cote dissipateur, rondelles r 4,0' if side == 'F' else 'cote pile, tetes de vis r 3,25'}) : "
                 "pointilles rouges = ancienne position, vert = nouvelle ; pistes d'origine conservees", fontsize=11)
    ax.set_xlabel("X KiCad (mm)")
plt.tight_layout(); plt.savefig("r05_deplacements.png", dpi=110)
