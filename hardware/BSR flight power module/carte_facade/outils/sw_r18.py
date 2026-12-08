"""r18 : anneau lumineux en C. m : macros (anneau neuf, logement dans le capot) ; b : pose de l'anneau dans l'assemblage
(repère identique) ; i : interférences de l'anneau ; v : vues."""
import os, sys, json, time, math, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
B = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade"); V4 = B + r"\V4_Carte_facade"
NAT = V4 + r"\02_reconstruction"; AN = V4 + r"\14_anneau_led"; MAC = B + (r"\Outils\macros_r18b" if os.environ.get("R18B") else r"\Outils\macros_r18")
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
DOS = {"Anneau_LED_C": AN, "Capot_Facade_Octo": NAT}
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
step = sys.argv[1]
PFX = "V5s_guide_led_L" if os.environ.get("R18B") else "V5s_anneau_led_C"
if step == "m":
    for n in json.load(open(MAC + r"\liste.json")):
        d = DOS[n]
        for sd in ("logs", "step"): os.makedirs(d + "\\" + sd, exist_ok=True)
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err); P(n, "macro", ok, err.value)
        fn = d + "\\logs\\" + n + ".log"
        if os.path.exists(fn):
            for l in open(fn, encoding="latin-1").read().splitlines():
                if l.startswith(("init", "ok|", "final", "sk|", "FAIL")) or "bad=" in l: P("   ", l)
    e, w = ref(), ref(); a = sw.OpenDoc6(AN + r"\Anneau_LED_C.SLDPRT", 1, 1, "", e, w)
    # opale : blanc laiteux, un peu transparent, légèrement émissif pour le rendu
    a.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.97, 0.97, 0.95, 0.6, 0.8, 0.3, 0.3, 0.35, 0.15])
    e1, w1 = ref(), ref(); P("couleur anneau", a.Save3(1, e1, w1)); P("boite", [round(v * 1000, 2) for v in a.GetPartBox(True)])
    sw.CloseDoc(a.GetTitle); P("RESULT OK")
if step == "b":
    t = topdoc()
    if any(c.Name2.startswith("Anneau_LED_C") for c in t.GetComponents(True)): P("deja pose")
    else:
        p = AN + r"\Anneau_LED_C.SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        t = topdoc(); c = t.AddComponent5(p, 0, "", False, "", 0, 0, 0)
        c.Select4(False, NUL, False); t.FixComponent(); t.ClearSelection2(True)
        P("pose", c.Name2, [round(v * 1000, 2) for v in c.GetBox(False, False)])
    t.EditRebuild3; e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "i":
    t = topdoc(); im = t.InterferenceDetectionManager
    im.TreatCoincidenceAsInterference = False; im.IncludeMultibodyPartInterferences = False
    res = im.GetInterferences or []
    n = 0
    for r in res:
        cs = [x.Name2 for x in r.Components]
        if any("Anneau_LED" in s for s in cs) or (any("Capot_Facade" in s for s in cs) and any(k in " ".join(cs) for k in ("MountBase", "Bague", "Rotor"))):
            P("INT", round(r.Volume * 1e9, 3), " <> ".join(cs)); n += 1
    P("total", len(res), "dont anneau / capot-bouton", n); im.Done(); P("RESULT OK")
if step == "v":
    t = topdoc()
    old = (sw.GetUserPreferenceIntegerValue(6), sw.GetUserPreferenceIntegerValue(9), sw.GetUserPreferenceToggle(28))
    sw.SetUserPreferenceIntegerValue(6, 1); sw.SetUserPreferenceIntegerValue(9, 200); sw.SetUserPreferenceToggle(28, True)
    cs = {c.Name2: c for c in t.GetComponents(True)}
    def vue(nom, view, roty=0.0, k=1.0, garde=None, zoom=None):
        cach = []
        if garde:
            cach = [n for n in cs if not n.startswith(garde) and not cs[n].IsSuppressed]
            t.ClearSelection2(True)
            for n in cach: cs[n].Select4(True, NUL, False)
            if cach: t.HideComponent2()
        t.ShowNamedView2("", view)
        if roty: t.ActiveView.RotateAboutCenter(roty, 0.0)
        if zoom:
            t.ClearSelection2(True)
            for n in cs:
                if n.startswith(zoom): cs[n].Select4(True, NUL, False)
            t.ViewZoomToSelection(); t.ClearSelection2(True)
        else: t.ViewZoomtofit2()
        mv = t.ActiveView; mv.Scale2 = mv.Scale2 * k; t.GraphicsRedraw2()
        e, w = ref(), ref(); P("img", nom, t.Extension.SaveAs3(V4 + "\\" + nom, 0, 3, NUL, NUL, e, w))
        if cach:
            t.ClearSelection2(True)
            for n in cach: cs[n].Select4(True, NUL, False)
            t.ShowComponent2(); t.ClearSelection2(True)
    vue(PFX + "_face.png", 1, zoom=("Anneau_LED_C",), k=0.8)
    vue(PFX + "_iso.png", 7, zoom=("Anneau_LED_C",), k=0.75)
    vue(PFX + "_seul.png", 7, garde=("Anneau_LED_C", "Carte_facade", "MountBase"), zoom=("Anneau_LED_C",), k=0.8)
    sw.SetUserPreferenceIntegerValue(6, old[0]); sw.SetUserPreferenceIntegerValue(9, old[1]); sw.SetUserPreferenceToggle(28, old[2])
    t.ShowNamedView2("", 7); t.ViewZoomtofit2(); e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "t":     # transformation identité pour l'anneau (pièce dessinée dans le repère de l'assemblage)
    t = topdoc(); mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
    c = [x for x in t.GetComponents(True) if x.Name2.startswith("Anneau_LED_C")][0]
    c.Select4(False, NUL, False); t.UnfixComponent(); t.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]))
    c.Select4(False, NUL, False); t.FixComponent(); t.ClearSelection2(True); t.EditRebuild3
    P("pose", [round(v * 1000, 2) for v in c.GetBox(False, False)])
    e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "q":
    t = topdoc()
    for c in t.GetComponents(False):
        if any(k in c.Name2 for k in ("SOIC-16W_7.5x10.3mm_P1.27mm.step-1", "C_0402_1005Metric_1.step-16", "MS-DO0164FMST02-1")):
            P(c.Name2.split("/")[-1], [round(v * 1000, 2) for v in c.GetBox(False, False)])
    P("RESULT OK")
if step == "u":     # retire le logement r18 du capot et ferme / régénère l'anneau
    t = topdoc()
    e, w = ref(), ref(); d = sw.OpenDoc6(NAT + r"\Capot_Facade_Octo.SLDPRT", 1, 1, "", e, w); e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); d = sw.ActiveDoc
    for n, typ in (("Logement_anneau_LED_r18", "BODYFEATURE"), ("Esquisse_Logement_Anneau_C_r18", "SKETCH")):
        d.ClearSelection2(True); ok = d.Extension.SelectByID2(n, typ, 0, 0, 0, False, 0, NUL, 0); P("sel", n, ok, d.Extension.DeleteSelection2(0) if ok else None)
    d.ForceRebuild3(False); e, w = ref(), ref(); P("save capot", d.Save3(1, e, w))
    e, w = ref(), ref(); a = sw.OpenDoc6(AN + r"\Anneau_LED_C.SLDPRT", 1, 1, "", e, w); e = ref(); sw.ActivateDoc3(a.GetTitle, False, 0, e); a = sw.ActiveDoc
    for n, typ in (("Entailles_bossages_vis", "BODYFEATURE"), ("Esquisse_Entailles_H101_H102", "SKETCH"), ("Anneau_C", "BODYFEATURE"), ("Esquisse_Anneau_C", "SKETCH")):
        a.ClearSelection2(True); ok = a.Extension.SelectByID2(n, typ, 0, 0, 0, False, 0, NUL, 0); P("sel", n, ok, a.Extension.DeleteSelection2(0) if ok else None)
    e, w = ref(), ref(); P("save anneau vide", a.Save3(1, e, w)); sw.CloseDoc(a.GetTitle); P("RESULT OK")
