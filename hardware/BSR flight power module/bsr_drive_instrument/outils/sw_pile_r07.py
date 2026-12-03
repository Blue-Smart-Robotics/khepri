"""Pile r07 : cartes de controle et PMP tournees de 180 deg autour de l'axe vertical au-dessus de la BSR Drive r07.
a : import des STEP r07 (SolidWorks : tout fermer avant) ; b : pose (ancienne transformation composee avec une rotation
de 180 deg autour de y passant par le centre des cartes, puis hauteur) ; c : interferences ; d : releve."""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; PILE = V4 + r"\09_pile_BSR"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
CARTES = {"carte_controle": (BASE + r"\BSR_Drive_KiCad\step_r07\Carte_controle_r07.step", PILE + r"\carte_controle_r07\carte_controle_r07.SLDASM"),
          "carte_pmp": (BASE + r"\BSR_Drive_KiCad\step_r07\PMP_r07.step", PILE + r"\carte_pmp_r07\carte_pmp_r07.SLDASM")}
Y_BAS = {"carte_controle": 14.94, "carte_pmp": 16.54 + 12.0}     # face B : controle sur J3 + femelle 11 mm ; PMP : entretoises 12 mm
XC, ZC = 17.33, -116.95                                             # centre des cartes dans l'assemblage
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
def T(a): return mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
def xf(c, doc, t):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = t
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def pcb_bas(c):
    """face inferieure du circuit (sous-composant *_PCB) dans l'assemblage"""
    for s in (c.GetChildren or []):
        if "PCB" in s.Name2.upper():
            b = box(s); return b[1] if b else None
    return None
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    os.makedirs(PILE + r"\carte_controle_r07", exist_ok=True); os.makedirs(PILE + r"\carte_pmp_r07", exist_ok=True)
    for n, (stp, out) in CARTES.items():
        t = time.time(); imp = sw.GetImportFileData(stp); err = ref(); d = sw.LoadFile4(stp, "r", imp, err)
        P(n, "import", d is not None, err.value, round(time.time() - t, 1))
        if d is not None:
            e, w = ref(), ref(); P("  save", d.Extension.SaveAs3(out, 0, 1, NUL, NUL, e, w), e.value); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    for n, (stp, out) in CARTES.items():
        sw.DocumentVisible(False, 2); e, w = ref(), ref(); sw.OpenDoc6(out, 2, 1, "", e, w); sw.DocumentVisible(True, 2)
    top = topdoc()
    comps = list(top.GetComponents(True))
    for n, (stp, out) in CARTES.items():
        new_name = os.path.splitext(os.path.basename(out))[0]
        for c in comps:
            if c.Name2.rsplit("-", 1)[0] == new_name:
                nm = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", nm)
        old = [c for c in comps if c.Name2.rsplit("-", 1)[0] == n and not c.IsSuppressed]
        if not old: old = [c for c in comps if c.Name2.rsplit("-", 1)[0] == n]
        old = old[0]; a = list(old.Transform2.ArrayData); P(n, "ancienne", old.Name2, [round(v, 5) for v in a[:13]], box(old))
        rot = T([-1, 0, 0, 0, 1, 0, 0, 0, -1, 2 * XC / 1000, 0, 2 * ZC / 1000, 1, 0, 0, 0])
        t = old.Transform2.Multiply(rot)
        c = top.AddComponent5(out, 0, "", False, "", 0, 0, 0)
        xf(c, top, t); y0 = pcb_bas(c); P("  pose", c.Name2, box(c), "bas PCB", y0)
        if y0 is not None:
            a2 = list(t.ArrayData); a2[10] += (Y_BAS[n] - y0) / 1000; xf(c, top, T(a2)); P("  hauteur", box(c), "bas PCB", pcb_bas(c))
        old.Select4(False, NUL, False); top.EditSuppress2; top.ClearSelection2(True); P("  ancienne supprimee (gardee)")
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT PLACED")
if step == "d":
    top = topdoc()
    for c in top.GetComponents(False):
        if c.IsSuppressed: continue
        nm = c.Name2
        if nm.startswith(("carte_controle_r07", "carte_pmp_r07", "bsr_drive_instrument_r07")) and any(k in nm for k in sys.argv[2].split(",")):
            P(nm, box(c))
    P("RESULT OK")
