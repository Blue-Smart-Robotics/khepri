"""Visserie (r05) : vis des barrettes de phase (6 x M4x6 ISO 7380) et de la BSR Drive (10 x M3x8 ISO 7380 sur les
rondelles isolantes), percages des bossages du dissipateur approfondis a 8,5 mm (taraudage M3 sur 6 mm).
Les 6 vis M4x6 des barrettes DC sont posees par v5_busdc_r05.py.
a : macros ; b : pose ; p : profondeur des percages du dissipateur ; c : interferences ; d : vues."""
import os, sys, json, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; MAC = BASE + r"\Outils\macros_visserie"; CO = V4 + r"\10_connecteurs\Colonnes"
CX = json.load(open(BASE + r"\Outils\connexions_r05.json")); XI = CX["XI"]; L = CX["liaison"]
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def M(e1, e2, e3, o): return list(e1) + list(e2) + list(e3) + [o[0] / 1000, o[1] / 1000, o[2] / 1000, 1.0, 0, 0, 0]
def asm():
    e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
PARTS = {"Vis_Phase_M4x6_ISO7380": (0.25, 0.25, 0.28), "Vis_Drive_M3x8_ISO7380": (0.55, 0.55, 0.6)}
E_UP = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    for n, col in PARTS.items():
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ouverture ratee", n, ok); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(col) + [0.6, 0.8, 0.7, 0.5, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1); P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)]); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    top = asm()
    for c in list(top.GetComponents(True)):
        if c.Name2.rsplit("-", 1)[0] in PARTS:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    y_bar = L["y_pcb_haut"] + L["h_borne"] + L["ep_barrette"]          # dessus des barrettes de phase : 6,4
    items = [(CO + r"\Vis_Phase_M4x6_ISO7380.SLDPRT", M(*E_UP, (XI + b["dx_borne"], y_bar, b["z_borne"]))) for b in CX["barrettes"]]
    items += [(CO + r"\Vis_Drive_M3x8_ISO7380.SLDPRT", M(*E_UP, (XI + dx, L["y_pcb_haut"], z))) for h, (dx, z) in sorted(CX["trous_drive"].items())]
    for p_, a in items:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
        top = asm(); c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", p_); continue
        xf(c, top, a); P("pose", c.Name2, box(c))
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT PLACED")
if step == "p":
    top = asm()
    comp = [c for c in top.GetComponents(True) if c.Name2.startswith("Dissipateur_Instrument")][0]
    m = comp.GetModelDoc2
    f = m.FeatureByName("Usinage_3e_percages_bossages")
    d = f.GetDefinition
    P("avant", round(d.GetDepth(True) * 1000, 2))
    d.AccessSelections(m, NUL); d.SetDepth(True, 0.0085)
    P("modif", f.ModifyDefinition(d, m, NUL))
    m.EditRebuild3; e, w = ref(), ref(); P("save piece", m.Save3(1, e, w), e.value)
    d2 = m.FeatureByName("Usinage_3e_percages_bossages").GetDefinition; P("apres", round(d2.GetDepth(True) * 1000, 2))
    top = asm(); top.EditRebuild3; e, w = ref(), ref(); P("save asm", top.Save3(1, e, w)); P("RESULT OK")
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
        if any(k in s for k in ("Vis_Phase", "Vis_Drive", "Vis_BusDC", "Rondelle_Isolante", "Dissipateur_Instrument")):
            P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:200]}")
    idm.Done(); P("RESULT OK")
if step == "d":
    top = asm(); comps = {c.Name2: c for c in top.GetComponents(True)}
    def vis(names, show):
        top.ClearSelection2(True)
        for n in names:
            if n in comps: comps[n].Select4(True, NUL, False)
        (top.ShowComponent2() if show else top.HideComponent2()); top.ClearSelection2(True)
    H = ["Tableau_de_bord_ep3-1"]; T = [n for n in comps if n.startswith("Tole_Demi_Octo")]
    PILE = [n for n in comps if n.startswith(("carte_controle", "carte_pmp"))]
    FOND = [n for n in comps if n.startswith(("Fond_Arriere", "Vis_F_M2_5x6", "Insert_M2_5"))]
    hide = H + T + PILE + FOND; vis(hide, False)
    for nm, view, pref in (("V5f_visserie_iso.png", 7, None), ("V5f_visserie_dessus.png", 5, None),
                           ("V5f_visserie_phases_gros_plan.png", 7, ("Vis_Phase", "Barrette_Phase")),
                           ("V5f_visserie_drive_gros_plan.png", 3, ("Vis_Drive", "Rondelle_Isolante"))):
        top.ShowNamedView2("", view); top.ViewZoomtofit2()
        if pref:
            top.ClearSelection2(True)
            for n in comps:
                if n.startswith(pref): comps[n].Select4(True, NUL, False)
            top.ViewZoomToSelection(); top.ClearSelection2(True)
        e, w = ref(), ref(); P("img", nm, top.Extension.SaveAs3(V4 + "\\" + nm, 0, 1, NUL, NUL, e, w), e.value)
    vis(hide, True); top.ShowNamedView2("", 7); top.ViewZoomtofit2(); e, w = ref(), ref(); top.Save3(1, e, w); P("RESULT OK")
