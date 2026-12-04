"""Vues des pieces pneumatiques r12 (images PNG dans 11_pneumatique\vues)."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
PN = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\11_pneumatique")
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
os.makedirs(PN + r"\vues", exist_ok=True)
for n, vues in (("Cloche_MS5611_Statique", (7, 6, 1)), ("Cloche_MS5611_TE", (7, 6)), ("Traversee_Pneumatique", (7, 4)), ("HSC_SMT_RR_Honeywell", (7, 5))):
    e, w = ref(), ref(); d = sw.OpenDoc6(PN + "\\" + n + ".SLDPRT", 1, 0, "", e, w)
    e = ref(); sw.ActivateDoc3(n + ".SLDPRT", False, 0, e); d = sw.ActiveDoc
    for v in vues:
        d.ShowNamedView2("", v); d.ViewZoomtofit2()
        e, w = ref(), ref(); P(n, v, d.Extension.SaveAs3(PN + rf"\vues\{n}_{v}.png", 0, 1, NUL, NUL, e, w))
    sw.CloseDoc(d.GetTitle)
P("RESULT OK")
