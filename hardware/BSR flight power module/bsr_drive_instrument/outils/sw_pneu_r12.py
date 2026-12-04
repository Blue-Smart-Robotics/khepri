"""Pile r12 : pneumatique de l'instrument.
m : pieces (macros pneumatique_r12.py) + couleurs
f : fond arriere : 3 percages O4,3 des traversees en haut (Pt x 3, TE x 13, Ps x 23 ; y 36), anciens trous O5 des
    prises M5 (cotes, y 0) rebouches
a : import du STEP r12 de la carte de controle (modele 3D du HSC corrige, corps PCB renomme e_dolly_PCB_r12)
r : assemblage : retire les 2 Raccord_Pression_M5, remplace la carte r11 par la r12, pose 3 traversees + joints +
    ecrous et les 2 cloches des MS5611
v : vues V5l_*"""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; PILE = V4 + r"\09_pile_BSR"; PN = V4 + r"\11_pneumatique"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"; MAC = BASE + r"\Outils\macros_pneu_r12"; TMP = BASE + r"\_tmp"
KS = BASE + r"\BSR_Drive_KiCad\step_r12"
CTRL_STEP, CTRL_ASM, CTRL_OLD = KS + r"\Carte_controle_r12b.step", PILE + r"\carte_controle_r12\carte_controle_r12.SLDASM", "carte_controle_r11"
Y_PCB = 16.91                                  # face superieure de la carte de controle (y assemblage)
TRAV = [("Pt", 3.0), ("TE", 13.0), ("Ps", 23.0)]; Y_TR, Z_FOND = 36.0, -234.1
CLOCHES = [("Cloche_MS5611_Statique", 161.33 - 126.0, -29.55 - 36.5), ("Cloche_MS5611_TE", 161.33 - 139.5, -29.55 - 36.5)]
RGB = {"Traversee_Pneumatique": (0.80, 0.62, 0.25), "Ecrou_M4_Mince": (0.80, 0.62, 0.25), "Joint_Traversee": (0.05, 0.05, 0.05),
       "Cloche_MS5611_Statique": (0.92, 0.92, 0.88), "Cloche_MS5611_TE": (0.55, 0.75, 0.95), "HSC_SMT_RR_Honeywell": (0.12, 0.12, 0.12)}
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
def ID(x, y, z): return [1, 0, 0, 0, 1, 0, 0, 0, 1, x / 1000, y / 1000, z / 1000, 1.0, 0, 0, 0]
step = sys.argv[1] if len(sys.argv) > 1 else "m"
if step == "m":
    for d in (PN, PN + r"\step", PN + r"\logs"): os.makedirs(d, exist_ok=True)
    for n in (sys.argv[2:] or json.load(open(MAC + r"\liste.json"))):
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        log = open(PN + r"\logs\\" + n + ".log").read() if os.path.exists(PN + r"\logs\\" + n + ".log") else ""
        bad = [l for l in log.splitlines() if "FAIL" in l or ("bad=" in l and not l.endswith("bad=0"))]
        e, w = ref(), ref(); d = sw.OpenDoc6(PN + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value, bad); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(RGB[n]) + [0.5, 0.8, 0.4, 0.3, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        e2, w2 = ref(), ref(); d.Extension.SaveAs3(PN + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
        vol = round(d.Extension.CreateMassProperty.Volume * 1e9, 2)
        P(n, ok, "boite", [round(v * 1000, 2) for v in d.GetPartBox(True)], "volume", vol, "log", bad or "ok"); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "f":
    e, w = ref(), ref(); sw.OpenDoc6(NAT + r"\Fond_Arriere_Octo.SLDPRT", 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Fond_Arriere_Octo.SLDPRT", False, 0, e); m = sw.ActiveDoc
    def vol(): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
    def plan_face():
        f = m.FirstFeature; k = 0
        while f is not None:
            if f.GetTypeName2 == "RefPlane":
                if k == 0: return f
                k += 1
            f = f.GetNextFeature
    def esquisse(nom, cercles):
        m.ClearSelection2(True); plan_face().Select2(False, 0)
        sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True
        for x, y, r in cercles: sm.CreateCircleByRadius(x / 1000, y / 1000, 0, r / 1000)
        sm.AddToDB = False; sm.InsertSketch(True)
        f = m.FirstFeature; sk = None
        while f is not None:
            if f.GetTypeName2 == "ProfileFeature": sk = f
            f = f.GetNextFeature
        sk.Name = nom; m.ClearSelection2(True); sk.Select2(False, 0); return sk
    v0 = vol(); P("volume fond", v0)
    if m.FeatureByName("Rebouchage_prises_M5") is None:
        esquisse("Esquisse_Rebouchage_Prises_M5", [(-19.17, 0.0, 2.5), (53.83, 0.0, 2.5)])
        # plan de face = z 0 ; le fond va de z -234,1 a -228 : bossage decale de 228 vers -z, sur 6,1
        fe = m.FeatureManager.FeatureExtrusion3(True, False, False, 0, 0, 0.0061, 0, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 3, 0.2341, True)
        if fe is None:
            m.ClearSelection2(True); m.FeatureByName("Esquisse_Rebouchage_Prises_M5").Select2(False, 0)
            fe = m.FeatureManager.FeatureExtrusion3(True, False, True, 0, 0, 0.0061, 0, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 3, 0.228, True)
        P("rebouchage", fe is not None, "delta", round(vol() - v0, 2), "attendu", round(2 * 3.14159 * 2.5 ** 2 * 6.1, 2))
        if fe is not None: fe.Name = "Rebouchage_prises_M5"
    if m.FeatureByName("Percages_traversees_pneumatiques") is None:
        v1 = vol()
        esquisse("Esquisse_Traversees_Pneumatiques", [(x, Y_TR, 2.15) for _, x in TRAV])
        fe = m.FeatureManager.FeatureCut4(True, False, False, 1, 1, 0.01, 0, False, False, False, False, 0, 0,
                                          False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        if fe is None:
            m.ClearSelection2(True); m.FeatureByName("Esquisse_Traversees_Pneumatiques").Select2(False, 0)
            fe = m.FeatureManager.FeatureCut4(True, False, True, 1, 1, 0.01, 0, False, False, False, False, 0, 0,
                                              False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        P("percages", fe is not None, "delta", round(vol() - v1, 2), "attendu", round(-3 * 3.14159 * 2.15 ** 2 * 6.1, 2))
        if fe is not None: fe.Name = "Percages_traversees_pneumatiques"
    m.ForceRebuild3(False); P("boite", [round(v * 1000, 2) for v in m.GetPartBox(True)], "volume", vol())
    e, w = ref(), ref(); P("save", m.Save3(1, e, w)); sw.CloseDoc(m.GetTitle); P("RESULT OK")
if step == "a":
    os.makedirs(os.path.dirname(CTRL_ASM), exist_ok=True)
    t = time.time(); imp = sw.GetImportFileData(CTRL_STEP); err = ref(); d = sw.LoadFile4(CTRL_STEP, "r", imp, err)
    P("ctrl import", d is not None, err.value, round(time.time() - t, 1))
    if d is not None:
        e, w = ref(), ref(); P("  save", d.Extension.SaveAs3(CTRL_ASM, 0, 1, NUL, NUL, e, w), e.value); sw.CloseDoc(d.GetTitle); P("RESULT OK")
    else: P("RESULT ECHEC import")
if step == "r":
    top = topdoc(); plan = []; tuer = []
    for c in top.GetComponents(True):
        b = c.Name2.rsplit("-", 1)[0]
        if b == "Raccord_Pression_M5": tuer.append(c)
        elif b == CTRL_OLD: plan.append((CTRL_ASM, list(c.Transform2.ArrayData), "carte")); tuer.append(c)
        elif b in ("Traversee_Pneumatique", "Joint_Traversee", "Ecrou_M4_Mince", "Cloche_MS5611_Statique", "Cloche_MS5611_TE"): tuer.append(c)
    for nom, x in TRAV:
        for piece in ("Traversee_Pneumatique", "Joint_Traversee", "Ecrou_M4_Mince"):
            plan.append((PN + "\\" + piece + ".SLDPRT", ID(x, Y_TR, Z_FOND), f"{piece} {nom}"))
    for nom, x, z in CLOCHES:
        plan.append((PN + "\\" + nom + ".SLDPRT", ID(x, Y_PCB, z), nom))
    for c in tuer:
        n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    for path, a, s in plan:
        top, c = ajoute(top, path, a); P("pose", s, "->", c.Name2 if c else None, box(c) if c else None)
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); sw.CloseAllDocuments(True); P("RESULT OK")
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
        H = [n for n in cs if n.startswith(("Tableau_de_bord", "Tole_Demi_Octo_Haut", "Capot", "Plaque_Fond", "Carte_facade", "Vis_F_M2", "Insert_M2", "Cadre_Ventilateur", "Ventilateur", "Ensemble_", "MountBase", "Moteur_BLDC", "Module_AMOLED", "Visserie_Fixation"))]
        PMP = [n for n in cs if n.startswith("carte_pmp")]
        groupes = dict(H=H, PMP=PMP)
        for name, view, hide, zoom in liste:
            hh = sum((groupes[g] for g in hide), [])
            vis(hh, False); top.ShowNamedView2("", view)
            if zoom:
                top.ClearSelection2(True)
                for n in cs:
                    if n.startswith(zoom) and not cs[n].IsSuppressed: cs[n].Select4(True, NUL, False)
                top.ViewZoomToSelection(); top.ClearSelection2(True)
            else: top.ViewZoomtofit2()
            e, w = ref(), ref(); P("img", conf, name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w)); vis(hh, True)
    vues("Fiches coudées", [("V5l_fond_traversees_arriere.png", 2, [], ("Fond_Arriere", "Traversee_Pneumatique")),
                            ("V5l_capteurs_pression_iso.png", 7, ["H", "PMP"], ("Cloche_MS5611", "carte_controle_r12")),
                            ("V5l_cloches_sous_PMP_gauche.png", 3, ["H"], ("Cloche_MS5611",)),
                            ("V5l_traversees_interieur_iso.png", 7, ["H"], ("Traversee_Pneumatique", "Ecrou_M4_Mince"))])
    top.ShowConfiguration2("Fiches coudées"); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
