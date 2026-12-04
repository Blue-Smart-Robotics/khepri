"""r11e : nettoyage du dissipateur. Supprime 4d (esquisse 1,4 x 1,4 fausse) et la 4e de r11b (coupee vers la semelle) avec
leurs esquisses, l'esquisse orpheline Esquisse2 ; la coupe gardee (r11c, sens vers les ailettes) devient Usinage_4e."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
NAT = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction")
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(NAT + r"\Dissipateur_Instrument.SLDPRT", 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Dissipateur_Instrument.SLDPRT", False, 0, e); m = sw.ActiveDoc
def vol(): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
P("volume", vol())
for n in ("Usinage_4e_encoche_paroi_tole", "Usinage_4d_encoche_prolongee"):
    f = m.FeatureByName(n)
    if f is None: continue
    m.ClearSelection2(True); f.Select2(False, 0); P("supprime", n, m.Extension.DeleteSelection2(1)); m.ClearSelection2(True); P("  volume", vol())
for n in ("Esquisse_Encoche_Paroi_Tole", "Esquisse_Encoche_Prolongee", "Esquisse2"):
    f = m.FeatureByName(n)
    if f is None: continue
    m.ClearSelection2(True); f.Select2(False, 0); P("supprime", n, m.Extension.DeleteSelection2(0)); m.ClearSelection2(True)
f = m.FeatureByName("Esquisse3")
if f is not None: f.Name = "Esquisse_Encoche_Paroi_Tole"
f = m.FeatureByName("Enlèv. mat.-Extru.3")
if f is not None: f.Name = "Usinage_4e_encoche_paroi_tole"
m.ForceRebuild3(False)
f = m.FirstFeature; t = []
while f is not None: t.append(f.Name); f = f.GetNextFeature
P("fin", t[-6:]); P("volume final", vol(), "attendu 169269,4")
e, w = ref(), ref(); P("save", m.Save3(1, e, w)); P("RESULT OK")
