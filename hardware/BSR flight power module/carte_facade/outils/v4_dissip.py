"""Place le dissipateur usine dans l'instrument (ailettes vers le bas) et allonge les toles a 230 mm."""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v4"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
XI = 17.33
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [v * 1000 for v in c.GetBox(False, False)]
    except Exception: return None
def opendoc(p, typ, vis=True):
    if not vis: sw.DocumentVisible(False, typ)
    e, w = ref(), ref(); d = sw.OpenDoc6(p, typ, 1, "", e, w)
    if not vis: sw.DocumentVisible(True, typ)
    P("open", os.path.basename(p), d is not None, e.value)
    if vis and d is not None:
        e = ref(); sw.ActivateDoc3(d.GetTitle + (".SLDASM" if typ == 2 else ".SLDPRT"), False, 0, e); return sw.ActiveDoc
    return d
def save(d):
    e, w = ref(), ref(); P("save", d.GetTitle, d.Save3(1, e, w), e.value, w.value)
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    doc.EditRebuild3; c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    P("close all", sw.CloseAllDocuments(True))
    top = opendoc(TOP, 2)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Tole_Demi_Octo", "Dissipateur_Instrument"):
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top)
    P("close all", sw.CloseAllDocuments(True))
    os.makedirs(BASE + r"\Dissipateur\step", exist_ok=True); os.makedirs(BASE + r"\Dissipateur\logs", exist_ok=True)
    for n in ("Tole_Demi_Octo", "Dissipateur_Instrument"):
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        log = open(NAT + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
        P("macro", n, ok, round(time.time() - t, 1), [l for l in log if l.startswith("FAIL")], log[-2])
    P("RESULT OK")
if step == "b":
    P("close all", sw.CloseAllDocuments(True))
    for n in ("Tole_Demi_Octo", "Dissipateur_Instrument"):
        opendoc(NAT + "\\" + n + ".SLDPRT", 1, vis=False)
    top = opendoc(TOP, 2)
    items = [(NAT + r"\Tole_Demi_Octo.SLDPRT", [1,0,0, 0,1,0, 0,0,1, 0,0,0, 1.0, 0,0,0]),
             (NAT + r"\Tole_Demi_Octo.SLDPRT", [-1,0,0, 0,-1,0, 0,0,1, 2*XI/1000,0,0, 1.0, 0,0,0]),
             # rotation de 180 deg autour de x : ailettes vers le bas, extrusion vers l'arriere ; bout des ailettes a y -40, face avant a z -20
             (NAT + r"\Dissipateur_Instrument.SLDPRT", [1,0,0, 0,-1,0, 0,0,-1, XI/1000, -1.5/1000, -20/1000, 1.0, 0,0,0])]
    for path, a in items:
        c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC ajout", path); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Tole_Demi_Octo", "Dissipateur_Instrument", "Plaque_Fond_Octo", "Carte_facade_octo"):
            b = box(c); P("TOP", c.Name2, ";".join(f"{v:.2f}" for v in b) if b else "?")
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = False; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if "Dissipateur" in s or "Tole" in s: P(f"  INT {it.Volume*1e9:9.3f} mm3  {s}")
    idm.Done()
    P("RESULT OK")
