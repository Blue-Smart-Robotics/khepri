"""Bus DC r07 : epines prolongees + coudes Cu vers carte de controle et PMP (macros generees par bus_dc_r07.py).
a : execute les macros, couleur cuivre, boite ; b : pose (transformation identite) ; c : interferences."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
MAC = BASE + r"\Outils\macros_busdc_r07"; CO = BASE + r"\V4_Carte_facade\10_connecteurs\Colonnes"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
CU = (0.85, 0.45, 0.2)
PARTS = ["Epine_DC_Plus_r07", "Epine_DC_Moins_r07", "Coude_Ctrl_Plus_r07", "Coude_Ctrl_Moins_r07", "Coude_PMP_Plus_r07", "Coude_PMP_Moins_r07"]
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    SEL = sys.argv[2].split(",") if len(sys.argv) > 2 else PARTS
    for n in [q for q in PARTS if q in SEL]:
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(CU) + [0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        try: P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)])
        except Exception: P(n, ok, "box ?")
        sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w)
    e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
    for c in list(top.GetComponents(True)):
        if c.Name2.rsplit("-", 1)[0] in PARTS:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    I = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1.0, 0, 0, 0]
    for n in PARTS:
        p_ = CO + "\\" + n + ".SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
        c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", n); continue
        c.Select4(False, NUL, False); top.UnfixComponent(); top.ClearSelection2(True)
        c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, I))
        c.Select4(False, NUL, False); top.FixComponent(); top.ClearSelection2(True)
        P("pose", c.Name2, box(c))
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT PLACED")
