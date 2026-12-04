"""Diagnostic r10 : boites des vis M3x6 / M4x6 de la pile et de JB3 selon la configuration active."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
for conf in ("Défaut", "Fiches coudées", "Fiches droites"):
    P("==", conf, top.ShowConfiguration2(conf), top.GetActiveConfiguration.Name)
    for c in top.GetComponents(True):
        n = c.Name2
        if n.startswith(("Vis_M3x6", "Vis_M4x6_ISO7380_Pile", "Entretoise_M3_FF", "carte_pmp_r10", "carte_controle_r10")):
            try: b = [round(v * 1000, 2) for v in c.GetBox(False, False)]
            except Exception: b = None
            P(" ", n, b, [round(v, 5) for v in c.Transform2.ArrayData][9:12])
top.ShowConfiguration2("Défaut")
P("RESULT OK")
