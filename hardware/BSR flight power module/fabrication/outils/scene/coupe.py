# coupe.py : coupes de la scene. usage : coupe.py x|y|z v out.png [u0 u1 v0 v1] [motif a masquer]
import sys, numpy as np, pickle, colorsys, hashlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
def segs(T, ax, val):
    d = T[:, :, ax]-val; m = (d.min(1) < 0) & (d.max(1) >= 0); T = T[m]; d = d[m]
    if len(T) == 0: return np.zeros((0, 2, 2))
    o = [i for i in range(3) if i != ax]; out = []
    P = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        c = (d[:, a] < 0) != (d[:, b] < 0); t = np.where(c, d[:, a]/np.where(c, d[:, a]-d[:, b], 1), np.nan)
        P.append(T[:, a]+(T[:, b]-T[:, a])*t[:, None])
    P = np.stack(P, 1); ok = ~np.isnan(P[:, :, 0]); r = np.zeros((len(T), 2, 2))
    for k in range(len(T)):
        q = P[k][ok[k]][:2]; r[k] = q[:, o]
    return r
def col(n):
    h = int(hashlib.md5(n.encode()).hexdigest()[:6], 16); return colorsys.hsv_to_rgb((h % 360)/360, 0.75, 0.6+0.25*((h//360) % 2))
def coupe(P, ax, val, out, lim=None, cache="", w=1500, titre=""):
    o = [i for i in range(3) if i != ax]; fig = None; items = []
    for p in P:
        if cache and any(c in p["nom"] for c in cache.split("|")): continue
        T = p["T"]
        if len(T) == 0: continue
        if T[:, :, ax].min() > val or T[:, :, ax].max() < val: continue
        s = segs(T, ax, val)
        if len(s): items.append((p["nom"], s))
    a = np.concatenate([s for _, s in items]).reshape(-1, 2); L = lim or (a[:, 0].min()-2, a[:, 0].max()+2, a[:, 1].min()-2, a[:, 1].max()+2)
    W = w/100; H = W*(L[3]-L[2])/(L[1]-L[0]); fig, x = plt.subplots(figsize=(W, max(3, min(H, 16))), dpi=100)
    seen = set()
    for n, s in items:
        g = n.split("/")[0]; x.add_collection(LineCollection(s, colors=[col(g)], linewidths=1.1))
        q = s.reshape(-1, 2); q = q[(q[:, 0] > L[0]) & (q[:, 0] < L[1]) & (q[:, 1] > L[2]) & (q[:, 1] < L[3])]
        if len(q) and (n not in seen):
            seen.add(n); c = q.mean(0); e = q.max(0)-q.min(0)
            if max(e) > (L[1]-L[0])*0.03: x.text(q[0, 0], q[0, 1], n.split("/")[-1][:22], fontsize=6.5, color=col(g))
    x.set_xlim(L[0], L[1]); x.set_ylim(L[2], L[3]); x.set_aspect("equal"); x.grid(alpha=.25); x.set_xlabel("xyz"[o[0]]); x.set_ylabel("xyz"[o[1]]); x.set_title(titre or f"coupe {'xyz'[ax]} = {val}", fontsize=9)
    x.locator_params(nbins=24); x.tick_params(labelsize=7); fig.tight_layout(); fig.savefig(out); plt.close(fig)
if __name__ == "__main__":
    import scene
    a = sys.argv; lim = tuple(float(v) for v in a[4:8]) if len(a) >= 8 else None
    coupe(scene.parts(), "xyz".index(a[1]), float(a[2]), a[3], lim, a[8] if len(a) > 8 else "")
