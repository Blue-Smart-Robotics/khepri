"""Controle d interferences complet (r15b) (toutes les paires, sans filtre de noms) dans une configuration de l'assemblage :
argument coudees | droites | ph_droites | dc_droites ; ecrit _tmp/interferences_r12_<arg>.txt."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
CONF = {"coudees": "Fiches coudées", "droites": "Fiches droites", "ph_droites": "Phases droites, DC coudées", "dc_droites": "Phases coudées, DC droites"}
tag = sys.argv[1] if len(sys.argv) > 1 else "coudees"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
P("configuration", CONF[tag], top.ShowConfiguration2(CONF[tag]))
idm = top.InterferenceDetectionManager
idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = False
rows = []
for it in (idm.GetInterferences or []):
    try: comps = [c.Name2 for c in it.Components]
    except Exception: comps = ["?"]
    rows.append((it.Volume * 1e9, " <> ".join(comps)))
idm.Done(); rows.sort(reverse=True)
lines = [f"configuration {CONF[tag]} : interferences {len(rows)}"] + [f"  INT {v:10.3f} mm3  {s[:260]}" for v, s in rows]
open(BASE + rf"\_tmp\interferences_r15b_{tag}.txt", "w", encoding="utf-8").write("\n".join(lines))
for l in lines: P(l)
P("RESULT OK")
