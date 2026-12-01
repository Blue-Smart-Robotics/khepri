"""Connecteurs sous l'instrument : embases SurLok (phases, DC) et Deutsch sur la tole du bas, colonnes cuivre
a travers le dissipateur jusqu'a la BSR Drive. a : regenere dissipateur, tole du bas et colonnes ; b : pose ; c : interferences."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v4"; MC = BASE + r"\Outils\macros_conn"
CN = V4 + r"\10_connecteurs"; SL = CN + r"\SurLok_simplifies"; CO = CN + r"\Colonnes"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
CX = json.load(open(BASE + r"\Outils\connexions.json")); XI = CX["XI"]; YS = CX["Y_SH"]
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
def save(d):
    e, w = ref(), ref(); P("save", d.GetTitle, d.Save3(1, e, w), e.value)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
CONN = [n for n, _ in CX["phases"]] + [n for n, _ in CX["dc"]] + [n for n, *_ in CX["dtm"]] + ["Colonne_Phase_Cu", "Colonne_DC_Cu"]
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    top = topdoc(); save(top)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ["Tole_Demi_Octo_Bas", "Dissipateur_Instrument"] + CONN:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top); P("close", sw.CloseAllDocuments(True))
    for d_ in (CO + r"\logs", CO + r"\step"): os.makedirs(d_, exist_ok=True)
    for f, logd, n in ((MAC + r"\Dissipateur_Instrument_cx.swb", NAT, "Dissipateur_Instrument"), (MAC + r"\Tole_Demi_Octo_Bas_cx.swb", NAT, "Tole_Demi_Octo_Bas"),
                       (MC + r"\Colonne_Phase_Cu.swb", CO, "Colonne_Phase_Cu"), (MC + r"\Colonne_DC_Cu.swb", CO, "Colonne_DC_Cu")):
        err = ref(); t = time.time(); ok = sw.RunMacro2(f, "", "main", 1, err)
        log = open(logd + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
        P("macro", n, ok, round(time.time() - t, 1), [l for l in log if "FAIL" in l or "bad=1" in l or "bad=2" in l][:6], log[-2])
    for n in ("Colonne_Phase_Cu", "Colonne_DC_Cu"):
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.85, 0.5, 0.2, 0.5, 0.9, 0.6, 0.5, 0.0, 0.0]); save(d); sw.CloseDoc(d.GetTitle)
    P("close", sw.CloseAllDocuments(True)); P("RESULT OK")
if step == "b":
    parts = [NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", NAT + r"\Dissipateur_Instrument.SLDPRT", CO + r"\Colonne_Phase_Cu.SLDPRT", CO + r"\Colonne_DC_Cu.SLDPRT"]
    parts += [SL + "\\" + n + ".SLDPRT" for n, _ in CX["phases"] + CX["dc"]] + [CN + "\\" + n + "\\" + n + ".SLDPRT" for n, *_ in CX["dtm"]]
    for p_ in parts:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc()
    E_SL = ((1, 0, 0), (0, 0, 1), (0, -1, 0))                 # embase : avant vers le bas, oreilles suivant z
    E_UP = ((1, 0, 0), (0, 0, -1), (0, 1, 0))                 # colonne : axe vers le haut
    items = [(NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", M((-1, 0, 0), (0, -1, 0), (0, 0, 1), (2 * XI, 0, 0))),
             (NAT + r"\Dissipateur_Instrument.SLDPRT", M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI, -1.5, 1.5)))]
    for n, z in CX["phases"]:
        x = XI + CX["x_phase_dx"]
        items.append((SL + "\\" + n + ".SLDPRT", M(*E_SL, (x, YS, z))))
        items.append((CO + r"\Colonne_Phase_Cu.SLDPRT", M(*E_UP, (x, CX["col_phase"]["y0"], z))))
    for n, z in CX["dc"]:
        x = XI + CX["x_dc_dx"]
        items.append((SL + "\\" + n + ".SLDPRT", M(*E_SL, (x, YS, z))))
        items.append((CO + r"\Colonne_DC_Cu.SLDPRT", M(*E_UP, (x, CX["col_dc"]["y0"], z))))
    for n, z, kind in CX["dtm"]:
        x = XI + CX["x_dtm_dx"]
        e = ((0, 0, 1), (1, 0, 0), (0, 1, 0)) if kind == "long_z" else ((1, 0, 0), (0, 0, -1), (0, 1, 0))
        items.append((CN + "\\" + n + "\\" + n + ".SLDPRT", M(*e, (x, YS - 3.43, z))))
    for p_, a in items:
        c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", p_); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Tole_Demi_Octo_Bas", "Dissipateur_Instrument", "DTM04-08PA-E005", "SLPIRBTPSR0", "Colonne_DC_Cu"):
            P("TOP", c.Name2, box(c))
    P("RESULT PLACED")
if step == "c":
    top = topdoc()
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    keys = CONN + ["Tole_Demi_Octo_Bas", "Dissipateur"]
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if any(k in s for k in keys): P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:150]}")
    idm.Done(); P("RESULT OK")
