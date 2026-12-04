"""Diagnostic r10 : ouvre SEUL carte_pmp_r10.SLDASM / carte_controle_r10.SLDASM (tout le reste ferme) et liste les trous
O4,5 / O3,2 du corps PCB, en repere de la sous-assemblage (KiCad : X, -Y)."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
PILE = BASE + r"\V4_Carte_facade\09_pile_BSR"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
sw.CloseAllDocuments(True); P("docs ouverts", sw.GetDocumentCount)
for nom in sys.argv[1:]:
    path = PILE + f"\\{nom}\\{nom}.SLDASM"
    e, w = ref(), ref(); d = sw.OpenDoc6(path, 2, 1, "", e, w); P(nom, d is not None, e.value, w.value)
    for c in d.GetComponents(False):
        if c.Name2.endswith("_PCB.step-1"):
            t = c.Transform2.ArrayData; R = t[:9]; O = t[9:12]; trous = set()
            for b in (c.GetBodies2(0) or []):
                for f in (b.GetFaces() or []):
                    s = f.GetSurface
                    if s.IsCylinder:
                        cp = s.CylinderParams
                        if abs(cp[6] * 1000 - 2.25) < 0.02:
                            p = cp[:3]; trous.add((round((p[0]*R[0]+p[1]*R[3]+p[2]*R[6]+O[0])*1000, 2), round((p[0]*R[1]+p[1]*R[4]+p[2]*R[7]+O[1])*1000, 2)))
            P("  ", c.Name2, c.GetPathName, sorted(trous))
    sw.CloseAllDocuments(True)
P("RESULT OK")
