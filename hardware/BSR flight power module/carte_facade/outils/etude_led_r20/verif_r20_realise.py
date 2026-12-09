"""r20, réalisé dans SolidWorks : relit l'export 3D de l'instrument (GLB) APRÈS modification et vérifie, sur les pièces telles que
construites, la carte LED annulaire, la bande transparente, le capot (gorge), la bague et le spacer remontés à z 14,5.
Relève les boîtes, les jeux (distance minimale entre surfaces échantillonnées, précision de l'ordre de 0,05 mm) et dessine
trois coupes radiales. Sorties : doc/etude_led_r20/r20_realise_coupes.png, r20_realise_plan.png, resultats_r20_realise.json.
Dépendances : numpy, scipy, trimesh, shapely, matplotlib.      Lancement : python verif_r20_realise.py [chemin.glb]"""
import json, sys, warnings
from pathlib import Path
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
GLB = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[3] / "models 3d" / "instrument" / "r16" / "instrument_KHEPRI_r16.glb"
OUT = HERE.parents[1] / "doc" / "etude_led_r20"; OUT.mkdir(parents=True, exist_ok=True)

def groupe(n):
    s = n.replace("\\", "/")
    for k, g in (("Carte_LED_anneau", "carte_led"), ("Bande_LED", "bande"), ("Anneau_LED_C", "ancien_anneau"), ("Capot_Facade_Octo", "capot"),
                 ("RotorSpacer", "spacer"), ("Bague_Rotative", "bague"), ("Tableau_de_bord", "tableau"), ("MountBase", "MountBase"),
                 ("Rotor", "Rotor"), ("Stator", "Stator"), ("MS-DO0164", "ecran164"), ("Capot_Rouge", "inverseur")):
        if k in s: return g
    return "autre"
sc = trimesh.load(str(GLB), force="scene")
MESH = {}
for n in sc.graph.nodes_geometry:
    T, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(T); m.vertices *= 1000.0
    lo, hi = m.bounds
    if hi[0] < -46 or lo[0] > 62 or hi[1] < -46 or lo[1] > 46 or hi[2] < -3 or lo[2] > 24: continue
    gr = groupe(n)
    if gr != "autre": MESH[n] = (gr, m)
def total(gr):
    L = [m for g, m in MESH.values() if g == gr]
    return trimesh.util.concatenate(L) if L else None
def bornes(gr):
    t = total(gr)
    return None if t is None else [[round(float(v), 2) for v in b] for b in t.bounds]
def rayon(gr):
    t = total(gr)
    if t is None: return None
    r = np.hypot(t.vertices[:, 0], t.vertices[:, 1]); return [round(float(r.min()), 2), round(float(r.max()), 2)]
def dist(a, b, n=120000):
    A, B = total(a), total(b)
    if A is None or B is None: return None
    pa = A.sample(n); pb = B.sample(n)
    return round(float(min(cKDTree(pb).query(pa)[0].min(), cKDTree(pa).query(pb)[0].min())), 3)
def dist_z(a, b, zmin=None, zmax=None):
    pass

R = {"fichier": str(GLB.name), "groupes_presents": sorted({g for g, _ in MESH.values()})}
R["boites_mm_[xmin,ymin,zmin],[xmax,ymax,zmax]"] = {g: bornes(g) for g in ("carte_led", "bande", "capot", "bague", "spacer", "ancien_anneau") if bornes(g)}
R["rayons_mini_maxi_mm"] = {g: rayon(g) for g in ("carte_led", "bande", "bague", "spacer") if rayon(g)}
# LED seules (les corps de la carte dont la face est blanche) : z max de la carte
cl = total("carte_led")
if cl is not None:
    R["carte_led_z_min_max_mm"] = [round(float(cl.bounds[0][2]), 2), round(float(cl.bounds[1][2]), 2)]
sp, bg, bd, ct = total("spacer"), total("bague"), total("bande"), total("carte_led")
if sp is not None: R["bas_du_spacer_z_mm"] = round(float(sp.bounds[0][2]), 2)
if bg is not None: R["bas_de_la_bague_z_mm"] = round(float(bg.bounds[0][2]), 2)
J = {}
if ct is not None and sp is not None: J["carte_led_a_spacer"] = dist("carte_led", "spacer")
if ct is not None and bg is not None: J["carte_led_a_bague"] = dist("carte_led", "bague")
if bd is not None and bg is not None: J["bande_a_bague"] = dist("bande", "bague")
if bd is not None and sp is not None: J["bande_a_spacer"] = dist("bande", "spacer")
if bd is not None: J["bande_a_tableau_carbone"] = dist("bande", "tableau")
if bd is not None: J["bande_a_capot_(pied_collé : contact)"] = dist("bande", "capot")
if ct is not None: J["carte_led_a_capot_(carte posée dans la gorge : contact)"] = dist("carte_led", "capot")
if ct is not None: J["carte_led_a_bande"] = dist("carte_led", "bande")
if ct is not None: J["carte_led_a_Rotor"] = dist("carte_led", "Rotor")
if ct is not None: J["carte_led_a_MountBase"] = dist("carte_led", "MountBase")
R["jeux_mm"] = J
R["ancien_anneau_en_C_encore_present"] = total("ancien_anneau") is not None
json.dump(R, open(OUT / "resultats_r20_realise.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))

# ---------------------------------------------------------------- coupes radiales
def polys_from(sec, to2d):
    out = []
    for e in sec.discrete:
        p = to2d(np.asarray(e))
        if len(p) >= 4 and np.allclose(p[0], p[-1]):
            pg = Polygon(p); pg = pg if pg.is_valid else pg.buffer(0)
            if pg.area > 1e-5: out.append(pg)
    if not out: return None
    u = out[0]
    for pg in out[1:]: u = u.symmetric_difference(pg)
    return u
def coupe_radiale(th):
    e = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); nrm = np.array([-e[1], e[0], 0]); G = {}
    for n, (gr, m) in MESH.items():
        sec = m.section(plane_origin=[0, 0, 0], plane_normal=nrm)
        if sec is None: continue
        u = polys_from(sec, lambda a: np.c_[a[:, :2] @ e, a[:, 2]])
        if u is not None: G.setdefault(gr, []).append(u)
    return {g: unary_union(v) for g, v in G.items()}
def dessine(ax, geom, **kw):
    for pg in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        if pg.geom_type != "Polygon" or pg.is_empty: continue
        v = list(pg.exterior.coords); c = [MPath.MOVETO] + [MPath.LINETO] * (len(v) - 2) + [MPath.CLOSEPOLY]
        for h in pg.interiors:
            hv = list(h.coords); v += hv; c += [MPath.MOVETO] + [MPath.LINETO] * (len(hv) - 2) + [MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(v, c), **kw))
cc = dict(capot="#e8b4b4", MountBase="#9db8d6", Rotor="#c9a6d6", Stator="#a07cc0", spacer="#f0d070", bague="#cfcfcf", tableau="#4a4a4a",
          ecran164="#8fd18f", carte_led="#2e8b57", bande="#ffe14d", ancien_anneau="#ff8080")
clip = box(10, -2.0, 36, 25)
fig, axs = plt.subplots(1, 3, figsize=(22, 8.4), sharey=True)
for ax, (th, titre) in zip(axs, ((11.25, "11,25° : axe d'une LED"), (0.0, "0° : un bras du spacer, écran à droite"), (180.0, "180° : bord du carbone"))):
    G = coupe_radiale(th)
    for g in ("tableau", "ecran164", "MountBase", "Rotor", "Stator", "capot", "spacer", "bague", "carte_led", "bande", "ancien_anneau"):
        if g in G: dessine(ax, G[g].intersection(clip), fc=cc[g], ec="#222", lw=0.5, alpha=0.95)
    ax.axhline(12.0, color="#06c", lw=0.8, ls="--"); ax.text(11.2, 11.1, "face, z = 12", color="#06c", fontsize=8)
    ax.axhline(14.5, color="#c00", lw=0.6, ls=":"); ax.text(11.2, 14.75, "bas de la bague et du spacer : z 14,5", color="#c00", fontsize=8, bbox=dict(fc="w", ec="none", alpha=0.75, pad=0.6))
    ax.set_title(titre, fontsize=11); ax.set_xlim(11, 33); ax.set_ylim(-0.5, 23.5); ax.set_aspect("equal")
    ax.set_xlabel(f"r (mm) depuis l'axe du bouton, plan radial à {th:g}°")
axs[0].set_ylabel("z (mm)")
fig.suptitle("Réalisé dans SolidWorks (r20) : carte LED annulaire (vert), bande transparente (jaune), bague et spacer remontés à z 14,5 — coupes de l'export 3D", fontsize=12)
plt.tight_layout(); plt.savefig(OUT / "r20_realise_coupes.png", dpi=100); plt.close()

# ---------------------------------------------------------------- plan à z 13 (LED et bande vues de dessus)
fig, ax = plt.subplots(figsize=(9.5, 9.5))
def coupe_z(z):
    G = {}
    for n, (gr, m) in MESH.items():
        if m.bounds[0][2] > z or m.bounds[1][2] < z: continue
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None: continue
        u = polys_from(sec, lambda a: a[:, :2])
        if u is not None: G.setdefault(gr, []).append(u)
    return {g: unary_union(v) for g, v in G.items()}
S = coupe_z(13.0)
for g in ("tableau", "capot", "MountBase", "Rotor", "ecran164", "bande", "carte_led"):
    if g in S: dessine(ax, S[g], fc=cc[g], ec="#222", lw=0.4, alpha=0.95)
ax.set_xlim(-32, 32); ax.set_ylim(-32, 32); ax.set_aspect("equal"); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
ax.set_title("Coupe à z = 13 mm : 16 LED (vert) dans la bande transparente (jaune)", fontsize=11)
plt.tight_layout(); plt.savefig(OUT / "r20_realise_plan.png", dpi=110); plt.close()
print("figures écrites dans", OUT)
