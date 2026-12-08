"""r18 : anneau lumineux en C autour du bouton (lumière des 8 LED SK6812 latérales de la carte façade).

Inspiré du SmartKnob View d'origine (V1) : même cercle de LED (r 15 à 18, z 0 à 2), lumière sortie dans l'écart autour du
bouton. Chez nous la bague s'arrête au-dessus de la façade (z 12,4) et l'axe du bouton est à 17,33 mm à gauche du centre
de l'instrument : un cercle complet passerait sous le tableau carbone et à travers la tôle. D'où un C.

- Côté droit, l'écran 1,64" (x dès 25,3, y ±21,3, z 9,1 à 12) recouvre l'anneau jusqu'à ±52° : le C se réduit à deux
  arcs, de 52° à 112° en haut et en bas (60° chacun, 2 LED sous chacun, à 61,5° et 106,5°). Sous l'écran, rien à voir ;
  c'est aussi là que sont le SOIC-16 (U du HX711) et un 0402 qu'un anneau complet heurtait.
- Anneau_LED_C (pièce neuve, PMMA opale ou PETG translucide) : rayons 27,3 à 28,8 (liseré de 1,5 mm visible autour de la
  bague, rayon 27,0, jeu 0,3), de z 0,3 (au ras des LED) à z 12,0 (affleure la façade). Ouverture du C centrée à gauche
  (180°) : le C couvre ±A_C ; au-delà, le bord extérieur sortirait de l'ouverture du tableau (disque O79,6 centré en
  (17,33 ; 0), atteint à ±117° pour r 28,8). Deux entailles sous z 4,7, de ±3,4 mm, au droit des bossages des vis H101 /
  H102 (0 ; ±29,8).
- Capot_Facade_Octo (reprise) : logement du C (rayons 27,2 à 28,9, mêmes angles), de z 3,4 à 12,5.
- MountBase : à imprimer en matière claire ou translucide (les LED sont logées dans sa paroi), comme l'original.
Repère : assemblage (axe du bouton à l'origine, z 0 = dessus de la carte façade, face en z 12)."""
import os, json, math
from swgen import PartGen
from geo import loop, rect, pol2
OUT = "/mnt/user-data/outputs/macros_r18"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
NAT = V4 + r"\02_reconstruction"; AN = V4 + r"\14_anneau_led"
os.makedirs(OUT, exist_ok=True)
R0, R1, Z0, Z1 = 27.3, 28.8, 0.3, 12.0
A_C = 112.0                                  # demi-ouverture du C (deg) : bord extérieur dans l'ouverture du tableau
A_D = 52.0                                   # côté droit : au-delà, l'anneau passerait sous l'écran 1,64" (y ±21,3, z 9,1-12)
def arc_sect(r0, r1, a0, a1):
    am = (a0 + a1) / 2
    return loop([pol2(r1, a0), ("A", pol2(r1, am), pol2(r1, a1)), pol2(r0, a1), ("A", pol2(r0, am), pol2(r0, a0))], "xy")
def secteur(r0, r1, a, d=0.0):
    """deux arcs, haut et bas, de A_D à a (deg) de part et d'autre de l'axe x"""
    return arc_sect(r0, r1, A_D - d, a) + arc_sect(r0, r1, -a, -(A_D - d))

class PartEdit(PartGen):
    def macro(self):
        s = PartGen.macro(self)
        prt = f"{self.base}\\{self.name}.SLDPRT"
        new = ("    Set Part = swApp.OpenDoc6(\"" + prt + "\", 1, 1, \"\", e1, w1)\n"
               "    If Part Is Nothing Then\n        Lg \"FAIL|open\"\n        Exit Sub\n    End If\n"
               "    swApp.ActivateDoc3 Part.GetTitle, False, 0, e1\n"
               "    Lg \"init|vol=\" & Format(Vol(), \"0.000\") & \"|box=\" & BoxStr()")
        old = "    Set Part = swApp.NewDocument(swApp.GetUserPreferenceStringValue(8), 0, 0, 0)\n    If Part Is Nothing Then\n        Lg \"FAIL|newdoc\"\n        Exit Sub\n    End If"
        assert old in s; s = s.replace(old, new)
        old2 = f'    bb = Part.Extension.SaveAs("{prt}", 0, 1, Nothing, e1, w1)'
        assert old2 in s
        return s.replace(old2, "    Part.ForceRebuild3 False\n    bb = Part.Save3(1, e1, w1)")
liste = []
p = (PartEdit if os.environ.get("REPRISE") else PartGen)("Anneau_LED_C", base=AN)   # REPRISE=1 : pièce existante vidée
p.sketch("front", secteur(R0, R1, A_C), "Esquisse_Anneau_C")
p.extrude_z("Anneau_C", Z0, Z1)
p.sketch("front", rect(-3.4, 26.5, 3.4, 30.0) + rect(-3.4, -30.0, 3.4, -26.5), "Esquisse_Entailles_H101_H102")
p.cut_z("Entailles_bossages_vis", Z0 - 0.5, 4.7)
p.write(OUT); liste.append(p.name)
q = PartEdit("Capot_Facade_Octo", base=NAT)
q.sketch("front", secteur(R0 - 0.1, R1 + 0.1, A_C + 0.3, 0.3), "Esquisse_Logement_Anneau_C_r18")
q.cut_z("Logement_anneau_LED_r18", 3.4, 12.5)
q.write(OUT); liste.append(q.name)
json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
# contrôle : bord extérieur dans l'ouverture du tableau
xc = 17.33
for a in (A_C,):
    x, y = pol2(R1 + 0.1, a); print("bord ext a", a, "distance au centre du tableau", round(math.hypot(x - xc, y), 2), "(< 39,8)")
