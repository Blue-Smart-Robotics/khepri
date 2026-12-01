"""Ventilateur 8025 (NMB 3110KL) au fond de l'instrument, toles allongees a 255 mm.
Etape a : enregistre l'assemblage, retire les toles, regenere la tole (255 mm), copie instrument du ventilateur
          avec les 4 coins coupes au contour octogonal (meme jeu de 0,5 mm que le dissipateur).
Etape b : remet les 2 toles, ajoute le ventilateur (sortie d'air vers l'arriere, z -220 a -245) et controle les interferences."""
import os, sys, time, math, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v4"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
FAN = NAT + r"\Ventilateur_8025_NMB_3110KL.SLDPRT"
XI = 17.33
C_OCT = 47.5 * math.sqrt(2)
K = C_OCT - 0.5 * math.sqrt(2)            # |x|+|y| <= K dans le repere du ventilateur (centre = centre instrument)
Z_FAN = -245.0                            # face de sortie (bras du moteur) ; face d'entree a -220 contre le dissipateur
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [v * 1000 for v in c.GetBox(False, False)]
    except Exception: return None
def opendoc(p, typ, vis=True):
    if not vis: sw.DocumentVisible(False, typ)
    e, w = ref(), ref(); d = sw.OpenDoc6(p, typ, 1, "", e, w)
    if not vis: sw.DocumentVisible(True, typ)
    P("open", os.path.basename(p), d is not None, e.value)
    if vis and d is not None:
        e = ref(); sw.ActivateDoc3(d.GetTitle + (".SLDASM" if typ == 2 else ".SLDPRT"), False, 0, e); return sw.ActiveDoc
    return d
def save(d):
    e, w = ref(), ref(); P("save", d.GetTitle, d.Save3(1, e, w), e.value, w.value)
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    doc.EditRebuild3; c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower(): save(d)
    P("close all", sw.CloseAllDocuments(True))
    top = opendoc(TOP, 2)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Tole_Demi_Octo", "Ventilateur_8025_NMB_3110KL"):
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top)
    P("close all", sw.CloseAllDocuments(True))
    err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + r"\Tole_Demi_Octo_L255.swb", "", "main", 1, err)
    log = open(NAT + r"\logs\Tole_Demi_Octo.log", encoding="latin-1").read().splitlines()
    P("macro tole", ok, round(time.time() - t, 1), [l for l in log if l.startswith("FAIL")], log[-2])
    P("close all", sw.CloseAllDocuments(True))
    d = opendoc(FAN, 1)
    if any(f.Name == "Usinage_1_coins_octogone" for f in [d.FeatureByPositionReverse(i) for i in range(3)] if f):
        P("coins deja coupes")
    else:
        f = d.FirstFeature
        while f is not None and f.GetTypeName2 != "RefPlane": f = f.GetNextFeature
        P("plan", f.Name); f.Select2(False, 0)
        SM = d.SketchManager; SM.InsertSketch(True); SM.AddToDB = True
        m = 1e-3; E = 46.0
        for sx in (1, -1):
            for sy in (1, -1):
                pts = [(sx * E, sy * (K - E)), (sx * (K - E), sy * E), (sx * E, sy * E)]
                for i in range(3):
                    a, b = pts[i], pts[(i + 1) % 3]
                    SM.CreateLine(a[0] * m, a[1] * m, 0, b[0] * m, b[1] * m, 0)
        SM.AddToDB = False; SM.InsertSketch(True)
        sk = d.FeatureByPositionReverse(0); sk.Name = "Esquisse_coins_octogone"
        d.ClearSelection2(True); sk.Select2(False, 0)
        fe = d.FeatureManager.FeatureCut4(True, False, False, 1, 1, 0.01, 0.01, False, False, False, False, 0, 0, False, False, False, False, False, False, True, True, True, False, 0, 0, False, False)
        P("coupe", fe is not None)
        if fe is not None: fe.Name = "Usinage_1_coins_octogone"
        d.EditRebuild3
        for b in (d.GetBodies2(0, False) or []):
            pts = [[c * 1000 for c in v.GetPoint] for v in b.GetVertices()]
            P(b.Name, "max |x|+|y| =", round(max(abs(p[0]) + abs(p[1]) for p in pts), 2), "limite", round(K, 2))
        save(d)
    P("close all", sw.CloseAllDocuments(True))
    P("RESULT OK")
if step == "b":
    for n in ("Tole_Demi_Octo", "Ventilateur_8025_NMB_3110KL"):
        opendoc(NAT + "\\" + n + ".SLDPRT", 1, vis=False)
    top = opendoc(TOP, 2)
    items = [(NAT + r"\Tole_Demi_Octo.SLDPRT", [1,0,0, 0,1,0, 0,0,1, 0,0,0, 1.0, 0,0,0]),
             (NAT + r"\Tole_Demi_Octo.SLDPRT", [-1,0,0, 0,-1,0, 0,0,1, 2*XI/1000,0,0, 1.0, 0,0,0]),
             # 180 deg autour de x : face des bras (sortie d'air, z 0 du modele) vers l'arriere a z -245
             (FAN, [1,0,0, 0,-1,0, 0,0,-1, XI/1000, 0, Z_FAN/1000, 1.0, 0,0,0])]
    for path, a in items:
        c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC ajout", path); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Tole_Demi_Octo", "Dissipateur_Instrument", "Ventilateur_8025_NMB_3110KL"):
            b = box(c); P("TOP", c.Name2, ";".join(f"{v:.2f}" for v in b) if b else "?")
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = False; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if any(k in s for k in ("Dissipateur", "Tole", "Ventilateur")): P(f"  INT {it.Volume*1e9:9.3f} mm3  {s}")
    idm.Done()
    P("RESULT OK")
