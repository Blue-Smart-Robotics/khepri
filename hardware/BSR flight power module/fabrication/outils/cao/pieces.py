# -*- coding: utf-8 -*-
"""Pieces mecaniques corrigees de l'instrument KHEPRI (r21), a partir des pieces r16/r20 (SolidWorks), repere de l'assemblage (mm).
python3 pieces.py [NOM…] : ecrit new/NOM.brep"""
import sys, os, json; sys.path.insert(0, "/home/claude/work/cad3")
from base import *
sys.path.insert(0, "/home/claude/work/scene")
import numpy as np
O = "/home/claude/work/cad3/new/"; os.makedirs(O, exist_ok=True); Q = math.sqrt(2); Z = (0, 0, 1); XC = 17.33
J = json.load(open("/home/claude/work/cad3/cartes.json")); PIECES = {}
def piece_neuve(f): NEUVES.append(f.__name__); return piece(f)
NEUVES = []
def piece(f): PIECES[f.__name__] = f; return f
def octo(m, z0, z1):
    """prisme de l'octogone interieur des toles (80 mm sur plats, 95 mm sur pans), rentre de m par cote"""
    a, k = 40-m, 67.18-m*Q; return prism([(XC+x, y, z0) for x, y in ((-a, k-a), (-(k-a), a), (k-a, a), (a, k-a), (a, -(k-a)), (k-a, -a), (-(k-a), -a), (-a, -(k-a)))], (0, 0, z1-z0))
def sans_lamelle(s, r=0.3, z0=-1e9, z1=1e9, dit=""):
    """retire les lamelles de moins de 2r d'epaisseur (piece prismatique selon z) : ouverture morphologique tranche par tranche"""
    from coupe import segs; from shapely.geometry import LineString, Polygon; from shapely.ops import unary_union, polygonize
    T = mesh(s, .03, .2).astype(float); zs = sorted({round(p[2], 2) for p in verts(s)}); zs = [z for i, z in enumerate(zs) if i == 0 or z-zs[i-1] > .015]; n = 0; C = []
    for a, b in zip(zs, zs[1:]):
        if b-a < .06 or a < z0-1e-6 or b > z1+1e-6: continue
        sg = segs(T, 2, (a+b)/2+.0013); L = [LineString([tuple(np.round(p, 4)), tuple(np.round(q, 4))]) for p, q in sg if np.linalg.norm(p-q) > 1e-5]
        if not L: continue
        S_ = np.array([(*p[:2], *q[:2]) for p, q in sg]); dedans = lambda c: int((((S_[:, 1] > c.y) != (S_[:, 3] > c.y)) & (c.x < S_[:, 0]+(c.y-S_[:, 1])*(S_[:, 2]-S_[:, 0])/np.where(S_[:, 3] == S_[:, 1], 1e-12, S_[:, 3]-S_[:, 1]))).sum()) % 2 == 1
        P_ = unary_union([q for q in polygonize(unary_union(L)) if dedans(q.representative_point())])
        P_ = P_.buffer(0); m = P_.difference(P_.buffer(-r).buffer(r*1.02)).buffer(-.004).buffer(.004)
        for q in (m.geoms if hasattr(m, "geoms") else [m]):
            if q.is_empty or q.area < .12: continue
            x = q.minimum_rotated_rectangle; c = list(x.exterior.coords); L_ = max(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
            if L_ < 1.0 or q.area/L_ > 2*r: continue
            q = q.buffer(.03, join_style=2).simplify(.005); C.append(prism([(x_, y_, a-.0) for x_, y_ in list(q.exterior.coords)[:-1]], (0, 0, b-a))); n += 1
    for c in C: s = cut(s, c)
    L = sorted(solids(s), key=volume); print("   lamelles retirees", dit, n, "solides", [round(volume(q), 2) for q in L][-4:]); return L[-1]
def sans_bulle(s):
    """garde la peau exterieure : supprime les cavites fermees microscopiques laissees par les operations"""
    from OCP.BRepClass3d import BRepClass3d; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid
    L = [BRepBuilderAPI_MakeSolid(BRepClass3d.OuterShell_s(TopoDS.Solid(q))).Solid() for q in solids(s)]; return max(L, key=lambda q: abs(volume(q)))
def ajuste(s, m=0.12):
    """jeu de montage dans les toles pour les pieces imprimees ou usinees au profil de l'octogone"""
    b = bbox(s); return common(s, octo(m, b[2]-1, b[5]+1))
def boites(src, cond):
    """boites englobantes des composants d'une carte (scene), filtrees"""
    import pickle
    B = json.load(open("/home/claude/work/cad3/boites.json"))[src]; return [b for n, b in B if cond(n, b)]
@piece
def MountBase():
    """socle du moteur : tourne de -60 deg (les 3 trous M1,6 tombent sur ceux du circuit), passage des fils de l'ecran a 30 deg, encoche des fils de l'anneau"""
    b = rot(orig("MountBase"), Z, -60); b = fuse(b, rot(box(3.3, -1.5, 0, 11.7, 1.5, 2.7), Z, -15))      # ancienne rainure bouchee
    b = cut(b, box(-3.5, -4.25, -1, 3.5, 4.25, 1.3), box(-2.6, -3.2, -1, 2.6, 3.2, 1.9))                    # logement du MT6701, dans l'axe de la carte
    b = cut(b, rot(box(0, -2.4, -1, 16, 2.4, 2.7), Z, 30), cone((0, 0, 2.69), Z, 2.35, 1.5, 1.3))          # rainure 4,8 x 2,7 debouchante, entree chanfreinee
    b = cut(b, rot(box(16.6, -2.6, 2.5, 22.5, 2.6, 5.0), Z, 67.5))                                         # fils J108 -> anneau de LED
    return unify(b)
@piece
def Support_Ecran_175():
    """porte-ecran : moyeu tourne de -60 deg avec l'arbre, bossages sur les trous H1 / H3. r22 : le module ecran se clipse en dernier, par l'avant.
    Fente a 45 deg du moyeu a la fenetre : le cable W03 (fiche GH 8 deja montee) entre par le cote ; fenetre sous J2 pour le brancher par derriere."""
    o = orig("Support_Ecran_175"); moyeu = rot(common(o, cyl((0, 0, 15), Z, 7.2, 10)), Z, -60)
    s = fuse(moyeu, cut(cyl((0, 0, 20.75), Z, 20.3, 0.8), cyl((0, 0, 20), Z, 6.8, 3)))
    env = fuse(cyl((0, 0, 20.75), Z, 20.3, 0.81), cone((0, 0, 21.55), Z, 20.3, 26.9, 6.6))               # porte-a-faux a 45 deg
    for x, y, r in ((9.0, 17.9, 1.8), (8.65, -18.0, 2.0), (-12.13, -14.15, 2.1)): s = fuse(s, common(cyl((x, y, 20.76), Z, r, 28.15-20.76), env))
    s = fuse(s, common(cyl((-7.6, 18.4, 20.76), Z, 1.5, 28.10-20.76), env))
    for x, y in ((9.0, 17.9), (8.65, -18.0), (-12.13, -14.15)): s = cut(s, cyl((x, y, 23.2), Z, 0.8, 6)); s = cut(s, cone((x, y, 27.75), Z, 0.8, 1.2, 0.41))
    s = cut(s, box(3, 10, 21.6, 14, 16.25, 30))                                                             # meplat devant les pastilles de J2
    s = cut(s, rot(box(-0.35, -2.5, 21.95, 9, 2.5, 24), Z, 225))                                                # sortie des 8 fils au-dessus de l'arbre, a l'oppose de J2 : ils font une boucle de reserve
    s = cut(s, cut(box(3.2, 1.4, 19.5, 21, 12.6, 21.75), cyl((0, 0, 19), Z, 6.2, 4)))      # fenetre sous J2, ouverte au bord : la fiche GH 8 (12,2 mm) y entre a plat
    s = cut(s, rot(box(0, -1.45, 15, 8.5, 1.45, 24), Z, 45))                                                    # fente d'entree du cable, du bord de la fenetre au centre du moyeu
    return unify(s)
@piece
def Entretoise_Ecran_175():
    """anneau entre circuit rond et dalle : degagements des soudures et composants du bord"""
    s = orig("Entretoise_Ecran_175")
    for b in boites("ecran_rond", lambda n, b: b[5] > 29.05 and b[2] > 28.5):
        r = max(math.hypot(x, y) for x in (b[0], b[3]) for y in (b[1], b[4]))
        if r > 21.5: s = cut(s, common(box(b[0]-.35, b[1]-.35, 28.9, b[3]+.35, b[4]+.35, b[5]+.4), cyl((0, 0, 28), Z, 23.0, 6)))
    s = cut(s, common(box(3.39-7.2, 19.0, 30.9, 3.39+7.2, 24, 33.2), cyl((0, 0, 28), Z, 23.6, 6)))        # repli de la nappe de la dalle, en haut
    return cut(s, box(.06-5.9, 18, 28.9, .06+5.9, 26, 31.2))      # passage de la carte microSD (en haut)
@piece
def Bague_Rotative_175_TDB():
    """r25 : une seule encoche de 12 x 2,6 mm pour la carte microSD, evasee vers l'exterieur, et un trait grave en face avant dans son axe (repere en haut)"""
    s = orig("Bague_Rotative_175_TDB"); a = 6.0
    s = cut(s, box(-a, 22, 28.8, a, 28, 31.4))
    s = cut(s, prism([(-a, 25.4, 28.81), (-a, 28, 28.81), (-a, 28, 26.6)], (2*a, 0, 0)), prism([(-a, 25.8, 31.39), (-a, 28, 31.39), (-a, 28, 32.4)], (2*a, 0, 0)))
    return cut(s, box(-.4, 23, 34.6, .4, 28, 36))
@piece
def Capot_Facade_Octo():
    """capot : r27 garde MS25224-1 et lettres ; prise USB-C recentree (13,0 ; -33,4) aux cotes GCT, poche de la fiche J102, le reste inchange"""
    s = orig("Capot_Facade_Octo"); X, Y = 13.0, -33.4; disque = cyl((XC, 0, 0), Z, 39.8, 12)
    s = fuse(s, common(box(5.7, -38.55, 6.4, 20.1, -30.6, 12), disque)); s = fuse(s, common(slab(X-7.3, Y-4.45, X+7.3, Y+4.45, 2.6, 5.55, 9.5), disque))
    s = cut(s, slab(X-5.5, Y-2.75, X+5.5, Y+2.75, 1.6, 5.4, 6.45), slab(X-4.7, Y-1.8, X+4.7, Y+1.8, 1.5, 6.3, 7.5), slab(X-6.4, Y-3.5, X+6.4, Y+3.5, 3.0, 7.35, 12.5))
    s = cut(s, common(slab(11.6, 27.7, 26.2, 36.9, 1.0, 7.0, 10.8), cyl((XC, 0, 0), Z, 38.6, 12)))
    from OCP.BRepAdaptor import BRepAdaptor_Surface; from OCP.GeomAbs import GeomAbs_Plane; e = TopExp_Explorer(orig("Capot_Facade_Octo"), TopAbs_FACE)      # peau de 0,2 mm au-dessus des inserts M2,5 : bossages remontes de 0,7 mm
    while e.More():
        f = TopoDS.Face(e.Current()); a = BRepAdaptor_Surface(f)
        if a.GetType() == GeomAbs_Plane and abs(a.Plane().Axis().Direction().Z()) > .99 and abs(a.Plane().Location().Z()-8.2) < .02: s = fuse(s, common(BRepPrimAPI_MakePrism(f, V((0, 0, .72))).Shape(), cyl((XC, 0, 7), Z, 80, 5)))
        e.Next()
    s = fuse(s, cyl((52.33, 18, 4.4), Z, 2.6, 1.2), cyl((51.33, -18, 4.4), Z, 2.6, 1.2), cyl((0, 29.8, 4.4), Z, 2.6, 1.2), cyl((0, -29.8, 4.4), Z, 2.6, 1.2))                                                                                       # fond des inserts M2 cote ecran 1,64 : 0,3 -> 1,4 mm
    s = cut(s, rot(slab(17.45, -2.6, 20.6, 2.6, 1.0, 8.5, 11.5), Z, 67.5))        # passage des 3 fils de l'anneau de LED (etait un trou de 2 mm), cache sous l'anneau
    # puits de lumiere du VEML7700 (U106 en (6,2 ; 33,4) depuis r21 : l'ancien emplacement etait derriere le tableau de bord) : logement du capteur + trou de 3,1 pour un jonc PMMA de 3
    s = fuse(s, box(1.55, 30.2, 0.6, 10.85, 35.7, 8.2)); s = cut(s, cut(box(2.35, 31.0, 0.5, 10.05, 34.9, 3.4), cyl((0, 29.8, 0), Z, 2.75, 5)), cyl((6.2, 32.95, 3.3), Z, 1.55, 9))
    # nervure cylindrique qui porte l'antenne souple 2,4 GHz devant la carte (dans le boitier alu elle serait blindee)
    sect = lambda r0, r1, a0, a1, z0, z1: prism([(r1*math.cos(math.radians(a)), r1*math.sin(math.radians(a)), z0) for a in np.linspace(a0, a1, 33)]+[(r0*math.cos(math.radians(a)), r0*math.sin(math.radians(a)), z0) for a in np.linspace(a1, a0, 33)], (0, 0, z1-z0))
    s = fuse(s, sect(26.3, 28.4, 62, 126, 1.6, 9.0)); s = cut(s, cyl((0, 29.8, -.1), Z, 1.6, 4.55))
    import garde; s = sans_lamelle(unify(ajuste(s)), .3, dit="capot"); BRepTools.Write_s(unify(garde.capot(s, False)), "/home/claude/work/cad3/capot_sans_lettres.brep"); return unify(garde.capot(s))      # r27 : garde MS25224-1 et marquage blanc
HP = (22.0, 2.0)          # axe du haut-parleur
@piece
def Plaque_Fond_Octo():
    s = orig("Plaque_Fond_Octo"); s = cut(s, box(10.4, -29.5, -6, 24.2, -22.5, -3)); s = fuse(s, box(1.5, -39.5, -5.2, 23.8, -38.4, -3.7))
    for b in boites("carte_facade", lambda n, b: b[2] < -1.65 and b[5] < 0.5 and "PCB" not in n):                    # composants dessous : 0,5 mm partout
        z = b[2]-0.45
        if z > -3.7:                                                                                       # bas : seulement les plots des vis
            s = cut(s, box(b[0]-.4, b[1]-.4, z, b[3]+.4, b[4]+.4, -1.5)) if any(math.hypot(max(b[0]-x, 0, x-b[3]), max(b[1]-y, 0, y-b[4])) < 3.4 for x, y in ((0, 29.8), (0, -29.8), (52.33, 18), (51.33, -18))) else s
        elif z > -4.6: s = cut(s, box(b[0]-.5, b[1]-.5, z, b[3]+.5, b[4]+.5, -3))
        else: s = cut(s, box(b[0]-.5, b[1]-.5, -6, b[3]+.5, b[4]+.5, -3))
    # fenetres de passage : fils du moteur sous H108, fiche PicoBlade J104 et ses fils, fiche W.FL de l'antenne
    s = cut(s, slab(-9.6, 5.3, -0.9, 12.9, 1.5, -6, -3), move(rot(slab(1.0, -5.4, 15.5, 5.4, 1.5, -6, -3), Z, 135), 17.7, -17.7, 0), slab(30.6, 13.4, 37.8, 19.6, 1.5, -6, -3))
    # logement du haut-parleur rond O28 (Visaton K 28 WP), devant le moyeu du ventilateur, membrane vers l'arriere ; trou de passage de ses 2 fils sous H109
    hx, hy = HP; s = fuse(s, cut(cyl((hx, hy, -5.0), (0, 0, -1), 15.4, 7.2), cyl((hx, hy, -6.9), (0, 0, -1), 14.15, 8), cyl((hx, hy, -5.2), (0, 0, -1), 12.6, 8)))
    s = cut(s, move(rot(box(10, -1.6, -6.95, 16.5, 1.6, -5.2), Z, 116), hx, hy, 0), cyl((13.4, 20.4, -6), Z, 1.9, 4))
    return sans_lamelle(unify(ajuste(s)), .4, dit="plaque")
XV = -4.6      # nouvelle position de la vis du bas du cadre (etait 1,66)
def coin(cx, cy, u0, u1, n0, n1, z0, z1):
    """boite dans le repere d'un coin de l'octogone : u le long du pan (0 au milieu, + vers le haut / le bas), n vers l'exterieur"""
    p = lambda u, n: (XC+cx*(n-u)/Q, cy*(n+u)/Q); return poly([p(u0, n0), p(u1, n0), p(u1, n1), p(u0, n1)], "z", z0, z1)
@piece
def Cadre_Ventilateur():
    """crochets decales : 11 mm de passage pour les nappes en bas a gauche, 9 mm en bas a droite ; becs chanfreines a 45 deg"""
    s = orig("Cadre_Ventilateur")
    for (cx, cy), (u0, u1), plein in (((-1, 1), (-2.2, 3.5), (-8.3, 2.2)), ((1, 1), (-2.85, 2.85), (-8.3, 2.2)), ((-1, -1), (2.2, 7.8), None), ((1, -1), (0.5, 6.2), (0.0, 2.2))):
        s = cut(s, coin(cx, cy, -4.3, 4.3, 43.5, 46.7, -42, -15)); s = cut(s, coin(cx, cy, -4.3, 1.999, 44.5, 46.7, -15.1, -12.9))
        if plein: s = fuse(s, coin(cx, cy, plein[0], plein[1], 44.3, 47.4, -15, -13))
        p = lambda u, n: (XC+cx*(n-u)/Q, cy*(n+u)/Q); pr = [(44.85, -13.0), (46.4, -13.0), (46.4, -41.2), (44.75, -41.2), (43.8, -40.25), (43.8, -39.45), (44.85, -39.45)]
        a, b = p(u0, 0), p(u1, 0); s = fuse(s, prism([(p(u0, n)[0], p(u0, n)[1], z) for n, z in pr], (b[0]-a[0], b[1]-a[1], 0)))
    s = cut(s, box(-1.85, -40.1, -13.0, 5.2, -32.6, -6.9), common(box(-1.85, -40.1, -15.1, 5.2, -32.6, -12.9), cyl((XC, 0, -16), Z, 38.0, 4)))   # plot du bas : genait la fiche de J101
    # grille de protection cote aspiration : 2 anneaux + 7 rayons, 1,5 mm devant le moyeu ; aucun fil ne peut atteindre les pales
    for r in (24.0, 31.0): s = fuse(s, cut(cyl((XC, 0, -13.5), Z, r+.65, 2.0), cyl((XC, 0, -14), Z, r-.65, 3)))
    for a in (0, 45, 90, 135, 180, 225, 315): s = fuse(s, move(common(rot(box(23.6, -.75, -13.5, 40, .75, -11.5), Z, a), cyl((0, 0, -20), Z, 38.6, 20)), XC, 0, 0))
    s = fuse(s, box(-8.1, -40, -15, -1.1, -32.7, -7)); s = cut(s, cyl((XV, -40.1, -11), (0, 1, 0), 1.75, 4.5), cyl((XV, -36, -11), (0, 1, 0), 1.3, 1.5))
    return sans_lamelle(unify(ajuste(s)), .3, -15.01, -7, dit="cadre")
@piece
def Dissipateur_Instrument():
    """dissipateur : poche agrandie sous D1 et C78 de la Drive, 2 taraudages M3 en face avant pour le montant"""
    s = orig("Dissipateur_Instrument"); s = cut(s, box(16.9, -5.0, -187.0, 34.3, -2.0, -184.4))
    for x, y in ((4.0, -8.75), (23.7, -8.75), (-17.0, -8.75)): s = cut(s, cyl((x, y, -53.0), (0, 0, -1), 1.25, 9.0))
    s = cut(s, box(-24, -41, -215, -22.52, 0, -50), box(57.18, -41, -215, 59, 0, -50))      # largeur 79,7 mm entre toles
    for z in Z_APPUI: s = cut(s, cyl((57.3, -8.75, z), (-1, 0, 0), 1.65, 9.1))                 # appui arriere : 2 taraudages M4 dans le flanc droit
    return s
def cannele(x, y, z0, L=5.6):
    """embout cannele pour tube 1,6 x 3,2 mm, axe -z a partir de z0 : ame D1,9, deux crans D2,3, bout chanfreine ; percage D0,8 : paroi 0,55 mm"""
    M = (0, 0, -1); b = cyl((x, y, z0), M, .95, L)
    for a in (1.0, 3.0): b = fuse(b, cone((x, y, z0-a), M, 1.15, .95, 1.7))
    return cut(b, cut(cyl((x, y, z0-L+.35), M, 2, 1), cone((x, y, z0-L+.35), M, .95, .62, .36)))
PORTS = {"TE": (20.35, 20.9), "Statique": (36.65, 20.9)}      # axe (x, y) de l'embout : a cote du condensateur C10 de la PMP qui descend a y 19,1
def cloche(n):
    """cloche r21 retournee vers l'arriere : un seul embout, axe a 4 mm du circuit (le tube passe au-dessus des SOT-23-5) ; toit de 0,45 mm sous le condensateur de la PMP"""
    s = mirror(orig(n), (0, 0, -66.05), Z); t = "TE" if n.endswith("TE") else "Statique"; x = 21.83 if t == "TE" else 35.33; px, y = PORTS[t]; x0, x1 = (18.4, 22.35) if t == "TE" else (34.65, 38.65)
    s = cut(s, box(x-5, 18.0, -80, x+5, 24, -70.62), box(x-5, 16.8, -80, x+5, 24, -71.66), box(x-5, 18.66, -72, x+5, 24, -60)); s = fuse(s, box(x-3.05, 17.4, -71.6, x+3.05, 18.66, -68.65), box(x0, 17.4, -71.6, x1, 22.45, -68.65))
    s = cut(s, box(x-1.85, 16.8, -70.2, x+1.85, 18.21, -63.2), box(px-1.0, 16.8, -70.2, px+1.0, 21.5, -69.2)); s = fuse(s, cannele(px, y, -71.5)); return unify(cut(s, cyl((px, y, -69.8), (0, 0, -1), .4, 9)))
@piece
def Cloche_MS5611_Statique(): return cloche("Cloche_MS5611_Statique")
@piece
def Cloche_MS5611_TE(): return cloche("Cloche_MS5611_TE")
@piece
def Tole_Demi_Octo_Haut():
    """tole du haut : la derniere ouie arriere gauche debouchait dans l'echancrure (languette de 3 mm impossible a plier) : bouchee"""
    s = fuse(orig("Tole_Demi_Octo_Haut"), box(-23.67, -13.6, -225.4, -22.67, -9.9, -211.9), box(-6.0, 40.0, -225.4, 29.0, 41.0, -211.9))      # les 6 ouies arriere du dessus donnaient sur le 48 V nu : bouchees
    for x in (-3.5, 2.5, 8.5, 14.5, 20.5, 26.5): s = cut(s, box(x-2.2, 39.5, -12.9, x+2.2, 41.5, -5.6))                                # entree d'air : 4,4 x 7,3 au lieu de 3 x 6
    for y in (-12, -6, 0, 6, 12): s = cut(s, box(-24, y-2.2, -12.9, -22.4, y+2.2, -5.6))
    for y in (-6, 0, 6, 12): s = cut(s, box(-24, y-2.0, -225.0, -22.4, y+2.0, -212.0))                                                 # sortie : 4 x 13 au lieu de 3 x 13
    # r26 : deux pans du flanc gauche passent sur la tole du haut, pour laisser a plat la place des joues de l'encoche
    for z0, z1 in FLANC_G: s = fuse(s, box(-23.67, -26.75, z0, -22.67, -16.0, z1))
    s = cut(s, cone((-23.67, Y_VIS_G, -231.45), (1, 0, 0), 2.5, 1.5, 1.0), cyl((-23.7, Y_VIS_G, -231.45), (1, 0, 0), 1.5, 2))
    return unify(s)
FLANC_G = ((-61.9, -33.9), (-234.1, -212.0)); Y_VIS_G = -22.2
ZE0, ZE1 = -62.9, -211.0        # l'encoche des phases, pliee dans la meme tole : fentes de degagement de 1 mm aux deux bouts
def encoche(z0, z1):
    """paroi, tablette et leurs deux plis (rayon interieur 1 mm, tole de 1 mm), de z0 a z1"""
    h = z1-z0; an = lambda x, y, b: common(cut(cyl((x, y, z0), Z, 2, h), cyl((x, y, z0-1), Z, 1, h+2)), b)
    return fuse(box(1.43, -41, z0, 3.0, -40, z1), an(1.43, -39, box(-1, -42, z0, 1.43, -39, z1)), box(-.57, -39, z0, .43, -14.5, z1), an(-1.57, -14.5, box(-1.57, -14.5, z0, 1, -12, z1)), box(-23.67, -13.5, z0, -1.57, -12.5, z1))
@piece
def Tole_Demi_Octo_Bas():
    """tole du bas : trou du cadre ventilateur deplace de x 1,66 a -4,6 ; une seule feuille, joues de l'encoche comprises (r26)"""
    s = orig("Tole_Demi_Octo_Bas"); s = fuse(s, cyl((1.66, -41, -11), (0, 1, 0), 2.7, 1.0)); s = cut(s, cone((XV, -41, -11), (0, 1, 0), 2.5, 1.5, 1.0))
    trous = [cyl((x, -14, z), (0, 1, 0), r, 2) for x, z, r in TROUS_ENCOCHE()]
    s = cut(s, box(-24, -41.5, -212.0, 1.43, -12.4, -61.9)); s = fuse(s, cut(encoche(ZE1, ZE0), *trous))
    for x in (8.5, 14.5, 20.5, 26.5, 32.5, 38.5): s = cut(s, box(x-2.2, -41.5, -12.9, x+2.2, -39.5, -5.6), box(x-2.0, -41.5, -225.0, x+2.0, -39.5, -212.0))
    for y in (-12, -6, 0, 6, 12): s = cut(s, box(57.0, y-2.2, -12.9, 58.7, y+2.2, -5.6), box(57.0, y-2.0, -225.0, 58.7, y+2.0, -212.0))
    for z in Z_APPUI: s = cut(s, cyl((56.5, -8.75, z), X_, 2.25, 3))                                                                      # appui arriere : 2 vis M4 dans le flanc droit du dissipateur
    # r26 : les deux joues sont pliees dans la tablette (rayon interieur 0,5 a l'avant, 1 a l'arriere), plus aucune piece rapportee
    for z0, z1 in FLANC_G: s = cut(s, prism([(x, y, z0-.1) for x, y in ((-21.564, -26.906), (-24.064, -29.406), (-26, -29.4), (-26, -16), (-21.7, -16))], (0, 0, z1-z0+.25)))
    s = cut(s, box(-24, -14.4, -63.6, -1.57, -12, -62.0), box(-24, -14.4, -212.0, -1.57, -12, -208.9))
    X0, X1, XB = -23.55, -2.3, -3.2
    for sg, zf, ri in ((1, -62.1, .5), (-1, -211.9, 1.0)):                      # zf : face de la joue cote ailettes
        zc = zf-sg*(1+ri); yc = -13.5-ri; q = box(X0, yc, min(zc, zf), XB, -12.0, max(zc, zf))
        arc = common(cut(cyl((X0, yc, zc), (1, 0, 0), 1+ri, XB-X0), cyl((X0-1, yc, zc), (1, 0, 0), ri, XB-X0+2)), q)
        s = fuse(s, box(X0, -13.5, min(zc, -63.6 if sg > 0 else -208.9)-(1.0 if sg > 0 else 0), XB, -12.5, max(zc, -63.6 if sg > 0 else -208.9)+(0 if sg > 0 else 1.0)), arc)
        d = 51.25-.12; P = [(X0, yc), (X0, -(d+X0)), (-(d-40.95), -40.95), (X1, -40.95), (X1, yc-.6), (XB, yc-.6), (XB, yc)]
        s = fuse(s, prism([(x, y, zf) for x, y in P], (0, 0, -sg*1.0)))
    return unify(s)
Z_APPUI = (-160.9, -203.0); X_ = (1, 0, 0)
def coin2(cx, cy, u, n): return (XC+cx*(n-u)/Q, cy*(n+u)/Q)
def TROUS_ENCOCHE():
    """axes des trous de la tablette (embases SurLok 3,6 mm) releves sur la piece d'origine"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface; from OCP.GeomAbs import GeomAbs_Cylinder; o = set(); e = TopExp_Explorer(orig("Tole_Demi_Octo_Bas"), TopAbs_FACE)
    while e.More():
        a = BRepAdaptor_Surface(TopoDS.Face(e.Current()))
        if a.GetType() == GeomAbs_Cylinder:
            c = a.Cylinder(); d = c.Axis().Direction(); p = c.Axis().Location()
            if abs(d.Y()) > .99 and -212 < p.Z() < -62 and p.X() < 1 and round(c.Radius(), 1) in (1.7, 6.6): o.add((round(p.X(), 3), round(p.Z(), 3), round(c.Radius(), 3)))
        e.Next()
    return sorted(o)
def poly_encoche(m):
    """contour (x, y) de l'ouverture laissee par l'encoche, retrait m par rapport a la face exterieure des toles"""
    k = 67.18+Q-m*Q; return [(-23.67+m, -13.6), (-23.67+m, -(k-XC-23.67+m)), (-(k-41+m)+XC, -41+m), (-0.75, -41+m), (-0.75, -14.9), (-2.0, -13.65)]
@piece
def Tableau_de_bord_ep3():
    """decoupe du tableau : simple trou O80 et 4 trous de vis. Le bouton (bague O54) deborde a gauche : il se monte par l'avant, en dernier"""
    return orig("Tableau_de_bord_ep3")
VIS_DTM_H = [(-14.5, -2.6), (6.33, -2.6), (28.33, -2.6), (49.0, -2.6)]; VIS_DTM_B = [(-4.67, -33.6), (6.33, -31.4), (28.33, -31.4), (39.33, -33.6)]
@piece
def Fond_Arriere_Octo():
    """fond arriere : 8 trous O3,4 pour les vis des brides des trois Deutsch (posees par l'interieur)"""
    s = orig("Fond_Arriere_Octo")
    for x, y in VIS_DTM_H+VIS_DTM_B: s = cut(s, cyl((x, y, -235), Z, 1.7, 8))
    return ajuste(s)
# barrettes de phase r23 : bornes M5 70 A (Wurth 7466005R, h 5) au pas de 10,8 ; plates, 2 mm plus haut qu'en r21, sur entretoises a epaulement ; ecrou M6 a collet dans le trou O8,2
XT, YB = -2.241, 6.4          # axe des bornes, dessous des barrettes
BORNES = {"R1": (-84.949, -74.0), "B1": (-95.749, -96.5), "O1": (-106.549, -119.0), "R2": (-163.449, -152.5), "B2": (-174.249, -175.0), "O2": (-185.049, -197.5)}
def barrette_phase(z4, z6):
    from OCP.GC import GC_MakeArcOfCircle; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace; from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism; from OCP.gp import gp_Pnt, gp_Vec
    ra, rb = 4.5, 6.0; a, b = np.array([XT, z4]), np.array([-12.67, z6]); d = b-a; L = np.hypot(*d); u = d/L; w = np.array([-u[1], u[0]]); c = (ra-rb)/L; k = math.sqrt(1-c*c); (a1, b1), (a2, b2) = [(a+ra*(u*c+w*k*sg), b+rb*(u*c+w*k*sg)) for sg in (1, -1)]
    G = lambda q: gp_Pnt(float(q[0]), YB, float(q[1])); m = BRepBuilderAPI_MakeWire()
    for e in (BRepBuilderAPI_MakeEdge(G(a1), G(b1)), BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(G(b1), G(b+rb*u), G(b2)).Value()), BRepBuilderAPI_MakeEdge(G(b2), G(a2)), BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(G(a2), G(a-ra*u), G(a1)).Value())): m.Add(e.Edge())
    s = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(m.Wire(), True).Face(), gp_Vec(0, 2.0, 0)).Shape()
    s = cut(s, cyl((XT, YB-1, z4), (0, 1, 0), 2.65, 5), cyl((-12.67, YB-1, z6), (0, 1, 0), 4.1, 5))
    if z6 < z4-5: s = cut(s, cyl((-2.14, YB-1, z4-9.45), (0, 1, 0), 5.5, 5))      # 2 mm d'air autour de l'entretoise six pans H7 ; O1 et O2 restent identiques
    return s
for nom_, (z4_, z6_) in BORNES.items():
    PIECES["Barrette_Phase_SLPHIRMTPS"+nom_] = (lambda a, b: lambda: barrette_phase(a, b))(z4_, z6_)
# barrettes du bus DC r21 : simple C a deux plis. La languette en Z vers la carte de controle est supprimee (elle empechait de serrer l'ecrou M8) : JB1 et JB2 sont alimentees par deux fils AWG 14 a cosses (W19, W20)
def barrette_dc(x0, x1, zg, zd, xs, xm, bas, taraud, coins=()):
    """x0..x1 : largeur ; zg / zd : bout avant de la semelle haute a gauche / a droite de xs ; xm : axe du goujon M8 ; bas : 3 vis M4 (x, z) ; taraud : M4 de la vis PMP"""
    X = (1, 0, 0); L = x1-x0; q = lambda yc, zc, sy: cut(common(cyl((x0, yc, zc), X, 5.0, L), box(x0, min(yc, yc+sy*5), zc-5, x1, max(yc, yc+sy*5), zc)), cyl((x0-1, yc, zc), X, 2.0, L+2))
    s = fuse(box(x0, 4.4, -217.1, x1, 7.4, -200.0), box(x0, 9.4, -222.1, x1, 27.0, -219.1), box(x0, 29.0, -217.1, x1, 32.0, max(zg, zd)), q(9.4, -217.1, -1), q(27.0, -217.1, 1))
    s = cut(s, box(x0-1, 28, zg, xs, 33, 0) if zg < zd else box(xs, 28, zd, x1+1, 33, 0))
    for c in coins: s = cut(s, prism([(x, 3, z) for x, z in c], (0, 5, 0)))           # coins retires de la semelle basse : 2 mm au moins vers tout autre potentiel
    for x, z in bas: s = cut(s, cyl((x, 3, z), (0, 1, 0), 2.25, 6), cyl((x, 28, z), (0, 1, 0), 2.5, 6))
    return unify(cut(s, cyl((taraud[0], 28, taraud[1]), (0, 1, 0), 1.65, 6), cyl((xm, 17.0, -224), (0, 0, 1), 4.25, 6)))
PIECES["Barrette_DC_Plus_r21"] = lambda: barrette_dc(-7.17, 13.33, -177.3, -179.9, 2.83, 0.83, [(-2.67, -212.5), (8.83, -212.5), (3.08, -204.5)], (-2.17, -181.55), [[(-8, -207.5), (-7.17, -207.5), (-1.17, -200.0), (-1.17, -199), (-8, -199)], [(4.4, -199), (4.4, -200.0), (6.9, -201.4), (14, -202.9), (14, -199)]])
PIECES["Barrette_DC_Moins_r21"] = lambda: barrette_dc(19.83, 41.83, -185.3, -198.55, 28.83, 33.83, [(25.83, -212.5), (37.33, -212.5), (31.58, -204.5)], (24.33, -189.55), [[(33.2, -199), (33.2, -200.0), (35.6, -204.6), (43, -204.6), (43, -199)]])
if __name__ == "__main__":
    import scene_boites
    for n in (sys.argv[1:] or PIECES):
        s = sans_bulle(PIECES[n]()); BRepTools.Write_s(s, O+n+".brep"); L = solids(s); print(n, "solides", len(L), "valide", valide(s), "vol", round(volume(s), 1), "(avant", round(volume(orig(n)), 1), ")", [round(v, 2) for v in bbox(s)])
