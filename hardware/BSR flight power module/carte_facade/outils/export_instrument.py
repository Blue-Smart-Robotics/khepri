"""Export de l'assemblage de reference de l'instrument : rend visibles les pieces cachees, STEP AP214 (arbre et noms
conserves, apparences) et vues PNG de reference."""
import os, sys, math, time, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
OUT = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\export_site")
os.makedirs(OUT, exist_ok=True)
e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":     # visibilite
    for c in t.GetComponents(False):
        if c.IsSuppressed: continue
        if c.Visible == 0:
            t.ClearSelection2(True); c.Select4(False, NUL, False); t.ShowComponent2(); t.ClearSelection2(True)
            P("affiche", c.Name2, c.Visible)
    rest = [c.Name2 for c in t.GetComponents(False) if not c.IsSuppressed and c.Visible == 0]
    P("encore caches", rest)
    t.EditRebuild3; e, w = ref(), ref(); P("save", t.Save3(1, e, w), e.value); P("RESULT OK")
if step == "s":     # STEP AP214 avec arbre
    sw.SetUserPreferenceIntegerValue(75, 214)          # swStepAP
    sw.SetUserPreferenceToggle(787, True)              # swStepExportAppearances
    sw.SetUserPreferenceToggle(397, True)              # swStepExportFaceEdgeProps
    P("AP", sw.GetUserPreferenceIntegerValue(75))
    tt = time.time(); f = OUT + r"\instrument_KHEPRI_SmartKnob_175_TDB.step"
    e, w = ref(), ref(); ok = t.Extension.SaveAs3(f, 0, 3, NUL, NUL, e, w)   # silencieux + copie
    P("step", ok, e.value, w.value, round(time.time() - tt, 1), os.path.getsize(f) if os.path.exists(f) else None); P("RESULT OK")
if step == "v":     # vues PNG en capture d'impression (fond blanc, 200 dpi, mise a l'echelle de la page)
    old = (sw.GetUserPreferenceIntegerValue(6), sw.GetUserPreferenceIntegerValue(9), sw.GetUserPreferenceToggle(28))
    sw.SetUserPreferenceIntegerValue(6, 1); sw.SetUserPreferenceIntegerValue(9, 200); sw.SetUserPreferenceToggle(28, True)
    t.ShowNamedView2("", 7); t.ViewZoomtofit2()
    def shot(nom, view, roty=0.0):
        t.ShowNamedView2("", view)
        if roty: t.ActiveView.RotateAboutCenter(0.0, roty)
        t.ViewZoomtofit2()
        mv = t.ActiveView; mv.Scale2 = mv.Scale2 * 0.58     # la capture d'impression garde la hauteur de la fenetre : on degage les cotes
        t.GraphicsRedraw2()
        e, w = ref(), ref(); f = OUT + "\\" + nom; P("img", nom, t.Extension.SaveAs3(f, 0, 3, NUL, NUL, e, w), e.value)
    shot("instrument_iso_avant.png", 7)
    shot("instrument_iso_arriere.png", 7, math.pi)
    shot("instrument_face.png", 1)
    shot("instrument_dessous.png", 6)
    shot("instrument_cote_droit.png", 4)
    shot("instrument_dessus.png", 5)
    sw.SetUserPreferenceIntegerValue(6, old[0]); sw.SetUserPreferenceIntegerValue(9, old[1]); sw.SetUserPreferenceToggle(28, old[2])
    t.ShowNamedView2("", 7); t.ViewZoomtofit2(); P("RESULT OK")
