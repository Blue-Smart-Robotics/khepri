"""r19 : inverseur à trois positions. m : macros (7211, capot, plaque) ; f : carte façade r19 importée et mise à la place
de la r16 (même transformation), capot rouge inchangé ; i : interférences façade ; v : vues."""
import os, sys, time, json, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
B = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade"); V4 = B + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"
INV = V4 + r"\13_inverseurs"; MAC = B + r"\Outils\macros_r19"; TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
STP = B + r"\KiCad_carte_facade\doc\carte_facade_r19b.step"; ASM = V4 + r"\07_carte_facade\Carte_facade_octo_r19b.SLDASM"
DOS = {"CK_7211_K12_encombrement": INV, "Capot_Facade_Octo": NAT, "Plaque_Fond_Octo": NAT}
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
step = sys.argv[1]
if step == "m":
    for n in json.load(open(MAC + r"\liste.json")):
        d = DOS[n]
        for sd in ("logs", "step"): os.makedirs(d + "\\" + sd, exist_ok=True)
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        P(n, "macro", ok, err.value, round(time.time() - t, 1))
        fn = d + r"\logs\\" + n + ".log"
        for l in (open(fn, encoding="latin-1").read().splitlines() if os.path.exists(fn) else []):
            if l.startswith(("init", "ok|", "final", "FAIL")) or "bad=" in l and not l.endswith("bad=0"): P("   ", l)
    P("RESULT OK")
if step == "f":
    t = time.time(); imp = sw.GetImportFileData(STP); err = ref(); d = sw.LoadFile4(STP, "r", imp, err); P("import", d is not None, err.value, round(time.time() - t, 1))
    time.sleep(3); d = sw.ActiveDoc; os.makedirs(os.path.dirname(ASM), exist_ok=True)
    e, w = ref(), ref(); P("saveas", d.Extension.SaveAs3(ASM, 0, 1 | 4, NUL, NUL, e, w), e.value)
    uq = [c for c in d.GetComponents(False) if "UQFN-20" in c.Name2]
    if len(uq) > 1:
        uq[-1].Select4(False, NUL, False); d.EditDelete(); d.ClearSelection2(True); e, w = ref(), ref(); d.Save3(1, e, w); P("UQFN-20 en double retire")
    sw.CloseDoc(d.GetTitle)
    top = topdoc(); old = [c for c in top.GetComponents(True) if c.Name2.startswith(("Carte_facade_octo_r16", "Carte_facade_octo_r19"))][0]
    a = list(old.Transform2.ArrayData); P("ancienne", old.Name2, box(old))
    old.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True)
    sw.DocumentVisible(False, 2); e, w = ref(), ref(); sw.OpenDoc6(ASM, 2, 1, "", e, w); sw.DocumentVisible(True, 2)
    top = topdoc(); c = top.AddComponent5(ASM, 0, "", False, "", 0, 0, 0)
    c.Select4(False, NUL, False); top.UnfixComponent(); top.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    c.Select4(False, NUL, False); top.FixComponent(); top.ClearSelection2(True)
    top.EditRebuild3; P("nouvelle", c.Name2, box(c)); e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "i":
    top = topdoc(); im = top.InterferenceDetectionManager; top.ClearSelection2(True)
    for x in top.GetComponents(True):
        if x.Name2.startswith(("Capot_Rouge_SW103", "Carte_facade_octo", "Capot_Facade_Octo", "Plaque_Fond_Octo", "Tableau_de_bord", "Anneau_LED")): x.Select4(True, NUL, False)
    im.TreatCoincidenceAsInterference = False; im.IncludeMultibodyPartInterferences = False
    res = im.GetInterferences or []
    L = []
    for r in res:
        cs = [x.Name2 for x in r.Components]; L.append((round(r.Volume * 1e9, 3), " <> ".join(cs)))
    im.Done(); top.ClearSelection2(True)
    for v, n in sorted(L, reverse=True): P("INT", v, n)
    P("total", len(L)); P("RESULT OK")
if step == "v":
    top = topdoc(); cs = {c.Name2: c for c in top.GetComponents(True)}
    garde = ("Capot_Facade_Octo", "Tableau_de_bord", "Ensemble_Bague", "Ensemble_Ecran", "Module_AMOLED", "Carte_facade_octo", "Capot_Rouge", "Anneau_LED", "Visserie_Fixation")
    cach = [n for n in cs if not n.startswith(garde) and not cs[n].IsSuppressed]
    top.ClearSelection2(True)
    for n in cach: cs[n].Select4(True, NUL, False)
    top.HideComponent2(); top.ClearSelection2(True)
    for nom, vue, k in (("V5t_inverseur_3_positions_face.png", 1, 1.0), ("V5t_inverseur_3_positions_iso.png", 7, 1.0)):
        top.ShowNamedView2("", vue); top.ViewZoomtofit2(); mv = top.ActiveView; mv.Scale2 = mv.Scale2 * k; top.GraphicsRedraw2()
        e, w = ref(), ref(); P("img", nom, top.Extension.SaveAs3(V4 + "\\" + nom, 0, 3, NUL, NUL, e, w))
    for n in cach: cs[n].Select4(True, NUL, False)
    top.ShowComponent2(); top.ClearSelection2(True); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
