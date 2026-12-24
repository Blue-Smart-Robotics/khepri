# colonne.py motif x y ... : intervalles en z de la piece au droit de (x;y)
import scene, sys, numpy as np
def inter(T, x, y):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); ok = np.abs(d) > 1e-9; a, b, c, d = a[ok], b[ok], c[ok], d[ok]
    u = ((x-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(y-a[:, 1]))/d; v = ((b[:, 0]-a[:, 0])*(y-a[:, 1])-(x-a[:, 0])*(b[:, 1]-a[:, 1]))/d; m = (u >= 0) & (v >= 0) & (u+v <= 1)
    return sorted(set(np.round(a[m, 2]+u[m]*(b[m, 2]-a[m, 2])+v[m]*(c[m, 2]-a[m, 2]), 2)))
if __name__ == "__main__":
    P = scene.parts(); xy = list(map(float, sys.argv[2:]))
    for p in P:
        if sys.argv[1] in p["nom"]:
            for x, y in zip(xy[::2], xy[1::2]): print(p["nom"][:40], (x, y), inter(p["T"].astype(float), x+1e-4, y+2e-4))
