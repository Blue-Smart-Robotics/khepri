"""r17 : encoches de détrompage des inverseurs SW101 à SW103 dans la face avant du capot (remarque de D. Colin, 7 déc.).

Les C&K 7101 K12 sont livrés avec un anneau de verrouillage (locking ring) dont l'ergot entre dans la face pour empêcher
le canon de tourner. Chaque trou de canon (O6,6) reçoit donc un trou d'ergot O2,4, borgne de 1,5 mm (face en z 12),
centré à 7,2 mm de l'axe, au-dessus (+y) pour SW101 et SW102 ; en dessous pour SW103, car au-dessus il tomberait hors
de la face (bord du disque de 79,6) ; sur le côté (±x), ceux de SW101 et SW102 mordraient le trou du voisin. SW103 est donc
monté tourné d'un demi-tour (empreinte à 180° sur la carte façade) : ses bornes 1 et 3 changent de place, si bien que
le levier en haut donne MARCHE (règle « ON en haut ») sans toucher aux nets ; le capot rouge doit alors avoir sa
charnière en bas pour tenir le levier en haut une fois fermé. Cotes provisoires, à caler sur l'anneau
livré (plan C&K de l'anneau absent de la fiche technique).
Le tableau de bord n'est pas touché : les inverseurs passent dans son ouverture de O79,6 et se serrent sur le capot."""
import os, json
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_r17"
NAT = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction"
SW = {"SW101": (24.9, -30.4), "SW102": (35.65, -30.4), "SW103": (29.63, 32.0)}
SENS = {"SW101": 1, "SW102": 1, "SW103": -1}    # +1 : ergot au-dessus du canon, -1 : en dessous
R_ERGOT, D_ERGOT, Z_F, PROF = 7.2, 2.4, 12.0, 1.5
os.makedirs(OUT, exist_ok=True)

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

p = PartEdit("Capot_Facade_Octo", base=NAT)
p.sketch("front", [circ(x, y + SENS[k] * R_ERGOT, D_ERGOT / 2) for k, (x, y) in SW.items()], "Esquisse_Ergots_inverseurs_r17")
p.cut_z("Ergots_inverseurs_r17", Z_F - PROF, Z_F + 0.5)
p.write(OUT); json.dump([p.name], open(OUT + "/liste.json", "w")); print("ok")
