"""Pile r13 : USB-C de la PMP en facade.
m : pieces neuves (prise GCT USB4725, Nano-Fit 2 x 3 accouple, faisceau) + reprises du capot et de la plaque de fond
r : assemblage : pose la prise (34 ; -27 ; 0), le Nano-Fit et le faisceau (repere assemblage)
v : vues V5m_*"""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; US = V4 + r"\12_usb_c"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"; MAC = BASE + r"\Outils\macros_usbc_r13"
NEUVES = ["GCT_USB4725_encombrement", "NanoFit_2x3_accouple_encombrement", "Faisceau_USB_C"]
EDITS = ["Capot_Facade_Octo", "Plaque_Fond_Octo"]
RGB = {"GCT_USB4725_encombrement": (0.62, 0.62, 0.66), "NanoFit_2x3_accouple_encombrement": (0.93, 0.92, 0.86),
       "Faisceau_USB_C": (0.95, 0.42, 0.08)}
POSE = {"GCT_USB4725_encombrement": (34.0, -27.0, 0.0), "NanoFit_2x3_accouple_encombrement": (0.0, 0.0, 0.0), "Faisceau_USB_C": (0.0, 0.0, 0.0)}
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
def ID(x, y, z): return [1, 0, 0, 0, 1, 0, 0, 0, 1, x / 1000, y / 1000, z / 1000, 1.0, 0, 0, 0]
def lire_log(dossier, n):
    fn = dossier + r"\logs\\" + n + ".log"
    return open(fn, encoding="latin-1").read().splitlines() if os.path.exists(fn) else []
step = sys.argv[1] if len(sys.argv) > 1 else "m"
if step == "m":
    for d in (US, US + r"\step", US + r"\logs"): os.makedirs(d, exist_ok=True)
    DEJA = {"Capot_Facade_Octo": "Ouverture_prise_USB_C", "Plaque_Fond_Octo": "Passage_faisceau_USB_C"}
    for n in (sys.argv[2:] or NEUVES + EDITS):
        dossier = US if n in NEUVES else NAT
        if n in EDITS:                       # macros d'edition : ne pas ajouter deux fois les fonctions
            e, w = ref(), ref(); d = sw.OpenDoc6(NAT + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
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
            e, w = ref(), ref(); d = sw.OpenDoc6(US + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
            if d is None: P("ECHEC ouverture", n); continue
            d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(RGB[n]) + [0.5, 0.8, 0.4, 0.3, 0.0, 0.0])
            e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
            e2, w2 = ref(), ref(); d.Extension.SaveAs3(US + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
            sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "r":
    top = topdoc(); tuer = []
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in NEUVES: tuer.append(c)
    for c in tuer:
        n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    for n in NEUVES:
        path = US + "\\" + n + ".SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(path, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        top = topdoc(); c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC ajout", n); continue
        xf(c, top, ID(*POSE[n])); P("pose", n, "->", c.Name2, box(c))
    top = topdoc(); top.EditRebuild3
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Capot_Facade_Octo", "Plaque_Fond_Octo"): P("boite", c.Name2, box(c))
    e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "v":
    top = topdoc()
    def vues(conf, liste):
        top.ShowConfiguration2(conf)
        cs = {c.Name2: c for c in top.GetComponents(True)}
        def vis(names, show):
            top.ClearSelection2(True)
            for n in names:
                if n in cs and not cs[n].IsSuppressed: cs[n].Select4(True, NUL, False)
            if names: (top.ShowComponent2() if show else top.HideComponent2())
            top.ClearSelection2(True)
        G = dict(
            TDB=[n for n in cs if n.startswith(("Tableau_de_bord", "Ensemble_Bague", "Visserie_Fixation"))],
            TOLES=[n for n in cs if n.startswith("Tole_Demi_Octo")],
            CAPOT=[n for n in cs if n.startswith(("Capot", "Module_AMOLED", "MountBase", "Moteur_BLDC"))],
            FACADE=[n for n in cs if n.startswith(("Carte_facade", "Plaque_Fond", "Vis_M2x8"))],
            VENT=[n for n in cs if n.startswith(("Ventilateur", "Cadre_Ventilateur"))],
            PMP=[n for n in cs if n.startswith("carte_pmp")],
            ARRIERE=[n for n in cs if n.startswith(("Fond_Arriere", "Dissipateur", "bsr_drive", "carte_controle", "SLPH", "Fiche_",
                                                     "Barrette", "Colonne", "Entretoise", "Ecrou", "Vis_Drive", "Rondelle", "Vis_M3",
                                                     "Vis_M4", "Traversee", "Joint_Trav", "Cloche", "Insert", "Vis_F_M2"))])
        for name, view, hide, zoom in liste:
            hh = sum((G[g] for g in hide), [])
            vis(hh, False); top.ShowNamedView2("", view)
            if zoom:
                top.ClearSelection2(True)
                for n in cs:
                    if n.startswith(zoom) and not cs[n].IsSuppressed: cs[n].Select4(True, NUL, False)
                top.ViewZoomToSelection(); top.ClearSelection2(True)
            else: top.ViewZoomtofit2()
            e, w = ref(), ref(); P("img", conf, name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w)); vis(hh, True)
    seul = sys.argv[2:]
    def filtre(l): return [v for v in l if not seul or v[0] in seul]
    vues("Fiches coudées", filtre([("V5m_prise_usbc_facade.png", 1, [], ("Capot_Facade_Octo",)),
                            ("V5m_prise_usbc_sous_capot_iso.png", 7, ["TDB", "CAPOT"], ("GCT_USB4725", "Carte_facade")),
                            ("V5m_faisceau_iso_sans_toles.png", 7, ["TDB", "TOLES"], ("Faisceau_USB_C", "NanoFit_2x3")),
                            ("V5m_faisceau_droite_sans_toles.png", 4, ["TDB", "TOLES"], ("Faisceau_USB_C", "NanoFit_2x3", "Ventilateur")),
                            ("V5m_faisceau_coin_arriere_facade.png", 2, ["TDB", "TOLES", "VENT", "PMP", "ARRIERE"], ("Faisceau_USB_C",)),
                            ("V5m_faisceau_dessus_sans_toles.png", 5, ["TDB", "TOLES"], ("Faisceau_USB_C", "NanoFit_2x3", "carte_pmp"))]))
    top.ShowConfiguration2("Fiches coudées"); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
