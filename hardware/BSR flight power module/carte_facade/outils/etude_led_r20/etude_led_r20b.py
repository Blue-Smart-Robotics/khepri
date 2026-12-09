"""r20b (étude, rien n'est modifié dans les cartes, le capot, la bague ni le spacer) :
anneau LED immobile AU-DESSUS de la face, autour du rotor, éclairant vers l'extérieur à travers une bande transparente
posée juste sous le bouton (le bouton s'arrête un peu plus haut).

Lit l'export 3D de l'instrument (hardware/models 3d/instrument/r16/instrument_KHEPRI_r16.glb, assemblage r19, axe du bouton à
l'origine, z 0 = dessus de la carte façade, face du tableau = z 12), relève ce qu'il y a autour du rotor au-dessus de la face,
dimensionne la carte LED annulaire (gorge de 1 mm dans la plaque du capot), la bande et la remontée de la bague, vérifie les jeux,
dessine le plan et trois coupes radiales.
Sorties : doc/etude_led_r20/etude_led_b_plan.png, etude_led_b_coupes.png, resultats_b.json.
Dépendances : numpy, trimesh, shapely, matplotlib.      Lancement : python etude_led_r20b.py"""
import json, warnings
from pathlib import Path
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Circle, Rectangle
from matplotlib.lines import Line2D
from shapely.geometry import Polygon, Point, box
from shapely.affinity import rotate
from shapely.ops import unary_union
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
GLB = HERE.parents[3] / "models 3d" / "instrument" / "r16" / "instrument_KHEPRI_r16.glb"
OUT = HERE.parents[1] / "doc" / "etude_led_r20"; OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- module proposé (mm)
FACE = 12.0                      # dessus du carbone et de la plaque du capot
GORGE = (17.2, 21.6, 1.0)        # gorge dans la plaque du capot : r intérieur, r extérieur, profondeur
PCB = (17.4, 21.4, 1.0)          # circuit imprimé annulaire, affleure la face
N_LED = 16
LED_FACE = 21.2                  # rayon de la face émettrice
LED_D, LED_W, LED_H = 1.6, 4.0, 2.0   # profondeur radiale, longueur tangentielle, hauteur (modèle SolidWorks de la carte)
R_CAP = 18.6                     # condensateurs 0402 de 100 nF, un par LED
BANDE = dict(r0=21.6, r1=27.5, z0=12.2, z1=14.2, pied_r1=22.2, pied_z0=FACE)   # bande transparente fixe (pied collé sur la plaque)
Z_BAGUE_NEUF = 14.5              # bas de la bague et du spacer (bras + manchon) après remontée
Z_BAGUE_ACTUEL = 12.4
TH_TROU, R_TROU, D_TROU = 67.5, 18.6, 2.0   # passage des fils : entre deux LED
ACTIF_X0 = 27.75                 # début de la zone active de la dalle 1,64" (demi-largeur y = 17,78)
LED_TH = [11.25 + 360.0/N_LED*i for i in range(N_LED)]

# ---------------------------------------------------------------- lecture du modèle
sc = trimesh.load(str(GLB), force="scene")
def groupe(n):
    t = n.split("/")[0]
    for k, g in (("Tableau", "tableau"), ("Capot_Facade", "capot"), ("MountBase", "MountBase"), ("Rotor-", "Rotor"), ("Stator", "Stator"),
                 ("RotorSpacer", "spacer"), ("Bague", "bague"), ("MS-DO", "ecran164"), ("Support_Ecran", "support"), ("Entretoise", "support"),
                 ("Dalle", "support"), ("PCB_ecran", "support"), ("Anneau", "anneau_r18b"), ("Vis_M2", "support"), ("Vis_M4", "visM4"),
                 ("Capot_Rouge", "inverseur"), ("Nappe", "nappe")):
        if t.startswith(k): return g
    if t.startswith("carte_facade"): return "pcb" if "PCB" in n and "SK6812" not in n else "carte"
    return "autre"
MESH = {}
for n in sc.graph.nodes_geometry:
    T, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(T); m.vertices *= 1000.0
    lo, hi = m.bounds
    if hi[0] < -46 or lo[0] > 62 or hi[1] < -46 or lo[1] > 46 or hi[2] < -3 or lo[2] > 24: continue
    gr = groupe(n)
    if gr in ("autre", "nappe") and n.startswith(("Tole", "Faisceau", "Plaque")): continue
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
        if m.bounds[0][2] > z or m.bounds[1][2] < z or gr in ("carte", "pcb"): continue
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None: continue
        u = polys_from(sec, lambda a: a[:, :2])
        if u is not None: G.setdefault(gr, []).append(u)
    return {g: unary_union(v) for g, v in G.items()}
def coupe_radiale(th):
    e = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); nrm = np.array([-e[1], e[0], 0]); G = {}
    for n, (gr, m) in MESH.items():
        if gr == "carte" and "SK6812" not in n: continue
        if gr == "carte": continue                    # les LED actuelles disparaissent de la carte façade
        sec = m.section(plane_origin=[0, 0, 0], plane_normal=nrm)
        if sec is None: continue
        u = polys_from(sec, lambda a: np.c_[a[:, :2] @ e, a[:, 2]])
        if u is not None: G.setdefault(gr, []).append(u)
    return {g: unary_union(v) for g, v in G.items()}
def dessine(ax, geom, **kw):
    for pg in (geom.geoms if hasattr(geom, "geoms") else [geom]):
        if pg.geom_type != "Polygon" or pg.is_empty: continue
        v = list(pg.exterior.coords); c = [MPath.MOVETO] + [MPath.LINETO]*(len(v) - 2) + [MPath.CLOSEPOLY]
        for h in pg.interiors:
            hv = list(h.coords); v += hv; c += [MPath.MOVETO] + [MPath.LINETO]*(len(hv) - 2) + [MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(v, c), **kw))
def anneau(r0, r1): return Point(0, 0).buffer(r1, 128).difference(Point(0, 0).buffer(r0, 128))
def led_poly(th): return rotate(box(LED_FACE - LED_D, -LED_W/2, LED_FACE, LED_W/2), th, origin=(0, 0))

# ---------------------------------------------------------------- relevé au-dessus de la face
R = {"parametres": dict(gorge_r0_r1_prof=GORGE, pcb_r0_r1_ep=PCB, nb_led=N_LED, led_face_r=LED_FACE, bande=BANDE,
                        bas_bague_et_spacer_neuf=Z_BAGUE_NEUF, bas_bague_et_spacer_actuel=Z_BAGUE_ACTUEL)}
Z = {z: coupe_z(z) for z in (11.5, 11.9, 13.0, 16.0, 20.0)}
def rayons(P, rmax=40):
    P = P.intersection(Point(0, 0).buffer(rmax)); pts = []
    for g in (P.geoms if hasattr(P, "geoms") else [P]):
        if g.geom_type == "Polygon": pts += list(g.exterior.coords) + [q for h in g.interiors for q in h.coords]
    r = np.hypot(*np.array(pts).T); return [round(float(r.min()), 2), round(float(r.max()), 2)]
rel = {}
for z in (13.0, 16.0, 20.0):
    rel[f"z{z}"] = {g: rayons(P) for g, P in Z[z].items() if g in ("Rotor", "spacer", "bague", "support", "visM4", "inverseur") and not P.is_empty and not P.intersection(Point(0, 0).buffer(40)).is_empty}
R["releve_au_dessus_de_la_face_rayons_mini_maxi_mm"] = rel
sp = Z[16.0]["spacer"]; bras = sp.intersection(anneau(17.7, 23))
R["spacer"] = dict(manchon_r="16,1 à 17,6", bras_nb=len(bras.geoms) if hasattr(bras, "geoms") else 1, bras_largeur_mm=1.5, z="12,4 à 20,25 (manchon et bras sur toute la hauteur)")
R["bague_peau_r_int_ext"] = "22,5 à 27,0 de z 12,4 à 22 ; pattes de fixation des bras jusqu'à r 20,9"

# ---------------------------------------------------------------- jeux
d = {}
poche = Z[11.5]["capot"].distance(Point(0, 0)); d["paroi_entre_poche_du_rotor_et_gorge_mm"] = round(GORGE[0] - poche, 2)
carb = Z[11.5]["tableau"]
d["rayon_poche_rotor_capot_mm"] = round(poche, 2)
d["gorge_au_bord_du_carbone_mm"] = round(carb.distance(Point(0, 0).buffer(GORGE[1], 128)), 2)
d["pied_de_bande_au_bord_du_carbone_mm"] = round(carb.distance(Point(0, 0).buffer(BANDE["pied_r1"], 128)), 2)
d["distance_axe_bord_carbone_a_180deg_mm"] = round(float(carb.distance(Point(0, 0))), 2)
d["epaisseur_de_plaque_sous_la_gorge_mm"] = round((FACE - GORGE[2]) - 9.0, 2)   # plaque z 9 à 11 sous la gorge
vis = Z[13.0].get("visM4"); d["bande_aux_tetes_de_vis_M4_mm"] = round(vis.distance(Point(0, 0).buffer(BANDE["r1"], 128)), 2) if vis is not None else None
statique_haut = [g for g in Z[13.0] if g not in ("Rotor", "spacer", "bague", "MountBase")]
d["autres_objets_fixes_au_dessus_de_la_face_dans_r_30"] = {g: round(Z[13.0][g].distance(Point(0, 0)), 1) for g in statique_haut}
d["bande_a_la_zone_active_ecran_mm"] = round(ACTIF_X0 - BANDE["r1"], 2)
ec = Z[11.9]["ecran164"]; d["bande_au_dessus_du_bord_de_l_ecran_aire_mm2"] = round(Point(0, 0).buffer(BANDE["r1"], 128).intersection(ec).area, 1)
d["bande_au_dessus_du_bord_de_l_ecran_x_mini_mm"] = round(float(ec.bounds[0]), 2)
d["jeu_bande_sur_face_mm"] = round(BANDE["z0"] - FACE, 2)
d["jeu_dessus_LED_sous_bras_et_bague_mm"] = round(Z_BAGUE_NEUF - (FACE + LED_H), 2)
d["jeu_dessus_bande_sous_bague_mm"] = round(Z_BAGUE_NEUF - BANDE["z1"], 2)
d["remontee_de_la_bague_et_du_spacer_mm"] = round(Z_BAGUE_NEUF - Z_BAGUE_ACTUEL, 2)
d["hauteur_de_prise_manchon_sur_rotor_mm"] = dict(actuelle=round(18.7 - Z_BAGUE_ACTUEL, 1), apres=round(18.7 - Z_BAGUE_NEUF, 1))
d["chemin_optique_face_LED_a_paroi_exterieure_mm"] = round(BANDE["r1"] - LED_FACE, 1)
d["coins_LED_rayon_mm"] = round(float(np.hypot(LED_FACE, LED_W/2)), 2)
d["coins_LED_au_bord_du_PCB_et_a_la_bande_mm"] = (round(PCB[1] - np.hypot(LED_FACE, LED_W/2), 2), round(BANDE["r0"] - np.hypot(LED_FACE, LED_W/2), 2))
d["liseré_visible_de_dessus_largeur_mm"] = round(BANDE["r1"] - 27.0, 2)
# ce qui est sous la plaque au droit du passage des fils
pt = Point(R_TROU*np.cos(np.radians(TH_TROU)), R_TROU*np.sin(np.radians(TH_TROU))).buffer(D_TROU/2 + 0.3)
sous = {}
for z in (6.0, 7.5, 8.9):
    S = coupe_z(z)
    sous[f"z{z}"] = {g: round(P.intersection(pt).area, 2) for g, P in S.items() if P.intersects(pt) and g != "capot"} or "libre"
d["sous_le_trou_des_fils_(aire_occupee_mm2)"] = sous
R["jeux_et_verifications"] = d
# pas des LED
tab = {}
for N in (12, 16, 20, 24):
    rc = LED_FACE - LED_D/2; p = 2*np.pi*rc/N
    tab[str(N)] = dict(pas_mm=round(p, 2), ecart_entre_boitiers_mm=round(p - LED_W, 2), pas_angulaire_deg=round(360/N, 1),
                       courant_blanc_12mA_A=round(N*0.036, 2), courant_blanc_20mA_A=round(N*0.060, 2))
R["nombre_de_LED"] = tab
json.dump(R, open(OUT / "resultats_b.json", "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(R, indent=1, ensure_ascii=False, default=str))

# ---------------------------------------------------------------- figure 1 : plan
fig, ax = plt.subplots(figsize=(12.5, 10))
cp = dict(tableau="#4a4a4a", capot="#e8b4b4", ecran164="#8fd18f", Rotor="#c9a6d6", MountBase="#9db8d6", inverseur="#bdbdbd", visM4="#d9a066")
S = Z[11.5]
for g in ("tableau", "capot", "MountBase", "Rotor", "ecran164"):
    if g in S: dessine(ax, S[g], fc=cp[g], ec="#333", lw=0.4)
dessine(ax, Z[13.0]["visM4"], fc=cp["visM4"], ec="#333", lw=0.5)
dessine(ax, anneau(GORGE[0], GORGE[1]), fc="none", ec="k", lw=0.9, ls="--")
dessine(ax, anneau(PCB[0], PCB[1]), fc="#2e8b57", ec="#0b3d20", lw=0.7, alpha=0.95)
dessine(ax, anneau(BANDE["r0"], BANDE["r1"]), fc="#ffe14d", ec="#8a6d00", lw=1.0, alpha=0.9)
dessine(ax, Z[20.0]["bague"], fc="#999", ec="#222", lw=0.8, alpha=0.30)
dessine(ax, Z[16.0]["spacer"], fc="#f0d070", ec="#8a6d00", lw=0.6, alpha=0.65)
for th in LED_TH:
    dessine(ax, led_poly(th), fc="#fafafa", ec="k", lw=0.7)
    c = LED_FACE*np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); u = c/np.hypot(*c)
    ax.annotate("", xy=c + 1.4*u + 0.0, xytext=c + 0.1*u, arrowprops=dict(arrowstyle="-|>", color="#c00", lw=0.8))
    cc = R_CAP*np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); ax.plot(*cc, "s", color="#333", ms=2.5)
ax.add_patch(Circle((R_TROU*np.cos(np.radians(TH_TROU)), R_TROU*np.sin(np.radians(TH_TROU))), D_TROU/2, fc="w", ec="#c00", lw=1.0))
ax.add_patch(Rectangle((ACTIF_X0, -17.78), 21.84, 35.56, fill=False, ec="k", lw=0.8, ls=":"))
ax.text(40, 0, "zone active\nde la dalle", ha="center", va="center", fontsize=9)
ax.plot(-12.3, 30.0, "D", color="#06c", ms=6); ax.text(-12.3, 27.3, "VEML7700", fontsize=8, color="#06c", ha="center", bbox=dict(fc="w", ec="none", alpha=0.7, pad=0.8))
ax.add_patch(Circle((0, 0), 27.0, fill=False, ec="#222", lw=1.3, ls="-.")); ax.plot(0, 0, "k+", ms=10)
ax.annotate(f"bord du carbone à {d['distance_axe_bord_carbone_a_180deg_mm']} mm\nde l'axe (à 180°)", xy=(-d["distance_axe_bord_carbone_a_180deg_mm"], 0), xytext=(-41.5, -12), fontsize=8.5, color="#fff", ha="left",
            arrowprops=dict(arrowstyle="->", color="#fff", lw=1.0))
ax.text(-38.5, 20, "carbone\n(tableau z 9 à 12)", fontsize=9, color="#fff", ha="center")
ax.text(18.3, -24, "5 bras du spacer\n(tournants, z ≥ 14,5)", fontsize=8, color="#7a5c00")
ax.set_xlim(-43, 62); ax.set_ylim(-37, 37); ax.set_aspect("equal"); ax.set_xlabel("x (mm), axe du bouton à l'origine"); ax.set_ylabel("y (mm)")
ax.set_title("Anneau LED autour du rotor : 16 SK6812 latérales, bande transparente fixe r 21,6 à 27,5 (vue de dessus)", fontsize=11)
ax.legend(handles=[Line2D([0], [0], color="#2e8b57", lw=8, label="circuit imprimé annulaire r 17,4 à 21,4 (dans une gorge de 1 mm de la plaque)"),
                   Line2D([0], [0], color="#fafafa", lw=8, mec="k", label="16 LED, face émettrice à r 21,2, pas de 22,5°"),
                   Line2D([0], [0], color="#ffe14d", lw=8, label="bande transparente fixe, r 21,6 à 27,5, z 12,2 à 14,2"),
                   Line2D([0], [0], color="#999", lw=8, alpha=0.5, label="bague (r 22,5 à 27,0), remontée à z 14,5"),
                   Line2D([0], [0], color="#f0d070", lw=8, label="manchon et bras du spacer (tournants)"),
                   Line2D([0], [0], marker="o", color="w", mec="#c00", ms=8, label="passage des fils, Ø 2, entre deux LED")], loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2, fontsize=8.5)
plt.tight_layout(); plt.savefig(OUT / "etude_led_b_plan.png", dpi=110, bbox_inches="tight"); plt.close()

# ---------------------------------------------------------------- figure 2 : coupes radiales
cc = dict(capot="#e8b4b4", pcb="#cfe8d5", MountBase="#9db8d6", Rotor="#c9a6d6", Stator="#a07cc0", spacer="#f0d070", bague="#cfcfcf",
          tableau="#4a4a4a", ecran164="#8fd18f", support="#e0f0e0")
clip = box(10, -2.0, 36, 25)
fig, axs = plt.subplots(1, 3, figsize=(22, 8.4), sharey=True)
for ax, (th, titre) in zip(axs, ((36.0, "36° : entre deux bras (manchon seul)"), (0.0, "0° : un bras du spacer, écran à droite"), (180.0, f"180° : bord du carbone à {d['distance_axe_bord_carbone_a_180deg_mm']} mm"))):
    G = coupe_radiale(th)
    gorge = box(GORGE[0], FACE - GORGE[2], GORGE[1], FACE)
    capot2 = G["capot"].difference(gorge) if "capot" in G else None
    haut = box(0, Z_BAGUE_NEUF, 60, 60)
    for g in ("tableau", "ecran164", "MountBase", "Rotor", "Stator"):
        if g in G: dessine(ax, G[g].intersection(clip), fc=cc[g], ec="#222", lw=0.5)
    if capot2 is not None: dessine(ax, capot2.intersection(clip), fc=cc["capot"], ec="#222", lw=0.5)
    for g in ("spacer", "bague"):
        if g in G:
            dessine(ax, G[g].intersection(clip).intersection(haut), fc=cc[g], ec="#222", lw=0.5)
            dessine(ax, G[g].intersection(clip).difference(haut), fc="none", ec="#c00", lw=0.8, ls="--", hatch="////")
    dessine(ax, box(PCB[0], FACE - PCB[2], PCB[1], FACE), fc="#2e8b57", ec="#0b3d20", lw=0.8)
    dessine(ax, box(R_CAP - 0.5, FACE, R_CAP + 0.5, FACE + 0.5), fc="#555", ec="k", lw=0.5)
    dessine(ax, box(LED_FACE - LED_D, FACE, LED_FACE, FACE + LED_H), fc="#fafafa", ec="k", lw=0.9)
    prof = Polygon([(BANDE["r0"], BANDE["pied_z0"]), (BANDE["pied_r1"], BANDE["pied_z0"]), (BANDE["pied_r1"], BANDE["z0"]), (BANDE["r1"], BANDE["z0"]),
                    (BANDE["r1"], BANDE["z1"]), (BANDE["r0"], BANDE["z1"])])
    dessine(ax, prof, fc="#ffe14d", ec="#8a6d00", lw=0.9, alpha=0.95)
    for x0, x1 in ((LED_FACE, BANDE["r0"]),): pass
    ax.annotate("", xy=(BANDE["r1"] - 0.2, 13.1), xytext=(LED_FACE + 0.1, 13.1), arrowprops=dict(arrowstyle="-|>", color="#c00", lw=1.0))
    ax.axhline(FACE, color="#06c", lw=0.8, ls="--"); ax.text(11.2, FACE - 0.9, "face, z = 12", color="#06c", fontsize=8)
    ax.axhline(Z_BAGUE_NEUF, color="#c00", lw=0.6, ls=":"); ax.text(11.2, Z_BAGUE_NEUF + 0.25, "bas de la bague et du spacer : z 14,5 (avant 12,4)", color="#c00", fontsize=8, bbox=dict(fc="w", ec="none", alpha=0.75, pad=0.6))
    ax.axvline(27.0, color="#222", lw=0.7, ls="-."); ax.text(27.12, 17.0, "bague r 27", fontsize=8, rotation=90)
    if th == 0.0: ax.axvline(ACTIF_X0, color="k", lw=0.7, ls=":"); ax.text(ACTIF_X0 + 0.15, 1.0, "début de la zone active\nde la dalle, r 27,75", fontsize=7.5, rotation=90, va="bottom")
    ax.set_title(titre, fontsize=11); ax.set_xlim(11, 33); ax.set_ylim(-0.5, 23.5); ax.set_aspect("equal")
    ax.set_xlabel(f"r (mm) depuis l'axe du bouton, plan radial à {th:.0f}°")
axs[0].set_ylabel("z (mm)")
axs[0].annotate("gorge 1,0 mm\ndans la plaque", xy=(19.0, 11.5), xytext=(17.5, 6.2), fontsize=8, arrowprops=dict(arrowstyle="-", color="k", lw=0.6))
axs[0].annotate("LED 2,0 x 1,6 mm\nface à r 21,2", xy=(20.4, 13.0), xytext=(18.0, 17.0), fontsize=8, arrowprops=dict(arrowstyle="-", color="k", lw=0.6))
axs[0].annotate("bande transparente\n5,9 x 2,0 mm", xy=(25.0, 13.2), xytext=(27.4, 14.9), fontsize=8, arrowprops=dict(arrowstyle="-", color="k", lw=0.6))
axs[1].annotate("matière retirée au bas des bras,\nde la bague et du manchon", xy=(20.0, 13.2), xytext=(11.5, 22.2), fontsize=8, color="#c00", arrowprops=dict(arrowstyle="-", color="#c00", lw=0.6))
fig.suptitle("Anneau LED autour du rotor, au-dessus de la face : 3 plans radiaux (les LED actuelles de la carte façade sont retirées)", fontsize=12)
plt.tight_layout(); plt.savefig(OUT / "etude_led_b_coupes.png", dpi=100); plt.close()
print("figures écrites dans", OUT)
