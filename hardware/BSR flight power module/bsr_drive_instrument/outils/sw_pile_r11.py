"""Pile r11 : carte de controle encochee (vis JDC3 / JDC6 de la Drive), embases SurLok 3,6 mm a platine 21 x 21
(trous a +-7,5 : tetes M3 hors du corps avant O14), fiches relevees au-dessus des tetes de vis (3,6 mm Z0 4,65 ;
8 mm Z0 5,7), vis M3x8 des embases deplacees, piece Tole_Encoche_Phases_L retiree (bord tombe sur la tole du bas).
a : import du STEP r11 de la carte de controle (corps PCB renomme e_dolly_PCB_r11)
m : macros des embases 3,6 mm r11 et des fiches r11 + couleurs
r : remplacement dans l'assemblage (carte, 6 embases, fiches, 12 vis M3x8, retrait de la tole en L)
k <cle> : configurations (une par appel)
v : vues V5k_*"""
import os, re, sys, json, time, math, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; PILE = V4 + r"\09_pile_BSR"; TOP = V4 + r"\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
SL = V4 + r"\10_connecteurs\SurLok_simplifies"; TMP = BASE + r"\_tmp"
MAC_C = BASE + r"\Outils\macros_conn_r11"; MAC_F = BASE + r"\Outils\macros_fiches_r11"
KS = BASE + r"\BSR_Drive_KiCad\step_r11"
CTRL_STEP, CTRL_ASM, CTRL_OLD = KS + r"\Carte_controle_r11b.step", PILE + r"\carte_controle_r11\carte_controle_r11.SLDASM", ("carte_controle_r10b",)
RGB = {"O": (1.0, 0.45, 0.0), "B": (0.08, 0.08, 0.08), "R": (0.8, 0.05, 0.05)}
PH_C, PH_D, DC_C, DC_D = "Fiche_SLPHPM10", "Fiche_SLPHIPM10", "Fiche_SLPPB35", "Fiche_SLPIPB35"
RE_EMB = re.compile(r"^SLPHIRMTPS([OBR])([12])$")
RE_FICHE = re.compile(r"^Fiche_(SLPHPM10BS|SLPHIPM10BS|SLPPB35BS|SLPIPB35BS)([OBR])_(coudee|droite)$")
A_OLD, A_NEW = 6.5, 7.5
CONFS = {"Fiches coudées": (False, False), "Fiches droites": (True, True),
         "Phases droites, DC coudées": (True, False), "Phases coudées, DC droites": (False, True)}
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
def comps(top): return list(top.GetComponents(True))
def base_of(c): return c.Name2.rsplit("-", 1)[0]
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    os.makedirs(os.path.dirname(CTRL_ASM), exist_ok=True)
    t = time.time(); imp = sw.GetImportFileData(CTRL_STEP); err = ref(); d = sw.LoadFile4(CTRL_STEP, "r", imp, err)
    P("ctrl import", d is not None, err.value, round(time.time() - t, 1))
    if d is not None:
        e, w = ref(), ref(); P("  save", d.Extension.SaveAs3(CTRL_ASM, 0, 1, NUL, NUL, e, w), e.value); sw.CloseDoc(d.GetTitle); P("RESULT OK")
    else: P("RESULT ECHEC import")
if step == "m":
    todo = [(n, c) for n, c, term, cal in json.load(open(MAC_C + r"\liste.json")) if n.startswith("SLPHIRMTPS")]
    todo += [(n, c) for n, c in json.load(open(MAC_F + r"\liste.json"))] + [(l[0], l[1]) for l in json.load(open(MAC_F + r"\liste_r10.json"))]
    for n, c in todo:
        mac = (MAC_C if n.startswith("SLP") else MAC_F) + "\\" + n + ".swb"
        err = ref(); ok = sw.RunMacro2(mac, "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(SL + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(RGB[c]) + [0.5, 0.8, 0.3, 0.3, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        e2, w2 = ref(), ref(); d.Extension.SaveAs3(SL + r"\step\\" + n + ".step", 0, 1, NUL, NUL, e2, w2)
        P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)]); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "r":
    top = topdoc(); cs = comps(top)
    emb = {}; plan = []; tuer = []
    for c in cs:
        b = base_of(c); a = list(c.Transform2.ArrayData); m = RE_EMB.match(b)
        if m:
            emb[c.Name2] = (a[9] * 1000, a[11] * 1000); plan.append((SL + f"\\{b}_r11.SLDPRT", a, "embase " + c.Name2)); tuer.append(c)
        elif RE_FICHE.match(b): plan.append((SL + f"\\{b}_r11.SLDPRT", a, "fiche " + c.Name2)); tuer.append(c)
        elif b in CTRL_OLD: plan.append((CTRL_ASM, a, "carte " + c.Name2)); tuer.append(c)
        elif b == "Tole_Encoche_Phases_L": tuer.append(c)
    P("embases", emb)
    for c in cs:
        if base_of(c) != "Vis_M3x8_ISO7380": continue
        bx = box(c); cx, cz = (bx[0] + bx[3]) / 2, (bx[2] + bx[5]) / 2
        n, (ex, ez) = min(emb.items(), key=lambda kv: math.hypot(cx - kv[1][0], cz - kv[1][1]))
        dx, dz = cx - ex, cz - ez
        if not (abs(abs(dx) - A_OLD) < 0.3 and abs(abs(dz) - A_OLD) < 0.3): P("vis non reconnue", c.Name2, round(dx, 2), round(dz, 2)); continue
        a = list(c.Transform2.ArrayData); sx, sz = math.copysign(1, dx), math.copysign(1, dz)
        a[9] += sx * (A_NEW - A_OLD) / 1000; a[11] += sz * (A_NEW - A_OLD) / 1000
        plan.append((c.GetPathName, a, f"vis {c.Name2} -> {n} ({sx * A_NEW:+.1f}, {sz * A_NEW:+.1f})")); tuer.append(c)
    json.dump([(p, a, s) for p, a, s in plan], open(TMP + r"\r11_plan.json", "w"))
    for c in tuer:
        n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    for path, a, s in plan:
        top, c = ajoute(top, path, a); P("pose", s, "->", c.Name2 if c else None, box(c) if c else None)
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); sw.CloseAllDocuments(True); P("RESULT OK")
if step == "k":
    CLE = {"defaut": None, "coudees": "Fiches coudées", "droites": "Fiches droites", "ph_droites": "Phases droites, DC coudées", "dc_droites": "Phases coudées, DC droites"}
    top = topdoc(); exist = list(top.GetConfigurationNames or []); P("configurations existantes", exist)
    def regle(ph_d, dc_d):
        n = 0
        for c in comps(top):
            b = base_of(c); etat = None
            if b.startswith(PH_C): etat = not ph_d
            elif b.startswith(PH_D): etat = ph_d
            elif b.startswith(DC_C): etat = not dc_d
            elif b.startswith(DC_D): etat = dc_d
            if etat is not None and (c.IsSuppressed == etat): c.SetSuppression2(2 if etat else 0); n += 1
        return n
    for cle in sys.argv[2:]:
        nom = CLE[cle]
        if nom is None: nom = [n for n in exist if n not in CONFS][0]; ph_d = dc_d = False
        else: ph_d, dc_d = CONFS[nom]
        P("active", nom, top.ShowConfiguration2(nom)); time.sleep(2)
        P(nom, "->", regle(ph_d, dc_d), "fiches changees"); top.EditRebuild3
        e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value)
    P("RESULT OK")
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
        H = [n for n in cs if n.startswith(("Tableau_de_bord", "Tole_Demi_Octo_Haut", "Fond_Arriere", "Capot", "Plaque_Fond", "Carte_facade", "Vis_F_M2", "Insert_M2"))]
        TOLES = [n for n in cs if n.startswith(("Tole_Demi_Octo", "Tableau_de_bord"))]
        PMP = [n for n in cs if n.startswith("carte_pmp_r10")]
        groupes = dict(H=H, TOLES=TOLES, PMP=PMP, TAB=[n for n in cs if n.startswith("Tableau_de_bord")])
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
    vues("Fiches coudées", [("V5k_ctrl_encoches_dessus.png", 5, ["H", "PMP"], ("carte_controle_r11", "Barrette_DC")),
                            ("V5k_pile_r11_iso.png", 7, ["H"], ("Barrette_DC", "carte_", "bsr_drive_instrument_r07")),
                            ("V5k_embases_phases_dessous.png", 6, [], ("SLPHIRMTPS", "Vis_M3x8")),
                            ("V5k_fiches_coudees_iso.png", 7, ["TAB"], None),
                            ("V5k_tole_bas_bord_tombe.png", 7, ["H", "PMP"], ("Tole_Demi_Octo_Bas", "SLPHIRMTPS", "Dissipateur"))])
    vues("Fiches droites", [("V5k_fiches_droites_iso.png", 7, ["TAB"], None),
                            ("V5k_fiches_phases_droites_dessous.png", 6, ["TOLES"], ("SLPHIRMTPS", "Fiche_SLPHIPM10"))])
    top.ShowConfiguration2("Fiches coudées"); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
