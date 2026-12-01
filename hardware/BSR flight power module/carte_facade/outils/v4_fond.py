"""Fond arriere visse dans les toles, ventilateur clipse dans le fond, dissipateur visse dans les toles.
Etape a : enregistre, retire toles / dissipateur / fond / visserie arriere, regenere les pieces (macros *_fd),
          perce 4 avant-trous de 2,2 mm dans la bride de sortie du ventilateur.
Etape b : remet tout en place (toles 260 mm, dissipateur remonte a y +3, fond z -251,1 -> -245), visserie, interferences."""
import os, sys, time, math, json, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v4"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
FAN = NAT + r"\Ventilateur_8025_NMB_3110KL.SLDPRT"
J = json.load(open(BASE + r"\Outils\vis_toles.json"))
XI, EP_T = 17.33, 1.0
Z_E = 8.9 - 219.0
Z_FO = -204.0
K2 = 47.5 * math.sqrt(2) - 3.0 * math.sqrt(2)     # coins recoupes du ventilateur (|x|+|y| <= 62,93)
Z_VIS_AR = Z_E + (8.9 - 6.25)
Z_DIS = [-59.25, -98.5, -137.75]
VIS_D = [[[XI - 40.0, -8.75], [-1.0, 0.0]], [[XI + 40.0, -8.75], [1.0, 0.0]]]
R_FS = 30.75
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
def M(e1, e2, e3, o):
    return list(e1) + list(e2) + list(e3) + [o[0] / 1000, o[1] / 1000, o[2] / 1000, 1.0, 0, 0, 0]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def radial(pts, zv, insert):
    out = []
    for (x, y), (nx, ny) in pts:
        e1 = (0.0, 0.0, 1.0); e3 = (nx, ny, 0.0); e2 = cross(e3, e1)
        o = (x + nx * EP_T, y + ny * EP_T, zv)
        out.append((NAT + r"\Vis_F_M2_5x6.SLDPRT", M(e1, e2, e3, o)))
        if insert:
            f3 = (-nx, -ny, 0.0); f2 = cross(f3, e1)
            out.append((NAT + r"\Insert_M2_5_L4.SLDPRT", M(e1, f2, f3, (o[0] - nx * 1.3, o[1] - ny * 1.3, zv))))
    return out
REMOVE = ("Tole_Demi_Octo", "Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument", "Fond_Arriere_Octo", "Vis_F_M2_5x10")
SUF = "_cl"
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower(): save(d)
    P("close all", sw.CloseAllDocuments(True))
    top = opendoc(TOP, 2)
    for c in top.GetComponents(True):
        base = c.Name2.rsplit("-", 1)[0]; b = box(c)
        arr = base in ("Vis_F_M2_5x6", "Insert_M2_5_L4") and b and b[5] < -50
        if base in REMOVE or arr:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top)
    P("close all", sw.CloseAllDocuments(True))
    for n in (sys.argv[2:] or ["Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument"]):
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + "_lg" + ".swb", "", "main", 1, err)
        log = open(NAT + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
        P("macro", n, ok, round(time.time() - t, 1), [l for l in log if "FAIL" in l or "bad=1" in l or "bad=2" in l][:8], log[-2])
    P("close all", sw.CloseAllDocuments(True))
    d = opendoc(FAN, 1)
    def feats():
        out = []; f = d.FirstFeature
        while f is not None: out.append(f); f = f.GetNextFeature
        return out
    for f in feats():
        if f.Name in ("Usinage_2_avant_trous_vis_fond", "Esquisse_avant_trous_vis_fond"):
            d.ClearSelection2(True); f.Select2(False, 0); d.EditDelete(); P("supprime", f.Name)
    if any(f.Name == "Usinage_2_coins_clips_fond" for f in feats()):
        P("coins clips deja faits")
    else:
        f = [f for f in feats() if f.GetTypeName2 == "RefPlane"][0]
        d.ClearSelection2(True); f.Select2(False, 0)
        SM = d.SketchManager; SM.InsertSketch(True); SM.AddToDB = True
        m = 1e-3; E = 46.0
        for sx in (1, -1):
            for sy in (1, -1):
                pts = [(sx * E, sy * (K2 - E)), (sx * (K2 - E), sy * E), (sx * E, sy * E)]
                for i in range(3):
                    a_, b_ = pts[i], pts[(i + 1) % 3]
                    SM.CreateLine(a_[0] * m, a_[1] * m, 0, b_[0] * m, b_[1] * m, 0)
        SM.AddToDB = False; SM.InsertSketch(True)
        sk = d.FeatureByPositionReverse(0); sk.Name = "Esquisse_coins_clips_fond"
        d.ClearSelection2(True); sk.Select2(False, 0)
        fe = d.FeatureManager.FeatureCut4(True, False, False, 1, 1, 0.01, 0.01, False, False, False, False, 0, 0, False, False, False, False, False, False, True, True, True, False, 0, 0, False, False)
        P("coupe coins clips", fe is not None)
        if fe is not None: fe.Name = "Usinage_2_coins_clips_fond"
        d.EditRebuild3
    # matiere de la bride d'entree sous les becs : sommets des faces des coins recoupes
    q = math.sqrt(0.5)
    for b in (d.GetBodies2(0, False) or []):
        zs = set()
        for fc in b.GetFaces():
            sf = fc.GetSurface
            try:
                pp = sf.PlaneParams
                if abs(abs(pp[0]) - q) < 1e-3 and abs(abs(pp[1]) - q) < 1e-3:
                    for ed in (fc.GetEdges() or []):
                        for v in (ed.GetStartVertex, ed.GetEndVertex):
                            if v is not None:
                                c = v.GetPoint
                                if c[0] > 0 and c[1] > 0: zs.add(round(c[2] * 1000, 2))
            except Exception: pass
        P(b.Name, "z des sommets du coin +x+y :", sorted(zs))
    save(d)
    P("close all", sw.CloseAllDocuments(True))
    P("RESULT OK")
if step == "b":
    for n in ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument", "Fond_Arriere_Octo", "Vis_F_M2_5x6", "Insert_M2_5_L4", "Ventilateur_8025_NMB_3110KL"):
        opendoc(NAT + "\\" + n + ".SLDPRT", 1, vis=False)
    top = opendoc(TOP, 2)
    I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    items = [(NAT + r"\Tole_Demi_Octo_Haut.SLDPRT", M(*I3, (0, 0, 0))),
             (NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", M((-1, 0, 0), (0, -1, 0), (0, 0, 1), (2 * XI, 0, 0))),
             (NAT + r"\Dissipateur_Instrument.SLDPRT", M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI, -1.5, 1.5))),
             (NAT + r"\Fond_Arriere_Octo.SLDPRT", M(*I3, (0, 0, 0)))]
    items += radial(J["VIS_T"], Z_VIS_AR, True)
    for z in Z_DIS: items += radial(VIS_D, z, False)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] == "Ventilateur_8025_NMB_3110KL":
            xf(c, top, M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI, 0, Z_FO))); P("ventilateur recule a", Z_FO)
    for path, a in items:
        c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC ajout", path); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument", "Fond_Arriere_Octo", "Ventilateur_8025_NMB_3110KL"):
            b = box(c); P("TOP", c.Name2, ";".join(f"{v:.2f}" for v in b) if b else "?")
    P("RESULT PLACED")
if step == "c":
    top = sw.ActiveDoc
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = False; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    keys = ("Dissipateur", "Tole", "Ventilateur", "Fond_Arriere", "Vis_F_M2_5x10")
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        hit = any(k in s for k in keys)
        if not hit and ("Vis_F_M2_5x6" in s or "Insert_M2_5_L4" in s):
            try: hit = any(box(c) and box(c)[5] < -50 for c in it.Components)
            except Exception: pass
        if hit: P(f"  INT {it.Volume*1e9:9.3f} mm3  {s}")
    idm.Done()
    P("RESULT OK")
