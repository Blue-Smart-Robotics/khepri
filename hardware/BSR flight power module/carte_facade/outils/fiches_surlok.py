"""Fiches cable SurLok Plus 3,6 mm COUDEES (SLPHPM10BS..), modele SIMPLIFIE d'encombrement.
Cotes catalogue Amphenol, fiche coudee 3,6 mm : A 21,2 / B 48,6 / C 23,1 / D 16 (non legendees ; lues ici comme
A = diametre de la tete, B = longueur hors-tout depuis le bord oppose de la tete, C = hauteur de la tete depuis la face
d'accouplement, D = diametre du presse-etoupe). Cable 10 mm2 (~ diam. 8) montre sur 40 mm.
Repere identique aux embases : panneau a z 0, la fiche coiffe le corps avant (diam. 14) jusqu'a z 3, sortie du cable vers +x."""
import os, json
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_fiches_r11"
BASE = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\10_connecteurs\SurLok_simplifies"
os.makedirs(OUT, exist_ok=True)
A, B, C, D, Z0, CAB, LCAB = 21.2, 48.6, 23.1, 16.0, 4.65, 8.0, 40.0   # r11 : tete a 0,5 mm au-dessus des tetes de vis M3 de la platine (2,5 + 1,65 + 0,5)
ZC = Z0 + C - D / 2                       # axe du presse-etoupe
L_PE = B - A / 2                          # longueur du presse-etoupe depuis l'axe de la fiche
liste = []
for c in ("O", "B", "R"):
    n = f"Fiche_SLPHPM10BS{c}_coudee_r11"
    p = PartGen(n, base=BASE)
    p.sketch("front", [circ(0, 0, A / 2)], "Esquisse_Tete")
    p.extrude_z("Tete", Z0, Z0 + C)
    p.sketch("right", [circ(0, 0, D / 2, ZC)], "Esquisse_Presse_Etoupe")
    p.extrude_dir("Presse_etoupe", L_PE)
    p.sketch("right", [circ(0, 0, CAB / 2, ZC)], "Esquisse_Cable")
    p.extrude_off("Cable_10mm2", L_PE, LCAB)
    p.sketch("front", [circ(0, 0, 7.1)], "Esquisse_Logement_Corps_Embase")
    p.cut_z("Logement_corps_embase", Z0 - 0.1, 17.0)
    p.write(OUT); liste.append([n, c])
json.dump(liste, open(OUT + "/liste.json", "w")); print(liste, "ZC", ZC, "L_PE", L_PE)
