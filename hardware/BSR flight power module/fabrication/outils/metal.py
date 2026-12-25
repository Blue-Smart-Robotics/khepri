# -*- coding: utf-8 -*-
"""metal.py <sortie> : tolerie et usinage. DXF des developpes et pieces plates, STEP, plans PDF."""
import sys, os, math, json; sys.path[:0] = ["/home/claude/work/fab/outils", "/home/claude/work/scene"]
from vue2d import *; from trous import percages; from deplie import deplie
import ezdxf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs; from OCP.TopoDS import TopoDS_Shape; from OCP.BRepTools import BRepTools; from OCP.BRep import BRep_Builder
OUT = sys.argv[1]; T_, U_ = OUT+"/tolerie_et_cuivre", OUT+"/usinage"; [os.makedirs(d, exist_ok=True) for d in (T_, U_)]
REV = "KHEPRI, instrument de vol — r26 — 25 décembre 2026"
def step(s, f): w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); w.Write(f)
def dxf(f, ext, inter, cercles, fraises=(), plis=(), note=""):
    d = ezdxf.new("R2010"); d.units = 4; m = d.modelspace()
    for n, c, lt in (("DECOUPE", 7, "CONTINUOUS"), ("FRAISURE", 1, "CONTINUOUS"), ("PLIAGE", 3, "CONTINUOUS"), ("NOTES", 8, "CONTINUOUS")): d.layers.add(n, color=c, linetype=lt)
    for p in [ext]+list(inter): m.add_lwpolyline([(round(x, 4), round(y, 4)) for x, y in list(p)[:-1]], close=True, dxfattribs={"layer": "DECOUPE"})
    for c, r in cercles: m.add_circle((round(float(c[0]), 4), round(float(c[1]), 4)), round(float(r), 4), dxfattribs={"layer": "DECOUPE"})
    for c, r in fraises: m.add_circle((round(float(c[0]), 4), round(float(c[1]), 4)), round(float(r), 4), dxfattribs={"layer": "FRAISURE"})
    for a, b in plis: m.add_line([float(v) for v in a], [float(v) for v in b], dxfattribs={"layer": "PLIAGE"})
    if note: x0 = min(x for x, y in ext); y0 = min(y for x, y in ext); m.add_text(note, height=2.5, dxfattribs={"layer": "NOTES"}).set_placement((x0, y0-8))
    d.saveas(f)
def page(titre, sous, w=16.5, h=11.7):
    fig = plt.figure(figsize=(w, h)); fig.text(.03, .965, titre, fontsize=17, weight="bold", va="top"); fig.text(.03, .930, sous, fontsize=10, va="top", color="#444"); fig.text(.97, .02, REV, fontsize=8, ha="right", color="#666"); return fig
def cote(a, p, q, d, txt=None, fs=8):
    """cote lineaire horizontale ou verticale, decalee de d"""
    p, q = np.array(p, float), np.array(q, float); hor = abs(q[0]-p[0]) >= abs(q[1]-p[1])
    P, Q = (np.array([p[0], d]), np.array([q[0], d])) if hor else (np.array([d, p[1]]), np.array([d, q[1]])); a.plot(*np.array([p, P]).T, color="#1f5fbf", lw=.4); a.plot(*np.array([q, Q]).T, color="#1f5fbf", lw=.4); a.annotate("", P, Q, arrowprops=dict(arrowstyle="<->", color="#1f5fbf", lw=.7, shrinkA=0, shrinkB=0))
    v = abs(q[0]-p[0]) if hor else abs(q[1]-p[1]); M = (P+Q)/2; a.text(M[0], M[1], txt or f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ","), fontsize=fs, color="#1f5fbf", ha="center", va="center", rotation=0 if hor else 90, bbox=dict(fc="white", ec="none", pad=.6))
TAB = (-32.208, 23.720)      # intersection des deux cercles de la decoupe du tableau
def tableau(fig, x, y, L, cols, dy=.0185, fs=8.2, titre=None):
    if titre: fig.text(x, y, titre, fontsize=10, weight="bold", va="top"); y -= .024
    for i, r in enumerate(L):
        for c, t in zip(cols, r): fig.text(x+c, y-i*dy, str(t), fontsize=fs, va="top", weight="bold" if i == 0 else "normal", family="DejaVu Sans")
    return y-len(L)*dy
f2 = lambda v: f"{v:.2f}".replace(".", ",")
def notes(fig, x, y, L, fs=8.8, dy=.0195):
    for i, t in enumerate(L): fig.text(x, y-i*dy, t, fontsize=fs, va="top")
# ---------------------------------------------------------------- toles et barrettes pliees
RESUME = {}
def piece_pliee(nom, graine, t, mat, titre, extra):
    s, _ = lire(nom); D = deplie(s, graine, t, verbeux=False); C = D["contour"]; C = max(C.geoms, key=lambda g: g.area) if hasattr(C, "geoms") else C
    x0, y0, x1, y1 = C.bounds; dec = np.array([x0, y0]); ext = [(x-x0, y-y0) for x, y in C.simplify(.004).exterior.coords]; W, H = x1-x0, y1-y0
    cer = [(h[1]-dec, h[2]) for h in D["trous"] if h[0] == "cercle"]; inter = [np.vstack([h[1], h[1][:1]])-dec for h in D["trous"] if h[0] != "cercle"]; fr = [(c-dec, r1) for c, r0, r1 in D["fraisures"]]; pl = [(p["a"]-dec, p["b"]-dec) for p in D["plis"]]
    # le trou traversant d'une fraisure est le petit cercle
    trav = []; 
    for c, r in cer:
        q = [(r0, r1) for cc, r0, r1 in [(c2-dec, a, b) for c2, a, b in D["fraisures"]] if np.linalg.norm(cc-c) < .03]
        trav.append((c, q[0][0] if q else r))
    if W < H and nom.startswith("Tole"): pass
    dxf(f"{T_}/{nom}_developpe.dxf", ext, inter, trav, fr, pl, f"{nom}  ep. {t:g} mm  {mat}  K={D['K']}  plis: voir plan PDF"); step(s, f"{T_}/{nom}.step")
    fig = page(titre, f"{mat}, épaisseur {f2(t).rstrip('0').rstrip(',')} mm — développé {f2(W)} × {f2(H)} mm (fibre neutre K = {f2(D['K'])}) — quantité 1 par instrument"); a = fig.add_axes([.04, .07, .56, .83]); a.plot(*np.array(ext).T, "k", lw=1.1)
    for p in inter: a.plot(*np.array(p).T, "k", lw=1.0)
    for c, r in trav: a.add_patch(plt.Circle(c, r, fill=False, ec="k", lw=.9))
    for c, r in fr: a.add_patch(plt.Circle(c, r, fill=False, ec="r", lw=.7))
    rows = [("Pli", "angle", "R int.", "longueur", "sens")]
    for i, p in enumerate(sorted(D["plis"], key=lambda p: (round((p["a"]+p["b"])[1], 0), (p["a"]+p["b"])[0]))):
        A, B = p["a"]-dec, p["b"]-dec; a.plot(*np.array([A, B]).T, color="#1a8f3c", ls=(0, (8, 3, 1.5, 3)), lw=.9); M = (A+B)/2; a.text(*M, f"P{i+1}", fontsize=8, color="#1a8f3c", ha="center", va="center", bbox=dict(fc="white", ec="#1a8f3c", lw=.5, pad=1)); rows.append((f"P{i+1}", f"{p['angle']:.0f}°", f2(p["Ri"]), f2(np.linalg.norm(B-A)), "vers l'observateur" if p["sens"] == "haut" else "à l'opposé"))
    from shapely.geometry import LineString
    lim = 3.0 if t < 2 else 2*t+2.0; pres = lambda c, r: min(LineString([p["a"]-dec, p["b"]-dec]).distance(Point(c)) for p in D["plis"])-r < lim
    th = [("Trou", "X", "Y", "Ø", "reprise")]; k = 0; np_ = 0
    for c, r in sorted(trav, key=lambda q: (round(q[0][1], 0), q[0][0])):
        k += 1; F = [R for cc, R in fr if np.linalg.norm(cc-c) < .03]; a.text(c[0]+r+.8, c[1]+r+.8, str(k), fontsize=6.5, color="#b02020"); q = pres(c, F[0] if F else r); np_ += q; tr_ = abs(r-1.65) < .02 and t > 2; th.append((f"{k}{' *' if q else ''}", f2(c[0]), f2(c[1]), f2(2*r), "tarauder M4" if tr_ else f"Ø{f2(2*F[0])} à 90°" if F else "—"))
    m = .035*max(W, H); cote(a, (0, 0), (W, 0), -1.6*m); cote(a, (0, 0), (0, H), -1.6*m); a.plot(0, 0, "o", color="#b02020", ms=4); a.text(.5*m, .4*m, "origine", fontsize=7, color="#b02020"); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-3*m, W+m); a.set_ylim(-3*m, H+m)
    y = tableau(fig, .63, .90, rows, (0, .035, .075, .12, .175), titre="Pliage (face vue : face extérieure)" if nom.startswith("Tole") else "Pliage"); n = len(th); y = tableau(fig, .63, y-.012, th, (0, .04, .095, .15, .195), dy=min(.0185, (y-.11-.0195*(len(extra)+1))/max(n, 1)), fs=8.2 if n < 26 else 6.6, titre="Perçages (depuis l'origine, mm)")
    if np_: extra = [f"* {np_} trous à moins de {f2(lim).rstrip('0').rstrip(',')} mm d'un pli : percer (et fraiser) après pliage, ou contrôler leur forme."]+list(extra)
    notes(fig, .63, max(.055+.0195*len(extra), y-.012), extra); RESUME[nom] = (round(W, 2), round(H, 2), len(D["plis"]), len(trav)); return fig
def hx(n): return n
P_T = ["Matière : aluminium 5754-H111, 1 mm. Rayon intérieur 1 mm, plis à 45° (V de 6 mm).", "Cotes intérieures après pliage : 80,0 (+0,5 / 0) sur les plats, 95 mm sur les pans.", "Fraisures Ø5 à 90° : la tête M2,5 doit affleurer. Celles des bouts laissent 0,15 mm au bord : ne pas chanfreiner ce bord.", "Ébavurer, anodisation noire ou thermolaquage ≤ 60 µm après fraisage ; masquer les faces intérieures.", "Le DXF est un contrôle : le plieur recalcule son développé d'après le STEP et ses outils."]
P_TB = ["Matière : aluminium 5754-H111, 1 mm. Rayon intérieur 1 mm ; 0,5 mm pour la joue avant (ligne à R 0,50).", "Ordre proposé : 1. les 2 joues (plis à 90° de 20 mm) ; 2. les pans et le flanc à 45° ;", "3. la tablette des prises, poinçon segmenté de 145 mm au plus entre les joues ; 4. la paroi de l'encoche.", "Joue avant : 0,4 mm de jeu avec la première prise. Contrôler 147,8 mm entre les faces des joues.", "Cotes intérieures après pliage : 80,0 (+0,5 / 0) sur les plats, 95 mm sur les pans.", "Fraisures Ø5 à 90° : la tête M2,5 doit affleurer. Ne pas chanfreiner le bord à côté.", "Ébavurer, anodisation noire ou thermolaquage ≤ 60 µm ; masquer les faces intérieures.", "Le DXF est un contrôle : le plieur recalcule son développé et valide l'ordre des plis."]
P_B = ["Matière : cuivre Cu-ETP (Cu-a1) demi-dur, 3 mm. Rayon intérieur 2 mm : plier perpendiculairement", "au laminage ou recuire la zone, contrôler l'absence de fissure.", "Ø3,3 : tarauder M4 (vis de la PMP). Ø4,5 : vis M4 des bornes de la Drive.", "Ø5 en face : passage de la clé. Ø8,5 : goujon M8 de l'embase.", "Étamer (5 à 8 µm) ou argenter les zones de contact. Angles vifs cassés 0,3 mm.", "Après essai à blanc : isoler toute la barrette (gaine thermorétractable ou Kapton + vernis),", "sauf les portées des bornes, de l'écrou M8 et de la vis de la PMP.", "r21 : la languette pliée en Z vers la carte de contrôle est supprimée (fils W19 et W20 à la place)."]
def principal():
    with PdfPages(f"{T_}/PLANS_tolerie_et_cuivre.pdf") as pdf:
        for a in (("Tole_Demi_Octo_Haut", lambda n, c, A: n[1]*A, 1.0, "aluminium 5754-H111", "Demi-tôle du haut", P_T), ("Tole_Demi_Octo_Bas", lambda n, c, A: -n[1]*A, 1.0, "aluminium 5754-H111", "Demi-tôle du bas (une seule feuille, joues de l'encoche comprises)", P_TB), ("Barrette_DC_Plus_r21", lambda n, c, A: A, 3.0, "cuivre Cu-ETP", "Barrette du bus DC, pôle +", P_B), ("Barrette_DC_Moins_r21", lambda n, c, A: A, 3.0, "cuivre Cu-ETP", "Barrette du bus DC, pôle −", P_B)):
            fig = piece_pliee(*a); pdf.savefig(fig); plt.close(fig)
        # barrettes de phase : plates, trois formes (une par couleur de prise)
        F3 = (("Barrette_Phase_SLPHIRMTPSR1", "Barrette_Phase_rouge", "prises rouges (R1, R2)"), ("Barrette_Phase_SLPHIRMTPSB1", "Barrette_Phase_noire", "prises noires (B1, B2)"), ("Barrette_Phase_SLPHIRMTPSO1", "Barrette_Phase_orange", "prises orange (O1, O2)"))
        fig = page("Barrettes de phase", "cuivre Cu-ETP, épaisseur 2 mm — pièces plates, découpe laser fibre, jet d'eau ou fraisage")
        for i, (src, nom, txt) in enumerate(F3):
            g = deplie(lire(src)[0], lambda n_, c, A: n_[1]*A, 2.0, verbeux=False); P = g["contour"]; P = max(P.geoms, key=lambda q: q.area) if hasattr(P, "geoms") else P; x0, y0, x1, y1 = P.bounds; E = [(x-x0, y-y0) for x, y in P.simplify(.004).exterior.coords]; H = [((h[1][0]-x0, h[1][1]-y0), h[2]) for h in g["trous"]]; step(lire(src)[0], f"{T_}/{nom}.step"); dxf(f"{T_}/{nom}.dxf", E, [], H, note=f"{nom} cuivre 2 mm x2")
            a = fig.add_axes([.03+.325*i, .47, .29, .40]); a.plot(*np.array(E).T, "k", lw=1.2); W, Ht = x1-x0, y1-y0
            for c, r in H: a.add_patch(plt.Circle(c, r, fill=False, ec="k", lw=1)); a.plot(*c, "+", color="#b02020"); a.text(c[0], c[1]+r+.4, f"Ø{f2(2*r)} ({f2(c[0])} ; {f2(c[1])})", fontsize=7, ha="center", color="#b02020")
            cote(a, (0, 0), (W, 0), -2.4); cote(a, (0, 0), (0, Ht), -2.4); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-5, 27); a.set_ylim(-5, 27); a.set_title(f"{nom}  × 2\n{txt}", fontsize=10); RESUME[nom] = (round(W, 2), round(Ht, 2), 0, len(H))
        R_ = lambda a, x, y, w, h, **k: a.add_patch(plt.Rectangle((x, y), w, h, fill=False, ec="k", lw=1.2, **k)); L_ = lambda a, *q: a.plot([q[0], q[2]], [q[1], q[3]], color=".45", lw=.7, ls="--")
        a = fig.add_axes([.04, .07, .27, .33]); R_(a, -4.5, 0, 9, 4.9); R_(a, -5.5, 4.9, 11, 4); [L_(a, x, 0, x, 8.9) for x in (-3.2, 3.2)]; cote(a, (-4.5, 0), (4.5, 0), -2, "Ø9"); cote(a, (-5.5, 8.9), (5.5, 8.9), 10.9, "Ø11"); cote(a, (5.5, 0), (5.5, 8.9), 8.5, "8,90 ±0,03"); cote(a, (-5.5, 0), (-5.5, 4.9), -8, "4,9"); a.text(0, 3.4, "Ø6,4", fontsize=8, ha="center", color="#b02020"); a.set_xlim(-13, 15); a.set_ylim(-5, 14); a.set_aspect("equal"); a.axis("off"); a.set_title("Entretoise_Phase_Cu  × 6\ncuivre, tournée, faces parallèles", fontsize=10)
        a = fig.add_axes([.32, .07, .27, .33]); R_(a, -5.77, 1.8, 11.54, 3.2); R_(a, -4, 0, 8, 1.8); [L_(a, x, 0, x, 5) for x in (-3, -2.5, 2.5, 3)]; cote(a, (-4, 0), (4, 0), -2, "Ø8 (0 / −0,1)"); cote(a, (-5.77, 5), (5.77, 5), 7, "six pans de 10"); cote(a, (5.77, 0), (5.77, 1.8), 8.8, "1,8"); cote(a, (-5.77, 1.8), (-5.77, 5), -8.3, "3,2"); a.text(0, 3.1, "M6", fontsize=8, ha="center", color="#b02020"); a.set_xlim(-14, 14); a.set_ylim(-5, 11); a.set_aspect("equal"); a.axis("off"); a.set_title("Ecrou_M6_collet  × 6\nlaiton, le collet entre dans la barrette", fontsize=10)
        notes(fig, .62, .37, ["Cuivre Cu-ETP. Ébavurer, casser les angles 0,2 mm,", "étamer ou argenter les portées.", "Les six entretoises : même hauteur à 0,03 mm près,", "sinon la barrette force sur la borne soudée.", "Écrou à collet : le goujon M6 ne dépasse la barrette", "que de 0,6 mm. Le collet va chercher 2,5 mm de filet.", "Mesurer d'abord le goujon d'une vraie prise SurLok.", "Isoler chant et dessus des barrettes (vernis ou Kapton) :", "1,5 mm d'air entre deux phases, sous 58 V."]); pdf.savefig(fig); plt.close(fig)
        fig = page("Découpe du tableau de bord", "tableau de 3 mm, vu du pilote : le bouton est à gauche"); a = fig.add_axes([.04, .20, .55, .68]); a.set_aspect("equal"); a.axis("off"); t1 = np.linspace(0, 2*np.pi, 300)
        a.plot(40*np.cos(t1), 40*np.sin(t1), "k", lw=1.6); a.add_patch(plt.Circle((-17.33, 0), 27.5, fill=False, ec="#999", lw=.8, ls="--"))
        for x in (-31.47, 31.47):
            for y in (-31.47, 31.47): a.add_patch(plt.Circle((x, y), 2.15, fill=False, ec="k", lw=1.2)); a.plot(x, y, "+", color="#b02020")
        a.plot([0, -17.33], [0, 0], "+", color="#b02020", ms=12); cote(a, (-17.33, 0), (0, 0), 6, "17,33"); cote(a, (-31.47, -31.47), (31.47, -31.47), -45); cote(a, (31.47, -31.47), (31.47, 31.47), 47); cote(a, (-40, 0), (40, 0), -54, "Ø80")
        a.text(12, 26, "Ø80", fontsize=13, ha="center"); a.text(-17.33, -12, "bouton (repère)", fontsize=9, ha="center", color="#777"); a.text(31.47, 35.5, "4 × Ø4,3", fontsize=11, ha="center", color="#b02020"); a.set_xlim(-62, 62); a.set_ylim(-64, 48)
        notes(fig, .62, .82, ["Trou rond standard Ø80 et 4 trous Ø4,3.", "Aucune autre découpe.", "", "L'instrument entre par l'arrière, sans son", "bouton. La bande lumineuse (Ø55), la bague", "(Ø54) et l'écran rond se posent ensuite par", "l'avant : ils débordent sur le tableau de", "4,8 mm à gauche du trou.", "", "Fixation : 4 vis M4 × 8 par l'avant."]); pdf.savefig(fig); plt.close(fig)
    for n, f_ in (("Entretoise_Phase_Cu", "Entretoise_Phase_Cu_r23_B1"), ("Ecrou_M6_collet", "Ecrou_M6_collet_laiton_B1")):
        q = TopoDS_Shape(); BRepTools.Read_s(q, f"/home/claude/work/cad3/ajouts/{f_}.brep", BRep_Builder()); step(q, f"{T_}/{n}.step")
    d = ezdxf.new("R2010"); d.units = 4; m = d.modelspace(); d.layers.add("DECOUPE", color=7); d.layers.add("NOTES", color=8)
    # decoupe du tableau : trou O80 seul ; le bouton se clipse par l'avant, apres la pose
    m.add_circle((0, 0), 40.0, dxfattribs={"layer": "DECOUPE"}); m.add_circle((-17.33, 0), 27.5, dxfattribs={"layer": "NOTES"})
    for x in (-31.47, 31.47):
        for y in (-31.47, 31.47): m.add_circle((x, y), 2.15, dxfattribs={"layer": "DECOUPE"})
    for k, t in enumerate(("Tableau de bord ep. 3 mm, vu du pilote (bouton a gauche)", "trou D80 et 4 trous D4,3 sur D89 ; cercle gris = bouton, ne pas decouper")): m.add_text(t, height=3, dxfattribs={"layer": "NOTES"}).set_placement((-55, -52-5*k))
    d.saveas(f"{T_}/Gabarit_tableau_de_bord.dxf")
    # ------------------------------------------------------------ dissipateur
    s, _ = lire("Dissipateur_Instrument"); step(s, f"{U_}/Dissipateur_Instrument.step"); b = bbox(s); X0, Z0, Y0 = -22.52, -53.0, -40.0     # origine : coin avant gauche, bas des ailettes
    with PdfPages(f"{U_}/PLANS_usinage.pdf") as pdf:
        fig = page("Dissipateur", "profilé aluminium 6060/6063 80 × 38,5 mm (semelle 11 mm, ailettes 1,4 mm), barre de 200 mm — quantité 1")
        H = percages(s, 4); a = fig.add_axes([.03, .46, .56, .44]); V, C = vue(s, (0, 1, 0), (0, 0, -1))
        for l in V: a.plot(l[:, 0]+Z0, l[:, 1]*1.0-X0*-1 if False else -(l[:, 1])-X0, "k", lw=.8)
        R = {"A": [], "B": [], "C": [], "D": [], "E": []}
        for d, D_, B, t0, t1 in H:
            if D_[1] == 1 and d == 3.0: R["A"].append((Z0-B[2], B[0]-X0))
            elif D_[1] == 1 and t0 < -12: R["B"].append((Z0-B[2], B[0]-X0))
            elif D_[2] == 1: R["C"].append((B[0]-X0, B[1]-Y0))
            elif D_[0] == 1 and d > 3.0: R["E"].append((Z0-B[2], B[1]-Y0))
            elif D_[0] == 1: R["D"].append((Z0-B[2], "gauche" if t0 < 0 else "droit"))
        for i, (z, x) in enumerate(sorted(R["A"])): a.text(z+4, x+3, f"A{i+1}", fontsize=7, color="#b02020")
        for i, (z, x) in enumerate(sorted(R["B"])): a.add_patch(plt.Circle((z, x), 1.5, fill=False, ec="#1f5fbf", lw=.7, ls="--")); a.text(z+1.8, x-1, f"B{i+1}", fontsize=7, color="#1f5fbf")
        cote(a, (0, 0), (157, 0), -9); cote(a, (0, 0), (0, 79.7), -9); a.plot(0, 0, "o", color="#b02020", ms=4); a.text(1, -4, "origine", fontsize=7, color="#b02020"); a.text(160, 40, "arrière →", fontsize=8, rotation=90, va="center"); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-16, 168); a.set_ylim(-14, 84); a.set_title("Vue de dessus (côté BSR Drive)", fontsize=9, loc="left")
        a = fig.add_axes([.03, .06, .30, .36]); V, C = vue(s, (0, 0, 1), (1, 0, 0))
        for l in V: a.plot(l[:, 0]-X0, l[:, 1]-Y0, "k", lw=.8)
        for i, (x, y) in enumerate(sorted(R["C"])): a.text(x+1.6, y+1.4, f"C{i+1}", fontsize=8, color="#b02020")
        cote(a, (0, 0), (79.7, 0), -4); cote(a, (0, 0), (0, 38.5), -5); cote(a, (79.7, 0), (79.7, 35), 84, "35"); cote(a, (79.7, 0), (79.7, 27.5), 90, "27,5"); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-9, 95); a.set_ylim(-8, 42); a.set_title("Vue de face (avant de l'instrument)", fontsize=9, loc="left")
        a = fig.add_axes([.34, .06, .27, .36]); V, C = vue(s, (-1, 0, 0), (0, 0, -1))
        for l in V: a.plot(l[:, 0]+Z0, -(l[:, 1])*-1-Y0 if l[:, 1].min() < 0 else l[:, 1]*-1-Y0, "k", lw=.7)
        a.set_aspect("equal"); a.axis("off"); a.set_title("Vue du flanc gauche", fontsize=9, loc="left"); cote(a, (0, 0), (157, 0), -4)
        y = tableau(fig, .63, .90, [("Rep.", "taraudage", "de l'avant", "du flanc G")]+[(f"A{i+1}", "M3, prof. 6 mini, avant-trou Ø2,5 prof. 8,5", f2(z), f2(x)) for i, (z, x) in enumerate(sorted(R["A"]))], (0, .035, .235, .285), dy=.0165, fs=7.6, titre="A — 10 bossages Ø7 (BSR Drive)")
        y = tableau(fig, .63, y-.008, [("Rep.", "taraudage", "de l'avant", "du flanc G")]+[(f"B{i+1}", "M3 par le dessous, prof. 6,5", f2(z), f2(x)) for i, (z, x) in enumerate(sorted(R["B"]))], (0, .035, .235, .285), dy=.0165, fs=7.6, titre="B — 12 taraudages des embases SurLok (depuis la semelle)")
        y = tableau(fig, .63, y-.008, [("Rep.", "taraudage", "du flanc G", "du bas")]+[(f"C{i+1}", "M3, prof. 7 mini, avant-trou Ø2,5 prof. 9", f2(x), f2(y_)) for i, (x, y_) in enumerate(sorted(R["C"]))], (0, .035, .235, .285), dy=.0165, fs=7.6, titre="C — 3 taraudages de la face avant")
        y = tableau(fig, .63, y-.008, [("Rep.", "taraudage", "de l'avant", "flanc")]+[(f"D{i+1}", "M2,5, prof. 6, avant-trou Ø2,05, à 31,25 du bas", f2(z), c) for i, (z, c) in enumerate(sorted(R["D"], key=lambda q: (q[1], q[0])))], (0, .035, .235, .285), dy=.0165, fs=7.6, titre="D — 6 taraudages des flancs (tôles)")
        y = tableau(fig, .63, y-.008, [("Rep.", "taraudage", "de l'avant", "du bas")]+[(f"E{i+1}", "M4, prof. 8, avant-trou Ø3,3 prof. 9, flanc droit", f2(z), f2(h)) for i, (z, h) in enumerate(sorted(R["E"]))], (0, .035, .235, .285), dy=.0165, fs=7.6, titre="E — 2 taraudages d'appui arrière")
        notes(fig, .63, y-.006, ["Partir du profilé de 200 mm : longueur 157, largeur ramenée à 79,7 (−0,1/0) à parts égales.", "Dessus fraisé : semelle à 35 mm du bas, plateau des MOSFET à 37 mm (Ra 1,6, planéité 0,05),", "bossages à 38,5 mm : les 10 dans le même plan à 0,05 mm. Poches et dégagements : STEP.", "Encoche des embases côté gauche et bas des ailettes à 45° : STEP.", "Anodisation incolore, plateau MOSFET et bossages épargnés. Le STEP fait foi."], fs=8, dy=.0165); pdf.savefig(fig); plt.close(fig)
        # traversee pneumatique
        s, _ = lire("Traversee_Pneumatique"); step(s, f"{U_}/Traversee_Pneumatique.step"); b = bbox(s); fig = page("Traversée pneumatique", "laiton CuZn39Pb3 (CW614N) décolleté — quantité 3 — ne pas imprimer en FDM : la paroi de l'embout intérieur fait 0,5 mm")
        cx, cy = (b[0]+b[3])/2, (b[1]+b[4])/2; a = fig.add_axes([.05, .45, .60, .40]); V, C = vue(s, (0, 1, 0), (0, 0, 1))
        for l in C: a.plot(l[:, 0]-b[2], l[:, 1], color="#999", lw=.5, ls="--")
        for l in V: a.plot(l[:, 0]-b[2], l[:, 1], "k", lw=.9)
        q = np.vstack([l for l in V]); ym, yM = q[:, 1].min(), q[:, 1].max(); cote(a, (0, ym), (b[5]-b[2], ym), ym-3); a.set_aspect("equal"); a.axis("off"); a.set_ylim(ym-6, yM+3)
        prof = []; Tm = tri(s, .01, .15); W = Tm.vertices-np.array([cx, cy, 0]); r = np.hypot(W[:, 0], W[:, 1]); z = W[:, 2]-b[2]
        for zz in np.unique(np.round(z, 2)): prof.append((zz, r[np.abs(z-zz) < .006].max(), r[np.abs(z-zz) < .006].min()))
        L = [("z (mm)", "Ø ext.", "Ø int.")]+[(f2(p[0]), f2(2*p[1]), f2(2*p[2])) for p in prof if True]; k = max(1, len(L)//30); tableau(fig, .70, .90, [L[0]]+L[1::k], (0, .06, .12), dy=.02, titre="Profil (z depuis l'extérieur)")
        notes(fig, .05, .36, ["Côté extérieur : embout cannelé pour tuyau de vol à voile Ø int. 5 mm.", "Milieu : filetage M4 à travers le fond arrière (6,1 mm), collerette 7 sur plats, joint et écrou M4 mince DIN 439 côté intérieur.", "Côté intérieur : embout Ø1,93 pour tube silicone 1,6 × 3,2 mm.", "Perçage débouchant ébavuré des deux côtés ; souffler avant montage. Le STEP fait foi."]); pdf.savefig(fig); plt.close(fig)
    json.dump(RESUME, open(OUT+"/resume_metal.json", "w"), indent=1); print(RESUME)
if __name__ == "__main__": principal()
