"""Pile r15b : nappe de la dalle 1,64" jusqu'a J9 d'apres la vraie dalle (queue en Z, partie a composants collee a la dalle).
m : piece neuve Nappe_Dalle_164 + reprises de la dalle (retrait de la nappe repliee) et du capot (fente)
r : pose la nappe dans l'assemblage (repere assemblage, identite)
v : vues V5o_*"""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; D164 = V4 + r"\04_ecran_1.64\dalle_PCB"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"; MAC = BASE + r"\Outils\macros_nappe_r15b"
NEUVES = {"Nappe_Dalle_164": D164}
EDITS = {"MS-DO0164FMST02": D164, "Capot_Facade_Octo": NAT}
DEJA = {"MS-DO0164FMST02": "Retrait_queue_nappe_r15b", "Capot_Facade_Octo": "Esquisse_Inexistante_r15b"}
RGB = {"Nappe_Dalle_164": (0.85, 0.55, 0.10)}
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
def T(a): return mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = T(a)
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def lire_log(dossier, n):
    fn = dossier + r"\logs\\" + n + ".log"
    return open(fn, encoding="latin-1").read().splitlines() if os.path.exists(fn) else []
step = sys.argv[1] if len(sys.argv) > 1 else "m"
if step == "m":
    for d in (D164 + r"\step", D164 + r"\logs", NAT + r"\step", NAT + r"\logs"): os.makedirs(d, exist_ok=True)
    for n in (sys.argv[2:] or list(NEUVES) + list(EDITS)):
        dossier = NEUVES.get(n) or EDITS[n]
        if n in EDITS:
            e, w = ref(), ref(); d = sw.OpenDoc6(dossier + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
            fait = d is not None and d.FeatureByName(DEJA[n]) is not None
            if d is not None: sw.CloseDoc(d.GetTitle)
            if fait: P(n, "deja repris (", DEJA[n], ") : macro sautee"); continue
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        log = lire_log(dossier, n)
        bad = [l for l in log if "FAIL" in l or ("bad=" in l and not l.endswith("bad=0"))]
        P(n, "macro", ok, err.value, round(time.time() - t, 1), "s")
        for l in log:
            if l.startswith(("init", "ok|", "final", "save")): P("   ", l)
        if bad: P("    PROBLEMES", bad)
        if n in NEUVES:
            e, w = ref(), ref(); d = sw.OpenDoc6(dossier + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
            if d is None: P("ECHEC ouverture", n); continue
            d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(RGB[n]) + [0.5, 0.8, 0.4, 0.3, 0.0, 0.0])
            e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
            e2, w2 = ref(), ref(); d.Extension.SaveAs3(dossier + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
            sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "r":
    top = topdoc()
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in NEUVES:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    for n, dossier in NEUVES.items():
        path = dossier + "\\" + n + ".SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(path, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        top = topdoc(); c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC ajout", n); continue
        xf(c, top, [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1.0, 0, 0, 0]); P("pose", n, "->", c.Name2, box(c))
    top = topdoc(); top.EditRebuild3
    for c in top.GetComponents(True):
        if c.Name2.startswith(("Module_AMOLED", "Capot_Facade_Octo")): P("boite", c.Name2, box(c))
    e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "v":
    top = topdoc(); top.ShowConfiguration2("Fiches coudées")
    cs = {c.Name2: c for c in top.GetComponents(True)}
    def montre_seul(garde):
        cach = [n for n in cs if not n.startswith(garde) and not cs[n].IsSuppressed]
        top.ClearSelection2(True)
        for n in cach: cs[n].Select4(True, NUL, False)
        if cach: top.HideComponent2()
        top.ClearSelection2(True); return cach
    def remontre(cach):
        top.ClearSelection2(True)
        for n in cach: cs[n].Select4(True, NUL, False)
        if cach: top.ShowComponent2()
        top.ClearSelection2(True)
    seul = sys.argv[2:]
    G = ("Carte_facade", "Module_AMOLED", "Nappe_Dalle")
    VUES = [("V5p_nappe_164_profil.png", 4, G, ("Module_AMOLED", "Nappe_Dalle")),
            ("V5p_nappe_164_iso.png", 7, G, ("Module_AMOLED", "Nappe_Dalle")),
            ("V5p_nappe_164_arriere.png", 2, ("Module_AMOLED", "Nappe_Dalle"), ("Module_AMOLED", "Nappe_Dalle")),
            ("V5p_nappe_164_capot_profil.png", 4, G + ("Capot_Facade",), ("Module_AMOLED", "Nappe_Dalle"))]
    for name, view, garde, zoom in VUES:
        if seul and name not in seul: continue
        cach = montre_seul(garde); top.ShowNamedView2("", view)
        top.ClearSelection2(True)
        for n in cs:
            if n.startswith(zoom) and not cs[n].IsSuppressed: cs[n].Select4(True, NUL, False)
        top.ViewZoomToSelection(); top.ClearSelection2(True)
        e, w = ref(), ref(); P("img", name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w)); remontre(cach)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
