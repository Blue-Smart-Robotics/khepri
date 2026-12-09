"""r20 (étude, rien n'est modifié dans les cartes ni le capot) : carte LED dédiée à hauteur du tableau de bord.

Lit l'export 3D de l'instrument (hardware/models 3d/instrument/r16/instrument_KHEPRI_r16.glb, assemblage r19, axe du bouton à
l'origine, z 0 = dessus de la carte façade, face = z 12), le coupe à plusieurs hauteurs et dans un plan radial, calcule les
secteurs où une fente de 6 mm de large (r 22,8 à 28,9) peut être ouverte dans la plaque avant du capot (z 9 à 12), vérifie
les jeux du module proposé et dessine le plan et la coupe radiale.
Sorties : doc/etude_led_r20/*.png et resultats.json.   Dépendances : numpy, trimesh, shapely, matplotlib.
Lancement : python etude_led_r20.py"""
import json, warnings
from pathlib import Path
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Circle
from matplotlib.lines import Line2D
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate, scale
from shapely.ops import unary_union
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
GLB = HERE.parents[3] / "models 3d" / "instrument" / "r16" / "instrument_KHEPRI_r16.glb"
OUT = HERE.parents[1] / "doc" / "etude_led_r20"; OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- module proposé (mm)
R_BAGUE = 27.0
R_G0, R_G1 = 27.3, 28.8          # guide opale : liseré visible, jeu 0,3 avec la bague
R_LEDW = 27.2                    # fenêtre d'émission des LED (0,1 mm du guide)
D_LED, H_LED, W_LED = 1.6, 2.0, 4.0   # LED : profondeur radiale, hauteur, longueur tangentielle (modèle SolidWorks de la carte)
R_PCB0, R_PCB1 = 23.0, 27.2      # circuit imprimé 1,0 mm
R_SLOT0, R_SLOT1 = 22.8, 28.9    # fente dans la plaque du capot
Z0, Z1 = 9.0, 12.0               # plaque avant du capot = épaisseur du tableau carbone
TH_A, TH_B = 34.0, 110.5         # arcs haut (TH_A à TH_B) et bas (symétrique)
R_C = R_LEDW - D_LED / 2
CAPOT_C = (17.33, 0.0); R_DISQUE = 39.8   # disque de façade du capot (Ø79,6) centré sur l'instrument
def arc(r0, r1, a0, a1, n=80):
    t = np.radians(np.linspace(a0, a1, n))
    return Polygon([(r1*np.cos(a), r1*np.sin(a)) for a in t] + [(r0*np.cos(a), r0*np.sin(a)) for a in t[::-1]])
def arcs(r0, r1, a0=TH_A, a1=TH_B):
    p = arc(r0, r1, a0, a1); return [p, scale(p, 1, -1, origin=(0, 0))]
def led_centers(N, a0=TH_A, a1=TH_B, marge=1.0):
    L = R_C*np.radians(a1 - a0); p = (L - W_LED - 2*marge)/(N - 1)
    return [a0 + np.degrees((marge + W_LED/2 + i*p)/R_C) for i in range(N)], p, L
def led_poly(th): return rotate(box(R_LEDW - D_LED, -W_LED/2, R_LEDW, W_LED/2), th, origin=(0, 0))

# ---------------------------------------------------------------- lecture du modèle
sc = trimesh.load(str(GLB), force="scene")
def groupe(n):
    top = n.split("/")[0]
    if top.startswith("Tableau"): return "tableau"
    if top.startswith("Capot_Facade"): return "capot"
    if top.startswith("MountBase"): return "MountBase"
    if top.startswith("MS-DO"): return "ecran164"
    if top.startswith("Anneau"): return "anneau_r18b"
    if top.startswith(("Vis", "Insert")): return "visserie"
    if top.startswith(("Rotor-", "Stator")): return "Rotor" if top.startswith("Rotor-") else "Stator"
    if top.startswith(("Bague", "RotorSpacer")): return "bague"
    if top.startswith("Nappe"): return "nappe"
    if top.startswith(("CK_", "Capot_Rouge")) or "CK_7" in n: return "inverseur"
    if top.startswith("carte_facade"): return "led" if "SK6812" in n else ("pcb" if "PCB" in n else "carte_compo")
    return "autre"
MESH = {}
for n in sc.graph.nodes_geometry:
    T, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(T); m.vertices *= 1000.0
    lo, hi = m.bounds
    if hi[0] < -46 or lo[0] > 62 or hi[1] < -46 or lo[1] > 46 or hi[2] < -6 or lo[2] > 22: continue
    gr = groupe(n)
    if gr == "autre" and n.startswith(("Tole", "Faisceau", "Plaque")): continue
    MESH[n] = (gr, m)

def polys_from(sec, to2d):
    out = []
    for e in sec.discrete:
        p = to2d(np.asarray(e))
        if len(p) >= 4 and np.allclose(p[0], p[-1]):
            pg = Polygon(p); pg = pg if pg.is_valid else pg.buffer(0)
            if pg.area > 1e-4: out.append(pg)
    if not out: return None
    u = out[0]
    for pg in out[1:]: u = u.symmetric_difference(pg)      # trous par parité
    return u
def coupe_z(z):
    G = {}
    for n, (gr, m) in MESH.items():
        if m.bounds[0][2] > z or m.bounds[1][2] < z: continue
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None: continue
        u = polys_from(sec, lambda a: a[:, :2])
        if u is not None: G.setdefault(gr, []).append(u)
    return {g: unary_union(v) for g, v in G.items()}
def coupe_radiale(th):
    e = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); nrm = np.array([-e[1], e[0], 0])
    G = {}
    for n, (gr, m) in MESH.items():
        if gr == "led" and abs(np.degrees(np.arctan2(m.vertices[:, 1].mean(), m.vertices[:, 0].mean())) - th) > 15: continue
        sec = m.section(plane_origin=[0, 0, 0], plane_normal=nrm)
        if sec is None: continue
        u = polys_from(sec, lambda a: np.c_[a[:, :2] @ e, a[:, 2]])
        if u is not None: G.setdefault(gr, []).append(u)
    return {g: unary_union(v) for g, v in G.items()}
def trous(geom):
    gs = geom.geoms if hasattr(geom, "geoms") else [geom]
    return [Polygon(h) for g in gs if g.geom_type == "Polygon" for h in g.interiors]

# ---------------------------------------------------------------- secteurs libres et jeux
ZS = (9.2, 10.0, 10.5, 11.0, 11.8)
Z = {z: coupe_z(z) for z in ZS}
def obstacles(z, mur):
    S = Z[z]; dur = unary_union([S[g] for g in S if g in ("tableau", "ecran164", "visserie", "inverseur", "nappe", "autre")])
    poche = [h for h in trous(S["capot"]) if h.intersects(Point(40, 0))]
    return unary_union([dur] + ([unary_union(poche).buffer(mur)] if poche else [dur.buffer(mur)]))
def secteurs_libres(r0, r1, mur=1.0, bord=1.0, pas=0.25):
    ang = np.arange(-180, 180.01, pas); ok = np.ones(len(ang), bool); C = Point(*CAPOT_C)
    for z in ZS:
        O = obstacles(z, mur)
        for i, th in enumerate(ang):
            t = np.radians(th); seg = LineString([(r0*np.cos(t), r0*np.sin(t)), (r1*np.cos(t), r1*np.sin(t))])
            if any(Point(p).distance(C) > R_DISQUE - bord for p in seg.coords) or seg.intersects(O): ok[i] = False
    res, i = [], 0
    while i < len(ok):
        if ok[i]:
            j = i
            while j + 1 < len(ok) and ok[j + 1]: j += 1
            res.append((float(ang[i]), float(ang[j]))); i = j + 1
        else: i += 1
    return res
R = {}
R["secteurs_libres_deg"] = {f"mur_ecran_{m}": secteurs_libres(R_G0, R_G1, mur=m) for m in (0.6, 1.0, 1.5)}
fente = unary_union(arcs(R_SLOT0, R_SLOT1)); C = Point(*CAPOT_C)
jeux = {}
for z in ZS:
    S = Z[z]; d = {g: round(fente.distance(S[g]), 2) for g in ("tableau", "ecran164", "visserie", "inverseur", "autre") if g in S}
    poche = [h for h in trous(S["capot"]) if h.intersects(Point(40, 0))]
    if poche: d["poche_ecran_capot"] = round(fente.distance(unary_union(poche)), 2)
    d["bord_disque_facade"] = round(R_DISQUE - max(Point(x, y).distance(C) for g in fente.geoms for x, y in g.exterior.coords), 2)
    d["interference_aire_mm2"] = round(sum(fente.intersection(S[g]).area for g in ("tableau", "ecran164", "visserie", "inverseur", "autre", "Rotor", "MountBase") if g in S), 3)
    jeux[f"z{z}"] = d
R["jeux_mini_de_la_fente_mm"] = jeux
R["pas_des_LED"] = {str(N): dict(pas_mm=round(led_centers(N)[1], 2), ecart_entre_boitiers_mm=round(led_centers(N)[1] - W_LED, 2)) for N in (4, 5, 6, 7)}
R["longueur_arc_LED_mm"] = round(led_centers(5)[2], 1)
R["distance_axe_bord_carbone_a_180deg_mm"] = round(R_DISQUE - CAPOT_C[0], 2)
R["LED_r18b_sous_les_arcs"] = "au plus 2 par arc (LED à 67,6° et 112,6° sur la carte), 4 sur 8"
json.dump(R, open(OUT / "resultats.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))

# ---------------------------------------------------------------- figure A : plan à z = 10,5
def dessine(ax, geom, **kw):
    for pg in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        if pg.geom_type != "Polygon": continue
        v = list(pg.exterior.coords); c = [MPath.MOVETO] + [MPath.LINETO]*(len(v) - 2) + [MPath.CLOSEPOLY]
        for h in pg.interiors:
            hv = list(h.coords); v += hv; c += [MPath.MOVETO] + [MPath.LINETO]*(len(hv) - 2) + [MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(v, c), **kw))
S = Z[10.5]; fig, ax = plt.subplots(figsize=(11, 9.2))
cp = dict(tableau="#4a4a4a", capot="#e8b4b4", ecran164="#8fd18f", visserie="#d9a066", Rotor="#c9a6d6", MountBase="#9db8d6", inverseur="#bdbdbd", autre="#bdbdbd")
for g in ("tableau", "capot", "MountBase", "Rotor", "ecran164", "visserie", "inverseur", "autre"):
    if g in S: dessine(ax, S[g], fc=cp[g], ec="#333", lw=0.4)
if "anneau_r18b" in S: dessine(ax, S["anneau_r18b"], fc="none", ec="#c00", lw=0.8, ls=":")
for p in arcs(R_SLOT0, R_SLOT1): dessine(ax, p, fc="none", ec="k", lw=1.0, ls="--")
for p in arcs(R_PCB0, R_PCB1): dessine(ax, p, fc="#2e8b57", ec="#0b3d20", lw=0.7, alpha=0.9)
for p in arcs(R_G0, R_G1): dessine(ax, p, fc="#ffe14d", ec="#8a6d00", lw=0.7)
ths, pas, L = led_centers(5)
for sg in (1, -1):
    for t in ths:
        dessine(ax, led_poly(sg*t), fc="#f4f4f4", ec="k", lw=0.8)
        c = R_LEDW*np.array([np.cos(np.radians(sg*t)), np.sin(np.radians(sg*t))]); d = c/np.hypot(*c)
        ax.annotate("", xy=c + 0.9*d, xytext=c - 0.1*d, arrowprops=dict(arrowstyle="-|>", color="#c00", lw=0.9))
ax.add_patch(Circle((0, 0), R_BAGUE, fill=False, ec="#222", lw=1.4, ls="-.")); ax.plot(0, 0, "k+", ms=10)
ax.text(-24.5, -22.5, "bague r 27", fontsize=8)
ax.annotate("", xy=(-R_DISQUE + CAPOT_C[0], -8), xytext=(0, -8), arrowprops=dict(arrowstyle="<->", color="#a00", lw=1.2))
ax.text(-21.5, -6.6, "22,5 mm jusqu'au\nbord du carbone", fontsize=8, color="#a00")
for sg in (1, -1):
    for a in (TH_A, TH_B):
        t = np.radians(sg*a); ax.plot([0, 33*np.cos(t)], [0, 33*np.sin(t)], color="#555", lw=0.5, ls=":")
ax.text(31.5, 19, "34°", fontsize=8); ax.text(-13, 33.2, "110,5°", fontsize=8)
ax.text(40, 0, "écran 1,64\"\n(dalle z 9,1 à 12)", fontsize=9, ha="center", va="center"); ax.text(-38, 20, "carbone\n(tableau z 9 à 12)", fontsize=9, color="#fff", ha="center")
ax.set_xlim(-45, 62); ax.set_ylim(-43, 43); ax.set_aspect("equal"); ax.set_xlabel("x (mm), axe du bouton à l'origine"); ax.set_ylabel("y (mm)")
ax.set_title("Carte LED dédiée : coupe à z = 10,5 mm, deux arcs de 76,5° (5 SK6812 latérales par arc)", fontsize=11)
ax.legend(handles=[Line2D([0], [0], color="#2e8b57", lw=8, label="circuit imprimé (arc), r 23,0 à 27,2"),
                   Line2D([0], [0], color="#f4f4f4", lw=8, mec="k", label="LED, fenêtre à r 27,2, vers l'extérieur"),
                   Line2D([0], [0], color="#ffe14d", lw=8, label="guide opale, r 27,3 à 28,8, affleure à z 12"),
                   Line2D([0], [0], color="k", lw=1, ls="--", label="fente dans la plaque du capot, r 22,8 à 28,9"),
                   Line2D([0], [0], color="#c00", lw=1, ls=":", label="ancien guide r18b (z 10,5)")], loc="lower left", fontsize=8)
plt.tight_layout(); plt.savefig(OUT / "etude_led_plan_z10p5.png", dpi=110); plt.close()

# ---------------------------------------------------------------- figure B : coupe radiale à 68°
TH = 68.0; G = coupe_radiale(TH); clip = box(10, -1.5, 45, 24)
cc = dict(capot="#e8b4b4", pcb="#2e8b57", led="#f4f4f4", MountBase="#9db8d6", anneau_r18b="#ffe14d", Rotor="#c9a6d6", Stator="#c9a6d6", bague="#cfcfcf", tableau="#4a4a4a")
fig, axs = plt.subplots(1, 2, figsize=(17, 8.2), sharey=True)
ax = axs[0]
for g in ("tableau", "capot", "MountBase", "Rotor", "Stator", "pcb", "bague", "led", "anneau_r18b"):
    if g in G: dessine(ax, G[g].intersection(clip), fc=cc[g], ec="#222", lw=0.5)
ax.set_title("Actuel (r18b) : LED sur la carte façade, guide en L, chemin optique d'environ 18 mm", fontsize=11)
ax = axs[1]
fente_r = box(R_SLOT0, Z0, R_SLOT1, Z1 + 0.5); rebouche = box(27.2, 3.4, 28.9, Z0)
capot2 = G["capot"].union(rebouche).difference(fente_r)
for g, geom in (("tableau", G["tableau"]), ("capot", capot2), ("MountBase", G["MountBase"]), ("Rotor", G["Rotor"]), ("pcb", G["pcb"]), ("bague", G["bague"])):
    dessine(ax, geom.intersection(clip), fc=cc[g], ec="#222", lw=0.5)
dessine(ax, box(R_PCB0, Z0, R_PCB1, Z0 + 1.0), fc="#2e8b57", ec="#0b3d20", lw=0.8)
dessine(ax, box(R_LEDW - D_LED, Z0 + 1.0, R_LEDW, Z0 + 1.0 + H_LED), fc="#f4f4f4", ec="k", lw=0.9)
dessine(ax, box(R_G0, Z0, R_G1, Z1), fc="#ffe14d", ec="#8a6d00", lw=0.9)
dessine(ax, box(R_PCB0 + 0.8, Z0 + 1.0, R_PCB0 + 1.6, Z0 + 1.5), fc="#555", ec="k", lw=0.5)
dessine(ax, rebouche, fc="none", ec="#a33", lw=0.8, hatch="///")
ax.annotate("circuit 1,0 mm", xy=(24.5, 9.5), xytext=(18.2, 6.6), fontsize=8, arrowprops=dict(arrowstyle="-", color="k", lw=0.6))
ax.annotate("LED 2,0 x 1,6 mm\nfenêtre vers l'extérieur", xy=(26.4, 11.0), xytext=(17.0, 13.2), fontsize=8, arrowprops=dict(arrowstyle="-", color="k", lw=0.6))
ax.annotate("guide opale\n1,5 x 3,0 mm", xy=(28.0, 10.5), xytext=(30.0, 14.0), fontsize=8, arrowprops=dict(arrowstyle="-", color="k", lw=0.6))
ax.annotate("ancienne fente rebouchée", xy=(28.0, 6.0), xytext=(30.5, 4.0), fontsize=8, arrowprops=dict(arrowstyle="-", color="#a33", lw=0.6), color="#a33")
ax.set_title("Proposé : carte LED dans la plaque avant du capot (z 9 à 12), guide plat de 3 mm", fontsize=11)
for ax in axs:
    ax.axhline(12, color="#06c", lw=0.8, ls="--"); ax.text(12.3, 12.15, "face, z = 12", color="#06c", fontsize=8)
    ax.axhline(9, color="#06c", lw=0.8, ls=":"); ax.text(12.3, 9.15, "z = 9 : dessous du tableau et de la plaque", color="#06c", fontsize=8)
    ax.axvline(27.0, color="#222", lw=0.8, ls="-."); ax.text(27.15, 18.0, "bague r 27", fontsize=8, rotation=90)
    ax.set_xlim(12, 40); ax.set_ylim(-1.5, 22); ax.set_aspect("equal"); ax.set_xlabel("r (mm) depuis l'axe du bouton, plan radial à 68°")
axs[0].set_ylabel("z (mm)")
plt.tight_layout(); plt.savefig(OUT / "etude_led_coupe_radiale.png", dpi=105); plt.close()
print("figures écrites dans", OUT)
