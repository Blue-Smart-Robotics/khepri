"""Diagnostic r10 : trous O4,5 (cylindres r 2,25) du corps PCB de la PMP et de la carte de controle, en coordonnees assemblage."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
for c in top.GetComponents(False):
    n = c.Name2
    if "_PCB" in n.rsplit("/", 1)[-1] and n.startswith(("carte_pmp_r10", "carte_controle_r10")):
        t = c.Transform2.ArrayData; R = t[:9]; O = t[9:12]
        def X(p): return [round((p[0] * R[0] + p[1] * R[3] + p[2] * R[6] + O[0]) * 1000, 2), round((p[0] * R[1] + p[1] * R[4] + p[2] * R[7] + O[1]) * 1000, 2), round((p[0] * R[2] + p[1] * R[5] + p[2] * R[8] + O[2]) * 1000, 2)]
        trous = set()
        for b in (c.GetBodies2(0) or []):
            for f in (b.GetFaces() or []):
                s = f.GetSurface
                if s.IsCylinder:
                    cp = s.CylinderParams
                    if abs(cp[6] * 1000 - 2.25) < 0.02 or abs(cp[6] * 1000 - 1.6) < 0.02:
                        q = X(cp[:3]); trous.add((round(cp[6] * 2000, 2), q[0], q[2]))
        P(n, sorted(trous))
P("RESULT OK")
