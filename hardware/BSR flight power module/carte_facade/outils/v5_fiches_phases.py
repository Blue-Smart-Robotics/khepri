"""Fiches cable SurLok 3,6 mm coudees sur les 6 embases de phase. a : macros + couleurs ; b : pose (meme repere que
l'embase, sortie du cable vers +x) ; c : interferences des fiches ; d : images."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_fiches"
SL = V4 + r"\10_connecteurs\SurLok_simplifies"; TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
def save(d):
    e, w = ref(), ref(); P("save", d.GetTitle, d.Save3(1, e, w), e.value)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
RGB = {"O": (1.0, 0.45, 0.0), "B": (0.08, 0.08, 0.08), "R": (0.8, 0.05, 0.05)}
liste = json.load(open(MAC + r"\liste.json"))
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    for n, c in liste:
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        log = open(SL + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
        e, w = ref(), ref(); d = sw.OpenDoc6(SL + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        r, g, b = RGB[c]
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [r, g, b, 0.5, 0.8, 0.3, 0.3, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        e2, w2 = ref(), ref(); d.Extension.SaveAs3(SL + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
        sw.CloseDoc(d.GetTitle)
        P(n, ok, round(time.time() - t, 1), [l for l in log if l.startswith("FAIL") or "bad=1" in l][:3], [l for l in log if l.startswith("final")])
    P("RESULT OK")
if step == "b":
    for n, c in liste:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(SL + "\\" + n + ".SLDPRT", 1, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc()
    for c in top.GetComponents(True):
        if c.Name2.startswith("Fiche_SLPHPM"):
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    col = {c_: n for n, c_ in liste}
    for c in list(top.GetComponents(True)):
        b = c.Name2.rsplit("-", 1)[0]
        if b.startswith("SLPHIRMTPS"):
            a = list(c.Transform2.ArrayData)
            f = top.AddComponent5(SL + "\\" + col[b[-2]] + ".SLDPRT", 0, "", False, "", 0, 0, 0)
            if f is None: P("ECHEC", b); continue
            xf(f, top, a); P("fiche", b, f.Name2, box(f))
    top.EditRebuild3; save(top); P("RESULT PLACED")
if step == "c":
    top = topdoc()
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if "Fiche" in s: P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:160]}")
    idm.Done(); P("RESULT OK")
if step == "d":
    top = topdoc()
    comps = {c.Name2: c for c in top.GetComponents(True)}
    def vis(names, show):
        top.ClearSelection2(True)
        for n in names:
            if n in comps: comps[n].Select4(True, NUL, False)
        if show: top.ShowComponent2()
        else: top.HideComponent2()
        top.ClearSelection2(True)
    def shot(name, view, hide):
        vis(hide, False)
        top.ShowNamedView2("", view); top.ViewZoomtofit2()
        e, w = ref(), ref(); ok = top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w); P("img", name, ok, e.value)
        vis(hide, True)
    H = ["Tableau_de_bord_ep3-1"]
    shot("V5_fiches_phases_dessous.png", 6, H)
    shot("V5_fiches_phases_avant.png", 1, H)
    shot("V5_fiches_phases_gauche.png", 3, H)
    shot("V5_fiches_phases_iso_dessous.png", 8, H)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); save(top)
    P("RESULT OK")
