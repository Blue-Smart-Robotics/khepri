"""Pile r10 : barrettes DC fendues (demi-barrette PMP / demi-barrette carte de controle), JB1 / JB3 deplaces, fiches
SurLok droites ET coudees (phases 3,6 mm et batterie 8 mm) avec choix par configurations de l'assemblage.
a : import des STEP r10 des deux cartes (SolidWorks fraichement lance)
d : demontage (cartes r08/r09, barrettes r09, vis de pile M4x6, pieces r10 d'un passage precedent) ; transformations
    notees dans _tmp/r10_transfo.json ; ferme tout
m : macros des barrettes r10 et des fiches r10 + couleurs
b : pose (cartes, barrettes, vis du pied et de la PMP, fiches droites de phase, fiches coudees et droites DC)
k : configurations « Fiches coudées », « Fiches droites », « Phases droites, DC coudées », « Phases coudées, DC droites »
    (la configuration existante reste = fiches coudees)
v : vues V5j_*"""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; PILE = V4 + r"\09_pile_BSR"; TOP = V4 + r"\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
CO = V4 + r"\10_connecteurs\Colonnes"; SL = V4 + r"\10_connecteurs\SurLok_simplifies"; TMP = BASE + r"\_tmp"
MAC_B = BASE + r"\Outils\macros_busdc_r10"; MAC_F = BASE + r"\Outils\macros_fiches_r10"
KS = BASE + r"\BSR_Drive_KiCad\step_r10"
CARTES = {"ctrl": (KS + r"\Carte_controle_r10.step", PILE + r"\carte_controle_r10\carte_controle_r10.SLDASM", ("carte_controle_r08", "carte_controle_r10")),
          "pmp": (KS + r"\PMP_r10.step", PILE + r"\carte_pmp_r10\carte_pmp_r10.SLDASM", ("carte_pmp_r09", "carte_pmp_r10"))}
# r10b : le corps PCB des STEP KiCad s'appelle toujours <carte>_PCB ; SolidWorks reutilisait en memoire le PCB d'une
# ancienne revision du meme nom (trous H3/H6, JB1/JB3 a l'ancienne place). Les STEP r10b ont un PCB renomme *_PCB_r10.
CARTES_B = {"ctrl": (KS + r"\Carte_controle_r10b.step", PILE + r"\carte_controle_r10b\carte_controle_r10b.SLDASM", ("carte_controle_r10",)),
            "pmp": (KS + r"\PMP_r10b.step", PILE + r"\carte_pmp_r10b\carte_pmp_r10b.SLDASM", ("carte_pmp_r10",))}
VIEILLES = ("carte_controle", "carte_pmp", "carte_controle_r07", "carte_pmp_r07")   # cartes supprimees gardees comme reperes
CU, ACIER = (0.85, 0.45, 0.2), (0.25, 0.25, 0.28)
RGB = {"O": (1.0, 0.45, 0.0), "B": (0.08, 0.08, 0.08), "R": (0.8, 0.05, 0.05)}
BARRES = ("Barrette_DC_Plus_r10", "Barrette_DC_Moins_r10")
VIS9 = {"Plus": dict(pied=(8.33, -170.55), pmp=(-2.17, -181.55)), "Moins": dict(pied=(33.83, -189.55), pmp=(24.33, -189.55))}
Y_PIED_H, Y_PMP_H = 23.0, 33.51
PH_C, PH_D, DC_C, DC_D = "Fiche_SLPHPM10", "Fiche_SLPHIPM10", "Fiche_SLPPB35", "Fiche_SLPIPB35"
CONFS = {"Fiches coudées": (False, False), "Fiches droites": (True, True),
         "Phases droites, DC coudées": (True, False), "Phases coudées, DC droites": (False, True)}   # (phases droites, DC droites)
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
UP = [1, 0, 0, 0, 0, -1, 0, 1, 0]
def pose_vis(top, x, y, z):
    """vis M4x6 ISO 7380 tete en haut, dessous de tete a y ; recalee d'apres sa boite"""
    o = [x, y, z]
    top, c = ajoute(top, CO + r"\Vis_M4x6_ISO7380_Pile.SLDPRT", UP + [v / 1000 for v in o] + [1.0, 0, 0, 0])
    b = box(c); d = (y - 6.0) - b[1]
    if abs(d) > 0.005: o[1] += d; xf(c, top, UP + [v / 1000 for v in o] + [1.0, 0, 0, 0]); b = box(c)
    P("vis", c.Name2, "OK" if abs(b[1] - (y - 6.0)) < 0.02 and abs(b[4] - (y + 2.2)) < 0.02 else "ECART", b); return top
def comps(top): return list(top.GetComponents(True))
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step in ("a", "a2"):
    for k, (stp, out, _) in (CARTES if step == "a" else CARTES_B).items():
        os.makedirs(os.path.dirname(out), exist_ok=True)
        t = time.time(); imp = sw.GetImportFileData(stp); err = ref(); d = sw.LoadFile4(stp, "r", imp, err)
        P(k, "import", d is not None, err.value, round(time.time() - t, 1))
        if d is not None:
            e, w = ref(), ref(); P("  save", d.Extension.SaveAs3(out, 0, 1, NUL, NUL, e, w), e.value); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "d":
    top = topdoc(); rec = {}
    try: rec = json.load(open(TMP + r"\r10_transfo.json"))
    except Exception: pass
    for c in comps(top):
        base = c.Name2.rsplit("-", 1)[0]
        for k, (_, _, noms) in CARTES.items():
            if base in noms: rec[k] = list(c.Transform2.ArrayData); P("transfo", k, c.Name2)
    json.dump(rec, open(TMP + r"\r10_transfo.json", "w"))
    tuer = ("Barrette_DC_Plus_r09", "Barrette_DC_Moins_r09", "Vis_M4x6_ISO7380_Pile") + BARRES
    for c in comps(top):
        n = c.Name2; base = n.rsplit("-", 1)[0]
        if base in tuer or any(base in v[2] for v in CARTES.values()) or base.startswith((PH_D, DC_C, DC_D)):
            c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value)
    sw.CloseAllDocuments(True); P("RESULT OK")
if step == "m":
    for n in BARRES:
        err = ref(); ok = sw.RunMacro2(MAC_B + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(CU) + [0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1); P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)]); sw.CloseDoc(d.GetTitle)
    for n, c, t, forme in json.load(open(MAC_F + r"\liste.json")):
        err = ref(); ok = sw.RunMacro2(MAC_F + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(SL + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(RGB[c]) + [0.5, 0.8, 0.3, 0.3, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        e2, w2 = ref(), ref(); d.Extension.SaveAs3(SL + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
        P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)]); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    rec = json.load(open(TMP + r"\r10_transfo.json")); top = topdoc()
    for k, (_, asm, _) in CARTES.items():
        top, c = ajoute(top, asm, rec[k]); P("carte", k, c.Name2 if c else None, box(c) if c else None)
    for n in BARRES:
        top, c = ajoute(top, CO + "\\" + n + ".SLDPRT", [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1.0, 0, 0, 0]); P("barrette", n, box(c) if c else None)
    for pol, v in VIS9.items():
        top = pose_vis(top, v["pied"][0], Y_PIED_H, v["pied"][1]); top = pose_vis(top, v["pmp"][0], Y_PMP_H, v["pmp"][1])
    for c in comps(top):
        base = c.Name2.rsplit("-", 1)[0]; a = list(c.Transform2.ArrayData)
        if base.startswith("SLPHIRMTPS"):                     # fiche droite de phase : meme repere que l'embase
            top, f = ajoute(top, SL + f"\\Fiche_SLPHIPM10BS{base[-2]}_droite.SLDPRT", a); P("fiche phase droite", base, box(f) if f else None)
        if base.startswith("SLPIRBTPS"):
            col = base[-2]
            top, f = ajoute(top, SL + f"\\Fiche_SLPIPB35BS{col}_droite.SLDPRT", a); P("fiche DC droite", base, box(f) if f else None)
            z = a[6:9]; x = [-1.0, 0.0, 0.0] if col == "R" else [1.0, 0.0, 0.0]   # coudee : sortie laterale vers l'exterieur (vers le bas : DTM04)
            y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
            top, f = ajoute(top, SL + f"\\Fiche_SLPPB35BS{col}_coudee.SLDPRT", x + y + list(z) + a[9:]); P("fiche DC coudee", base, box(f) if f else None)
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "r":
    # remplace les cartes par les r10b, retire les anciennes cartes supprimees, repose les vis M3x6 (tete hors des cartes,
    # un seul positionnement : le 2e Transform2 n'etait pas enregistre) et les fiches DC coudees (sortie laterale :
    # vers le bas elles touchaient les DTM04 du fond)
    top = topdoc(); rec = {}
    for c in comps(top):
        base = c.Name2.rsplit("-", 1)[0]
        for k, (_, _, noms) in CARTES_B.items():
            if base in noms: rec[k] = list(c.Transform2.ArrayData)
    P("transfos", list(rec))
    m36 = {}
    for c in comps(top):
        n = c.Name2; base = n.rsplit("-", 1)[0]
        if base == "Vis_M3x6_ISO7380":
            b = box(c); m36[n] = ((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, b[1] < 20)
        if base in VIEILLES or any(base in v[2] for v in CARTES_B.values()) or base == "Vis_M3x6_ISO7380" or base.startswith(DC_C):
            c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    for k, (_, asm, _) in CARTES_B.items():
        top, c = ajoute(top, asm, rec[k]); P("carte", k, c.Name2 if c else None, box(c) if c else None)
    DOWN = [1, 0, 0, 0, 0, 1, 0, -1, 0]
    for n, (x, z, bas) in m36.items():
        y, rot = (13.75, DOWN) if bas else (35.16, UP)
        top, c = ajoute(top, CO + r"\Vis_M3x6_ISO7380.SLDPRT", rot + [x / 1000, y / 1000, z / 1000, 1.0, 0, 0, 0]); P("vis M3x6", c.Name2, box(c))
    for c in comps(top):
        base = c.Name2.rsplit("-", 1)[0]; a = list(c.Transform2.ArrayData)
        if base.startswith("SLPIRBTPS"):
            col = base[-2]; z = a[6:9]; x = [-1.0, 0.0, 0.0] if col == "R" else [1.0, 0.0, 0.0]
            y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
            top, f = ajoute(top, SL + f"\\Fiche_SLPPB35BS{col}_coudee.SLDPRT", x + y + list(z) + a[9:]); P("fiche DC coudee", base, box(f) if f else None)
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value)
    sw.CloseAllDocuments(True); P("RESULT OK")
if step == "r2":
    # suite de r : vis M3x6 (entretoises F-F HM1 / HM2) et fiches DC coudees laterales, si absentes
    top = topdoc(); noms = [c.Name2.rsplit("-", 1)[0] for c in comps(top)]
    DOWN = [1, 0, 0, 0, 0, 1, 0, -1, 0]
    if "Vis_M3x6_ISO7380" not in noms:
        for x, z in ((24.83, -173.05), (5.33, -154.05)):
            for y, rot in ((13.75, DOWN), (35.16, UP)):
                c = None
                for path in (V4 + r"\02_reconstruction\Vis_M3x6_ISO7380.SLDPRT", CO + r"\Vis_M3x6_ISO7380.SLDPRT"):
                    top, c = ajoute(top, path, rot + [x / 1000, y / 1000, z / 1000, 1.0, 0, 0, 0])
                    if c is not None: break
                P("vis M3x6", c.Name2 if c else None, box(c) if c else None)
    if not any(n.startswith(DC_C) for n in noms):
        for c in comps(top):
            base = c.Name2.rsplit("-", 1)[0]; a = list(c.Transform2.ArrayData)
            if base.startswith("SLPIRBTPS"):
                col = base[-2]; z = a[6:9]; x = [-1.0, 0.0, 0.0] if col == "R" else [1.0, 0.0, 0.0]
                y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
                top, f = ajoute(top, SL + f"\\Fiche_SLPPB35BS{col}_coudee.SLDPRT", x + y + list(z) + a[9:]); P("fiche DC coudee", base, box(f) if f else None)
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "k":
    # une configuration par appel (argument 2 = cle) : SolidWorks a plante en enchainant deux ajouts de configuration
    CLE = {"defaut": None, "coudees": "Fiches coudées", "droites": "Fiches droites", "ph_droites": "Phases droites, DC coudées", "dc_droites": "Phases coudées, DC droites"}
    top = topdoc(); cm = top.ConfigurationManager
    exist = list(top.GetConfigurationNames or []); P("configurations existantes", exist)
    def regle(ph_d, dc_d):
        n = 0
        for c in comps(top):
            b = c.Name2.rsplit("-", 1)[0]; etat = None
            if b.startswith(PH_C): etat = not ph_d
            elif b.startswith(PH_D): etat = ph_d
            elif b.startswith(DC_C): etat = not dc_d
            elif b.startswith(DC_D): etat = dc_d
            if etat is not None and (c.IsSuppressed == etat): c.SetSuppression2(2 if etat else 0); n += 1
        return n
    for cle in sys.argv[2:]:
        nom = CLE[cle]
        if nom is None:
            nom = [n for n in exist if n not in CONFS][0]; ph_d = dc_d = False
            P("active", nom, top.ShowConfiguration2(nom))
        else:
            ph_d, dc_d = CONFS[nom]
            if nom not in exist:
                cfg = cm.AddConfiguration2(nom, "r10 : choix fiches SurLok droites / coudees", "", 0, "", "", False); P("ajout", nom, cfg is not None)
                time.sleep(3); top = topdoc()
            P("active", nom, top.ShowConfiguration2(nom))
        time.sleep(2)
        P(nom, "->", regle(ph_d, dc_d), "fiches changees"); top.EditRebuild3
        e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); exist = list(top.GetConfigurationNames or [])
    P("configs", exist); P("RESULT OK")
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
        H = [n for n in cs if n.startswith(("Tableau_de_bord", "Tole_Demi_Octo", "Fond_Arriere", "Capot", "Plaque_Fond", "Carte_facade", "Vis_F_M2", "Insert_M2"))]
        TOLES = [n for n in cs if n.startswith(("Tole_Demi_Octo", "Tableau_de_bord"))]
        PMP = [n for n in cs if n.startswith("carte_pmp_r10")]; CTRL = [n for n in cs if n.startswith("carte_controle_r10")]
        groupes = dict(H=H, TOLES=TOLES, PMP=PMP, CTRL=CTRL, TAB=[n for n in cs if n.startswith("Tableau_de_bord")])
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
    B = ("Barrette_DC_Plus_r10", "Barrette_DC_Moins_r10")
    vues("Fiches coudées", [("V5j_barrettes_r10_iso.png", 7, ["H", "PMP"], B), ("V5j_barrettes_r10_seules_gauche.png", 3, ["H", "PMP", "CTRL"], B),
                            ("V5j_pile_r10_gauche.png", 3, ["H"], ("Barrette_DC", "carte_", "bsr_drive_instrument_r07")),
                            ("V5j_fiches_coudees_iso.png", 7, ["TAB"], None), ("V5j_fiches_DC_coudees_arriere.png", 2, ["TAB"], ("SLPIRB", "Fiche_SLPPB35"))])
    vues("Fiches droites", [("V5j_fiches_droites_iso.png", 7, ["TAB"], None), ("V5j_fiches_DC_droites_arriere.png", 8, ["TAB"], ("SLPIRB", "Fiche_SLPIPB35")),
                            ("V5j_fiches_phases_droites_dessous.png", 6, ["TOLES"], ("SLPHIRMTPS", "Fiche_SLPHIPM10"))])
    top.ShowConfiguration2("Fiches coudées"); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
