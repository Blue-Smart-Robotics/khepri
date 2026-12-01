"""Exporte le developpe de la demi-tole en DXF et la tole en STEP, et donne les dimensions du flan."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
for NOM in ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas"):
    P(NOM)
    e, w = ref(), ref(); d = sw.OpenDoc6(NAT + "\\" + NOM + ".SLDPRT", 1, 1, "", e, w); P("open", d is not None, e.value)
    e = ref(); sw.ActivateDoc3(d.GetTitle + ".SLDPRT", False, 0, e); d = sw.ActiveDoc
    os.makedirs(V4 + r"\08_toles", exist_ok=True)
    dxf = V4 + "\\08_toles\\" + NOM + "_developpe.dxf"
    d._FlagAsMethod("ExportToDWG2")
    ok = d.ExportToDWG2(dxf, d.GetPathName, 1, True, NUL, False, False, 1 | 4 | 8, NUL)
    P("dxf", ok, os.path.exists(dxf), os.path.getsize(dxf) if os.path.exists(dxf) else 0)
    f = d.FirstFeature
    while f is not None:
        if f.GetTypeName2 in ("FlatPattern",):
            P("flat", f.Name)
            f.SetSuppression2(1, 2, NUL)   # depli
            d.EditRebuild3
            b = d.GetPartBox(True); P("box deplie", ";".join(f"{v*1000:.2f}" for v in b))
            f.SetSuppression2(0, 2, NUL)
            d.EditRebuild3
        f = f.GetNextFeature
    e1, w1 = ref(), ref(); P("step", d.Extension.SaveAs3(V4 + "\\08_toles\\" + NOM + ".step", 0, 1, NUL, NUL, e1, w1), e1.value)
    sw.CloseDoc(d.GetTitle)
P("RESULT OK")

