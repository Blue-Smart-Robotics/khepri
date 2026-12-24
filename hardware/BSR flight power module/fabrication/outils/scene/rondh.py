import scene, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
P = scene.parts(); fig, axs = plt.subplots(1, 2, figsize=(22, 11), dpi=80)
for ax, side in zip(axs, "FB"):
    for p in P:
        if p["src"] != "ecran_rond": continue
        T = p["T"].reshape(-1, 3); b0, b1 = T.min(0), T.max(0)
        if "PCB" in p["nom"]: continue
        h = 28.15-b0[2] if side == "F" else b1[2]-28.95
        if h > 0.05: ax.add_patch(plt.Rectangle((b0[0], b0[1]), b1[0]-b0[0], b1[1]-b0[1], fc=plt.cm.viridis(min(h, 4)/4), alpha=.5, ec="k", lw=.5)); ax.text((b0[0]+b1[0])/2, (b0[1]+b1[1])/2, f"{h:.2f}", fontsize=7, ha="center", va="center")
    for r in (22, 23): ax.add_patch(plt.Circle((0, 0), r, fill=False))
    for x, y in ((9.2, 17.55), (7.35, -18.25), (-12.13, -14.15)): ax.add_patch(plt.Circle((x, y), 2.0, fill=False, ec="r", lw=1.5))
    ax.set_xlim(-26, 26); ax.set_ylim(-24, 24); ax.set_aspect("equal"); ax.grid(alpha=.3); ax.set_title(side)
fig.tight_layout(); fig.savefig("rondh.png")
for p in P:
    if p["nom"].startswith("Ensemble_Ecran_175") or "MountBase" in p["nom"] or "Rotor" in p["nom"] or "Stator" in p["nom"] or "Bague" in p["nom"] or "Moteur" in p["nom"]:
        T=p["T"].reshape(-1,3); print(p["nom"][:60], T.min(0).round(2), T.max(0).round(2))
