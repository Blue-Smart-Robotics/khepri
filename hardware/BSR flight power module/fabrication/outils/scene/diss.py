import scene, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from coupe import segs
P = scene.parts(); D = [p for p in P if p["nom"].startswith("Dissipateur")][0]
fig, ax = plt.subplots(figsize=(11, 20), dpi=95)
for y, c in ((-1.6, "k"), (-3.5, "tab:blue"), (-5.5, "tab:orange")):
    s = segs(D["T"], 1, y); s = s[:, :, [0, 1]]; ax.add_collection(LineCollection(s, colors=c, linewidths=1.2))
for p in P:
    if p["src"] != "bsr_drive" or "PCB" in p["nom"]: continue
    b0, b1 = p["T"].reshape(-1, 3).min(0), p["T"].reshape(-1, 3).max(0)
    if b0[1] < -0.8 and b1[1] < 1.0:
        h = -0.5-b0[1]; ax.add_patch(plt.Rectangle((b0[0], b0[2]), b1[0]-b0[0], b1[2]-b0[2], fill=False, ec="red" if h > 1.9 else "green", lw=1)); ax.text((b0[0]+b1[0])/2, (b0[2]+b1[2])/2, f"{h:.2f}", fontsize=6, ha="center", va="center", color="red" if h > 1.9 else "green")
ax.set_xlim(-24, 58); ax.set_ylim(-212, -52); ax.set_aspect("equal"); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig("diss.png")
