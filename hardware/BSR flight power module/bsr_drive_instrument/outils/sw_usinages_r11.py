"""r11, usinages par COM dans les pieces existantes.
1. Tole_Demi_Octo_Bas (la tole en L est maintenant pliee dans la tole du bas : paroi + aile sous le dissipateur + 2 joues,
   bords tombes faits a la main dans SolidWorks) : coin des joues coupe suivant le pan a 45 deg de l'octogone (0,5 mm en
   retrait), percages de l'aile : O13,2 corps des embases + O3,4 vis M3 en (x +- 7,5 ; z +- 7,5).
2. Dissipateur_Instrument : avant-trous M3 deplaces en (x +- 7,5 ; z +- 7,5) (platine 21 x 21 elargie, Usinage_4c2
   supprime -> Usinage_4c3) ; encoche des ailettes prolongee de 1,3 mm (la paroi de la tole du bas est a x -0,57 -> 0,43).
   ATTENTION : Usinage_4d etait faux (rectangle de 1,4 x 1,4 seulement, 42 mm3 enleves) ; remplace par Usinage_4e
   (sw_diss_r11b.py -> sens corrige par sw_diss_r11c.py, nettoyage sw_diss_r11e.py).
Repere tole du bas : x_p = 34,66 - x, y_p = -y, z_p = z. Repere dissipateur : x_l = x - 17,33, z_l = -31,5 - z."""
import os, json, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
NAT = BASE + r"\V4_Carte_facade\02_reconstruction"
CX = json.load(open(BASE + r"\Outils\connexions_r09.json"))
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
R = 7.5
def ouvre(nom):
    e, w = ref(), ref(); sw.OpenDoc6(NAT + "\\" + nom + ".SLDPRT", 1, 0, "", e, w)
    e = ref(); sw.ActivateDoc3(nom + ".SLDPRT", False, 0, e); return sw.ActiveDoc
def vol(m): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
def coupe(m, d1, flip=False, t0=0, off=0.0, flipoff=False, through=False):
    return m.FeatureManager.FeatureCut4(not through, False, flip, 1 if through else 0, 1 if through else 0, d1 / 1000, 0, False, False, False, False, 0, 0,
                                        False, False, False, False, False, True, True, True, True, False, t0, off / 1000, flipoff, False)
def plan(m, idx):
    ft = m.FirstFeature; k = 0
    while ft is not None:
        if ft.GetTypeName2 == "RefPlane":
            if k == idx: return ft
            k += 1
        ft = ft.GetNextFeature
def esquisse(m, pl, nom, dessin):
    m.ClearSelection2(True); pl.Select2(False, 0)
    sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True; dessin(sm); sm.AddToDB = False; sm.InsertSketch(True)
    sk = m.FeatureByPositionReverse(0); sk.Name = nom; m.ClearSelection2(True); sk.Select2(False, 0); return sk
# ---------- 1. tole du bas
m = ouvre("Tole_Demi_Octo_Bas"); v0 = vol(m); P("tole bas volume", v0)
if m.FeatureByName("Coin_45_joues") is None:
    # triangle au-dela du pan a 45 deg : (44,3 ; 39,5) - (56,83 ; 26,97) decale de 0,5 mm vers l'interieur, sur les joues
    a, b = (44.3 - 0.71, 39.5), (56.83, 26.97 - 0.71)
    def tri(sm):
        pts = [a, b, (60.0, b[1] - 3.17), (60.0, 43.0), (a[0] - 3.5, 43.0)]
        for p, q in zip(pts, pts[1:] + pts[:1]): sm.CreateLine(p[0] / 1000, p[1] / 1000, 0, q[0] / 1000, q[1] / 1000, 0)
    for nom, z0, z1 in (("avant", -61.9, -62.95), ("arriere", -210.95, -212.0)):
        sk = esquisse(m, plan(m, 0), f"Esquisse_Coin_45_joue_{nom}", tri)
        fe = coupe(m, abs(z1 - z0), False, 3, abs(z0), True)
        if fe is None:
            m.ClearSelection2(True); sk.Select2(False, 0); fe = coupe(m, abs(z1 - z0), True, 3, abs(z0), True); P("  sens inverse")
        P("coin", nom, fe is not None)
        if fe is not None: fe.Name = f"Coin_45_joue_{nom}"
    P("tole apres coins", vol(m))
if m.FeatureByName("Percages_aile_embases") is None:
    pl = plan(m, 1)                                            # plan de dessus (normale y)
    def trous(sm):
        for _, z, dx in CX["phases"]:
            xp = 34.66 - (CX["XI"] + dx)
            sm.CreateCircleByRadius(xp / 1000, -z / 1000, 0, 0.0066)
            for s in (1, -1): sm.CreateCircleByRadius((xp - s * R) / 1000, -(z + s * R) / 1000, 0, 0.0017)
    sk = esquisse(m, pl, "Esquisse_Percages_Aile", trous)
    fe = coupe(m, 0, False, through=True)
    if fe is None: m.ClearSelection2(True); sk.Select2(False, 0); fe = coupe(m, 0, True, through=True); P("  sens inverse")
    P("percages aile", fe is not None)
    if fe is not None: fe.Name = "Percages_aile_embases"
    P("tole apres percages", vol(m), "attendu", round(vol(m), 2))
m.ForceRebuild3(False)
b = [round(x * 1000, 2) for x in m.GetPartBox(True)]; P("boite tole", b, "volume", vol(m), "delta", round(vol(m) - v0, 1))
e, w = ref(), ref(); P("save", m.Save3(1, e, w)); sw.CloseDoc(m.GetTitle)
# ---------- 2. dissipateur
m = ouvre("Dissipateur_Instrument"); v0 = vol(m); P("dissipateur volume", v0)
if m.FeatureByName("Usinage_4c3_taraudages_M3_platines") is None:
    f = m.FeatureByName("Usinage_4c2_taraudages_M3_platines")
    if f is not None: m.ClearSelection2(True); f.Select2(False, 0); P("4c2 supprime", m.EditSuppress2); m.ClearSelection2(True)
    def taps(sm):
        for _, z, dx in CX["phases"]:
            zl = 1.5 + CX["DZ"] - z
            for s in (1, -1): sm.CreateCircleByRadius((dx + s * R) / 1000, -(zl - s * R) / 1000, 0, 0.00125)
    sk = esquisse(m, m.FeatureByName("Plan_dessous_semelle"), "Esquisse_Taraudages_Platines_r11", taps)
    fe = coupe(m, 6.5); P("4c3", fe is not None)
    if fe is not None: fe.Name = "Usinage_4c3_taraudages_M3_platines"
    P("delta taraudages", round(vol(m) - v0, 2), "attendu 0 (meme nombre, meme volume) si aucun ne debouche")
if m.FeatureByName("Usinage_4d_encoche_prolongee") is None:
    E = CX["encoche_phases"]; za, zb = 1.5 + CX["DZ"] - E["z0"], 1.5 + CX["DZ"] - E["z1"]
    x0, x1 = E["dx1"] - 0.1, E["dx1"] + 1.3
    def rect(sm): sm.CreateCornerRectangle(x0 / 1000, -min(za, zb) / 1000, 0, x1 / 1000, -max(za, zb) / 1000, 0)
    v1 = vol(m)
    sk = esquisse(m, m.FeatureByName("Plan_dessous_semelle"), "Esquisse_Encoche_Prolongee", rect)
    fe = coupe(m, 35.0, True); P("4d", fe is not None)
    if fe is not None: fe.Name = "Usinage_4d_encoche_prolongee"
    P("delta encoche", round(vol(m) - v1, 1))
b = [round(x * 1000, 2) for x in m.GetPartBox(True)]; P("boite dissipateur", b)
e, w = ref(), ref(); P("save", m.Save3(1, e, w)); sw.CloseDoc(m.GetTitle)
P("RESULT OK")
