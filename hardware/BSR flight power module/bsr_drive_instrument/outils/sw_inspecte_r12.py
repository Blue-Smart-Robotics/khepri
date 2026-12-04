"""Inspection avant r12 (pneumatique) : boites de tous les composants (tous niveaux) de la configuration active
-> _tmp/boites_r12.json ; fonctions de Raccord_Pression_M5 et Fond_Arriere_Octo."""
import os, json, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
P("configuration", t.ConfigurationManager.ActiveConfiguration.Name)
out = {}
for c in t.GetComponents(False):
    if c.IsSuppressed: continue
    try: b = [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: b = None
    try: tr = [round(v, 5) for v in c.Transform2.ArrayData]
    except Exception: tr = None
    par = c.GetParent
    out[c.Name2] = dict(box=b, tr=tr, path=c.GetPathName, top=par is None)
json.dump(out, open(BASE + r"\_tmp\boites_r12.json", "w"), indent=0)
P("composants", len(out))
for part in ("Raccord_Pression_M5", "Fond_Arriere_Octo"):
    e, w = ref(), ref(); d = sw.OpenDoc6(BASE + r"\V4_Carte_facade\02_reconstruction\\" + part + ".SLDPRT", 1, 1, "", e, w)
    f = d.FirstFeature; names = []
    while f is not None:
        if f.GetTypeName2 not in ("MaterialFolder", "SensorFolder", "DocsFolder", "DetailCabinet", "HistoryFolder", "SelectionSetFolder", "CommentsFolder", "FavoriteFolder", "EqnFolder", "InkMarkupFolder", "SurfaceBodyFolder", "SolidBodyFolder", "OriginProfileFeature", "RefPlane", "Attribute"):
            names.append(f"{f.Name}[{f.GetTypeName2}]{'(supp)' if f.IsSuppressed else ''}")
        f = f.GetNextFeature
    P("##", part, [round(v * 1000, 2) for v in d.GetPartBox(True)]); P("   ", " | ".join(names))
P("RESULT OK")
