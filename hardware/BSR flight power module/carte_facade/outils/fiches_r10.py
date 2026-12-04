"""Fiches cable SurLok Plus r10, modeles SIMPLIFIES d'encombrement (en attendant les STEP Amphenol), meme repere que les
embases : panneau a z 0, cote accouplement vers +z, sortie coudee vers +x local.
Codification Amphenol (flyer SurLok Plus 3,6 mm, catalogue SurLok Plus) :
  3,6 mm  coudee  SLPHPM10BS<couleur><clavette>    droite  SLPHIPM10BS<couleur><clavette>   (cable 10 mm2)
  8 mm    coudee  SLPPB35BS<couleur><clavette>     droite  SLPIPB35BS<couleur><clavette>    (cable 35 mm2)
  clavette identique a l'embase (phases : 1 = 20 deg, 2 = 30 deg ; DC : 0 = 90 deg rouge, 1 = 180 deg noire).
Cotes : 3,6 mm, tete A 21,2 x C 23,1 (catalogue, comme la coudee r05) ; droite : presse-etoupe O16 sur 25 mm (estime).
8 mm (estime d'apres le corps avant O19 de l'embase) : tete O26 x 32, presse-etoupe O20, cable 35 mm2 O12 ;
coudee : sortie a 48 mm de l'axe ; droite : presse-etoupe sur 35 mm. La tete demarre a 0,5 mm au-dessus des tetes de vis de la platine (r11 : 3,6 mm Z0 4,65 ; 8 mm Z0 5,7)."""
import os, json
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_fiches_r11"
BASE = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\10_connecteurs\SurLok_simplifies"
os.makedirs(OUT, exist_ok=True)
LCAB = 40.0
TYPES = {   # nom : (couleurs, A tete, C tete, D presse-etoupe, cable, Z0 debut tete, logement (O, prof.), coudee: B, droite: long. PE)
    "36": dict(A=21.2, C=23.1, D=16.0, CAB=8.0, Z0=4.65, LOG=(14.2, 17.0), B=48.6, LPE=25.0),
    "80": dict(A=26.0, C=32.0, D=20.0, CAB=12.0, Z0=5.7, LOG=(19.2, 21.5), B=61.0, LPE=35.0)}
NOMS = [("Fiche_SLPHIPM10BS{c}_droite", "36", "droite", "OBR"),
        ("Fiche_SLPPB35BS{c}_coudee", "80", "coudee", "RB"),
        ("Fiche_SLPIPB35BS{c}_droite", "80", "droite", "RB")]
liste = []
for gabarit, t, forme, couleurs in NOMS:
    T = TYPES[t]
    for c in couleurs:
        n = gabarit.format(c=c) + "_r11"
        p = PartGen(n, base=BASE)
        p.sketch("front", [circ(0, 0, T["A"] / 2)], "Esquisse_Tete")
        p.extrude_z("Tete", T["Z0"], T["Z0"] + T["C"])
        if forme == "coudee":
            zc, lpe = T["Z0"] + T["C"] - T["D"] / 2, T["B"] - T["A"] / 2
            p.sketch("right", [circ(0, 0, T["D"] / 2, zc)], "Esquisse_Presse_Etoupe"); p.extrude_dir("Presse_etoupe", lpe)
            p.sketch("right", [circ(0, 0, T["CAB"] / 2, zc)], "Esquisse_Cable"); p.extrude_off("Cable", lpe, LCAB)
        else:
            z1 = T["Z0"] + T["C"]
            p.sketch("front", [circ(0, 0, T["D"] / 2)], "Esquisse_Presse_Etoupe"); p.extrude_z("Presse_etoupe", z1, z1 + T["LPE"])
            p.sketch("front", [circ(0, 0, T["CAB"] / 2)], "Esquisse_Cable"); p.extrude_z("Cable", z1 + T["LPE"], z1 + T["LPE"] + LCAB)
        p.sketch("front", [circ(0, 0, T["LOG"][0] / 2)], "Esquisse_Logement_Corps_Embase")
        p.cut_z("Logement_corps_embase", T["Z0"] - 0.1, T["LOG"][1])
        p.write(OUT); liste.append([n, c, t, forme])
json.dump(liste, open(OUT + "/liste_r10.json", "w")); print(liste)
