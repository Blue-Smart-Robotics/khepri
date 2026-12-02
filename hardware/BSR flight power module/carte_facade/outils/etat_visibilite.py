"""Liste les composants caches, supprimes ou transparents de l'assemblage de reference (tous niveaux)."""
import win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
TOP = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
t = None
for d in (sw.GetDocuments or []):
    if d.GetPathName.lower() == TOP.lower(): t = d
if t is None:
    e, w = ref(), ref(); t = sw.OpenDoc6(TOP, 2, 1, "", e, w)
e = ref(); sw.ActivateDoc3(t.GetTitle, False, 0, e); t = sw.ActiveDoc
print("doc", t.GetPathName, "config", t.ConfigurationManager.ActiveConfiguration.Name, flush=True)
n = 0
for c in t.GetComponents(False):
    n += 1
    s = []
    if c.IsSuppressed: s.append("SUPPRIME")
    try:
        if c.Visible == 0: s.append("CACHE")
    except Exception: pass
    try:
        if c.IsHidden(True): s.append("cache(dans contexte)")
    except Exception: pass
    try:
        if c.GetExcludeFromBOM: pass
    except Exception: pass
    if s: print(" | ".join(s), c.Name2, c.GetPathName.split("\\")[-1], flush=True)
print("composants", n)
# vues nommees et config d'eclatement
cm = t.ConfigurationManager.ActiveConfiguration
try: print("vues eclatees", t.GetExplodedViewNames2(cm.Name) if hasattr(t, "GetExplodedViewNames2") else t.GetExplodedViewNames(cm.Name))
except Exception as ex: print("eclatee ?", ex)
print("RESULT OK")
