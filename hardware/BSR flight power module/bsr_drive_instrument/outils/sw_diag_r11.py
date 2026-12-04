"""Diagnostic r11 : boite(s) de l'interference tole du bas / dissipateur, boites des deux pieces, corps de la tole."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
P(top.ShowConfiguration2("Fiches coudées"))
for c in top.GetComponents(True):
    if c.Name2.startswith(("Tole_Demi_Octo_Bas", "Dissipateur_Instrument")):
        P(c.Name2, [round(v * 1000, 2) for v in c.GetBox(False, False)], [round(v, 4) for v in c.Transform2.ArrayData])
idm = top.InterferenceDetectionManager
idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True
for it in (idm.GetInterferences or []):
    try: comps = [c.Name2 for c in it.Components]
    except Exception: continue
    if not any(n.startswith("Tole_Demi_Octo_Bas") for n in comps): continue
    P("INT", comps, round(it.Volume * 1e9, 1))
    for attr in ("Interference", "InterferenceBody", "GetInterferenceBody"):
        try:
            b = getattr(it, attr)
            if callable(b): b = b()
            bb = b.GetBodyBox
            if callable(bb): bb = bb()
            P("  boite", attr, [round(v * 1000, 2) for v in bb])
            fs = b.GetFaces() if hasattr(b, "GetFaces") else None
            P("  faces", len(fs) if fs else None); break
        except Exception as ex: P("  ", attr, "non", str(ex)[:80])
idm.Done(); P("RESULT OK")
