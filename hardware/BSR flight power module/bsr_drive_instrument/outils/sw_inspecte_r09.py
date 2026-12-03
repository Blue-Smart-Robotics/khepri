"""Inspection avant r09 : boites de tous les composants (tous niveaux) -> _tmp/boites_r09.json ; fonctions des pieces
qui portent les embases SurLok (dissipateur, tole en L, fond, embases) ; transformations des embases."""
import os, sys, json, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
out = {}
for c in t.GetComponents(False):
    if c.IsSuppressed: continue
    try: b = [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: b = None
    try: tr = [round(v, 5) for v in c.Transform2.ArrayData]
    except Exception: tr = None
    path = c.GetPathName
    out[c.Name2] = dict(box=b, tr=tr, vis=c.Visible, path=path, top=c.GetParent() is None)
json.dump(out, open(BASE + r"\_tmp\boites_r09.json", "w"), indent=0)
P("composants", len(out))
for n, v in out.items():
    if v["top"] and any(k in n for k in ("SLP", "Fiche", "Tole", "Fond", "Dissip", "Barrette", "Vis", "Ecrou", "REDCUBE", "Entretoise", "Languette")):
        P(n, v["box"], v["tr"][:9] if v["tr"] else None, "cache" if v["vis"] == 0 else "")
for part in ("Dissipateur_Instrument", "Tole_Encoche_Phases_L", "Fond_Arriere_Octo", "SLPHIRMTPSR1", "SLPIRBTPSR0"):
    for n, v in out.items():
        if n.rsplit("-", 1)[0] == part:
            e, w = ref(), ref(); d = sw.OpenDoc6(v["path"], 1, 1, "", e, w)
            if d is None: P("ECHEC", part); break
            f = d.FirstFeature; names = []
            while f is not None:
                if f.GetTypeName2 not in ("MaterialFolder", "SensorFolder", "DocsFolder", "DetailCabinet", "HistoryFolder", "SelectionSetFolder", "CommentsFolder", "FavoriteFolder", "EqnFolder", "InkMarkupFolder", "SurfaceBodyFolder", "SolidBodyFolder", "ProfileFeature", "OriginProfileFeature", "RefPlane", "Attribute"):
                    names.append(f"{f.Name}[{f.GetTypeName2}]{'(supp)' if f.IsSuppressed else ''}")
                f = f.GetNextFeature
            P("##", part, v["path"]); P("   ", " | ".join(names))
            break
P("RESULT OK")
