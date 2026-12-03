"""Pile r08 : carte de controle et PMP (retournee) reculees de 16,45 mm vers les connecteurs batterie ; PMP posee sur la
semelle de l'epine (dessous a y 31,54, entretoises de 15 mm). Epines / coudes r08, 3e tole en L de l'encoche des
phases (embases et fiches descendues de 1 mm).
a : import des STEP r08 (un par appel, SolidWorks fraichement lance) ; m : pieces du bus DC et tole (macros) ;
b : pose ; c : interferences ; v : vues."""
import os, sys, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; PILE = V4 + r"\09_pile_BSR"; TOP = V4 + r"\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
CO = V4 + r"\10_connecteurs\Colonnes"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_busdc_r08"
CARTES = {"carte_controle_r07": (BASE + r"\BSR_Drive_KiCad\step_r08\Carte_controle_r08.step", PILE + r"\carte_controle_r08\carte_controle_r08.SLDASM", 0.46),
          "carte_pmp_r07": (BASE + r"\BSR_Drive_KiCad\step_r08\PMP_r08.step", PILE + r"\carte_pmp_r08\carte_pmp_r08.SLDASM", 3.46)}
DZ = -16.45
PARTS = {"Barrette_DC_Boucle_Plus_r08": CO, "Barrette_DC_Boucle_Moins_r08": CO, "Tole_Encoche_Phases_L": NAT}
ANCIENS = ("Epine_DC_Plus_r08", "Epine_DC_Moins_r08", "Coude_Ctrl_Plus_r08", "Coude_Ctrl_Moins_r08", "Epine_DC_Plus_r07", "Epine_DC_Moins_r07", "Coude_Ctrl_Plus_r07", "Coude_Ctrl_Moins_r07", "Coude_PMP_Plus_r07", "Coude_PMP_Moins_r07")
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
def suppr(top, names):
    for c in list(top.GetComponents(True)):
        if c.Name2.rsplit("-", 1)[0] in names:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    for k, (stp, out, dy) in CARTES.items():
        if len(sys.argv) > 2 and k not in sys.argv[2].split(","): continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        t = time.time(); imp = sw.GetImportFileData(stp); err = ref(); d = sw.LoadFile4(stp, "r", imp, err)
        P(k, "import", d is not None, err.value, round(time.time() - t, 1))
        if d is not None:
            e, w = ref(), ref(); P("  save", d.Extension.SaveAs3(out, 0, 1, NUL, NUL, e, w), e.value); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "m":
    for n, folder in PARTS.items():
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(folder + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value); continue
        col = (0.85, 0.45, 0.2) if "Tole" not in n else (0.75, 0.75, 0.78)
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(col) + [0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        try: P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)])
        except Exception: P(n, ok, "box ?")
        sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    for k, (stp, out, dy) in CARTES.items():
        sw.DocumentVisible(False, 2); e, w = ref(), ref(); sw.OpenDoc6(out, 2, 1, "", e, w); sw.DocumentVisible(True, 2)
    top = topdoc(); comps = list(top.GetComponents(True))
    for k, (stp, out, dy) in CARTES.items():
        nn = os.path.splitext(os.path.basename(out))[0]
        suppr(top, (nn,))
        old = [c for c in top.GetComponents(True) if c.Name2.rsplit("-", 1)[0] == k]   # carte r07 supprimee (gardee) : sa transformation sert de reference
        if not old: P("pas de", k); continue
        old = old[0]; a = list(old.Transform2.ArrayData); a[11] += DZ / 1000; a[10] += dy / 1000
        c = top.AddComponent5(out, 0, "", False, "", 0, 0, 0); xf(c, top, T(a)); P("pose", c.Name2, box(c))
        if not old.IsSuppressed: old.Select4(False, NUL, False); top.EditSuppress2; top.ClearSelection2(True); P("  supprime (garde)", old.Name2)
    suppr(top, ANCIENS + tuple(PARTS))
    I = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1.0, 0, 0, 0]
    for n, folder in PARTS.items():
        p_ = folder + "\\" + n + ".SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        top = topdoc(); c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", n); continue
        xf(c, top, T(I)); P("pose", c.Name2, box(c))
    # embases de phase et fiches : 1 mm plus bas (la tole en L passe entre la semelle du dissipateur et les platines)
    if "--sans-embases" not in sys.argv:
        for c in top.GetComponents(True):
            if c.Name2.startswith(("SLPHIRMTPS", "Fiche_SLPHPM10")) and not c.IsSuppressed:
                a = list(c.Transform2.ArrayData); a[10] -= 0.001; xf(c, top, T(a)); P("  -1 mm", c.Name2, box(c))
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT PLACED")
if step == "c":
    top = topdoc()
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = False
    res = idm.GetInterferences; P("interferences", len(res or []))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if any(k in s for k in ("_r08", "Tole", "Encoche", "SLPH", "Fiche")) and not ("REDCUBE" in s or "Vis_Drive" in s):
            P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:230]}")
    idm.Done(); P("RESULT OK")

if step == "v":
    top = topdoc()
    comps = {c.Name2: c for c in top.GetComponents(True)}
    def vis(names, show):
        top.ClearSelection2(True)
        for n in names:
            if n in comps: comps[n].Select4(True, NUL, False)
        if show: top.ShowComponent2()
        else: top.HideComponent2()
        top.ClearSelection2(True)
    H = [n for n in comps if n.startswith(("Tableau_de_bord", "Tole_Demi_Octo", "Fond_Arriere", "Capot", "Plaque_Fond", "Carte_facade", "Vis_F_M2", "Insert_M2"))]
    PMP = [n for n in comps if n.startswith("carte_pmp_r08")]
    TOLES = [n for n in comps if n.startswith(("Tole_Demi_Octo", "Tableau_de_bord"))]
    def shot(name, view, hide, zoom_sel=None):
        vis(hide, False); top.ShowNamedView2("", view); top.ViewZoomtofit2()
        if zoom_sel:
            top.ClearSelection2(True)
            for n in comps:
                if n.startswith(zoom_sel): comps[n].Select4(True, NUL, False)
            top.ViewZoomToSelection(); top.ClearSelection2(True)
        e, w = ref(), ref(); P("img", name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w), e.value); vis(hide, True)
    vis([n for n in comps if n.startswith("Tole_Demi_Octo")], True)
    shot("V5h_pile_r08_gauche.png", 3, H, ("Barrette_DC_Boucle", "carte_", "bsr_drive_instrument_r07"))
    shot("V5h_pile_r08_barrettes_iso_arriere.png", 8, H, ("Barrette_DC_Boucle", "Barrette_DC_P", "Barrette_DC_M"))
    shot("V5h_pile_r08_barrettes_sans_pmp.png", 8, H + PMP, ("Barrette_DC_Boucle", "Barrette_DC_P", "Barrette_DC_M"))
    shot("V5h_tole_L_encoche_dessous.png", 6, [n for n in comps if n.startswith("Tableau_de_bord")])
    shot("V5h_tole_L_encoche_face_arriere.png", 2, [n for n in comps if n.startswith(("Tableau_de_bord", "Fond_Arriere", "DTM", "SLPIRB", "Prise_"))])
    shot("V5h_instrument_iso.png", 7, [])
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")

if step == "e":
    """entretoises hexagonales : BSR Drive -> carte de controle (M-F 14 mm, a la place des vis M3x8 de la Drive aux trous
    alignes H2, H4, H7) ; carte de controle -> PMP (F-F 15 mm + 2 vis M3x6 ISO 7380 aux trous H3, H6, HM1, HM2)."""
    EP = ["Entretoise_M3_MF_14_Wurth_971140321", "Entretoise_M3_FF_15_Wurth_970150321", "Vis_M3x6_ISO7380"]
    for n in EP:
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n); continue
        col = (0.72, 0.72, 0.75) if "Entretoise" in n else (0.25, 0.25, 0.28)
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(col) + [0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1); P(n, ok); sw.CloseDoc(d.GetTitle)
    top = topdoc()
    suppr(top, tuple(EP))
    DRIVE = {"H2": (21.46, -154.5), "H4": (39.86, -199.0), "H7": (-2.14, -116.0)}
    CTRL = {"H3": (-5.17, -186.84), "H6": (13.23, -176.84), "HM1": (24.83, -173.05), "HM2": (5.33, -154.05)}
    Y_DRIVE, Y_CTRL_B, Y_CTRL_H, Y_PMP_H = 1.4, 15.4, 17.0, 33.51
    for c in list(top.GetComponents(True)):
        if c.Name2.startswith("Vis_Drive_M3x8_ISO7380"):
            b_ = box(c)
            if not b_: continue
            cx, cz = (b_[0] + b_[3]) / 2, (b_[2] + b_[5]) / 2
            for h, (x, z) in DRIVE.items():
                if abs(cx - x) < 1.5 and abs(cz - z) < 1.5:
                    nm = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("vis de la Drive retiree", h, nm)
    UP = [1, 0, 0, 0, 0, -1, 0, 1, 0]; DOWN = [1, 0, 0, 0, 0, 1, 0, -1, 0]
    def pose(n, rot, x, y, z):
        p_ = CO + "\\" + n + ".SLDPRT"
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        t = topdoc(); c = t.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        xf(c, t, T(rot + [x / 1000, y / 1000, z / 1000, 1.0, 0, 0, 0])); P("pose", c.Name2, box(c))
    UP9 = [0.98769, 0, -0.15643, -0.15643, 0, -0.98769, 0, 1, 0]   # H7 : six pans tourne de 9 deg, un plat face au bord de la barrette de phase SO1 (2,79 mm de l axe)
    for h, (x, z) in DRIVE.items(): pose(EP[0], UP9 if h == "H7" else UP, x, Y_DRIVE, z)
    for h, (x, z) in CTRL.items():
        pose(EP[1], UP, x, Y_CTRL_H, z)
        pose(EP[2], DOWN, x, Y_CTRL_B, z)          # vis par-dessous la carte de controle (tete vers le bas)
        pose(EP[2], UP, x, Y_PMP_H, z)            # vis par-dessus la PMP
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")