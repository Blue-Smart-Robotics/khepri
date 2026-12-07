"""r17 : encoches de détrompage des inverseurs dans le capot (macro), puis vue de détail de la face."""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
B = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade"); V4 = B + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"
MAC = B + r"\Outils\macros_r17"
step = sys.argv[1]
if step == "m":
    import shutil
    if not os.path.exists(NAT + r"\Capot_Facade_Octo_avant_r17.SLDPRT"):
        sw.CloseDoc("Capot_Facade_Octo.SLDPRT")
    err = ref(); ok = sw.RunMacro2(MAC + r"\Capot_Facade_Octo.swb", "", "main", 1, err); P("macro", ok, err.value)
    fn = NAT + r"\logs\Capot_Facade_Octo.log"
    if os.path.exists(fn):
        for l in open(fn, encoding="latin-1").read().splitlines()[-8:]: P("  ", l)
    P("RESULT OK")
if step == "v":
    e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
    t.EditRebuild3
    cs = {c.Name2: c for c in t.GetComponents(True)}
    garde = ("Capot_Facade_Octo", "Tableau_de_bord", "Ensemble_Bague", "Ensemble_Ecran", "Module_AMOLED")
    cach = [n for n in cs if not n.startswith(garde) and not cs[n].IsSuppressed]
    t.ClearSelection2(True)
    for n in cach: cs[n].Select4(True, NUL, False)
    t.HideComponent2(); t.ClearSelection2(True)
    t.ShowNamedView2("", 1); t.ViewZoomtofit2(); mv = t.ActiveView; mv.Scale2 = mv.Scale2 * 1.7; t.GraphicsRedraw2()
    e, w = ref(), ref(); P("img", t.Extension.SaveAs3(V4 + r"\V5r_capot_ergots_inverseurs.png", 0, 3, NUL, NUL, e, w))
    for n in cach: cs[n].Select4(True, NUL, False)
    t.ShowComponent2(); t.ClearSelection2(True); t.ShowNamedView2("", 7); t.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "u":     # retire la première version des ergots
    p = NAT + r"\Capot_Facade_Octo.SLDPRT"
    e, w = ref(), ref(); d = sw.OpenDoc6(p, 1, 1, "", e, w); e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); d = sw.ActiveDoc
    for n, typ in (("Ergots_inverseurs_r17", "BODYFEATURE"), ("Esquisse_Ergots_inverseurs_r17", "SKETCH")):
        d.ClearSelection2(True); ok = d.Extension.SelectByID2(n, typ, 0, 0, 0, False, 0, NUL, 0)
        P("sel", n, ok, d.Extension.DeleteSelection2(0) if ok else None)
    d.ForceRebuild3(False); e, w = ref(), ref(); P("save", d.Save3(1, e, w)); P("RESULT OK")
if step == "g":     # capot rouge de SW103 retourné (charnière en bas), puis interférences du capot rouge
    e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
    mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
    c = [x for x in t.GetComponents(True) if x.Name2.startswith("Capot_Rouge_SW103")][0]
    a = list(c.Transform2.ArrayData); cx, cy = 0.02963, 0.032
    P("avant", [round(v, 5) for v in a[:12]])
    for i in (0, 3, 6): a[i], a[i + 1] = -a[i], -a[i + 1]          # R . Rz(pi)
    a[9], a[10] = 2 * cx - a[9], 2 * cy - a[10]
    c.Select4(False, NUL, False); t.UnfixComponent(); t.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    c.Select4(False, NUL, False); t.FixComponent(); t.ClearSelection2(True); t.EditRebuild3
    P("apres", [round(v * 1000, 2) for v in c.GetBox(False, False)])
    t.ShowNamedView2("", 7); t.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "i":
    e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
    im = t.InterferenceDetectionManager
    t.ClearSelection2(True)
    for x in t.GetComponents(True):
        if x.Name2.startswith(("Capot_Rouge_SW103", "Carte_facade_octo", "Capot_Facade_Octo", "Tableau_de_bord", "Ensemble_Bague", "Ensemble_Ecran")): x.Select4(True, NUL, False)
    im.TreatCoincidenceAsInterference = False; im.IncludeMultibodyPartInterferences = False
    res = im.GetInterferences or []
    for r in res:
        cs = [x.Name2 for x in r.Components]
        if any("Capot_Rouge" in n for n in cs): P("INT", round(r.Volume * 1e9, 3), " <> ".join(cs))
    im.Done(); t.ClearSelection2(True)
    e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
