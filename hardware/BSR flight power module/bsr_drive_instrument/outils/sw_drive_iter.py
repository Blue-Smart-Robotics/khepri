"""Boucle KiCad -> SolidWorks : importe le STEP de la Drive (revision rNN), l'enregistre en piece, la met a la place de
l'ancienne bsr_drive (meme transformation), compare les encombrements et liste les interferences de la Drive."""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
REV = sys.argv[1]
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; PILE = V4 + r"\09_pile_BSR"
STEP = BASE + rf"\BSR_Drive_KiCad\step\bsr_drive_instrument_{REV}.step"
PRT = PILE + rf"\bsr_drive_instrument_{REV}.SLDASM"     # le STEP KiCad arrive en assemblage
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
step = sys.argv[2] if len(sys.argv) > 2 else "a"
if step == "a":
    t = time.time()
    imp = sw.GetImportFileData(STEP)
    err = ref(); d = sw.LoadFile4(STEP, "r", imp, err); P("import", d is not None, err.value, round(time.time() - t, 1))
    if d is not None:
        e, w = ref(), ref(); P("save", d.Extension.SaveAs3(PRT, 0, 1, NUL, NUL, e, w), e.value, d.GetType)
        try: P("box piece", [round(v * 1000, 2) for v in d.GetPartBox(True)])
        except Exception as ex: P("box?", ex)
        sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(PRT, 2, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc()
    old = None
    for c in top.GetComponents(True):
        n = c.Name2.rsplit("-", 1)[0]
        if n == "bsr_drive" or n.startswith("bsr_drive_instrument"):
            if not c.IsSuppressed and old is None and n == "bsr_drive": old = c
            if n.startswith("bsr_drive_instrument"):
                nm = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", nm)
    if old is None:
        for c in top.GetComponents(True):
            if c.Name2.rsplit("-", 1)[0] == "bsr_drive": old = c
    a = list(old.Transform2.ArrayData)
    P("ancienne", old.Name2, box(old))
    c = top.AddComponent5(PRT, 0, "", False, "", 0, 0, 0)
    a[10] += (1.99224 + 0.91) / 1000   # KiCad : face F a z = epaisseur (Altium : 0) ; +0,91 : rondelles isolantes de 1 mm (face F a y -0,5)
    xf(c, top, a); P("nouvelle", c.Name2, box(c))
    old.Select4(False, NUL, False); top.EditSuppress2; top.ClearSelection2(True); P("ancienne supprimee (suppression SW, gardee pour comparaison)")
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT PLACED")
if step == "c":
    top = topdoc()
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    res = idm.GetInterferences; P("interferences", len(res or []))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if "bsr_drive" in s: P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:200]}")
    idm.Done(); P("RESULT OK")
