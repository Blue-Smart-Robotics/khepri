"""r16 : reprises mécaniques de l'USB de façade, macros SolidWorks.

- Plaque_Fond_Octo (reprise, depuis Plaque_Fond_Octo_avant_r16) : J101 passe en GH 14 (corps de 20,75 mm, bout gauche en
  x 2,21 de l'assemblage) : l'ouverture de J101 est prolongée à gauche jusqu'en x 1,75, seulement pour y <= -31,4, pour
  rester hors du plot d'appui de H102 (rayon 2,3 en (0 ; -29,8)).
- Faisceau_USB_C (12_usb_c, régénéré) : 4 fils (VBUS, GND, CC1, CC2) ; J106 en 2 x 2, pastilles en x 36,3 / 39,1 et
  y -18,8 / -21,6 : la sortie du faisceau démarre 2,8 mm plus bas qu'en r14, le reste du trajet est inchangé.
- Cable_GH4_USB_Drive (09_pile_BSR, neuve) : câble GH 4 entre J30 de la carte de contrôle (entrée latérale, face B) et J29
  de la BSR Drive (vertical, face B). Pièce dessinée dans le repère du STEP de la carte de contrôle (x = x KiCad,
  y = -y KiCad, z = 0 sur la face B, vers la Drive en z négatif) et posée avec la même transformation que la carte.
  J30 en (128,5 ; 54,10), ouverture vers +x, avant du corps en x 130,95, fiche centrée en z -2,1 ; J29 se projette en
  (139,97 ; 54,10) ; face B de la Drive en z -14,0, dessus de l'embase de J29 en z -9,8, dessus de la fiche (hauteur
  accouplée prise à 7,3 mm, cote du plan JST à confirmer) en z -6,7. Encombrement seulement : fiches hors des embases,
  nappe de 4 fils de 3,6 x 1 mm en L (le vrai câble passe en arrondi à l'intérieur du L)."""
import os, math, json
from swgen import PartGen
from geo import loop, rect, rrect
OUT = "/mnt/user-data/outputs/macros_usb_r16"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
NAT = V4 + r"\02_reconstruction"; US = V4 + r"\12_usb_c"; PILE = V4 + r"\09_pile_BSR"
os.makedirs(OUT, exist_ok=True)
liste = []

class PartEdit(PartGen):
    """ouvre une pièce existante, ajoute des fonctions, enregistre"""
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
        return s.replace(old2, "    Part.ForceRebuild3 False\n    bb = Part.Save3(1, e1, w1)")

def fini(p):
    p.write(OUT); liste.append(p.name)

# ---------------- plaque de fond : ouverture de J101 (GH 14) ----------------
p = PartEdit("Plaque_Fond_Octo", base=NAT)
p.sketch("front", rect(1.75, -39.3, 2.9, -31.4), "Esquisse_Ouverture_J101_GH14_r16")
p.cut_z("Ouverture_J101_GH14_r16", -5.3, -1.5)
fini(p)

# ---------------- faisceau USB-C à 4 fils (repère assemblage) ----------------
ZT0, ZT1 = -5.4, -9.1
CH_C = (54.18, -28.21)
q = math.sqrt(0.5)
NF = dict(y0=-1.0, ym=10.0, y1=22.0)
def prisme_rot(c, l_along, l_across):
    u, n = (q, q), (q, -q)
    a, b = l_along / 2, l_across / 2
    P = lambda s, t: (c[0] + u[0] * s + n[0] * t, c[1] + u[1] * s + n[1] * t)
    return loop([P(-a, -b), P(a, -b), P(a, b), P(-a, b)], "xy")
p = PartGen("Faisceau_USB_C", base=US)
segs = [
    ("Sortie_J106", rect(35.2, -22.7, 40.3, -17.7), -6.75, -1.65),       # r16 : 2 x 2 pastilles, y -18,8 / -21,6
    ("Descente_derriere_plaque", rect(35.6, -29.7, 40.4, -17.5), ZT1, ZT0),
    ("Devant_ventilateur", rect(35.6, -29.7, 53.2, -26.0), ZT1, ZT0),
    ("Plongee_coin_bas_droit", prisme_rot(CH_C, 3.7, 2.3), -48.0, ZT0),
    ("Fente_flanc_droit_bas", rect(52.0, -28.2, 55.7, NF["y0"]), -48.0, -44.3),
    ("Fente_flanc_droit_haut", rect(52.3, NF["y1"], 56.0, 27.4), -50.7, -44.3),
    ("Sous_PMP", rect(33.5, 25.0, 55.0, 28.7), -50.7, -47.0),
    ("Entree_J10", rect(30.0, 28.7, 37.4, 32.0), -51.8, -47.3),
]
for nom, sk, z0, z1 in segs:
    p.sketch("front", sk, "Esquisse_" + nom)
    p.extrude_z(nom, z0, z1)
fini(p)

# ---------------- câble GH 4 J30 -> J29 (repère du STEP de la carte de contrôle) ----------------
YC = -54.10                                     # y STEP = -y KiCad
X_J30_AV, X_FICHE30 = 130.95, 133.5             # avant du corps de J30, dos de la fiche
X_J29 = 139.97
Z_B_DRIVE, Z_EMB29, Z_FICHE29 = -14.0, -9.8, -6.7
p = PartGen("Cable_GH4_USB_Drive", base=PILE)
p.sketch("front", rect(X_J30_AV, YC - 3.12, X_FICHE30, YC + 3.12), "Esquisse_Fiche_J30")
p.extrude_z("Fiche_GHR_J30", -3.9, -0.3)
p.sketch("front", rect(X_J29 - 1.7, YC - 3.12, X_J29 + 1.7, YC + 3.12), "Esquisse_Fiche_J29")
p.extrude_z("Fiche_GHR_J29", Z_EMB29, Z_FICHE29)
p.sketch("front", rect(X_FICHE30, YC - 1.8, X_J29 + 0.5, YC + 1.8), "Esquisse_Nappe_Horizontale")
p.extrude_z("Nappe_horizontale", -2.6, -1.6)
p.sketch("front", rect(X_J29 - 0.5, YC - 1.8, X_J29 + 0.5, YC + 1.8), "Esquisse_Nappe_Verticale")
p.extrude_z("Nappe_verticale", Z_FICHE29, -2.6)
fini(p)

json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
