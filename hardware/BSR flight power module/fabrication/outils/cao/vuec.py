# vuec.py axe v sortie u0 u1 v0 v1 [epaisseur] [cables…] : coupe de la scene + fils projetes (tranche +- epaisseur)
import sys; sys.argv, A = [sys.argv[0]], sys.argv[1:]
exec(open("/home/claude/work/cad3/cables.py").read().split('if __name__ == "__main__":')[0]); import os
import pickle
if os.path.exists('/tmp/cables.pkl') and '--brut' not in A:
    for n, c in pickle.load(open('/tmp/cables.pkl', 'rb')).items():
        CABLES[n] = dict(W=c['W'], fils=c['fils'])
A = [a for a in A if a != '--brut']
import scene2, coupe as cp, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
ax_, val, out, lim, ep = "xyz".index(A[0]), float(A[1]), A[2], tuple(map(float, A[3:7])), float(A[7]) if len(A) > 7 else 2; sel = A[8:]
P = scene2.parts(True, False); o = [i for i in range(3) if i != ax_]; W = 15; H = W*(lim[3]-lim[2])/(lim[1]-lim[0]); fig, x = plt.subplots(figsize=(W, min(H, 16)), dpi=95)
for p in P:
    T = p["T"]
    if not len(T) or T[:, :, ax_].min() > val or T[:, :, ax_].max() < val: continue
    s = cp.segs(T, ax_, val)
    if not len(s): continue
    g = p["nom"].split("/")[0]; x.add_collection(LineCollection(s, colors=[cp.col(g)], linewidths=1.0)); q = s.reshape(-1, 2); q = q[(q[:, 0] > lim[0]) & (q[:, 0] < lim[1]) & (q[:, 1] > lim[2]) & (q[:, 1] < lim[3])]
    if len(q) and max(q.max(0)-q.min(0)) > (lim[1]-lim[0])*.05: x.text(*q[0], p["nom"].split("/")[-1][:20], fontsize=6.5, color=cp.col(g))
for nm, c in CABLES.items():
    if sel and not any(nm.startswith(s) for s in sel): continue
    for f, w in zip(c["fils"], c["W"]):
        m = np.abs(w[:, ax_]-val) < ep; q = w[:, o]; x.plot(q[:, 0], q[:, 1], color=(.75, .75, .75), lw=.5); a = np.where(m[:, None], q, np.nan); x.plot(a[:, 0], a[:, 1], color=f[5] if sum(f[5]) < 2.6 else (.4, .7, .9), lw=2.2)
x.set_xlim(*lim[:2]); x.set_ylim(*lim[2:]); x.set_aspect("equal"); x.grid(alpha=.25); x.locator_params(nbins=26); x.tick_params(labelsize=7); x.set_title(f"{A[0]} = {val} (+-{ep})"); fig.tight_layout(); fig.savefig(out)
