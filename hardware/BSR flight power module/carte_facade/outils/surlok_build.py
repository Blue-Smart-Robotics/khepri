"""Construit les 16 embases SurLok simplifiees (macros), les colore et les enregistre."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
MAC = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\Outils\macros_conn")
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\10_connecteurs\SurLok_simplifies")
os.makedirs(BASE + r"\logs", exist_ok=True); os.makedirs(BASE + r"\step", exist_ok=True)
RGB = {"O": (1.0, 0.45, 0.0), "B": (0.08, 0.08, 0.08), "R": (0.8, 0.05, 0.05)}
liste = json.load(open(MAC + r"\liste.json"))
sel = sys.argv[1:] or [n for n, *_ in liste]
for n, c, term, size in liste:
    if n not in sel: continue
    err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
    log = open(BASE + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
    bad = [l for l in log if l.startswith("FAIL") or "bad=1" in l or "bad=2" in l]
    e, w = ref(), ref(); d = sw.OpenDoc6(BASE + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
    r, g, b = RGB[c]
    d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [r, g, b, 0.5, 0.8, 0.3, 0.3, 0.0, 0.0])
    e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
    e2, w2 = ref(), ref(); d.Extension.SaveAs3(BASE + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
    sw.CloseDoc(d.GetTitle)
    P(n, ok, round(time.time() - t, 1), bad[:3], log[-2])
P("RESULT OK")
