"""r12 : pneumatique de l'instrument (variometre et anemometre de la carte de controle).

Diametres retenus
- Exterieur (lignes du planeur) : tuyau d'instrument 5 mm interieur (PVC 5 x 8 Winter 9001, silicone 5 x 8), raccords
  du commerce en 3/16" ou 5 mm : embout cannele O5,6 / O4,6, 2 crans, 10 mm de long.
- Interieur : silicone 1/16" (1,6 x 3,2 mm). Honeywell conseille 1,68 mm interieur pour ses embouts radiaux O1,93
  (note TN 008283) ; toutes les cannelures interieures (traversees, cloches) sont donc a O1,93 comme celles du HSC.

Pieces (macros SolidWorks, repere aligne sur l'assemblage sauf le HSC qui est dans le repere des modeles 3D KiCad)
- Traversee_Pneumatique : traversee de cloison du fond arriere, laiton decollete. Repere : z 0 = face exterieure du fond,
  exterieur vers -z. Embout 5 mm dehors, collerette six pans 7 sur plats, joint plat, filetage M4 a travers le fond
  (6,1 mm), ecrou M4 mince dedans, epaulement, embout O1,93 dedans. Percage O2,5 puis O0,8.
- Joint_Traversee (nitrile O7,4 x O4,2 x 0,8) et Ecrou_M4_Mince (DIN 439, 7 sur plats x 2,2), meme repere.
- Cloche_MS5611_Statique (2 embouts : entree depuis la traversee Ps, sortie vers le port P-stat du HSC) et
  Cloche_MS5611_TE (1 embout) : repere = centre du capteur sur la face du circuit, x et z de l'assemblage, y vers le
  haut. Collees au Sikaflex sur le vernis, gorge a colle sous le pied, embouts vers le bord avant de la carte.
  Hauteur limitee par les condensateurs de la PMP au-dessus (PCR 100 uF a 2,19 mm du circuit, CP 10 x 10,5 a 4,5 mm).
- HSC_SMT_RR_Honeywell : modele 3D du capteur differentiel (HSCMRRN001PD2A3), repere KiCad (x, y = -Y empreinte,
  z hauteur), ports vers +y. Cotes du plan Honeywell « SMT RR » : corps 10 x 10, hauteur 6,99, axe des ports a 4,80,
  embouts 2 x O1,93 ; entraxe 4,0 et saillie 4,6 lus dans le plan sans legende : A VERIFIER sur le plan avant de
  figer l'empreinte (le sens du decalage de 0,8 mm de la paire de ports n'est pas modelise)."""
import os, json
from swgen import PartGen
from geo import loop, rect, rrect, circ
OUT = "/mnt/user-data/outputs/macros_pneu_r12"
BASE = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\11_pneumatique"
os.makedirs(OUT, exist_ok=True)
liste = []
def fini(p):
    p.write(OUT); liste.append(p.name)

# ---------------- Traversee de cloison ----------------
EXT_TIP, COL0, COL1 = -13.8, -3.8, -0.8           # bout de l'embout exterieur, collerette
FOND, NUT, SH0, SH1, TIP = 6.1, 2.2, 9.3, 10.3, 16.3
prof = [(1.25, EXT_TIP), (2.0, EXT_TIP), (2.8, -10.3), (2.2, -10.3), (2.8, -7.3), (2.3, -7.3), (2.3, COL1), (2.0, COL1),
        (2.0, SH0), (1.5, SH0), (1.5, SH1), (0.8, SH1), (0.8, 11.3), (0.965, 11.3), (0.8, 13.3), (0.965, 13.3),
        (0.7, TIP), (0.4, TIP), (0.4, 8.0), (1.25, 8.0)]
p = PartGen("Traversee_Pneumatique", base=BASE)
p.sketch("top", loop(prof, "xz") + [("CL", (0, 0, -100), (0, 0, 100))], "Esquisse_Profil_Traversee")
p.revolve("Corps_revolution")
AC = 7.0 / 3 ** 0.5
p.sketch("front", [("POLY", (0, 0, 0), (AC, 0, 0), 6)], "Esquisse_Six_Pans_7")    # plats horizontaux
p.extrude_z("Collerette_six_pans_7", COL0, COL1)
p.sketch("front", [circ(0, 0, 1.25)], "Esquisse_Percage_Collerette")
p.cut_z("Percage_collerette", COL0 - 0.1, COL1 + 0.1)
fini(p)
p = PartGen("Joint_Traversee", base=BASE)
p.sketch("front", [circ(0, 0, 3.7), circ(0, 0, 2.1)], "Esquisse_Joint")
p.extrude_z("Joint_plat_nitrile", COL1, 0.0)
fini(p)
p = PartGen("Ecrou_M4_Mince", base=BASE)
p.sketch("front", [("POLY", (0, 0, 0), (AC, 0, 0), 6), circ(0, 0, 2.0)], "Esquisse_Ecrou")
p.extrude_z("Ecrou_DIN439_M4", FOND, FOND + NUT)
fini(p)

# ---------------- Cloches des MS5611 ----------------
YB = 2.3                                    # axe des embouts au-dessus du circuit
def barbe(p, xb, i):
    """embout O1,93 d'axe // z en (xb, YB), du flanc avant du bossage (z 4,6) jusqu'a z 9,6, percage O0,8"""
    pr = [(0.4, 4.4), (1.2, 4.4), (1.2, 5.1), (0.8, 5.1), (0.8, 5.6), (0.965, 5.6), (0.8, 7.3), (0.965, 7.3), (0.7, 9.6), (0.4, 9.6)]
    pts = [(YB + r, z) for r, z in pr]
    plane = None
    if abs(xb) > 1e-6:
        plane = f"Plan_embout_{i}"; p.plane_offset(plane, "right", abs(xb), flip=xb < 0)
    p.sketch("right", loop(pts, "yz") + [("CL", (0, YB, -100), (0, YB, 100))], f"Esquisse_Embout_{i}", plane_feat=plane)
    p.revolve(f"Embout_O1_93_{i}")
def cloche(nom, xs):
    p = PartGen(nom, base=BASE)
    p.sketch("top", rrect(-4.3, -5.3, 4.3, 5.6, 1.0, "xz"), "Esquisse_Pied")
    p.extrude_dir("Pied_de_collage", 0.6)
    p.sketch("top", rrect(-3.05, -4.05, 3.05, 4.6, 0.6, "xz"), "Esquisse_Corps")
    p.extrude_dir("Corps", 1.9)
    p.sketch("top", rect(-3.25, 1.6, 3.25, 4.6, "xz"), "Esquisse_Bossage")
    p.extrude_dir("Bossage_embouts", 3.5)
    p.sketch("top", rect(-1.85, -2.85, 1.85, 2.85, "xz"), "Esquisse_Logement_Capteur")
    p.cut_off("Logement_capteur", 1.3, 1.3)
    p.sketch("top", rect(-2.6, 2.5, 2.6, 3.9, "xz"), "Esquisse_Chambre_Embouts")
    p.cut_off("Chambre_embouts", 2.9, 2.9)
    p.sketch("top", rect(-3.7, -4.45, 3.7, 5.0, "xz") + rect(-3.1, -3.85, 3.1, 4.4, "xz"), "Esquisse_Gorge_Colle")
    p.cut_off("Gorge_a_Sikaflex", 0.4, 0.4)
    for i, xb in enumerate(xs, 1):
        barbe(p, xb, i)
    p.sketch("front", [circ(xb, YB, 0.4) for xb in xs], "Esquisse_Percages_Embouts")
    p.cut_z("Percages_vers_chambre", 3.7, 4.7)
    fini(p)
cloche("Cloche_MS5611_Statique", [1.9, -1.9])    # 1 : entree (traversee Ps), 2 : sortie vers P-stat du HSC
cloche("Cloche_MS5611_TE", [0.0])

# ---------------- HSC SMT RR (repere KiCad) ----------------
p = PartGen("HSC_SMT_RR_Honeywell", base=BASE)
p.sketch("front", rect(-5.0, -5.0, 5.0, 5.0), "Esquisse_Corps")
p.extrude_z("Corps", 0.25, 6.77)
p.sketch("front", [it for c in (-3.81, -1.27, 1.27, 3.81) for sx in (1, -1) for it in rect(sx * 4.9, c - 0.23, sx * 6.675, c + 0.23)], "Esquisse_Pattes")
p.extrude_z("Pattes_8x0_46", 0.0, 0.3)
PX, PZ = 2.0, 4.80
RF = 2.19                                        # fourreaux O4,38 : entraxe 4 < 4,38, un seul contour oblong
p.sketch("top", loop([(-PX, PZ - RF), (PX, PZ - RF), ("A", (PX + RF, PZ), (PX, PZ + RF)), (-PX, PZ + RF), ("A", (-PX - RF, PZ), (-PX, PZ - RF))], "xz"), "Esquisse_Fourreaux_Ports")
p.extrude_off("Fourreaux_ports", 3.0, 2.0)
p.sketch("top", [circ(sx * PX, 0.0, 0.965, PZ) for sx in (1, -1)], "Esquisse_Embouts")
p.extrude_off("Embouts_O1_93", 5.0, 4.6)
p.sketch("top", [circ(sx * PX, 0.0, 0.4, PZ) for sx in (1, -1)], "Esquisse_Percages")
p.cut_off("Percages_ports", 9.7, 5.0)
fini(p)
json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
