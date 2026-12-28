# -*- coding: utf-8 -*-
"""montage_complet.py <rapport.md> : rejoue tout le montage, dans l'ordre de la notice, avec les formes exactes.
Pour chaque piece : le trajet de pose (balayage), puis la place de l'outil sur chaque vis. Les fils sont souples : ils ne sont pas testes comme obstacles."""
from trajet import *
import sys, time
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder; from OCP.gp import gp_Ax2
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
sys.path.insert(0, "/home/claude/work/cad3"); import cache as ca
Z, Y, X = (0, 0, 1), (0, 1, 0), (1, 0, 0); m = lambda v: tuple(-a for a in v); RAP = []; t0 = time.time(); KO = []
def cond(L, f): return [p for p in L if f(boite(p["s"]))]
def outil_(p, u, d, L, n=[10**7]):
    n[0] += 1; return dict(nom="outil", court="outil", s=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*[float(v) for v in p]), gp_Dir(*[float(v) for v in u])), d/2, L).Shape(), i=n[0], src="outil")
I25 = g("Insert_M2_5_L4$"); VF = g("Vis_F_M2_5x6$"); V8 = g(".*Vis_M4x8_ISO7380"); PILE = g("Vis_M4x6_ISO7380_Pile")
# ce qui doit se toucher : filets, serrages, encliquetages
VOULU = [("Vis_Phase", "REDCUBE"), ("Vis_", "Dissipateur"), ("Vis_", "Insert"), ("Vis_", "Entretoise_M3"), ("Vis_M2x4", "Support_Ecran"), ("Vis_M4x8", "Capot_Facade"), ("Vis_M4x6", "Barrette_DC"), ("Ecrou_M8", "SLPIRB"), ("Rotor", "MountBase"), ("Support_Ecran", "MountBase"), ("Ventilateur", "Cadre"), ("Berceau", "pmp_khepri_PCB"), ("Vis_F_M2_5", ".*"), ("Ecrou_Canon", "CK_7101"), ("Cache_", "Cache_"), ("Ecrou_Cache", "Vis_Cache"), ("Vis_Cache", "Ecrou_Cache"), ("Vis_Cache", "Cache_"), ("Vis_M4x6", "REDCUBE")]
def pose(etape, titre, mob, pos, env, geste, outil=None, retrait=1.0, seuil=.05):
    R = {k: v for k, v in essai(mob, [e for e in env if e not in mob], pos, tait=True, seuil=seuil).items() if not any(re.match(a, k[0]) and re.match(b, k[1].split("/")[-1]) for a, b in VOULU)}; ko = [f"{k[0]} / {k[1].split('/')[-1]} ({v[0]:.2f} mm³)" for k, v in R.items()]
    if outil:
        u, d, L = outil
        for v in mob:
            w = dict(u) if False else (u(v) if callable(u) else np.array(u, float)); b = boite(v["s"]); c = (b[:3]+b[3:])/2; k = np.argmax(np.abs(w)); q = c+w*((b[3+k] if w[k] > 0 else b[k])-c[k])/w[k]
            Q = essai([outil_(q-w*retrait, w, d, L)], [e for e in env+mob if e is not v and not re.match("SLPHIRM|SLPIRB|Vis_|Ecrou", e["court"]) or (e in mob and e is not v)], [(0, 0, 0)], tait=True, seuil=.05)
            ko += [f"outil sur {v['court']} / {a[1].split('/')[-1]} ({z[0]:.1f} mm³)" for a, z in Q.items()]
    env.extend([p for p in mob if p not in env]); RAP.append((etape, titre, len(mob), geste, "oui" if not ko else "NON : "+" ; ".join(ko[:4]))); print(f"{time.time()-t0:5.0f} s  {etape:<9s} {titre:<46s} {len(mob):4d}  {geste:<44s} {'libre' if not ko else ko[:4]}", flush=True)
    if ko: KO.append((titre, ko))
# lettres gravees (0,4 mm de profondeur) sans effet sur le montage : formes sans lettres, pour le temps de calcul
from OCP.BRepTools import BRepTools; from OCP.BRep import BRep_Builder; from OCP.TopoDS import TopoDS_Shape
_c = TopoDS_Shape(); BRepTools.Read_s(_c, "/home/claude/work/cad3/capot_sans_lettres.brep", BRep_Builder()); g("Capot_Facade_Octo")[0]["s"] = _c
# ================================================================ facade
F = list(g(src="carte_facade")); pose("3 Façade", "socle du moteur", g("MountBase"), droit(Z, 30), F, "par l'avant"); pose("3 Façade", "stator", g("Stator"), droit(Z, 30), F, "par l'avant"); pose("3 Façade", "3 vis M1,6 × 10", g("Vis_M1_6x10"), droit(m(Z), 25), F, "par l'arrière", (m(Z), 3, 60))
sw = [p for p in F if p["court"].startswith("CK_7")]; F2 = [p for p in F if p not in sw]
pose("3 Façade", "capot de façade, antenne collée", g("Capot_Facade_Octo", "Insert_M2_L3", "Antenne_2G4")+cond(I25, lambda b: b[2] > 0), droit(Z, 30), F2, "par l'avant, leviers au milieu"); F = F2+sw
pose("3 Façade", "guide de lumière", g("Guide_Lumiere"), droit(Z, 20), F, "par l'avant"); pose("3 Façade", "dalle 1,64\"", g("MS-DO0164"), droit(Z, 20), F, "par l'avant, nappe déjà sur J9")
pose("3 Façade", "plaque de fond", g("Plaque_Fond_Octo"), droit(m(Z), 25), F, "par l'arrière"); pose("3 Façade", "haut-parleur dans sa bague", g("Haut_Parleur"), droit(m(Z), 25), F, "par l'arrière"); pose("3 Façade", "4 vis M2 × 8", g("Vis_M2x8"), droit(m(Z), 20), F, "par l'arrière", (m(Z), 3, 60))
pose("3 Façade", "anneau LED", g(src="carte_led_anneau"), droit(Z, 30), F, "par l'avant")
pose("3 Façade", "rotor", g("Rotor$"), droit(Z, 40), F, "par l'avant")
# module ecran, monte sur table : il ne se clipse qu'a la fin, par l'avant
M = list(g("Support_Ecran")); pose("3 Module écran", "carte ronde sur son support", g(src="ecran_rond"), droit(Z, 30), M, "sur table"); pose("3 Module écran", "3 vis M2 × 4", g("Vis_M2x4"), droit(Z, 20), M, "par l'avant", (Z, 3, 60))
pose("3 Module écran", "entretoise puis dalle ronde", g("Entretoise_Ecran")+g("Dalle_AMOLED"), droit(Z, 20), M, "sur table")
# ================================================================ base
B = list(g("Dissipateur")); pose("4 Base", "tôle du bas", g("Tole_Demi_Octo_Bas"), droit(m(Y), 90, 1), B, "par-dessous (ou dissipateur par-dessus)"); pose("4 Base", "3 vis du flanc", cond(VF, lambda b: b[0] > 50 and -12 < b[1] and b[4] < -4 and -200 < b[2] < -70), droit(X, 15), B, "par la droite", (X, 4, 60), -.05)
pose("4 Base", "6 prises de phase", g("SLPHIRMTPS"), droit(m(Y), 80, 1), B, "par-dessous"); pose("4 Base", "12 vis M3 × 8", cond(g("Vis_M3x8_ISO7380"), lambda b: b[4] < -5), droit(m(Y), 60, 1), B, "par-dessous", (m(Y), 3, 90))
pose("5 Drive", "2 mousses, pâte thermique, rondelles isolantes", g("Mousse_Thermique", "Pate_Thermique", "Rondelle_Isolante"), droit(Y, 20), B, "par-dessus")
pose("5 Drive", "BSR Drive avec ses 4 fiches", g(src="bsr_drive")+[p for p in g("REDCUBE") if p["src"] != "carte_controle"]+g(r"F_W10.*fiche", r"F_W11.*fiche", r"F_W05.*fiche_J29", r"F_W06.*fiche_J3$"), droit(Y, 60, 1), B, "par-dessus"); pose("5 Drive", "7 vis M3 × 8", g("Vis_Drive_M3x8"), droit(Y, 25), B, "par-dessus", (Y, 3, 90)); pose("5 Drive", "3 entretoises de 14 mm", g("Entretoise_M3_MF"), droit(Y, 25), B, "par-dessus")
for p in g("Entretoise_M3_MF"):
    b = boite(p["s"]); R = essai([outil_(((b[0]+b[3])/2, b[4]-9, (b[2]+b[5])/2), Y, 8, 80)], [e for e in B if e is not p], [(0, 0, 0)], tait=True); 
    if R: KO.append(("douille entretoise", list(R)))
pose("5 Drive", "6 entretoises cuivre et 6 barrettes", g("Entretoise_Phase_Cu")+g("Barrette_Phase"), droit(Y, 25), B, "par-dessus"); pose("5 Drive", "6 écrous M6 à collet", g("Ecrou_M6"), droit(Y, 25), B, "par-dessus", (Y, 14, 80)); pose("5 Drive", "6 rondelles M5", g("Rondelle_M5"), droit(Y, 25), B, "par-dessus"); pose("5 Drive", "6 vis M5 × 8", g("Vis_Phase"), droit(Y, 25), B, "par-dessus", (Y, 3, 90))
pose("6 Contrôle", "montant avant", g("Montant_Avant"), droit(Z, 40), B, "par l'avant"); pose("6 Contrôle", "2 vis M3 × 10", g("Vis_M3x10_Montant"), droit(Z, 25), B, "par l'avant", (Z, 3, 90)); pose("6 Contrôle", "guide de nappe", g("Guide_Nappe"), droit(Z, 30), B, "par l'avant"); pose("6 Contrôle", "vis fraisée M3 × 8", g("Vis_F_M3x8_Guide"), droit(Z, 25), B, "par l'avant", (Z, 3, 90))
pose("6 Contrôle", "carte de contrôle équipée", g(src="carte_controle")+g("Entretoise_M3_FF", "Cloche")+cond(g("Vis_M3x6_ISO7380$"), lambda b: b[1] < 14.5)+g(r"F_W18.*fiche", r"F_W05.*fiche_J30", r"F_W06.*fiche_J31"), [(0, .1, -z) for z in np.arange(.5, 5.1, .5)]+[(0, y, -5) for y in np.arange(.5, 60, .5)], B, "5 mm en arrière, descendre, avancer"); pose("6 Contrôle", "3 vis M3 × 6", g("Vis_M3x6_Controle"), droit(Y, 30), B, "par-dessus", (Y, 3, 90))
C = list(g("Cadre_Ventilateur"))+cond(I25, lambda b: -14 < b[2] and b[5] < -7); V = g("Ventilateur"); pose("6 Contrôle", "ventilateur clipsé dans son cadre", V, droit(m(Z), 40), C, "par l'arrière du cadre, 4 crochets"); pose("6 Contrôle", "cadre et ventilateur", C, droit(Y, 95), B, "par-dessus")
FA = [p for p in F]+g(r"F_W12.*fiche", r"F_W03.*fiche_J102", r"F_W01.*fiche_J101", r"F_W02.*fiche_J107"); pose("7 Façade", "module façade", FA, droit(Z, 40), B, "par l'avant")
# ================================================================ arriere, sur table
A = g("Fond_Arriere_Octo", "Insert_M4_L5")+cond(I25, lambda b: b[5] < -220); pose("8 Arrière", "3 boîtiers Deutsch", g("DTM04"), droit(m(Z), 60, 1), A, "par l'extérieur"); pose("8 Arrière", "bride basse", g("Bride_DTM_basse", "Insert_M3_basse"), droit(m(Y), 60), A, "par-dessous"); pose("8 Arrière", "bride haute", g("Bride_DTM_haute", "Insert_M3_haute"), droit(Y, 60), A, "par-dessus, avant les prises du bus")
pose("8 Arrière", "8 vis M3 × 10", g("Vis_M3x10_haute", "Vis_M3x10_basse"), droit(Z, 30), A, "par l'intérieur", (Z, 3, 90)); pose("8 Arrière", "3 traversées et joints", g("Joint_Traversee", "Traversee"), droit(m(Z), 40, 1), A, "par l'extérieur"); pose("8 Arrière", "3 écrous M4", g("Ecrou_M4"), droit(Z, 20), A, "par l'intérieur")
pose("8 Arrière", "2 prises du bus", g("SLPIRBTPS"), droit(m(Z), 80, 1), A, "par l'extérieur"); pose("8 Arrière", "8 vis M4 × 8", cond(V8, lambda b: b[5] < -200), droit(m(Z), 30), A, "par l'extérieur", (m(Z), 4, 60))
pose("8 Arrière", "2 barrettes DC, 6 vis M4 × 6 déjà dedans", g("Barrette_DC_", "Vis_BusDC"), droit(Z, 60, 1), A, "par l'intérieur"); pose("8 Arrière", "cosses M8", g("Cosse_M8"), droit(Z, 30), A, "par l'intérieur"); pose("8 Arrière", "2 écrous M8", g("Ecrou_M8"), droit(Z, 30), A, "douille de 13 courte", (Z, 17.5, 30))
pose("9 Pose arrière", "ensemble arrière dans la tôle", A, [(0, y, 0) for y in np.arange(.2, 3.51, .2)]+[(0, 3.5, -z) for z in np.arange(1, 91, 1)], B, "3,5 mm plus haut, glisser, descendre")
for v in g("Vis_BusDC"):
    b = boite(v["s"]); x, z = (b[0]+b[3])/2, (b[2]+b[5])/2; ok = [(i, az) for i in (0, 10, 15, 20) for az in range(0, 360, 30) if not essai([outil_((x, b[4]-1.2, z), (np.sin(np.radians(i))*np.cos(np.radians(az)), np.cos(np.radians(i)), np.sin(np.radians(i))*np.sin(np.radians(az))), 2.9, 45)], [e for e in B if e is not v], [(0, 0, 0)], tait=True, seuil=.1)]
    RAP.append(("9 Pose arrière", f"clé à boule sur la vis x {x:.0f}, z {z:.0f}", 1, f"clé inclinée de {ok[0][0]}°" if ok else "aucune", "oui" if ok else "NON")); print("   cle", round(x), round(z), ok[:2]); KO.extend([] if ok else [("cle bus", x)])
pose("9 Pose arrière", "rondelles de JB1 et JB2", g("Rondelles_JB"), droit(Y, 9), B, "à la pince, sous la semelle haute")
for q in ("Plus", "Moins"):
    c = g("Cosse_M4_"+q); E = [e for e in B if not e["court"].startswith("Rondelles_JB")]
    L_ = [az for az in range(0, 360, 15) if not essai(c, E, [(np.cos(np.radians(az))*s_, .5, np.sin(np.radians(az))*s_) for s_ in np.arange(.5, 16, .5)], tait=True, seuil=.05)]
    RAP.append(("9 Pose arrière", f"cosse M4 {'+' if q == 'Plus' else '−'}", 2, "à la pince, glissée dans l'axe de son fil", "oui" if L_ else "NON")); print("   cosse", q, L_); KO.extend([] if L_ else [("cosse", q)])
B += [p for p in g("Cosse_M4") if p not in B]; pose("9 Pose arrière", "2 vis M4 × 6 (JB1, JB2)", cond(PILE, lambda b: b[4] < 30), droit(Y, 30), B, "par-dessus", (Y, 4, 90)); B += g("Raccord_T")+g(r"F_W09.*fiche", r"F_W07.*fiche_J24", r"F_W1[56].*fiche", r"F_W08.*fiche", r"F_W01.*fiche_J20", r"F_W02.*fiche_J29$")
piv = (13, 31.86, -46.4); a = 4.5; pose("10 PMP", "carte de charge", g(src="carte_pmp")+g(r"F_W07.*fiche_J8"), [(0, 0, 0, X, piv, t) for t in np.arange(.25, a+.01, .25)]+[(0, 0, -z, X, piv, a) for z in np.arange(.5, 4.01, .5)]+[(0, y, -4, X, piv, a) for y in np.arange(.5, 40, .5)], B, "en biais (4,5°), avant dans la rainure, rabattre"); pose("10 PMP", "2 vis M4 × 6", cond(PILE, lambda b: b[4] > 30), droit(Y, 30), B, "par-dessus", (Y, 4, 90))
pose("11 Cellules", "tiroir", g("Berceau"), droit(Y, 30, .25), B, "clipsé par-dessus"); pose("11 Cellules", "2 vis M3 × 6", g("Vis_M3x6_PMP"), droit(Y, 30), B, "par-dessus", (Y, 3, 90)); pose("11 Cellules", "2 cellules et leurs circuits", g("Cellule", "Circuit_PCM"), droit(Y, 30), B, "par-dessus")
pose("13 Fermeture", "tôle du haut", g("Tole_Demi_Octo_Haut"), droit(Y, 90, 1), B, "par-dessus")
N8 = [np.array([np.cos(t), np.sin(t), 0]) for t in np.radians(range(0, 360, 45))]; nb = 0
for v in [v for v in VF if v not in B]:
    b = boite(v["s"]); c = (b[:3]+b[3:])/2-np.array([17.33, 0, 0]); c[2] = 0; u = min(N8, key=lambda q: abs(q@c-38.4) if (np.abs(np.abs(q)-.70711) < .01).any() == (abs(b[3]-b[0]-6.0) > .05 and abs(b[4]-b[1]-6.0) > .05) else 99)
    R = {k: x for k, x in essai([v], [e for e in B if e is not v], droit(tuple(u), 15), tait=True, seuil=.05).items() if not k[1].startswith("Insert")}
    if R: KO.append(("vis fraisee", b.round(1).tolist(), list(R)))
    nb += 1; B.append(v)
RAP.append(("13 Fermeture", f"{nb} vis fraisées M2,5 × 6", nb, "perpendiculaires à chaque pan", "oui" if not any(k[0] == "vis fraisee" for k in KO) else "NON"))
# levier de la coupure : modele soude levier en haut (MARCHE) ; memes formes levier au milieu et en bas
T = g("Tableau_de_bord"); s7 = g("CK_7101_SYC")[0]
def lev_(a, i): return dict(s7, s=ca.fuse(ca.move(ca.corps(), ca.P0[0], ca.P0[1], 0), ca.levier_monde(a)), i=10**8+i)
bas = lev_(-ca.TH, 0); mil = lev_(0, 1)
pose("13 Fermeture", "instrument dans le tableau", B, droit(m(Z), 60, 1), list(T), "par l'arrière, levier de coupure en haut (MARCHE)"); B += T
pose("13 Fermeture", "4 vis M4 × 8", cond(V8, lambda b: b[5] > 5), droit(Z, 30), B, "par l'avant", (Z, 4, 90))
pose("14 Bouton", "bande diffusante", g("Bande_LED"), droit(Z, 30), B, "par l'avant, sur le tableau"); pose("14 Bouton", "bague et sa fourche, déjà assemblées", g("Bague_Rotative", "RotorSpacer"), droit(Z, 40), B, "par l'avant, pressées sur le rotor")
fi = g(r"F_W03.*fiche_J2$"); cf = boite(fi[0]["s"]); cf = tuple((cf[:3]+cf[3:])/2); E2 = [p for p in M if "SM08B" not in p["court"]]
pose("14 Bouton", "fiche GH 8 : enfoncée dans J2", fi, [(0, -y, 0) for y in np.arange(.25, 3.01, .25)], E2, "module tenu devant la bague"); pose("14 Bouton", "fiche GH 8 : entrée par la fenêtre du support", fi, [(0, -3.45, -.4*i, X, cf, 2*i) for i in range(1, 9)]+[(0, -3.45-min(.8, .2*z), -3.2-z, X, cf, 16) for z in np.arange(0, 12, .5)], list(M), "par derrière, en biais ; frôle la coque de la prise USB-C (0,2 mm³ de la boîte simplifiée de la fiche) : à essayer sur le premier exemplaire", seuil=.25)
pose("14 Bouton", "module écran clipsé", M+fi, droit(Z, 40), B, "par l'avant, pousser jusqu'au clic"); S = [p for p in B if p is not s7]+[mil]
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
pose("15 Cache", "embase du cache", g("Cache_Embase"), droit(Z, 30), S, "par l'avant, ergot dans son trou"); pose("15 Cache", "écrou du canon", g("Ecrou_Canon"), droit(Z, 30), S, "par l'avant")
tube = BRepAlgoAPI_Cut(BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(ca.P0[0], ca.P0[1], 13.6), gp_Dir(0, 0, 1)), 6.0, 60).Shape(), BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(ca.P0[0], ca.P0[1], 10), gp_Dir(0, 0, 1)), 4.65, 90).Shape()).Shape()
Q = essai([dict(nom="cle", court="clé à tube Ø12", s=tube, i=5*10**8, src="outil")], S, [(0, 0, 0)], tait=True, seuil=.05); print("cle a tube", Q); RAP.append(("15 Cache", "clé à tube de 8, Ø 12 mm au plus, sur l'écrou", 1, "avant le couvercle", "oui" if not Q else "NON")); KO.extend([("cle a tube", list(Q))] if Q else [])
hg = (0, ca.P0[1]+ca.HY, ca.P0[2]+ca.HZ); B += [p for p in S if p not in B and p is not mil]; HX = [p for p in B if p is not s7]; C_ = g("Cache_Couvercle"); C90 = [dict(C_[0], s=ca.monde(ca.couvercle(), 90), i=10**8+5)]
pose("15 Cache", "couvercle, présenté ouvert à 90°", C90, droit(Z, 30), HX+[s7], "par l'avant"); HX = [p for p in HX if p not in C90]
pose("15 Cache", "vis M2 × 16 de la charnière", g("Vis_Cache"), droit(X, 25), HX+C90+[s7], "par la droite", (X, 2.5, 60)); HX = [p for p in HX if p not in C90]
pose("15 Cache", "écrou frein M2", g("Ecrou_Cache"), droit(m(X), 12), HX+C90+[s7], "par la gauche"); HX = [p for p in HX if p not in C90]
for nom_, lv, ang_ in (("MARCHE", s7, range(4, 97, 4)), ("COUPURE", bas, range(60, 97, 4))):
    Q = essai(C_, [p for p in B if p is not s7]+[lv], [(0, 0, 0, X, hg, -t) for t in ang_], tait=True, seuil=.05); Q = {k: v for k, v in Q.items() if not re.match("Cache_|Vis_Cache|Ecrou_Cache", k[1].split("/")[-1])}; print("couvercle, levier", nom_, Q)
    RAP.append(("15 Cache", f"couvercle rouge, levier sur {nom_}, ouverture {ang_[0]} à 96°", 1, "bascule vers le haut, au-dessus du tableau", "oui" if not Q else "NON")); KO.extend([("couvercle "+nom_, list(Q))] if Q else [])
B += g("Cache_Couvercle", "Vis_Cache", "Ecrou_Cache"); ci = ca.cinematique(); print(ci); ok = all(not v["ouverture"] and v["ferme_jeu"] > .5 and v["centre"] > .5 and v["coupure"] > .5 for v in ci[0].values()); RAP.append(("15 Cache", "le cache ne se ferme que levier sur MARCHE", 1, "coupe plane, course de 10 à 15°", "oui" if ok else "NON")); KO.extend([] if ok else [("cinematique", ci)])
# ================================================================ r24 : carte microSD, bouton tourne au repere
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
def libre(nom, forme, sens, axe):
    c = [dict(nom=nom, court=nom, s=forme, i=2*10**8+len(RAP), src="essai")]; bg = g("Bague_Rotative")[0]; E = [p for p in B if p is not bg and not re.search("microSD|BAT-HLD|BatteryHolder", p["nom"])]; L = []
    for az in range(0, 360, 5):
        t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), np.radians(az)); q = dict(bg, s=BRepBuilderAPI_Transform(bg["s"], t, True).Shape(), i=3*10**8+az)
        if not essai(c, E+[q] if az in (axe, axe-5, axe+5) else [q], [(0, sens*v, 0) for v in np.arange(0, 32, .5)], tait=True, seuil=.01): L.append(az)
    tourne = not essai(c, [bg], [(0, 0, 0, Z, (0, 0, 0), t) for t in range(0, 360, 10)], tait=True, seuil=.01); ok = L == [axe % 360] and tourne; print(nom, "passe aux angles", L, "bague libre une fois en place", tourne); RAP.append(("16 Au sol", nom, 1, f"à la pince fine, repère du bouton {'en haut' if sens > 0 else 'en bas'} ; bloquée aux autres angles (essai tous les 5°)", "oui" if ok else "NON"))
    if not ok: KO.append((nom, L))
from OCP.gp import gp_Ax1
libre("carte microSD", BRepPrimAPI_MakeBox(gp_Pnt(-5.44, 6.56, 29.6), gp_Pnt(5.56, 21.56, 30.7)).Shape(), 1, 0)
pose("3 Écran", "pile CR1220, avant l'entretoise et la dalle", [dict(nom="pile", court="pile CR1220", s=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(.25, -12.99, 29.0), gp_Dir(0, 0, 1)), 6.25, 2.0).Shape(), i=4*10**8, src="essai")], [(0, -v, 0) for v in np.arange(.5, 32, .5)], [p for p in g(src="ecran_rond")+g("Support_Ecran_175", "Vis_M2x4_Ecran") if not re.search("BAT-HLD", p["nom"])], "glissée depuis le bord de la carte")
# ================================================================ rien d'oublie
faits = {p["i"] for p in B} | {p["i"] for p in F} | {p["i"] for p in M}; reste = [p["court"] for p in P if p["i"] not in faits and not p["court"].startswith(("F_", "Fiche_SLP", "Collier", "Nappe", "NanoFit", "Insert_M2_L3", "Marquage_Blanc"))]; print("pieces non posees :", reste[:20]); print("ECHECS", KO)
if len(sys.argv) > 1:
    with open(sys.argv[1], "w") as f:
        f.write("# Contrôle du montage, pièce par pièce (r28)\n\nChaque pièce est amenée à sa place le long du trajet indiqué, avec les formes CAO exactes, contre tout ce qui est déjà monté. Pour chaque vis, un cylindre au diamètre de l'outil vérifie qu'on peut la serrer. Les fils sont souples : seules leurs fiches sont testées.\n\nScript : [`../outils/montage/montage_complet.py`](../outils/montage/montage_complet.py). **C'est un calcul, pas un essai :** aucun exemplaire n'a encore été monté.\n\n| Étape de la notice | Pièce | Corps | Trajet essayé | Passe |\n|---|---|---|---|---|\n")
        for r in RAP: f.write("| "+" | ".join(str(x) for x in r)+" |\n")
    print("rapport", len(RAP), "lignes")
