# -*- coding: utf-8 -*-
"""Pieces ajoutees en r21 (repere de l'assemblage). Ecrit ajouts/NOM.brep et ajouts/liste.json (hors cables)"""
import sys, os, json; sys.path.insert(0, "/home/claude/work/cad3")
from base import *
A = "/home/claude/work/cad3/ajouts/"; os.makedirs(A, exist_ok=True); Z = (0, 0, 1); L = []
NOIR = (.12, .12, .13); GRIS = (.72, .73, .75); INOX = (.80, .81, .83)
def ajoute(nom, s, c, **k):
    v = [q for q in solids(s)]; print(nom, len(v), valide(s), round(volume(s), 1), [round(x, 2) for x in bbox(s)]); BRepTools.Write_s(s, A+nom+".brep"); L.append(dict(nom=nom, fichier=nom+".brep", c=c, **k))
# --- montant avant : tient les bords avant de la carte de controle (rainure y 15,25 -> 17,05) et de la PMP (rainure y 31,85 -> 33,66)
m = fuse(box(0.6, -12.2, -53, 27.1, -5.2, -49), box(11.2, -12.2, -53, 16.5, 35.2, -46.2))
m = fuse(m, poly([(-5.2, -49), (-5.2, -46.2), (-12.2, -46.2), (-12.2, -49)], "x", 11.2, 16.5))
for s in (-1, 1): x = 11.2 if s < 0 else 16.5; m = fuse(m, prism([(x, -5.3, -52.9), (x+s*6, -5.3, -52.9), (x, 2.0, -52.9)], (0, 0, 3.0)))      # goussets
m = fuse(m, box(11.2, 13.2, -60.9, 16.5, 19.0, -52.5)); m = cut(m, box(11.0, 15.25, -61.5, 16.7, 17.05, -58.0))                            # machoire carte de controle
m = fuse(m, box(-8.0, 29.9, -49.4, 22.0, 35.2, -43.2)); m = cut(m, box(-8.5, 31.85, -50, 22.5, 33.66, -46.05))                              # machoire PMP
m = cut(m, prism([(-8.5, 33.60, -50.0), (-8.5, 34.10, -50.0), (-8.5, 33.60, -46.05)], (31.0, 0, 0)))                                          # levre haute en depouille (6 deg) : la PMP se presente en biais puis se rabat
m = fuse(m, prism([(11.2, 29.9, -43.2), (2.0, 29.9, -43.2), (11.2, 22.0, -43.2)], (0, 0, -5.0)))                                             # jambe de force
m = fuse(m, box(11.2, 22.0, -53, 16.5, 30.0, -43.2)); m = cut(m, box(-9, 29.9, -54, 23, 36, -49.4))
for x in (4.0, 23.7): m = cut(m, cyl((x, -8.75, -53.5), Z, 1.7, 6))
m = fillet(m, 1.2, lambda b: abs(b[3]-b[0]) < 1e-3 and abs(b[4]-b[1]) < 1e-3 and b[5]-b[2] < 7.5 and b[1] < -12 and (b[0] < 1 or b[0] > 27))
ajoute("Montant_Avant", unify(m), NOIR)
import garde as gd; from OCP.BRep import BRep_Builder as _BB; from OCP.TopoDS import TopoDS_Compound as _TC
def lot(S):
    c = _TC(); b = _BB(); b.MakeCompound(c)
    for q in S: b.Add(c, q)
    return c
ajoute("Socle_Garde", gd.socle(), NOIR); ajoute("MS25224_1_Embase", gd.monde(gd.embase()), gd.NOIR); ajoute("MS25224_1_Couvercle", gd.monde(gd.couvercle()), gd.ROUGE); ajoute("MS25224_1_Axe", gd.monde(gd.axe()), INOX)
_v = fuse(cone((gd.VX, gd.VY, 14.45), (0, 0, -1), 2.5, 1.25, 1.25), cyl((gd.VX, gd.VY, 13.3), (0, 0, -1), 1.25, 4.85)); ajoute("Vis_Socle_M2_5x6", _v, INOX)
ajoute("CK_7101T_Corps", gd.monde(gd.corps()), GRIS); ajoute("CK_7101T_Levier", gd.monde(gd.levier()), GRIS); ajoute("CK_7101T_Ecrou", gd.monde(gd.ecrou()), INOX)
ajoute("Marquage_Blanc_Socle", lot(gd.solide(gd.marques_socle(), 14.1, 14.5)), gd.BLANC); ajoute("Marquage_Blanc_Capot", lot(gd.solide(gd.marques_capot(), 11.6, 12.0)), gd.BLANC)
def vis(n, d, l, dk, k, s, p, dirv):
    """vis ISO 7380 : p = dessous de tete, dirv = sens de la tige"""
    a = np.array(p, float); u = np.array(dirv, float); t = cyl(a, u, d/2, l); h = common(cyl(a, -u, dk/2, k), sphere(a+u*(dk*dk/8/k-k/2), dk*dk/8/k+k/2)); h = cut(h, cyl(a-u*(k*0.35), -u, s/2, k)); return fuse(t, h)
import numpy as np
for i, x in enumerate((4.0, 23.7)): ajoute(f"Vis_M3x10_Montant_{i+1}", vis("", 3, 10, 5.7, 1.65, 2, (x, -8.75, -49.0), (0, 0, -1)), INOX)
for i, (x, y) in enumerate(((9.0, 17.9), (8.65, -18.0), (-12.13, -14.15))): ajoute(f"Vis_M2x4_Ecran_{i+1}", vis("", 2, 4, 3.5, 1.3, 1.3, (x, y, 28.95), (0, 0, -1)), INOX)
# --- berceau des deux cellules plates 404050 au-dessus de la PMP
X0, X1 = -8.9, 43.55; b = box(X0, 33.6, -147.6, X1, 34.4, -54.2); b = fuse(b, *[box(X0, 33.6, z0, X1, 38.4, z0+1.2) for z0 in (-147.6, -101.35, -55.4)])
b = fuse(b, *[box(x, 33.6, -147.6, x+1.2, 38.4, -54.2) for x in (X0, X1-1.2)])
b = fuse(b, box(-0.5, 33.6, -159.5, 30.6, 34.4, -147.0), box(17.5, 33.6, -178.0, 30.6, 34.4, -159.0))
b = cut(b, cyl((5.33, 33, -154.05), (0, 1, 0), 1.7, 3), cyl((24.83, 33, -173.05), (0, 1, 0), 1.7, 3), cyl((5.33, 34.4, -154.05), (0, 1, 0), 3.4, 6), cyl((24.83, 34.4, -173.05), (0, 1, 0), 3.4, 6))
for xa, xb, h in ((-12.95, -11.8, -10.6), (38.26, 39.4, 37.1)):                                                                              # clips sur les grands bords de la PMP
    for z in (-72.0, -132.0):
        g = -1 if xa < 0 else 1; c = fuse(box(xa, 30.75, z, xb, 34.4, z+8), box(min(xa, h), 30.75, z, max(xb, h), 31.8, z+8))
        if xa < 0: c = fuse(c, box(xa, 33.6, z, X0+0.5, 34.4, z+8))
        b = fuse(b, c)
b = cut(b, box(X0-1, 34.9, -63.5, X0+1.3, 39, -56.6), box(X1-1.3, 34.9, -110.0, X1+1, 39, -103.1))                                          # sorties des fils, au droit des circuits PCM
ajoute("Berceau_Cellules", unify(b), NOIR)
for i, (z0, z1) in enumerate(((-98.9, -56.4), (-145.6, -103.0))):
    c = fillet(box(-7.6, 34.5, z0, 42.3, 38.5, z1-3.0), 1.2, lambda b: abs(b[5]-b[2]) > 5 and b[3]-b[0] < 0.01); ajoute(f"Cellule_LiPo_404050_{i+1}", c, (.75, .77, .80)); ajoute(f"Circuit_PCM_{i+1}", box(-6, 35.4, z1-2.9, 40.6, 37.6, z1), (.1, .35, .15))
for i, (x, z) in enumerate(((5.33, -154.05), (24.83, -173.05))): ajoute(f"Vis_M3x6_PMP_{i+1}", vis("", 3, 6, 5.7, 1.65, 2, (x, 34.4, z), (0, -1, 0)), INOX)
# --- phases r23 : borne M5, vis basse DIN 7984 M5 x 8 + rondelle etroite, entretoise a epaulement, ecrou M6 a collet
from pieces import BORNES, XT, YB
Y_ = (0, 1, 0); CU = (.78, .42, .20); LAIT = (.83, .68, .30)
def six(af, p, h): r = af/3**.5; return prism([(p[0]+r*math.cos(math.radians(60*i)), p[1], p[2]+r*math.sin(math.radians(60*i))) for i in range(6)], (0, h, 0))
for n_, (z4, z6) in BORNES.items():
    ajoute("REDCUBE_7466005R_"+n_, cut(fuse(cyl((XT, 1.4, z4), Y_, 4.5, 5.0), cyl((XT, .4, z4), Y_, 3.0, 1.0)), cyl((XT, 0, z4), Y_, 2.1, 8)), LAIT)
    ajoute("Entretoise_Phase_Cu_r23_"+n_, cut(fuse(cyl((-12.67, -2.5, z6), Y_, 4.5, 5.0), cyl((-12.67, 2.4, z6), Y_, 5.5, 4.0)), cyl((-12.67, -3, z6), Y_, 3.2, 11)), CU)
    ajoute("Rondelle_M5_etroite_DIN433_"+n_, cut(cyl((XT, YB+2, z4), Y_, 4.5, 1.0), cyl((XT, YB+1, z4), Y_, 2.65, 3)), INOX)
    ajoute("Vis_Phase_M5x8_DIN7984_"+n_, cut(fuse(cyl((XT, YB+3, z4), Y_, 4.25, 3.5), cyl((XT, YB-5, z4), Y_, 2.5, 8.05)), six(3.0, (XT, YB+4.5, z4), 3)), INOX)
    ajoute("Ecrou_M6_collet_laiton_"+n_, cut(fuse(six(10.0, (-12.67, YB+2, z6), 3.2), cyl((-12.67, YB+.2, z6), Y_, 4.0, 1.9)), cyl((-12.67, YB-1, z6), Y_, 3.02, 9)), LAIT)
# --- mousses thermiques 1,5 mm comprimees entre dissipateur (y -3,0) et boitiers
for i, (x0, x1, z0, z1, y) in enumerate(((3.2, 13.5, -122.2, -74.6, -1.72), (3.2, 13.3, -200.6, -133.8, -1.72), (24.4, 32.4, -101.6, -87.6, -1.89), (24.4, 32.4, -183.9, -170.0, -1.89))): ajoute(f"Mousse_Thermique_{i+1}", box(x0, -3.0, z0, x1, y, z1), (.45, .62, .78))
# --- haut-parleur rond Visaton K 28 WP 8 ohm (O28 x 5,5) dans la bague de la plaque de fond, membrane vers l'arriere
from pieces import HP
h = fuse(cyl((HP[0], HP[1], -6.9), (0, 0, -1), 14.0, 5.5)); h = cut(h, cut(cyl((HP[0], HP[1], -11.9), (0, 0, -1), 11.8, 2), cyl((HP[0], HP[1], -11.8), (0, 0, -1), 6.5, 3)))
ajoute("Haut_Parleur_K28WP", h, NOIR)
# --- antenne souple 2,4 GHz collee sur la nervure du capot, face au bouton (r 26,08 -> 26,28), et jonc PMMA du capteur de lumiere
A_ = lambda r, a, z: (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z); N_a = np.linspace(65.5, 122.4, 41)
ajoute("Antenne_2G4_souple", prism([A_(26.28, a, 1.9) for a in N_a]+[A_(26.08, a, 1.9) for a in N_a[::-1]], (0, 0, 7.0)), (.85, .55, .15))
ajoute("Guide_Lumiere_PMMA_3x8_6", cyl((6.2, 32.95, 3.4), Z, 1.5, 8.6), (.80, .90, .95))
# --- brides des trois receptacles Deutsch DTM (cote fils contre le fond, prise vers l'exterieur) : deux demi-coquilles serrees derriere la collerette
import numpy as np; sys.path.insert(0, "/home/claude/work/scene")
from pieces import VIS_DTM_H, VIS_DTM_B
def contour(T, z):
    from coupe import segs; from shapely.geometry import LineString, Polygon; from shapely.ops import unary_union, polygonize
    sg = segs(T.astype(float), 2, z); return unary_union([Polygon(q.exterior) for q in polygonize(unary_union([LineString([tuple(np.round(a, 3)), tuple(np.round(b, 3))]) for a, b in sg if np.linalg.norm(a-b) > 1e-6]))])
def brides():
    import scene2; from shapely.geometry import box as sbox, Polygon; from shapely.ops import unary_union
    P = [p for p in scene2.parts(False) if p["nom"].startswith("DTM")]; col = unary_union([contour(p["T"], z) for p in P for z in (-240.5, -239, -237, -236)]).buffer(0.3, join_style=2).simplify(0.02); etr = unary_union([contour(p["T"], z) for p in P for z in (-243, -246)]).buffer(0.2, join_style=2).simplify(0.02)
    W = 67.18-1.6; X = 17.33; octo = Polygon([(X-39, -(W-39)), (X-39, 1.4), (X+39, 1.4), (X+39, -(W-39)), (X+W-38, -38), (X-W+38, -38)])
    def balaie(g, dy):            # la demi-coquille arrive selon y : pas de contre-depouille
        q = []
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            q.append(p); c = list(p.exterior.coords)
            for a, b in zip(c, c[1:]):
                if abs(a[0]-b[0]) > 1e-6: r = Polygon([a, b, (b[0], b[1]+dy), (a[0], a[1]+dy)]); q.append(r if r.is_valid else r.buffer(0))
        return unary_union(q)
    for nom, y0, y1, V in (("Bride_DTM_haute", -17.95, 1.4, VIS_DTM_H), ("Bride_DTM_basse", -37.6, -18.05, VIS_DTM_B)):
        zone = octo.intersection(sbox(-18.6, y0, 53.2, y1)); s = None; dy = -30 if "haute" in nom else 30; moitie = sbox(-40, -18, 80, 40) if dy < 0 else sbox(-40, -60, 80, -18)
        net = lambda g: g.buffer(-.42, join_style=2).buffer(.42, join_style=2)
        for g, z0, z1 in ((net(zone.difference(balaie(col.intersection(moitie), dy))).difference(col), -241.75, -234.1), (net(zone.difference(balaie(etr.intersection(moitie), dy))).difference(etr), -246.6, -241.75)):
            for q in (g.geoms if hasattr(g, "geoms") else [g]):
                if q.area < 1.0: continue
                b = poly([(round(x, 3), round(y, 3)) for x, y in list(q.exterior.coords)[:-1]], "z", z0, z1); s = b if s is None else fuse(s, b)
        for x, y in V: s = cut(s, cyl((x, y, -234.0), (0, 0, -1), 2.1, 5.6))
        ajoute(nom, unify(s), NOIR)
        for i, (x, y) in enumerate(V): ajoute(f"Insert_M3_{nom[-5:]}_{i+1}", cut(cyl((x, y, -234.2), (0, 0, -1), 2.1, 5.0), cyl((x, y, -234.0), (0, 0, -1), 1.25, 6)), (.83, .68, .30)); ajoute(f"Vis_M3x10_{nom[-5:]}_{i+1}", vis("", 2.5, 10, 5.7, 1.65, 2, (x, y, -228.0), (0, 0, -1)), INOX)
brides()
# --- raccord en T cannele 1/16 in sur la ligne statique (vers la cloche statique et vers le capteur HSC)
from pieces import cannele
TC = (7.6, 22.4, -96.5); dz = lambda s: move(s, *TC); t = fuse(cyl((TC[0], TC[1], TC[2]-2.6), Z, 1.55, 5.2), cyl((TC[0]-1.0, TC[1], TC[2]), (1, 0, 0), 1.55, 3.6))
t = fuse(t, dz(cannele(0, 0, -2.5)), dz(rot(cannele(0, 0, -2.5), (0, 1, 0), 180)), dz(rot(cannele(0, 0, -2.5), (0, 1, 0), -90))); t = cut(t, cyl((TC[0], TC[1], TC[2]-9), Z, .4, 18), cyl(TC, (1, 0, 0), .4, 9)); ajoute("Raccord_T_1_16", unify(t), (.86, .86, .82))
# --- guide des deux nappes de facade, visse en face avant du dissipateur (gorge ouverte vers l'avant, deux colliers)
g = box(-21.6, -16.7, -53, -12.4, -0.8, -45.6); g = cut(g, box(-20.4, -18, -50.3, -13.6, 1, -45)); g = cut(g, cyl((-17, -8.75, -54), Z, 1.7, 6), cone((-17, -8.75, -52.05), Z, 1.7, 3.2, 1.76))
for y in (-14.4, -3.1): g = cut(g, box(-22, y-1.5, -51.5, -12, y+1.5, -48.9), box(-22, y-1.5, -51.5, -20.95, y+1.5, -45), box(-13.05, y-1.5, -51.5, -12, y+1.5, -45), box(-22, y-1.5, -47.7, -12, y+1.5, -45))      # gorges des colliers, sous les nappes et autour des joues
ajoute("Guide_Nappe_Gauche", unify(g), NOIR)
def fraisee(d, l, dk, p, dirv):
    a_ = np.array(p, float); u = np.array(dirv, float); k = (dk-d)/2; return cut(fuse(cone(a_, u, dk/2, d/2, k), cyl(a_, u, d/2, l)), cyl(a_, u, 1.0, 1.2))
ajoute("Vis_F_M3x8_Guide", fraisee(3, 8, 6.0, (-17, -8.75, -50.4), (0, 0, -1)), INOX)
# --- joue arriere de l'encoche : insert M2,5 et vis fraisee, memes references que les 36 autres
q2 = 1/2**.5; pj = lambda n: (17.33-n*q2, -n*q2, -219.0)
# --- rondelles a dents DIN 6798A M4 sous les tetes des vis de pied des barrettes (JB1, JB2)
# --- 3 vis M3x6 qui serrent la carte de controle sur les entretoises M-F (taraudage en haut, y 9,4 -> 15,4), et 3 vis M1,6x10 du stator (par l'arriere de la carte facade)
for n_, x, z in (("HD2", 21.46, -154.5), ("HD4", 39.86, -199.0), ("HD7", -2.14, -116.0)): ajoute("Vis_M3x6_Controle_"+n_, vis("", 3, 6, 5.7, 1.65, 2, (x, 17.0, z), (0, -1, 0)), INOX)
for n_, x, y in (("H105", 5.13, -8.88), ("H106", -10.25, 0.0), ("H107", 5.13, 8.88)): ajoute("Vis_M1_6x10_Stator_"+n_, cut(fuse(cyl((x, y, -1.7), Z, .8, 10.0), cyl((x, y, -1.7), (0, 0, -1), 1.6, 1.3)), cyl((x, y, -3.2), Z, .6, 1.0)), INOX)
# --- bus DC r21 : ecrous M8 minces (DIN 439, 4 mm) et fils a cosses vers JB1 / JB2
def cosse_m8(xm, a, rho):
    """cosse a oeillet M8 pour AWG 16, languette pliee a 90 deg : le fut part vers l'avant (+z)"""
    a = math.radians(a); u = np.array([math.cos(a), math.sin(a), 0]); w = np.array([-u[1], u[0], 0]); c = np.array([xm, 17.0, -219.1]); q = c+u*rho
    e = rho-0.9; s = fuse(cyl(c, Z, 6.75, 1.0), prism([tuple(c+u*r+w*k) for r, k in ((3, -3.2), (e, -2.0), (e, 2.0), (3, 3.2))], (0, 0, 1.0)), prism([tuple(c+u*r+w*k) for r, k in ((e-1, -2.0), (e, -2.0), (e, 2.0), (e-1, 2.0))], (0, 0, 3.0)))
    return cut(s, cyl(c-np.array([0, 0, 1.]), Z, 4.2, 3)), cut(cyl(q+np.array([0, 0, 2.6]), Z, 2.0, 11.5), cyl(q+np.array([0, 0, 9.]), Z, 1.52, 6)), q+np.array([0, 0, 14.1])
def cosse_m4(x, z, d, releve=0.0):
    """cosse a oeillet M4 pour AWG 16 ; releve : angle du fut au-dessus du plan de l'oeillet"""
    d = np.array([d[0], 0, d[1]], float); d /= np.linalg.norm(d); w = np.array([d[2], 0, -d[0]]); c = np.array([x, 20.0, z]); Y = (0, 1, 0)
    s = fuse(cyl(c, Y, 4.25, 1.0), prism([tuple(c+d*r+w*k) for r, k in ((2, -2.6), (8.2, -2.2), (8.2, 2.2), (2, 2.6))], (0, 1.0, 0))); b = c+d*7.6+np.array([0, 2.3, 0]); r_ = math.radians(releve); d = d*math.cos(r_)+np.array([0, math.sin(r_), 0])
    return cut(s, cyl(c-np.array([0, 1., 0]), Y, 2.15, 3)), cut(cyl(b, d, 2.0, 10.4), cyl(b+d*6.4, d, 1.52, 5)), b+d*10.4, d
ROUGE_, NOIR_ = (.78, .10, .08), (.10, .10, .11); BOUTS = {}
for n_, xm_, a_, rho_, jb, dj, col in (("Plus", 0.83, 122.0, 11.6, (8.33, -170.55), (-.82, -.572), ROUGE_), ("Moins", 33.83, 14.4, 12.5, (33.83, -189.55), (0, 1), NOIR_)):   # la cosse M4 du moins est relevee de 30 deg pour passer au-dessus de J14
    e = cut(prism([(xm_+7.506*math.cos(math.radians(60*k)), 17.0+7.506*math.sin(math.radians(60*k)), -218.1) for k in range(6)], (0, 0, 4.0)), cyl((xm_, 17.0, -219), Z, 3.45, 6)); ajoute(f"Ecrou_M8_Mince_{n_}", e, (.80, .66, .30))
    o, f, p8 = cosse_m8(xm_, a_, rho_); ajoute(f"Cosse_M8_{n_}", o, (.80, .81, .83)); ajoute(f"Cosse_M8_{n_}_fut", f, col)
    o, f, p4, d4 = cosse_m4(*jb, dj, 30.0 if n_ == 'Moins' else 0.0); ajoute(f"Cosse_M4_{n_}", o, (.80, .81, .83)); ajoute(f"Cosse_M4_{n_}_fut", f, col); ajoute(f"Rondelles_JB_{n_}", cut(cyl((jb[0], 21.0, jb[1]), (0, 1, 0), 4.4, 2.5), cyl((jb[0], 20.0, jb[1]), (0, 1, 0), 2.15, 5)), INOX)
    BOUTS[n_] = dict(p8=[float(q) for q in p8], p4=[float(q) for q in p4], d4=[float(q) for q in d4])
json.dump(BOUTS, open("/home/claude/work/cad3/bouts_dc.json", "w")); print(BOUTS)
json.dump(L, open(A+"liste.json", "w"), indent=0)
