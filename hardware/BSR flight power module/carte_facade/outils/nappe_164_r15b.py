"""r15b : nappe de la dalle 1,64" jusqu'a J9, d'apres la vraie dalle (remplace le trajet r15).

Constat d'Antoine sur la vraie dalle : toute la partie de la nappe qui porte des composants reste collee au dos de la
dalle ; seul le dernier morceau (environ 32 mm, la queue avec raidisseur et fiche A4S) part en Z jusqu'au connecteur.
Sur le module 1,64" seul, ce Z est tres serre et la queue est collee au circuit ; ici la carte facade est plus loin
(8,35 mm), le Z est simplement moins serre. J9 reste a sa place (38,68 ; 2,27).

Pieces (repere assemblage)
- Nappe_Dalle_164 (regeneree) : queue en Z de 7,2 mm de large, du point ou elle quitte la partie collee (y 4,7, z 10,3)
  jusqu'au raidisseur pose sur J9 (8,6 x 4 mm, z 0,8 a 1,03).
- MS-DO0164FMST02 (dalle) : la fonction r15 qui retirait toute la nappe repliee est supprimee ; seule la queue d'origine
  (Z serre + raidisseur + fiche) est retiree.
- Capot_Facade_Octo : la fente r15 sous le bas de la dalle est supprimee (plus utile)."""
import os, json, math
from swgen import PartGen
from geo import loop, rect
OUT = "/mnt/user-data/outputs/macros_nappe_r15b"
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
    def supprime(self, nom):
        self.raw(f'Set fe = FeatByName("{nom}")')
        self.raw("If fe Is Nothing Then")
        self.raw(f'    Lg "ok|{nom} absente"')
        self.raw("Else")
        self.raw("    Part.ClearSelection2 True")
        self.raw("    fe.Select2 False, 0")
        self.raw(f'    Lg "ok|suppression {nom}|" & Part.EditSuppress2()')
        self.raw("End If")

def fini(p):
    p.write(OUT); liste.append(p.name)

def epaissir(pts, e):
    """polyligne (y, z) -> contour ferme d'epaisseur e (raccords en onglet), cote gauche / droite du sens de parcours"""
    def nrm(a, b):
        dy, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dy, dz); return (-dz / L, dy / L)
    g, d = [], []
    for i, p in enumerate(pts):
        if i == 0: n = nrm(pts[0], pts[1])
        elif i == len(pts) - 1: n = nrm(pts[-2], pts[-1])
        else:
            n1, n2 = nrm(pts[i - 1], p), nrm(p, pts[i + 1]); s = (n1[0] + n2[0], n1[1] + n2[1]); L = math.hypot(*s)
            k = 1.0 / max(0.3, (s[0] * n1[0] + s[1] * n1[1]) / L); n = (s[0] / L * k, s[1] / L * k)
        g.append((p[0] + n[0] * e / 2, p[1] + n[1] * e / 2)); d.append((p[0] - n[0] * e / 2, p[1] - n[1] * e / 2))
    return g + d[::-1]

def arc(c, r, a0, a1, n=6):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

XM = 38.67; J9 = (38.68, 2.27); E = 0.12
# trajet de la queue dans le plan (y, z) : quitte la partie collee, part vers +y sous la dalle, se replie (Z), revient
# vers -y en descendant, se replie encore et se pose sur J9
traj = ([(4.71, 10.24), (12.3, 9.25)] + arc((12.5, 8.55), 0.7, 75, -90, 7)[1:] +
        [(-0.6, 4.55)] + arc((-0.7, 3.85), 0.7, 90, 270, 7)[1:] + [(0.27, 1.09), (4.27, 1.09)])
L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(traj, traj[1:]))
print("longueur de la queue (axe) : %.1f mm" % L)
p = PartGen("Nappe_Dalle_164", base=D164)
p.plane_offset("Plan_axe_dalle", "right", XM)
p.sketch("right", loop(epaissir(traj, E), "yz"), "Esquisse_Queue_Z", plane_feat="Plan_axe_dalle")
p.extrude_mid("Queue_en_Z", 7.2)
p.sketch("front", rect(XM - 4.3, J9[1] - 2.0, XM + 4.3, J9[1] + 2.0), "Esquisse_Raidisseur")
p.extrude_z("Raidisseur_sur_J9", 0.80, 1.03)
fini(p)

p = PartEdit("MS-DO0164FMST02", base=D164)
p.supprime("Retrait_nappe_repliee_r15")
p.sketch("front", rect(-4.4, 4.6, 4.4, 13.4), "Esquisse_Retrait_Queue_Nappe")
p.cut_z("Retrait_queue_nappe_r15b", -3.0, -0.25)
fini(p)

p = PartEdit("Capot_Facade_Octo", base=NAT)
p.supprime("Fente_nappe_164")
fini(p)

json.dump({"liste": liste, "longueur_queue": round(L, 1)}, open(OUT + "/liste.json", "w")); print(liste)
