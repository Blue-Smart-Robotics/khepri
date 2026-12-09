"""r20 : anneau LED autour du rotor + bande transparente fixe sous le bouton.
b : sauvegardes (avant_r20) et pieces neuves vides ; m : macros (bague, spacer, capot, carte LED, bande) ; c : couleurs ;
a : assemblage (retire Anneau_LED_C, pose carte LED et bande) ; i : interferences ; v : vues."""
import os, sys, time, json, shutil, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
B = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade"); V4 = B + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"
V1 = B + r"\V1_SmartKnob_origine\02_reconstruction"; AN = V4 + r"\15_anneau_led_r20"; OLD = V4 + r"\14_anneau_led"; MAC = B + r"\Outils\macros_r20"; TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
DOS = {"Bague_Rotative_175_TDB": NAT, "RotorSpacer_TDB": NAT, "Capot_Facade_Octo": NAT, "Carte_LED_anneau": AN, "Bande_LED": AN}
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
step = sys.argv[1]
if step == "b":
    for n in ("Capot_Facade_Octo", "Bague_Rotative_175_TDB", "RotorSpacer_TDB"):
        s, d = f"{NAT}\\{n}.SLDPRT", f"{NAT}\\{n}_avant_r20.SLDPRT"
        if not os.path.exists(d): shutil.copy2(s, d); P("sauvegarde", d)
    d = NAT + r"\SmartKnob_KHEPRI_175_TDB_avant_r20.SLDASM"
    if not os.path.exists(d): shutil.copy2(TOP, d); P("sauvegarde", d)
    for sd in ("logs", "step"): os.makedirs(AN + "\\" + sd, exist_ok=True)
    tmpl = sw.GetUserPreferenceStringValue(8); P("gabarit", tmpl)
    for n in ("Carte_LED_anneau", "Bande_LED"):
        p = f"{AN}\\{n}.SLDPRT"
        if os.path.exists(p): P("existe", p); continue
        doc = sw.NewDocument(tmpl, 0, 0, 0); e, w = ref(), ref(); P("cree", n, doc.Extension.SaveAs3(p, 0, 1 | 4, NUL, NUL, e, w), e.value)
        sw.CloseDoc(doc.GetTitle)
    P("RESULT OK")
if step == "m":
    noms = sys.argv[2:] or json.load(open(MAC + r"\liste.json"))
    for n in noms:
        d = DOS[n]
        for sd in ("logs", "step"): os.makedirs(d + "\\" + sd, exist_ok=True)
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        P(n, "macro", ok, err.value, round(time.time() - t, 1))
        fn = d + r"\logs\\" + n + ".log"
        for l in (open(fn, encoding="latin-1").read().splitlines() if os.path.exists(fn) else []):
            if l.startswith(("init", "ok|", "final", "FAIL", "del|", "sk|", "save")): P("   ", l)
    P("RESULT OK")
if step == "c":     # couleurs : bande opale, carte verte, LED blanches, condensateurs bruns ; état de MountBase
    def ouvre(p):
        e, w = ref(), ref(); d = sw.OpenDoc6(p, 1, 1, "", e, w); return d
    a = ouvre(AN + r"\Bande_LED.SLDPRT")
    a.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.97, 0.97, 0.95, 0.6, 0.8, 0.3, 0.3, 0.35, 0.15])
    e1, w1 = ref(), ref(); P("couleur bande", a.Save3(1, e1, w1), [round(v * 1000, 2) for v in a.GetPartBox(True)]); sw.CloseDoc(a.GetTitle)
    a = ouvre(AN + r"\Carte_LED_anneau.SLDPRT")
    n = {"fr4": 0, "led": 0, "cond": 0}
    for b in a.GetBodies2(0, True):
        bx = b.GetBodyBox()
        h = (bx[3] - bx[0]) * 1000
        if h > 30: b.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.05, 0.45, 0.18, 0.6, 0.4, 0.3, 0.3, 0.0, 0.0]); n["fr4"] += 1
        elif h > 2: b.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.96, 0.96, 0.92, 0.8, 0.5, 0.3, 0.3, 0.0, 0.0]); n["led"] += 1
        else: b.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.55, 0.38, 0.2, 0.6, 0.4, 0.3, 0.3, 0.0, 0.0]); n["cond"] += 1
    e1, w1 = ref(), ref(); P("couleurs carte", n, a.Save3(1, e1, w1)); sw.CloseDoc(a.GetTitle)
    m = ouvre(V1 + r"\MountBase.SLDPRT"); P("MountBase couleur", m.MaterialPropertyValues); sw.CloseDoc(m.GetTitle)
    P("RESULT OK")
if step == "a":     # assemblage : retire Anneau_LED_C, pose Carte_LED_anneau et Bande_LED (repere identique, fixes)
    t = topdoc(); P("assemblage ouvert", t.GetTitle)
    for c in [x for x in t.GetComponents(True) if x.Name2.startswith("Anneau_LED_C")]:
        P("retire", c.Name2); c.Select4(False, NUL, False); t.EditDelete(); t.ClearSelection2(True)
    for n in ("Carte_LED_anneau", "Bande_LED"):
        if any(x.Name2.startswith(n) for x in t.GetComponents(True)): P("deja pose", n); continue
        p = AN + "\\" + n + ".SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        t = topdoc(); c = t.AddComponent5(p, 0, "", False, "", 0, 0, 0)
        c.Select4(False, NUL, False); t.UnfixComponent(); t.ClearSelection2(True)
        c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]))
        c.Select4(False, NUL, False); t.FixComponent(); t.ClearSelection2(True)
        P("pose", c.Name2, box(c))
    t.EditRebuild3; e, w = ref(), ref(); P("save", t.Save3(1, e, w), e.value)
    for c in t.GetComponents(True):
        if c.Name2.startswith(("Bague_Rotative", "RotorSpacer", "Capot_Facade_Octo", "Carte_LED", "Bande_LED", "MountBase", "Ensemble_Bague")): P("comp", c.Name2, box(c))
    P("RESULT OK")
if step == "i":     # interferences : nouvelles pieces, capot, bague, spacer, bouton, tableau de bord
    t = topdoc(); im = t.InterferenceDetectionManager
    im.TreatCoincidenceAsInterference = False; im.IncludeMultibodyPartInterferences = False
    res = im.GetInterferences or []
    n = 0
    for r in res:
        cs = [x.Name2 for x in r.Components]; s = " ".join(cs)
        if any(k in s for k in ("Carte_LED", "Bande_LED", "Anneau_LED")) or (any("Capot_Facade" in x for x in cs) and any(k in s for k in ("MountBase", "Bague", "Rotor", "Knob"))):
            P("INT", round(r.Volume * 1e9, 3), " <> ".join(cs)); n += 1
    P("total", len(res), "dont nouvelles pieces / capot-bouton", n); im.Done(); P("RESULT OK")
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
    vue("V5s_anneau_led_B_face.png", 1, zoom=("Bande_LED",), k=0.8)
    vue("V5s_anneau_led_B_iso.png", 7, zoom=("Bande_LED",), k=0.75)
    vue("V5s_anneau_led_B_seul.png", 7, garde=("Carte_LED", "Bande_LED", "Capot_Facade_Octo", "MountBase", "Ensemble_Bague"), zoom=("Bande_LED",), k=0.8)
    vue("V5s_anneau_led_B_sans_bague.png", 7, garde=("Carte_LED", "Bande_LED", "Capot_Facade_Octo", "MountBase"), zoom=("Bande_LED",), k=0.8)
    sw.SetUserPreferenceIntegerValue(6, old[0]); sw.SetUserPreferenceIntegerValue(9, old[1]); sw.SetUserPreferenceToggle(28, old[2])
    t.ShowNamedView2("", 7); t.ViewZoomtofit2(); e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "pf":    # couleurs posees aussi sur les faces des pieces neuves (le STEP les emporte)
    OPALE = [0.97, 0.97, 0.95, 0.6, 0.8, 0.3, 0.3, 0.35, 0.15]; FR4 = [0.05, 0.45, 0.18, 0.6, 0.4, 0.3, 0.3, 0.0, 0.0]
    LED = [0.96, 0.96, 0.92, 0.8, 0.5, 0.3, 0.3, 0.0, 0.0]; CAP = [0.55, 0.38, 0.2, 0.6, 0.4, 0.3, 0.3, 0.0, 0.0]
    for nom in ("Bande_LED", "Carte_LED_anneau"):
        e, w = ref(), ref(); d = sw.OpenDoc6(AN + "\\" + nom + ".SLDPRT", 1, 1, "", e, w); nf = 0
        for b in (d.GetBodies2(-1, False) or []):
            if nom == "Bande_LED": v = OPALE
            else:
                bx = b.GetBodyBox(); h = (bx[3] - bx[0]) * 1000
                v = FR4 if h > 30 else (LED if h > 2 else CAP)
            va = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, v); b.MaterialPropertyValues2 = va
            for f in (b.GetFaces() or []): f.MaterialPropertyValues = va; nf += 1
        e1, w1 = ref(), ref(); P(nom, "faces", nf, "save", d.Save3(1, e1, w1), e1.value); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
