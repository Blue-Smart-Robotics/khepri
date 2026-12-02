"""Bus DC (r05) : remplace la languette r04, les 4 bornes M5, les barrettes en L et les ecrous par : languette 16 mm,
6 bornes CMS REDCUBE M4 (3 par polarite en triangle), 6 vis M4x6 ISO 7380, 2 barrettes cintrees, 2 ecrous M8 plat en
bas ; a : macros ; b : pose ; c : interferences ; d : vues V5e."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_busdc_r05"; CO = V4 + r"\10_connecteurs\Colonnes"
CX = json.load(open(BASE + r"\Outils\connexions_r05.json")); XI = CX["XI"]; BD = CX["bus_dc"]; L = CX["liaison"]
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def asm():
    e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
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
CU = (0.85, 0.45, 0.2)
PARTS = {"Drive_Languette_Bus_DC_r05": (0.1, 0.45, 0.25), "REDCUBE_746600430_CMS": (0.75, 0.1, 0.1), "Ecrou_M8_Laiton_r05": (0.8, 0.65, 0.25),
         "Barrette_DC_Plus_r05": CU, "Barrette_DC_Moins_r05": CU, "Vis_BusDC_M4x6_ISO7380": (0.25, 0.25, 0.28)}
ANCIENS = ("Vis_M4x6_ISO7380", "Drive_Languette_Bus_DC", "REDCUBE_7466005", "Ecrou_M8_Laiton", "Barrette_DC_Plus", "Barrette_DC_Moins")
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    sel = sys.argv[2].split(",") if len(sys.argv) > 2 else list(PARTS)
    for n, col in PARTS.items():
        if n not in sel: continue
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC ouverture", n); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(col) + [0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        try: P(n, ok, [round(v * 1000, 1) for v in d.GetPartBox(True)])
        except Exception: P(n, ok)
        sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    top = asm()
    for c in list(top.GetComponents(True)):
        b = c.Name2.rsplit("-", 1)[0]
        a = list(c.Transform2.ArrayData)
        if b in PARTS or b in ANCIENS:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    E_UP = ((1, 0, 0), (0, 0, -1), (0, 1, 0)); I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    items = [(CO + r"\Drive_Languette_Bus_DC_r05.SLDPRT", M(*I, (0, 0, 0))), (CO + r"\Barrette_DC_Plus_r05.SLDPRT", M(*I, (0, 0, 0))),
             (CO + r"\Barrette_DC_Moins_r05.SLDPRT", M(*I, (0, 0, 0)))]
    EB = BD["barrette"]
    for k, v in BD["bornes"].items():
        items.append((CO + r"\REDCUBE_746600430_CMS.SLDPRT", M(*E_UP, (XI + v["dx"], L["y_pcb_haut"], v["z"]))))
        items.append((CO + r"\Vis_BusDC_M4x6_ISO7380.SLDPRT", M(*E_UP, (XI + v["dx"], EB["y0"] + EB["ep"], v["z"]))))
    G = BD["goujon_dc"]
    for dxs in (-16.5, 16.5):
        items.append((CO + r"\Ecrou_M8_Laiton_r05.SLDPRT", M(*I, (XI + dxs, G["y"], EB["z_plaque0"] + EB["ep"]))))
    for p_, a in items:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
        c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", p_); continue
        xf(c, top, a); P("pose", c.Name2, box(c))
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT PLACED")
if step == "c":
    top = asm()
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    res = idm.GetInterferences; P("interferences", len(res or []))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if any(k in s for k in ("Languette", "REDCUBE_746600430_CMS", "Barrette_DC", "Ecrou_M8", "SLPIRB", "Vis_BusDC")):
            P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:190]}")
    idm.Done(); P("RESULT OK")
if step == "d":
    top = asm()
    comps = {c.Name2: c for c in top.GetComponents(True)}
    def vis(names, show):
        top.ClearSelection2(True)
        for n in names:
            if n in comps: comps[n].Select4(True, NUL, False)
        if show: top.ShowComponent2()
        else: top.HideComponent2()
        top.ClearSelection2(True)
    def shot(name, view, hide):
        vis(hide, False); top.ShowNamedView2("", view); top.ViewZoomtofit2()
        e, w = ref(), ref(); P("img", name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w), e.value); vis(hide, True)
    H = ["Tableau_de_bord_ep3-1"]; T = [n for n in comps if n.startswith("Tole_Demi_Octo")]
    PILE = [n for n in comps if n.startswith(("carte_controle", "carte_pmp"))]
    FOND = [n for n in comps if n.startswith(("Fond_Arriere", "Vis_F_M2_5x6", "Insert_M2_5"))]
    shot("V5e_busdc_iso_arriere_sans_fond.png", 8, H + T + PILE + FOND)
    shot("V5e_busdc_gauche_sans_toles.png", 3, H + T + PILE)
    shot("V5e_busdc_dessus_sans_pile.png", 5, H + T + PILE)
    # gros plan sur les barrettes
    hide = H + T + PILE + FOND; vis(hide, False)
    for view in (7, 3):
        top.ShowNamedView2("", view); top.ClearSelection2(True)
        for n in comps:
            if n.startswith(("Barrette_DC", "Ecrou_M8_Laiton_r05", "Drive_Languette_Bus_DC_r05")): comps[n].Select4(True, NUL, False)
        top.ViewZoomToSelection(); top.ClearSelection2(True)
        e, w = ref(), ref(); nm = f"V5e_busdc_gros_plan_{'iso' if view == 7 else 'gauche'}.png"
        P("img", nm, top.Extension.SaveAs3(V4 + "\\" + nm, 0, 1, NUL, NUL, e, w), e.value)
    vis(hide, True)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); e, w = ref(), ref(); top.Save3(1, e, w); P("RESULT OK")
