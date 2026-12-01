import os, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
P = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction")
d = sw.ActiveDoc; print(d.GetTitle)
feats = []; f = d.FirstFeature
while f is not None: feats.append(f); f = f.GetNextFeature
for f in feats:
    if f.GetTypeName2 == "FlatPattern": f.Name = "Etat_deplie"; print("deplie renomme")
# supprimer les esquisses de test et les cercles d'essai, garder la grande esquisse (40 entites)
prof = [f for f in feats if f.GetTypeName2 == "ProfileFeature" and f.Name.startswith(("Esquisse", "Sketch", "Croquis"))]
print("esquisses libres", [f.Name for f in prof][-6:])
cand = None
for f in prof:
    s = f.GetSpecificFeature2
    try: n = s.GetSketchSegmentCount() if callable(getattr(s, "GetSketchSegmentCount", None)) else None
    except Exception: n = None
    segs = s.GetSketchSegments
    k = len(segs) if segs else 0
    if k >= 40 and cand is None: cand = f
    elif k in (1,) and f.Name not in ("Esquisse_Profil_Tole",): 
        d.ClearSelection2(True); f.Select2(False, 0); d.EditDelete(); print("supprime essai", f.Name)
print("esquisse retenue", cand.Name if cand else None)
cand.Name = "Esquisse_Decoupes_Embases"
d.ClearSelection2(True); cand.Select2(False, 0)
fe = d.FeatureManager.FeatureCut4(True, False, False, 0, 0, 0.045, 0.0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
if fe is None:
    d.ClearSelection2(True); cand.Select2(False, 0)
    fe = d.FeatureManager.FeatureCut4(True, False, True, 0, 0, 0.045, 0.0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
print("coupe", fe is not None)
if fe is not None:
    fe.Name = "Decoupes_embases_connecteurs"
    print("vol", round(d.GetBodies2(0, False)[0].GetMassProperties(1)[3] * 1e9, 1))
    e, w = ref(), ref(); print("save", d.Save3(1, e, w))
    e, w = ref(), ref(); d.Extension.SaveAs3(P + r"\step\Tole_Demi_Octo_Bas.step", 0, 1, NUL, NUL, e, w)
print("RESULT OK")
