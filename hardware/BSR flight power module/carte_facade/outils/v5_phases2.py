"""Phases en deux rangees (moteur gauche a gauche, moteur droit a droite) pour laisser la place aux fiches coudees.
a : retire tole du bas, dissipateur, embases, colonnes, fiches ; regenere tole du bas + dissipateur.
b : repose tout, fiches coudees sortant vers l'exterieur de chaque rangee. c : interferences."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v5"
CN = V4 + r"\10_connecteurs"; SL = CN + r"\SurLok_simplifies"; CO = CN + r"\Colonnes"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
CX = json.load(open(BASE + r"\Outils\connexions.json")); XI = CX["XI"]; YS = CX["Y_SH"]; DZ = CX["DZ"]
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def M(e1, e2, e3, o): return list(e1) + list(e2) + list(e3) + [o[0] / 1000, o[1] / 1000, o[2] / 1000, 1.0, 0, 0, 0]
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
base = lambda c: c.Name2.rsplit("-", 1)[0]
DEL = ("Tole_Demi_Octo_Bas", "Dissipateur_Instrument", "Colonne_Phase_Cu")
FICHE = {"O": "Fiche_SLPHPM10BSO_coudee", "B": "Fiche_SLPHPM10BSB_coudee", "R": "Fiche_SLPHPM10BSR_coudee"}
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    top = topdoc(); save(top)
    for c in top.GetComponents(True):
        b = base(c)
        if b in DEL or b.startswith(("SLPHIRMTPS", "Fiche_SLPHPM")):
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top); P("close", sw.CloseAllDocuments(True))
    for n in ("Tole_Demi_Octo_Bas", "Dissipateur_Instrument"):
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        log = open(NAT + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
        P("macro", n, ok, round(time.time() - t, 1), [l for l in log if "FAIL" in l][:6], [l for l in log if l.startswith("final")])
    P("close", sw.CloseAllDocuments(True)); P("RESULT OK")
if step == "b":
    parts = [NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", NAT + r"\Dissipateur_Instrument.SLDPRT", CO + r"\Colonne_Phase_Cu.SLDPRT"]
    parts += [SL + "\\" + n + ".SLDPRT" for n, *_ in CX["phases"]] + [SL + "\\" + f + ".SLDPRT" for f in FICHE.values()]
    for p_ in parts:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc()
    E_SL = ((1, 0, 0), (0, 0, 1), (0, -1, 0)); E_SLG = ((-1, 0, 0), (0, 0, -1), (0, -1, 0)); E_UP = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    items = [(NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", M((-1, 0, 0), (0, -1, 0), (0, 0, 1), (2 * XI, 0, 0))),
             (NAT + r"\Dissipateur_Instrument.SLDPRT", M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI, -1.5, 1.5 + DZ)))]
    for n, z, dx in CX["phases"]:
        x = XI + dx
        items.append((SL + "\\" + n + ".SLDPRT", M(*E_SL, (x, YS, z))))
        items.append((CO + r"\Colonne_Phase_Cu.SLDPRT", M(*E_UP, (x, CX["col_phase"]["y0"], z))))
        items.append((SL + "\\" + FICHE[n[-2]] + ".SLDPRT", M(*(E_SLG if dx < 0 else E_SL), (x, YS, z))))
    for p_, a in items:
        c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", p_); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if base(c).startswith(("Fiche", "SLPHIRM")) or base(c) in DEL: P("TOP", c.Name2, box(c))
    P("RESULT PLACED")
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
        if any(k in s for k in ("Fiche", "SLPHIRM", "Colonne", "Dissipateur", "Tole_Demi_Octo_Bas")): P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:160]}")
    idm.Done(); P("RESULT OK")
