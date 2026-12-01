"""Pose la pile BSR dans l'instrument : BSR Drive sur les bossages du dissipateur (cote MOSFET vers le bas),
carte de controle au-dessus (XT60 J9/J17 en face, trous M3 communs), carte PMP au-dessus.
Calage par les trous : drive (x_d, y_d, z_d) -> x = y_d + XI - 24,97 ; y = -z_d - 1,5 ; z = -x_d - 28.
Cartes KiCad (repere STEP, y = -y_KiCad) : x = xs + XI - 144 ; y = zs + y0 ; z = -ys - 187,8."""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; PB = V4 + r"\09_pile_BSR"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
XI = 17.33
G_XT60 = 23.0                          # carte a carte, XT60 2+4 accouplee (estimation, a mesurer)
Y_DRV = -1.5                           # face cote MOSFET de la BSR Drive = dessus des bossages
Y_CTRL = Y_DRV + 1.99 + G_XT60         # face inferieure de la carte de controle
Y_PMP = Y_CTRL + 1.51 + 10.6 + 0.5     # au-dessus des composants les plus hauts de la carte de controle
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def M(e1, e2, e3, o): return list(e1) + list(e2) + list(e3) + [o[0] / 1000, o[1] / 1000, o[2] / 1000, 1.0, 0, 0, 0]
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    doc.EditRebuild3; c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
ITEMS = [("bsr_drive", PB + r"\bsr_drive\bsr_drive.SLDPRT", M((0, 0, -1), (1, 0, 0), (0, -1, 0), (XI - 24.97, Y_DRV, -28.0))),
         ("carte_controle", PB + r"\carte_controle\carte_controle.SLDASM", M((1, 0, 0), (0, 0, -1), (0, 1, 0), (XI - 144.0, Y_CTRL, -187.8))),
         ("carte_pmp", PB + r"\carte_pmp\carte_pmp.SLDASM", M((1, 0, 0), (0, 0, -1), (0, 1, 0), (XI - 144.0, Y_PMP, -187.8)))]
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    top = None
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower(): top = d
    for nm, path, a in ITEMS:
        if not any(d.GetPathName.lower() == path.lower() for d in (sw.GetDocuments or [])):
            typ = 1 if path.lower().endswith(".sldprt") else 2
            sw.DocumentVisible(False, typ); e, w = ref(), ref(); d = sw.OpenDoc6(path, typ, 1, "", e, w); sw.DocumentVisible(True, typ)
            P("ouvre", nm, d is not None, e.value)
    e = ref(); sw.ActivateDoc3(top.GetTitle, False, 0, e); top = sw.ActiveDoc
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in [i[0] for i in ITEMS]:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    for nm, path, a in ITEMS:
        c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", nm); continue
        xf(c, top, a); P("pose", c.Name2, box(c))
    top.EditRebuild3
    e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value)
    P("RESULT OK")
if step == "b":
    top = sw.ActiveDoc
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    keys = [i[0] for i in ITEMS]
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if any(k in s for k in keys): P(f"  INT {it.Volume*1e9:10.2f} mm3  {s}")
    idm.Done()
    P("RESULT OK")
