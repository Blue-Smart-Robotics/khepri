"""Pile r16 : USB de façade. Cartes façade, contrôle et BSR Drive remplacées par leurs STEP r16, plaque de fond reprise
(ouverture de J101 en GH 14), faisceau USB-C à 4 fils, câble GH 4 J30 -> J29 entre la carte de contrôle et la Drive.
a : import des trois STEP r16 (assemblages)
d : relève les transformations des cartes en place (façade r14, contrôle r12, Drive r07, ou r16 si on rejoue) dans
    _tmp/r16_transfo.json, les retire avec le câble d'un passage précédent, enregistre, ferme tout
m : macros (plaque de fond, faisceau, câble) + couleurs
b : pose des trois cartes r16 et du câble (même transformation que la carte de contrôle)
v : vues V5q_*"""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; PILE = V4 + r"\09_pile_BSR"; US = V4 + r"\12_usb_c"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"; TMP = BASE + r"\_tmp"; MAC = BASE + r"\Outils\macros_usb_r16"
KS = BASE + r"\BSR_Drive_KiCad"
CARTES = {
    "facade": (BASE + r"\KiCad_carte_facade\doc\carte_facade_r16b.step", V4 + r"\07_carte_facade\Carte_facade_octo_r16.SLDASM",
               ("Carte_facade_octo_r14", "Carte_facade_octo_r16")),
    "ctrl": (KS + r"\step_r16\Carte_controle_r16b.step", PILE + r"\carte_controle_r16\carte_controle_r16.SLDASM",
             ("carte_controle_r12", "carte_controle_r16")),
    "drive": (KS + r"\step\bsr_drive_instrument_r16b.step", PILE + r"\bsr_drive_instrument_r16.SLDASM",
              ("bsr_drive_instrument_r07", "bsr_drive_instrument_r16"))}
CABLE = PILE + r"\Cable_GH4_USB_Drive.SLDPRT"
NEUVES = {"Faisceau_USB_C": (US, (0.95, 0.42, 0.08)), "Cable_GH4_USB_Drive": (PILE, (0.95, 0.85, 0.10))}
EDITS = {"Plaque_Fond_Octo": NAT}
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
def ajoute(top, path, a):
    t = 2 if path.lower().endswith("sldasm") else 1
    sw.DocumentVisible(False, t); e, w = ref(), ref(); sw.OpenDoc6(path, t, 1, "", e, w); sw.DocumentVisible(True, t)
    top = topdoc(); c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
    if c is None: P("ECHEC ajout", path); return top, None
    xf(c, top, a); return top, c
def lire_log(dossier, n):
    fn = dossier + r"\logs\\" + n + ".log"
    return open(fn, encoding="latin-1").read().splitlines() if os.path.exists(fn) else []
step = sys.argv[1] if len(sys.argv) > 1 else "a"

if step == "a":
    for k, (stp, out, _) in CARTES.items():
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not os.path.exists(stp): P("ECHEC STEP absent", stp); continue
        t = time.time(); imp = sw.GetImportFileData(stp); err = ref(); d = sw.LoadFile4(stp, "r", imp, err)
        P(k, "import", d is not None, err.value, round(time.time() - t, 1))
        ok = False
        for i, opt in enumerate((1 | 4, 1, 1 | 2, 0)):
            time.sleep(3); d = sw.ActiveDoc
            if d is None: continue
            e, w = ref(), ref(); ok = d.Extension.SaveAs3(out, 0, opt, NUL, NUL, e, w); P("  saveas", i, opt, d.GetTitle, ok, e.value, w.value)
            if ok: break
        if k == "facade" and ok:
            cf = sw.ActiveDoc
            uq = [c for c in cf.GetComponents(False) if "UQFN-20" in c.Name2]
            if len(uq) > 1:
                uq[-1].Select4(False, NUL, False); cf.EditDelete(); cf.ClearSelection2(True); P("  UQFN-20 en double retire")
                e, w = ref(), ref(); cf.Save3(1, e, w)
        P("  close all", sw.CloseAllDocuments(True))
    P("RESULT OK")

if step == "d":
    top = topdoc(); rec = {}
    try: rec = json.load(open(TMP + r"\r16_transfo.json"))
    except Exception: pass
    for c in list(top.GetComponents(True)):
        base = c.Name2.rsplit("-", 1)[0]
        for k, (_, _, noms) in CARTES.items():
            if base == noms[0] and not c.IsSuppressed: rec[k] = list(c.Transform2.ArrayData); P("transfo", k, c.Name2, box(c))
            elif base == noms[1] and k not in rec: rec[k] = list(c.Transform2.ArrayData); P("transfo (r16)", k, c.Name2)
    json.dump(rec, open(TMP + r"\r16_transfo.json", "w"), indent=1)
    for c in list(top.GetComponents(True)):
        n = c.Name2; base = n.rsplit("-", 1)[0]
        if any(base in v[2] for v in CARTES.values()) or base == "Cable_GH4_USB_Drive":
            c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value)
    sw.CloseAllDocuments(True); P("RESULT OK")

if step == "m":
    for n in json.load(open(MAC + r"\liste.json")):
        dossier = NEUVES[n][0] if n in NEUVES else EDITS[n]
        for sd in ("logs", "step"): os.makedirs(dossier + "\\" + sd, exist_ok=True)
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
            d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(NEUVES[n][1]) + [0.5, 0.8, 0.4, 0.3, 0.0, 0.0])
            e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
            P("   boite", [round(v * 1000, 2) for v in d.GetPartBox(True)])
            sw.CloseDoc(d.GetTitle)
    sw.CloseAllDocuments(True); P("RESULT OK")

if step == "b":
    rec = json.load(open(TMP + r"\r16_transfo.json")); top = topdoc()
    for k, (_, asm, _) in CARTES.items():
        if k not in rec: P("ECHEC pas de transformation pour", k); continue
        top, c = ajoute(top, asm, rec[k]); P("carte", k, c.Name2 if c else None, box(c) if c else None)
    top, c = ajoute(top, CABLE, rec["ctrl"]); P("cable", c.Name2 if c else None, box(c) if c else None)
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Plaque_Fond_Octo", "Faisceau_USB_C", "Capot_Facade_Octo"): P("boite", c.Name2, box(c))
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")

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
    VUES = [("V5q_plaque_fond_J101_GH14.png", 2, ("Carte_facade", "Plaque_Fond", "Capot_Facade"), ("Plaque_Fond",)),
            ("V5q_carte_facade_arriere_r16.png", 2, ("Carte_facade",), None),
            ("V5q_carte_facade_avant_r16.png", 1, ("Carte_facade",), None),
            ("V5q_faisceau_4_fils.png", 2, ("Carte_facade", "Plaque_Fond", "Faisceau_USB_C"), ("Faisceau_USB_C",)),
            # la carte de contrôle est masquée : en isométrique on regarde la face B de la Drive (vers la carte de
            # contrôle), avec J29, la fiche et la nappe ; J30 est caché par la carte, voir la vue de côté
            ("V5q_cable_J30_J29_iso.png", 7, ("bsr_drive_instrument_r16", "Cable_GH4"), ("Cable_GH4",)),
            ("V5q_cable_J30_J29_cote.png", 3, ("carte_controle_r16", "bsr_drive_instrument_r16", "Cable_GH4"), ("Cable_GH4",)),
            ("V5q_pile_r16_iso.png", 7, ("carte_controle_r16", "bsr_drive_instrument_r16", "carte_pmp", "Cable_GH4", "Barrette"), None)]
    for name, view, garde, zoom in VUES:
        if seul and name not in seul: continue
        cach = montre_seul(garde); top.ShowNamedView2("", view)
        if zoom:
            top.ClearSelection2(True)
            for n in cs:
                if n.startswith(zoom) and not cs[n].IsSuppressed: cs[n].Select4(True, NUL, False)
            top.ViewZoomToSelection(); top.ClearSelection2(True)
            if name.startswith("V5q_cable"):
                for _ in range(2): top.ViewZoomout()
        else: top.ViewZoomtofit2()
        e, w = ref(), ref(); P("img", name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w)); remontre(cach)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
