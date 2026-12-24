import scene, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
P = scene.parts()
fig, axs = plt.subplots(1, 2, figsize=(24, 24*0.95), dpi=80)
for ax, (src, y0, sgn, tit) in zip(axs, (("carte_controle", 16.91, 1, "controle, dessus (vers PMP)"), ("carte_pmp", 33.51, 1, "PMP : dessus (rouge = au-dessus de y 33,55) et dessous (gris)"))):
    for p in P:
        T = p["T"].reshape(-1, 3)
        if len(T) == 0 or "PCB" in p["nom"] and p["src"] == src: continue
        b0, b1 = T.min(0), T.max(0)
        if p["src"] == src:
            h = b1[1]-y0
            if src == "carte_controle" and h > 0.02: ax.add_patch(plt.Rectangle((b0[0], b0[2]), b1[0]-b0[0], b1[2]-b0[2], fc=plt.cm.viridis(min(h, 12)/12), alpha=.6, ec="k", lw=.5)); ax.text((b0[0]+b1[0])/2, (b0[2]+b1[2])/2, f"{h:.1f}", fontsize=6, ha="center", va="center")
            if src == "carte_pmp":
                d = 32.0-b0[1]
                if d > 0.05: ax.add_patch(plt.Rectangle((b0[0], b0[2]), b1[0]-b0[0], b1[2]-b0[2], fc="lightgray", ec="gray", lw=.5)); ax.text((b0[0]+b1[0])/2, (b0[2]+b1[2])/2, f"{d:.1f}", fontsize=6, ha="center", va="center", color="gray")
                if h > 0.05: ax.add_patch(plt.Rectangle((b0[0], b0[2]), b1[0]-b0[0], b1[2]-b0[2], fill=False, ec="r", lw=1)); ax.text(b0[0], b0[2], f"+{h:.2f}", fontsize=7, color="r")
        elif p["src"] == "r16" and b1[1] > y0+0.2 and b0[1] < (32 if src == "carte_controle" else 40) and b0[2] > -230 and b1[2] < -40 and not any(k in p["nom"] for k in ("Tole", "Fond_", "Cadre", "Ventil")) and b1[0]-b0[0] < 60:
            ax.add_patch(plt.Rectangle((b0[0], b0[2]), b1[0]-b0[0], b1[2]-b0[2], fill=False, ec="b", lw=1)); ax.text(b0[0], b0[2], p["nom"].split("/")[-1][:14]+f" {b0[1]:.1f}..{b1[1]:.1f}", fontsize=6, color="b")
    ax.set_xlim(-24, 59); ax.set_ylim(-212, -44); ax.set_aspect("equal"); ax.set_title(tit); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig("hauteurs.png")
