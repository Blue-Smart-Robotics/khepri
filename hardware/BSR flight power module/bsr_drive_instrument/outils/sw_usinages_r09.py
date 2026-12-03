"""Usinages r09, faits par COM dans les pieces existantes (pieces ouvertes dans leur propre fenetre, puis enregistrees) :
1. Dissipateur_Instrument : les 12 taraudages M3 des platines des embases de phase etaient sur la MAUVAISE diagonale
   (repere du dissipateur tourne de 180 deg autour de x : z local = -31,5 - z assemblage, la diagonale (+6,5 ; +6,5)
   du script donnait (+6,5 ; -6,5) dans l'assemblage, sous la matiere de la platine). Usinage_4c supprime, remplace par
   Usinage_4c2 : avant-trous O2,5 profondeur 6,5 (taraudage M3 sur 6) en (x +- 6,5 ; z +- 6,5) de l'assemblage, comme les
   percages des platines et de la tole en L.
2. Fond_Arriere_Octo (plastique) : logements O5,6 x 5,1 des inserts M4 a chaud sous les platines des 2 embases DC
   (4 par embase, 21 x 21), depuis la face arriere (z -234,1) ; les trous O4,5 traversants restent pour la pointe de vis."""
import os, json, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
NAT = BASE + r"\V4_Carte_facade\02_reconstruction"
CX = json.load(open(BASE + r"\Outils\connexions_r09.json"))   # copie de carte_facade/outils/connexions.json du depot (le connexions.json du PC est celui de la V4)
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def ouvre(nom):
    e, w = ref(), ref(); m = sw.OpenDoc6(NAT + "\\" + nom + ".SLDPRT", 1, 0, "", e, w)
    e = ref(); sw.ActivateDoc3(nom + ".SLDPRT", False, 0, e); return sw.ActiveDoc
def vol(m): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
def coupe(m, d1, flip=False, t0=0, off=0.0, flipoff=False):
    fm = m.FeatureManager
    return fm.FeatureCut4(True, False, flip, 0, 0, d1 / 1000, 0, False, False, False, False, 0, 0, False, False, False, False, False,
                          True, True, True, True, False, t0, off / 1000, flipoff, False)
# ---------- 1. dissipateur
m = ouvre("Dissipateur_Instrument")
v0 = vol(m); P("dissipateur volume avant", v0)
if m.FeatureByName("Usinage_4c2_taraudages_M3_platines") is None:
    f = m.FeatureByName("Usinage_4c_taraudages_M3_platines")
    if f is not None:
        m.ClearSelection2(True); f.Select2(False, 0); P("4c supprime", m.EditSuppress2); m.ClearSelection2(True)
    pl = m.FeatureByName("Plan_dessous_semelle")
    m.ClearSelection2(True); pl.Select2(False, 0)
    sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True
    n = 0
    for _, z, dx in CX["phases"]:
        zl = 1.5 + CX["DZ"] - z
        for s in (1, -1):
            xl, zz = dx + s * 6.5, zl - s * 6.5             # (x + s 6,5 ; z_ass + s 6,5) dans l'assemblage
            sm.CreateCircleByRadius(xl / 1000, -zz / 1000, 0, 0.00125); n += 1
    sm.AddToDB = False; sm.InsertSketch(True)
    sk = m.FeatureByPositionReverse(0); sk.Name = "Esquisse_Taraudages_Platines_r09"
    m.ClearSelection2(True); sk.Select2(False, 0)
    fe = coupe(m, 6.5)
    P("cercles", n, "coupe", fe is not None)
    if fe is not None:
        fe.Name = "Usinage_4c2_taraudages_M3_platines"
        m.ForceRebuild3(False); v1 = vol(m)
        # attendu : - 12 x pi 1,25^2 x 6,5 (nouveaux) + 12 x pi 1,25^2 x 6 (4c supprime) = -29,45 mm3
        P("dissipateur volume apres", v1, "delta", round(v1 - v0, 2), "attendu -29,45 (moins si un trou debouche dans une poche)")
    e, w = ref(), ref(); P("save", m.Save3(1, e, w))
else:
    P("deja fait")
sw.CloseDoc(m.GetTitle)
# ---------- 2. fond arriere
m = ouvre("Fond_Arriere_Octo")
v0 = vol(m); P("fond volume avant", v0)
if m.FeatureByName("Logements_inserts_M4_SurLok_DC") is None:
    fp = None; ft = m.FirstFeature
    while ft is not None:
        if ft.GetTypeName2 == "RefPlane": fp = ft; break
        ft = ft.GetNextFeature
    m.ClearSelection2(True); fp.Select2(False, 0)
    sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True
    for _, dx, dy in CX["dc_ar"]:
        for sx in (1, -1):
            for sy in (1, -1):
                sm.CreateCircleByRadius((CX["XI"] + dx + sx * 10.5) / 1000, (dy + sy * 10.5) / 1000, 0, 0.0028)
    sm.AddToDB = False; sm.InsertSketch(True)
    sk = m.FeatureByPositionReverse(0); sk.Name = "Esquisse_Inserts_M4_SurLok_DC"
    m.ClearSelection2(True); sk.Select2(False, 0)
    # de z -229,0 vers -z jusqu'a -234,1 (face arriere) : decalage de depart 229,0 retourne, profondeur 5,2
    fe = coupe(m, 5.2, False, 3, 229.0, True)
    if fe is None:
        m.ClearSelection2(True); sk.Select2(False, 0); fe = coupe(m, 5.2, True, 3, 229.0, True); P("sens inverse")
    P("coupe", fe is not None)
    if fe is not None:
        fe.Name = "Logements_inserts_M4_SurLok_DC"; m.ForceRebuild3(False); v1 = vol(m)
        P("fond volume apres", v1, "delta", round(v1 - v0, 2), "attendu", round(-8 * 3.14159 * (2.8 ** 2 - 2.25 ** 2) * 5.1, 1))
        b = [round(x * 1000, 2) for x in m.GetPartBox(True)]; P("boite fond", b)
    e, w = ref(), ref(); P("save", m.Save3(1, e, w))
else:
    P("deja fait")
sw.CloseDoc(m.GetTitle)
P("RESULT OK")
