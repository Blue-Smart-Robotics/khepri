"""r15 : nappe de la dalle 1,64" jusqu'a J9 (la carte du module Waveshare n'existe plus : la nappe de la dalle se branche
directement sur la carte facade).

Estimation tiree du modele 3D Waveshare de la dalle (MS-DO0164FMST02, nappe repliee a plat derriere la dalle) : environ
32 mm de nappe entre le bas de la dalle et le centre de la fiche, une bande de 15,3 mm de large a la sortie, une zone
de 20,4 mm de large qui porte des composants (jusqu'a 1 mm d'epaisseur), puis une queue de 8,6 mm de large avec raidisseur
et fiche A4S. Abscisse curviligne s : 0 a la sortie de la dalle, s = 1 + (y_dalle + 20,2) sur la nappe repliee.

Trajet r15 (repere assemblage) : la nappe sort au bas de la dalle (y -20,2), descend a la verticale jusqu'a z 6,6,
tourne (rayon 1) et revient a plat sous l'ecran a z 5,6 (composants vers la carte, au-dessus de z 4,6), puis la queue
descend sur J9 (38,68 ; 2,27), avec environ 1,8 mm de mou. Une cale mousse de 4,5 mm collee sur la carte soutient la
partie a composants.

Pieces
- Nappe_Dalle_164 (neuve, encombrement, repere assemblage) : descente, coude, partie plate, zone des composants, queue
  et raidisseur au-dessus de J9, cale mousse.
- MS-DO0164FMST02 (dalle, reprise) : retrait de la nappe repliee (tout ce qui est sous la dalle, z local < 0).
- Capot_Facade_Octo (reprise) : fente dans le plancher sous le bas de la dalle pour la descente de la nappe."""
import os, json
from swgen import PartGen
from geo import rect, rrect
OUT = "/mnt/user-data/outputs/macros_nappe_r15"
V4 = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade"
NAT = V4 + r"\02_reconstruction"; D164 = V4 + r"\04_ecran_1.64\dalle_PCB"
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

# ---------------- geometrie (repere assemblage) ----------------
XM, Z_DOS = 38.67, 10.5                 # axe de la dalle, dos de la dalle (sans la nappe repliee)
Y_SORTIE = -20.30, -20.12               # descente, juste derriere le bas de la dalle
X_BANDE = 29.86, 45.17                  # bande de sortie
X_LARGE = 27.40, 47.84                  # zone des composants
Z_PLAT = 5.60                           # face de la nappe tournee vers la carte, partie plate
E_N = 0.15                              # epaisseur de la nappe
Y_COUDE = -19.20
Y_LARGE0, Y_QUEUE0 = -15.40, 1.24       # debut de la zone a composants, debut de la queue
J9 = (38.68, 2.27)
Z_J9 = 0.80                             # hauteur emboitee A4S
X_QUEUE = XM - 4.30, XM + 4.30
Y_QUEUE = J9[1] - 2.80, J9[1] + 2.00    # raidisseur (4 mm) + jeu pour le mou de la queue

p = PartGen("Nappe_Dalle_164", base=D164)
p.sketch("front", rect(X_BANDE[0], Y_SORTIE[0], X_BANDE[1], Y_SORTIE[1]), "Esquisse_Descente")
p.extrude_z("Descente_bas_de_dalle", Z_PLAT + 1.0, Z_DOS)
p.sketch("front", rect(X_BANDE[0], Y_SORTIE[0], X_BANDE[1], Y_COUDE), "Esquisse_Coude")
p.extrude_z("Coude_rayon_1", Z_PLAT, Z_PLAT + 1.0)
p.sketch("front", rect(X_BANDE[0], Y_COUDE, X_BANDE[1], Y_LARGE0), "Esquisse_Bande_Plate")
p.extrude_z("Bande_plate", Z_PLAT, Z_PLAT + E_N)
p.sketch("front", rect(X_LARGE[0], Y_LARGE0, X_LARGE[1], Y_QUEUE0), "Esquisse_Zone_Composants")
p.extrude_z("Zone_composants_nappe", Z_PLAT - 1.0, Z_PLAT + E_N)
p.sketch("front", rect(X_QUEUE[0], Y_QUEUE[0], X_QUEUE[1], Y_QUEUE[1]), "Esquisse_Queue_Raidisseur")
p.extrude_z("Queue_et_raidisseur_sur_J9", Z_J9, Z_PLAT + E_N)
p.sketch("front", rrect(XM - 7.5, -12.0, XM + 7.5, -2.0, 1.0), "Esquisse_Cale_Mousse")
p.extrude_z("Cale_mousse_4_5", 0.0, 4.5)
fini(p)

# ---------------- dalle : retrait de la nappe repliee ----------------
p = PartEdit("MS-DO0164FMST02", base=D164)
p.sketch("front", rect(-15.0, -23.0, 15.0, 22.0), "Esquisse_Retrait_Nappe_Repliee")
p.cut_z("Retrait_nappe_repliee_r15", -3.0, -0.005)
fini(p)

# ---------------- capot : fente sous le bas de la dalle ----------------
p = PartEdit("Capot_Facade_Octo", base=NAT)
p.sketch("front", rrect(X_BANDE[0] - 0.45, Y_SORTIE[0] - 0.40, X_BANDE[1] + 0.45, Y_COUDE + 0.40, 0.3), "Esquisse_Fente_Nappe_164")
p.cut_z("Fente_nappe_164", 7.9, 9.0)
fini(p)

json.dump(liste, open(OUT + "/liste.json", "w")); print(liste)
