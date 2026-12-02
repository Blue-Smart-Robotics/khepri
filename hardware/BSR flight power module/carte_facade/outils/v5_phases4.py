"""V5b : embases de phase en une rangee equidistante dans une encoche en L (coin bas-gauche), fiches coudees vers la
gauche ; liaison goujon -> entretoise -> barrette -> ecrou sur le bord de la Drive.
a : retire + regenere ; b : pose ; c : interferences ; d : images."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v5"; MACL = BASE + r"\Outils\macros_liaison"
CN = V4 + r"\10_connecteurs"; SL = CN + r"\SurLok_simplifies"; CO = CN + r"\Colonnes"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
CX = json.load(open(BASE + r"\Outils\connexions.json")); XI = CX["XI"]; DZ = CX["DZ"]; YP = CX["Y_PANNEAU_PHASES"]
OLD_DIS, NEW_DIS = [-83.5, -131.5, -179.5], CX["z_vis_dissipateur"]
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def M(e1, e2, e3, o): return list(e1) + list(e2) + list(e3) + [o[0] / 1000, o[1] / 1000, o[2] / 1000, 1.0, 0, 0, 0]
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
def save(d):
    e, w = ref(), ref(); P("save", d.GetTitle, d.Save3(1, e, w), e.value)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
base = lambda c: c.Name2.rsplit("-", 1)[0]
DEL = ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument", "Colonne_Phase_Cu", "Entretoise_Phase_Cu", "Barrette_Phase_Cu", "Ecrou_M6_Laiton", "Ecrou_M6_Mince_Laiton", "REDCUBE_746600430", "Rondelle_Isolante_M3x7x1")
FICHE = {"O": "Fiche_SLPHPM10BSO_coudee", "B": "Fiche_SLPHPM10BSB_coudee", "R": "Fiche_SLPHPM10BSR_coudee"}
CU = (0.85, 0.45, 0.2)
LIA = {"Entretoise_Phase_Cu": CU, "Ecrou_M6_Mince_Laiton": (0.8, 0.65, 0.25), "REDCUBE_746600430": (0.75, 0.1, 0.1), "Rondelle_Isolante_M3x7x1": (0.85, 0.9, 0.95)}
LIA.update({"Barrette_Phase_" + b["embase"]: CU for b in CX["barrettes"]})
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    top = topdoc(); save(top)
    for c in top.GetComponents(True):
        b = base(c)
        if b in DEL or b.startswith(("SLPHIRMTPS", "Fiche_SLPHPM", "Barrette_Phase_")):
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top); P("close", sw.CloseAllDocuments(True))
    for n in LIA:
        err = ref(); ok = sw.RunMacro2(MACL + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        r, g, b_ = LIA[n]; d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [r, g, b_, 0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1); sw.CloseDoc(d.GetTitle); P("liaison", n, ok)
    for n in ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument"):
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        log = open(NAT + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
        P("macro", n, ok, round(time.time() - t, 1), [l for l in log if "FAIL" in l][:6], [l for l in log if l.startswith("final")])
    P("close", sw.CloseAllDocuments(True)); P("RESULT OK")
if step == "b":
    parts = [NAT + "\\" + n + ".SLDPRT" for n in ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Dissipateur_Instrument")]
    parts += [SL + "\\" + n + ".SLDPRT" for n, *_ in CX["phases"]] + [SL + "\\" + f + ".SLDPRT" for f in FICHE.values()] + [CO + "\\" + n + ".SLDPRT" for n in LIA]
    for p_ in parts:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc()
    nmv = 0
    for c in list(top.GetComponents(True)):
        if base(c) == "Vis_F_M2_5x6":
            a = list(c.Transform2.ArrayData); oz = a[11] * 1000
            if -200 < oz < -40:
                k = min(range(3), key=lambda i: abs(OLD_DIS[i] - oz))
                if abs(OLD_DIS[k] - oz) < 3: a[11] += (NEW_DIS[k] - OLD_DIS[k]) / 1000; xf(c, top, a); nmv += 1
    P("vis dissipateur deplacees", nmv)
    E_SL = ((1, 0, 0), (0, 0, 1), (0, -1, 0)); E_SLG = ((-1, 0, 0), (0, 0, -1), (0, -1, 0)); E_UP = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    items = [(NAT + r"\Tole_Demi_Octo_Haut.SLDPRT", M((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))),
             (NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", M((-1, 0, 0), (0, -1, 0), (0, 0, 1), (2 * XI, 0, 0))),
             (NAT + r"\Dissipateur_Instrument.SLDPRT", M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI, -1.5, 1.5 + DZ)))]
    LI = CX["liaison"]; YB = LI["y_pcb_haut"] + LI["h_borne"]
    for n, z, dx in CX["phases"]:
        x = XI + dx
        items.append((SL + "\\" + n + ".SLDPRT", M(*E_SL, (x, YP, z))))
        items.append((SL + "\\" + FICHE[n[-2]] + ".SLDPRT", M(*E_SLG, (x, YP, z))))
        items.append((CO + r"\Entretoise_Phase_Cu.SLDPRT", M(*E_UP, (x, LI["y_corps_arriere"], z))))
        items.append((CO + "\\Barrette_Phase_" + n + ".SLDPRT", M(*E_UP, (x, YB, z))))
        items.append((CO + r"\Ecrou_M6_Mince_Laiton.SLDPRT", M(*E_UP, (x, YB + LI["ep_barrette"], z))))
    for bb in CX["barrettes"]:
        items.append((CO + r"\REDCUBE_746600430.SLDPRT", M(*E_UP, (XI + bb["dx_borne"], LI["y_pcb_haut"], bb["z_borne"]))))
    for h, (dxh, zh) in CX["trous_drive"].items():
        items.append((CO + r"\Rondelle_Isolante_M3x7x1.SLDPRT", M(*E_UP, (XI + dxh, LI["y_pcb_bas"] - 1.0, zh))))
    for p_, a in items:
        c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", p_); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if base(c).startswith(("Barrette", "SLPHIRM", "REDCUBE", "Rondelle")) or base(c) in DEL[:3]: P("TOP", c.Name2, box(c))
    P("RESULT PLACED")
if step == "c":
    top = topdoc()
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    t = time.time(); res = idm.GetInterferences; P("interferences", len(res or []), round(time.time() - t, 1))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if "Insert_M2" in s or "Vis_M4" in s or "MountBase" in s: continue
        P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:170]}")
    idm.Done(); P("RESULT OK")
if step == "d":
    top = topdoc()
    comps = {c.Name2: c for c in top.GetComponents(True)}
    def vis(names, show):
        top.ClearSelection2(True)
        for n in names:
            if n in comps: comps[n].Select4(True, NUL, False)
        if show: top.ShowComponent2()
        else: top.HideComponent2()
        top.ClearSelection2(True)
    def shot(name, view, hide):
        vis(hide, False)
        top.ShowNamedView2("", view); top.ViewZoomtofit2()
        e, w = ref(), ref(); ok = top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w); P("img", name, ok, e.value)
        vis(hide, True)
    H = ["Tableau_de_bord_ep3-1"]; T = [n for n in comps if n.startswith("Tole_Demi_Octo")]
    PILE = [n for n in comps if n.startswith(("carte_controle", "carte_pmp"))]
    shot("V5b_encoche_avant.png", 1, H)
    shot("V5b_encoche_dessous.png", 6, H)
    shot("V5b_encoche_gauche.png", 3, H)
    shot("V5b_encoche_iso_dessous.png", 8, H)
    shot("V5b_encoche_avant_sans_toles_ni_pile.png", 1, H + T + PILE)
    shot("V5b_encoche_iso_sans_toles_ni_pile.png", 7, H + T + PILE)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); save(top)
    P("RESULT OK")
