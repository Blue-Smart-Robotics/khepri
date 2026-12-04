"""r11c : Usinage_4e du dissipateur dans le bon sens. Pour chaque sens de coupe : coupe, enregistrement, reconstruction de
l'assemblage et volume de l'intersection tole du bas / dissipateur ; garde le sens qui l'annule."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
NAT = BASE + r"\V4_Carte_facade\02_reconstruction"; TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def call(o, name, *a):
    f = getattr(o, name)
    try: return f(*a)
    except TypeError: return f
def part():
    e, w = ref(), ref(); sw.OpenDoc6(NAT + r"\Dissipateur_Instrument.SLDPRT", 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Dissipateur_Instrument.SLDPRT", False, 0, e); return sw.ActiveDoc
def inter():
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
    top.ForceRebuild3(False); cs = {c.Name2: c for c in top.GetComponents(True)}
    def corps(n):
        c = cs[n]; k = call(c.GetBody, "Copy"); k.ApplyTransform(c.Transform2); return k
    r = corps("Tole_Demi_Octo_Bas-1").Operations2(15901, corps("Dissipateur_Instrument-1"), 0)
    if isinstance(r, tuple): r = r[0]
    v = 0.0
    for k in (r or []): v += k.GetMassProperties(1.0)[3] * 1e9
    return round(v, 1)
m = part()
def vol(): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
for n in ("Usinage_4e_encoche_paroi_tole",):
    f = m.FeatureByName(n)
    if f is not None:
        m.ClearSelection2(True); f.Select2(False, 0); m.EditDelete; m.ClearSelection2(True)
for n in ("Esquisse_Encoche_Paroi_Tole", "Esquisse_Encoche_Paroi_0", "Esquisse_Encoche_Paroi_1"):
    f = m.FeatureByName(n)
    if f is not None: m.ClearSelection2(True); f.Select2(False, 0); m.EditDelete; m.ClearSelection2(True)
e, w = ref(), ref(); m.Save3(1, e, w); P("sans 4e : volume", vol(), "intersection", inter())
x0, x1, y0, y1 = -18.1, 1.53 - 17.33, -180.5, -30.4
garde = None
for flip in (False, True):
    m = part(); v1 = vol()
    m.ClearSelection2(True); m.FeatureByName("Plan_dessous_semelle").Select2(False, 0)
    sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True
    sm.CreateCornerRectangle(x0 / 1000, y0 / 1000, 0, x1 / 1000, y1 / 1000, 0); sm.AddToDB = False; sm.InsertSketch(True)
    f = m.FirstFeature; sk = None
    while f is not None:
        if f.GetTypeName2 == "ProfileFeature": sk = f
        f = f.GetNextFeature
    sk.Name = "Esquisse_Encoche_Paroi_Tole"; m.ClearSelection2(True); sk.Select2(False, 0)
    fe = m.FeatureManager.FeatureCut4(True, False, flip, 0, 0, 0.035, 0, False, False, False, False, 0, 0,
                                      False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
    if fe is None: P("flip", flip, "coupe impossible"); continue
    fe.Name = "Usinage_4e_encoche_paroi_tole"; d = round(vol() - v1, 1)
    e, w = ref(), ref(); m.Save3(1, e, w); vi = inter(); P("flip", flip, "delta", d, "intersection", vi)
    if vi < 1.0: garde = flip; break
    m = part(); m.ClearSelection2(True); m.FeatureByName("Usinage_4e_encoche_paroi_tole").Select2(False, 0); m.EditDelete; m.ClearSelection2(True)
    m.ClearSelection2(True); m.FeatureByName("Esquisse_Encoche_Paroi_Tole").Select2(False, 0); m.EditDelete; m.ClearSelection2(True)
    e, w = ref(), ref(); m.Save3(1, e, w)
m = part(); P("garde", garde, "volume final", vol()); e, w = ref(), ref(); P("save", m.Save3(1, e, w)); P("RESULT OK")
