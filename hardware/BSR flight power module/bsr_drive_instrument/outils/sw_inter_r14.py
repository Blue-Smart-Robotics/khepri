"""Pile r14 : commandes physiques en facade (inverseurs C&K 7101 K12, capot rouge de la coupure propulsion) et
USB-C deplacee en (13 ; -34,8).
m : pieces neuves (inverseur, capot rouge, faisceau regenere) + reprises du capot, de la plaque de fond et de la tole du
    haut (remises d'abord a l'etat d'avant r13 / d'avant r14 par r14_tout.ps1, donc rejouable)
f : remplace la carte facade de l'assemblage par le STEP KiCad r14 (inverseurs et prise USB-C compris) ; retire la prise
    GCT posee a part en r13
r : pose le capot rouge sur SW103, decale la vis et l'insert de la tole du dessus (avant) de x 33 a x 38
v : vues V5n_*
w : vues V5n_* ne montrant que quelques pieces (plaque de fond, faisceau, carte facade seule)"""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; US = V4 + r"\12_usb_c"; INV = V4 + r"\13_inverseurs"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"; MAC = BASE + r"\Outils\macros_inter_r14"
STEP = BASE + r"\KiCad_carte_facade\doc\carte_facade_r14.step"
CF = V4 + r"\07_carte_facade\Carte_facade_octo_r14.SLDASM"
NEUVES = {"CK_7101_K12_encombrement": INV, "Capot_Rouge_SW103": INV, "Faisceau_USB_C": US}
EDITS = ["Capot_Facade_Octo", "Plaque_Fond_Octo", "Tole_Demi_Octo_Haut"]
RGB = {"CK_7101_K12_encombrement": (0.20, 0.20, 0.22), "Capot_Rouge_SW103": (0.85, 0.05, 0.05), "Faisceau_USB_C": (0.95, 0.42, 0.08)}
SW103 = (29.63, 32.0)
DX_VIS = 5.0                                     # vis de tole du dessus (avant) : x 33 -> 38
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
def T(a): return mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
def ID(x, y, z): return [1, 0, 0, 0, 1, 0, 0, 0, 1, x / 1000, y / 1000, z / 1000, 1.0, 0, 0, 0]
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = T(a)
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def save(d):
    e, w = ref(), ref(); P("save", d.GetTitle, d.Save3(1, e, w), e.value, w.value)
def lire_log(dossier, n):
    fn = dossier + r"\logs\\" + n + ".log"
    return open(fn, encoding="latin-1").read().splitlines() if os.path.exists(fn) else []
step = sys.argv[1] if len(sys.argv) > 1 else "m"

if step == "m":
    for d in (INV, INV + r"\step", INV + r"\logs", US + r"\step", US + r"\logs"): os.makedirs(d, exist_ok=True)
    for n in (sys.argv[2:] or list(NEUVES) + EDITS):
        dossier = NEUVES.get(n, NAT)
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

if step == "f":
    P("close all", sw.CloseAllDocuments(True))
    if not os.path.exists(STEP): P("RESULT ECHEC STEP absent", STEP); sys.exit(1)
    err = ref(); t = time.time(); doc = sw.LoadFile4(STEP, "r", NUL, err); P("load step", doc is not None, err.value, round(time.time() - t, 1))
    ok = False
    for k, opt in enumerate((1 | 4, 1, 1 | 2, 0)):
        time.sleep(5); doc = sw.ActiveDoc
        e1, w1 = ref(), ref(); ok = doc.Extension.SaveAs3(CF, 0, opt, NUL, NUL, e1, w1); P("saveas", k, opt, doc.GetTitle, ok, e1.value, w1.value)
        if ok: break
    cf = sw.ActiveDoc
    uq = [c for c in cf.GetComponents(False) if "UQFN-20" in c.Name2]
    if len(uq) > 1:
        uq[-1].Select4(False, NUL, False); cf.EditDelete(); cf.ClearSelection2(True); P("UQFN-20 en double retire")
    save(cf)
    P("close all", sw.CloseAllDocuments(True))
    sw.DocumentVisible(False, 2); e, w = ref(), ref(); sw.OpenDoc6(CF, 2, 1, "", e, w); sw.DocumentVisible(True, 2)
    top = topdoc()
    for c in top.GetComponents(True):
        b = c.Name2.rsplit("-", 1)[0]
        if b in ("Carte_facade_octo", "GCT_USB4725_encombrement"):
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    top = topdoc(); c = top.AddComponent5(CF, 0, "", False, "", 0, 0, 0)
    if c is None: P("RESULT ECHEC ajout carte"); sys.exit(1)
    xf(c, top, ID(0, 0, -1.6)); top.EditRebuild3; P("pose", c.Name2, box(c))
    save(top); P("RESULT OK")

if step == "r":
    top = topdoc()
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] == "Capot_Rouge_SW103":
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    path = INV + r"\Capot_Rouge_SW103.SLDPRT"
    sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(path, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc(); c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
    if c is None: P("ECHEC ajout capot rouge")
    else: xf(c, top, ID(SW103[0], SW103[1], 12.0)); P("pose", c.Name2, box(c))
    # vis + insert de la tole du dessus, cote facade : boite autour de (33 ; 40 ; 6,25) -> decalage de +5 en x
    for c in top.GetComponents(True):
        b = c.Name2.rsplit("-", 1)[0]
        if b not in ("Vis_F_M2_5x6", "Insert_M2_5_L4") or c.IsSuppressed: continue
        bx = box(c)
        if not bx: continue
        cx, cy, cz = (bx[0] + bx[3]) / 2, (bx[1] + bx[4]) / 2, (bx[2] + bx[5]) / 2
        if abs(cx - 33.0) < 2.0 and 33.0 < cy < 44.0 and 2.0 < cz < 10.0:
            a = list(c.Transform2.ArrayData); a[9] += DX_VIS / 1000.0
            xf(c, top, a); P("decale", c.Name2, bx, "->", box(c))
        elif abs(cx - 38.0) < 2.0 and 33.0 < cy < 44.0 and 2.0 < cz < 10.0:
            P("deja en x 38", c.Name2, bx)
    top.EditRebuild3
    for c in top.GetComponents(True):
        if c.Name2.rsplit("-", 1)[0] in ("Capot_Facade_Octo", "Plaque_Fond_Octo", "Tole_Demi_Octo_Haut", "Faisceau_USB_C"): P("boite", c.Name2, box(c))
    save(top); P("RESULT OK")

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
            CAPOT=[n for n in cs if n.startswith(("Capot_Facade", "Module_AMOLED", "MountBase", "Moteur_BLDC", "Capot_Rouge"))],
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
    vues("Fiches coudées", filtre([("V5n_facade_inverseurs.png", 1, [], ("Capot_Facade_Octo",)),
                            ("V5n_facade_inverseurs_iso.png", 7, [], ("Capot_Facade_Octo", "Capot_Rouge")),
                            ("V5n_inverseurs_sous_capot_iso.png", 7, ["TDB", "CAPOT"], ("Carte_facade",)),
                            ("V5n_plaque_fond_arriere.png", 2, ["TOLES", "VENT", "PMP", "ARRIERE"], ("Plaque_Fond_Octo",)),
                            ("V5n_faisceau_iso_sans_toles.png", 7, ["TDB", "TOLES"], ("Faisceau_USB_C", "NanoFit_2x3")),
                            ("V5n_tole_dessus_vis_avant.png", 5, [], ("Capot_Facade_Octo",))]))
    top.ShowConfiguration2("Fiches coudées"); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")

if step == "w":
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
    VUES = [("V5n_plaque_fond_arriere.png", 2, ("Carte_facade", "Plaque_Fond", "Vis_M2x8", "Capot_Facade")),
            ("V5n_faisceau_arriere.png", 2, ("Carte_facade", "Plaque_Fond", "Vis_M2x8", "Capot_Facade", "Faisceau_USB_C")),
            ("V5n_carte_facade_avant.png", 1, ("Carte_facade",)),
            ("V5n_carte_facade_arriere.png", 2, ("Carte_facade",)),
            ("V5n_capot_avant.png", 1, ("Capot_Facade", "Capot_Rouge", "Carte_facade"))]
    for name, view, garde in VUES:
        if seul and name not in seul: continue
        cach = montre_seul(garde); top.ShowNamedView2("", view); top.ViewZoomtofit2()
        e, w = ref(), ref(); P("img", name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w)); remontre(cach)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
