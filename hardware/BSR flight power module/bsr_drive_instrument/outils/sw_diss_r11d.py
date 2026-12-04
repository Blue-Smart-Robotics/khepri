"""r11d : fin de l'arbre du dissipateur ; supprime la coupe 4e faite dans le mauvais sens (vers la semelle) par r11b."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
NAT = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction")
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(NAT + r"\Dissipateur_Instrument.SLDPRT", 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Dissipateur_Instrument.SLDPRT", False, 0, e); m = sw.ActiveDoc
def vol(): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
def arbre():
    f = m.FirstFeature; t = []
    while f is not None: t.append(f); f = f.GetNextFeature
    return t
P("volume", vol()); t = arbre(); P([f"{f.Name}[{f.GetTypeName2}]" for f in t[-10:]])
coupes = [f for f in t if f.GetTypeName2 == "Cut" and (f.Name.startswith("Usinage_4e") or f.Name.startswith("Enlev"))]
P("coupes 4e / sans nom", [f.Name for f in coupes])
if len(sys.argv) > 1 and sys.argv[1] != "x":
    f = m.FeatureByName(sys.argv[1]); m.ClearSelection2(True); P("select", f.Select2(False, 0))
    P("supprime", m.Extension.DeleteSelection2(1 + 2)); m.ClearSelection2(True)
    m.ForceRebuild3(False); P("volume", vol()); t = arbre(); P([f"{f.Name}[{f.GetTypeName2}]" for f in t[-8:]])
    e, w = ref(), ref(); P("save", m.Save3(1, e, w))
P("RESULT OK")
