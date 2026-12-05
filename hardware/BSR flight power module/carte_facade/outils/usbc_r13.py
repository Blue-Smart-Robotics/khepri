"""r13 : USB-C de la PMP ramenee en facade (prise sur la carte facade, faisceau de 6 fils jusqu'a la PMP).

Pieces neuves (macros SolidWorks, dossier 12_usb_c)
- GCT_USB4725_encombrement : prise USB-C verticale CMS IP67 (5 A / 48 V / 240 W). Plan GCT incomplet : encombrement
  provisoire (pattes 11,4 x 7,5, coque 8,94 x 3,26 jusqu'a 6,55 mm, collerette de joint 10,4 x 4,8 sous le capot).
  Repere des modeles 3D KiCad (x, y = -Y empreinte, z = hauteur au-dessus du circuit) ; dans l'assemblage : translation
  (34 ; -27 ; 0), J105 de la carte facade a (166,67 ; 127) KiCad.
- NanoFit_2x3_accouple_encombrement : connecteur fil a fil Molex Nano-Fit 2 x 3 (fiche cote facade, embase cote PMP),
  boite d'encombrement du couple accouple, dans la fente entre ventilateur et dissipateur, cote droit (repere assemblage).
- Faisceau_USB_C : trace du faisceau (6 fils : 2 x AWG20 VBUS / GND, 4 x AWG26 CC1 CC2 D+ D-, PTFE), en prismes
  (repere assemblage) : sortie des pastilles J106 a travers la plaque de fond, devant le ventilateur (entre les bossages
  de vis de tole du pan bas droit et du flanc droit), plongee dans le haut du coin bas droit (entre le crochet du cadre
  et la vis du flanc droit), montee le long du flanc droit dans la fente ventilateur / dissipateur, connecteur Nano-Fit,
  puis sous le coin avant droit de la PMP jusqu'aux pastilles J10 (fils inseres par-dessous).

Reprises de pieces existantes (02_reconstruction, macros d'edition qui ouvrent la piece et ajoutent les fonctions)
- Capot_Facade_Octo : bossage sous le plateau (z 6,6 -> 8) autour de la prise, logement du surmoulage de la fiche
  12,8 x 7 (z 7,3 -> 12), ouverture 10 x 4 de la coque (levre de 0,7 mm sur laquelle appuie le joint de la prise).
- Plaque_Fond_Octo : passage des fils de J106, 10,6 x 5,7."""
import os, math, json
from swgen import PartGen, f as F
from geo import loop, rect, rrect, circ
OUT = "/mnt/user-data/outputs/macros_usbc_r13"
BASE = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\12_usb_c"
NAT = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction"
os.makedirs(OUT, exist_ok=True)
liste = []

class PartEdit(PartGen):
    """ouvre une piece existante, ajoute des fonctions, enregistre (piece + STEP)"""
    def macro(self):
        s = PartGen.macro(self)
        prt = f"{self.base}\\{self.name}.SLDPRT"
        new = ("    Set Part = swApp.OpenDoc6(\"" + prt + "\", 1, 1, \"\", e1, w1)\n"
               "    If Part Is Nothing Then\n        Lg \"FAIL|open\"\n        Exit Sub\n    End If\n"
               "    swApp.ActivateDoc3 Part.GetTitle, False, 0, e1\n"
               "    Lg \"init|vol=\" & Format(Vol(), \"0.000\") & \"|box=\" & BoxStr()")
        old = "    Set Part = swApp.NewDocument(swApp.GetUserPreferenceStringValue(8), 0, 0, 0)\n    If Part Is Nothing Then\n        Lg \"FAIL|newdoc\"\n        Exit Sub\n    End If"
        assert old in s
        s = s.replace(old, new)
        old2 = f'    bb = Part.Extension.SaveAs("{prt}", 0, 1, Nothing, e1, w1)'
        assert old2 in s
        s = s.replace(old2, "    Part.ForceRebuild3 False\n    bb = Part.Save3(1, e1, w1)")
        return s

def fini(p):
    p.write(OUT); liste.append(p.name)

def stade(cx, cy, L, H):
    """oblong L x H (L > H) d'axe x"""
    r = H / 2; a = L / 2 - r
    return loop([(cx - a, cy - r), (cx + a, cy - r), ("A", (cx + a + r, cy), (cx + a, cy + r)), (cx - a, cy + r),
                 ("A", (cx - a - r, cy), (cx - a, cy - r))], "xy")

# ---------------- prise USB-C (repere KiCad) ----------------
p = PartGen("GCT_USB4725_encombrement", base=BASE)
p.sketch("front", rect(-5.7, -3.75, 5.7, 3.75), "Esquisse_Pattes")
p.extrude_z("Pattes_CMS_enveloppe", 0.0, 0.4)
p.sketch("front", rrect(-4.8, -2.3, 4.8, 2.3, 1.0), "Esquisse_Corps")
p.extrude_z("Corps", 0.4, 5.6)
p.sketch("front", stade(0, 0, 8.94, 3.26), "Esquisse_Coque")
p.extrude_z("Coque_8_94x3_26", 0.4, 6.55)
p.sketch("front", rrect(-5.2, -2.4, 5.2, 2.4, 2.0) + stade(0, 0, 8.94, 3.26), "Esquisse_Collerette_Joint")
p.extrude_z("Collerette_joint_IP67", 5.6, 6.55)
p.sketch("front", stade(0, 0, 8.34, 2.56), "Esquisse_Cavite")
p.cut_z("Cavite_fiche", 0.9, 6.6)
p.sketch("front", rect(-3.345, -0.35, 3.345, 0.35), "Esquisse_Languette")
p.extrude_z("Languette_contacts", 0.9, 5.9)
fini(p)

# ---------------- Nano-Fit 2 x 3 accouple (repere assemblage) ----------------
NF = dict(y0=-1.0, ym=10.0, y1=22.0)
p = PartGen("NanoFit_2x3_accouple_encombrement", base=BASE)
# plans paralleles au plan de dessus (y = cte, esquisse en (x, -z)), sans retournement : extrusion vers +y,
# flip=True vers -y
p.plane_offset("Plan_y_accouplement", "top", NF["ym"])               # plan y = 10 (plan de joint fiche / embase)
p.sketch("top", rect(47.0, -52.0, 56.9, -42.6, "xz"), "Esquisse_Fiche_Facade", plane_feat="Plan_y_accouplement")
p.extrude_dir("Fiche_105307_cote_facade", NF["ym"] - NF["y0"], flip=True)
p.sketch("top", rect(46.7, -52.3, 57.2, -42.3, "xz"), "Esquisse_Embase_PMP", plane_feat="Plan_y_accouplement")
p.extrude_dir("Embase_105308_cote_PMP", NF["y1"] - NF["ym"])
p.plane_offset("Plan_y_verrou", "top", 6.0)
p.sketch("top", rect(45.9, -49.0, 47.05, -45.5, "xz"), "Esquisse_Verrou", plane_feat="Plan_y_verrou")
p.extrude_dir("Verrou", 6.0)
fini(p)

# ---------------- faisceau (repere assemblage) ----------------
ZT0, ZT1 = -5.4, -9.1                    # devant le ventilateur : entre plaque de fond (-5,2) et cerceau (-13)
CH_C = (54.18, -28.21)                   # axe de la plongee dans le coin bas droit
q = math.sqrt(0.5)
def prisme_rot(c, l_along, l_across):
    u, n = (q, q), (q, -q)                # le long du pan bas droit / vers le pan
    a, b = l_along / 2, l_across / 2
    P = lambda s, t: (c[0] + u[0] * s + n[0] * t, c[1] + u[1] * s + n[1] * t)
    return loop([P(-a, -b), P(a, -b), P(a, b), P(-a, b)], "xy")
p = PartGen("Faisceau_USB_C", base=BASE)
segs = [  # (nom, esquisse sur le plan de face, z0, z1)
    ("Sortie_J106_rang_1", rect(30.95, -33.25, 40.35, -31.55), -6.75, -1.65),
    ("Sortie_J106_rang_2", rect(33.35, -35.85, 37.75, -34.15), -6.75, -1.65),
    ("Remontee_derriere_plaque", rect(35.6, -33.3, 40.4, -26.0), ZT1, ZT0),
    ("Devant_ventilateur", rect(35.6, -29.7, 53.2, -26.0), ZT1, ZT0),
    ("Plongee_coin_bas_droit", prisme_rot(CH_C, 3.7, 2.3), -48.0, ZT0),
    # les coins hauts / bas des segments du flanc droit restent a 0,4 mm des pans (x -/+ y <= 84,51 - 0,6)
    ("Fente_flanc_droit_bas", rect(52.0, -28.2, 55.7, NF["y0"]), -48.0, -44.3),
    ("Fente_flanc_droit_haut", rect(52.3, NF["y1"], 56.0, 27.4), -50.7, -44.3),
    ("Sous_PMP", rect(33.5, 25.0, 55.0, 28.7), -50.7, -47.0),
    ("Entree_J10", rect(30.0, 28.7, 37.4, 32.0), -51.8, -47.3),
]
for nom, sk, z0, z1 in segs:
    p.sketch("front", sk, "Esquisse_" + nom)
    p.extrude_z(nom, z0, z1)
fini(p)

# ---------------- capot : prise USB-C ----------------
PX, PY = 34.0, -27.0
p = PartEdit("Capot_Facade_Octo", base=NAT)
p.sketch("front", rrect(PX - 7.4, PY - 4.5, PX + 7.4, -23.65, 2.0), "Esquisse_Bossage_USB_C")
p.extrude_z("Bossage_prise_USB_C", 6.6, 8.0)
p.sketch("front", rrect(PX - 6.4, PY - 3.5, PX + 6.4, PY + 3.5, 2.5), "Esquisse_Logement_Surmoulage_USB_C")
p.cut_z("Logement_surmoulage_USB_C", 7.3, 12.1)
p.sketch("front", rrect(PX - 5.0, PY - 2.0, PX + 5.0, PY + 2.0, 1.5), "Esquisse_Ouverture_USB_C")
p.cut_z("Ouverture_prise_USB_C", 6.0, 7.4)
fini(p)

# ---------------- plaque de fond : passage des fils ----------------
p = PartEdit("Plaque_Fond_Octo", base=NAT)
p.sketch("front", rrect(30.4, -36.6, 41.0, -30.9, 1.2), "Esquisse_Passage_Faisceau_USB_C")
p.cut_z("Passage_faisceau_USB_C", -5.4, -1.4)
fini(p)

json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
