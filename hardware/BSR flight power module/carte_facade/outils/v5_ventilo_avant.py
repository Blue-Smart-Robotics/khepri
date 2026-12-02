"""V5 : ventilateur juste derriere la facade (z -15 -> -40), dissipateur + Drive + pile + phases reculés de 33 mm,
toles de 243 mm, cadre de ventilateur visse, fond arriere avec DC, Deutsch et prises de pression.
a : retire et regenere ; b : pose ; c : interferences ; d : images + depliés."""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; MAC = BASE + r"\Outils\macros_v5"
CN = V4 + r"\10_connecteurs"; SL = CN + r"\SurLok_simplifies"
TOP = NAT + r"\SmartKnob_KHEPRI_175_TDB.SLDASM"
CX = json.load(open(BASE + r"\Outils\connexions.json")); XI = CX["XI"]; DZ = CX["DZ"]
L_T, Z_T0 = 243.0, 8.9; Z_E = Z_T0 - L_T
Z_VIS, Z_VIS_CV, Z_VIS_AR_OLD = 6.25, -11.0, -207.45; Z_VIS_AR = Z_E + (Z_T0 - Z_VIS)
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
def tr(c): return list(c.Transform2.ArrayData)
def moved(c, dz): a = tr(c); a[11] += dz / 1000; return a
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
NEW = ["Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Fond_Arriere_Octo", "Dissipateur_Instrument", "Cadre_Ventilateur", "Raccord_Pression_M5"]
REAR = [n for n, *_ in CX["dc_ar"]] + [n for n, *_ in CX["dtm_ar"]]
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    top = topdoc(); save(top)
    for c in top.GetComponents(True):
        if base(c) in NEW + REAR:
            n = c.Name2; c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    save(top); P("close", sw.CloseAllDocuments(True))
    os.makedirs(NAT + r"\logs", exist_ok=True); os.makedirs(NAT + r"\step", exist_ok=True)
    liste = sys.argv[2].split(",") if len(sys.argv) > 2 else ["Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas", "Fond_Arriere_Octo", "Cadre_Ventilateur", "Raccord_Pression_M5", "Dissipateur_Instrument"]
    for n in liste:
        err = ref(); t = time.time(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        try:
            log = open(NAT + r"\logs\\" + n + ".log", encoding="latin-1").read().splitlines()
            P("macro", n, ok, round(time.time() - t, 1), [l for l in log if "FAIL" in l or "bad=1" in l or "bad=2" in l][:8], [l for l in log if l.startswith("final")])
        except Exception as ex: P("macro", n, ok, "pas de log", ex)
    P("close", sw.CloseAllDocuments(True)); P("RESULT OK")
if step == "b":
    parts = [NAT + "\\" + n + ".SLDPRT" for n in NEW] + [SL + "\\" + n + ".SLDPRT" for n, *_ in CX["dc_ar"]] + [CN + "\\" + n + "\\" + n + ".SLDPRT" for n, *_ in CX["dtm_ar"]]
    for p_ in parts:
        sw.DocumentVisible(False, 1); e, w = ref(), ref(); sw.OpenDoc6(p_, 1, 1, "", e, w); sw.DocumentVisible(True, 1)
    top = topdoc()
    comps = list(top.GetComponents(True))
    # 1) deplacements
    nmv = 0
    for c in comps:
        b, oz = base(c), tr(c)[11] * 1000
        dz = None
        if b in ("bsr_drive", "carte_controle", "carte_pmp", "Colonne_Phase_Cu") or b.startswith("SLPHIRMTPS"): dz = DZ
        elif b == "Vis_F_M2_5x6" and -200 < oz < -40: dz = DZ                       # vis du dissipateur
        elif b in ("Vis_F_M2_5x6", "Insert_M2_5_L4") and oz < -200: dz = Z_VIS_AR - Z_VIS_AR_OLD   # vis du fond
        elif b == "Ventilateur_8025_NMB_3110KL": dz = -40.0 - oz
        if dz is not None:
            xf(c, top, moved(c, dz)); nmv += 1
    P("deplaces", nmv)
    # 2) vis + inserts du cadre : copies des vis avant
    nadd = 0
    for c in comps:
        b, oz = base(c), tr(c)[11] * 1000
        if b in ("Vis_F_M2_5x6", "Insert_M2_5_L4") and oz > 0:
            a = moved(c, Z_VIS_CV - Z_VIS)
            n = top.AddComponent5(c.GetPathName, 0, "", False, "", 0, 0, 0)
            if n is None: P("ECHEC copie", c.Name2); continue
            xf(n, top, a); nadd += 1
    P("vis cadre", nadd)
    # 3) nouvelles pieces
    items = [(NAT + r"\Tole_Demi_Octo_Haut.SLDPRT", M((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))),
             (NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", M((-1, 0, 0), (0, -1, 0), (0, 0, 1), (2 * XI, 0, 0))),
             (NAT + r"\Fond_Arriere_Octo.SLDPRT", M((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))),
             (NAT + r"\Cadre_Ventilateur.SLDPRT", M((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))),
             (NAT + r"\Dissipateur_Instrument.SLDPRT", M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI, -1.5, 1.5 + DZ)))]
    for n, dx, dy in CX["dc_ar"]:
        items.append((SL + "\\" + n + ".SLDPRT", M((1, 0, 0), (0, -1, 0), (0, 0, -1), (XI + dx, dy, Z_E))))
    for n, dx, dy, kind in CX["dtm_ar"]:
        e = ((0, 1, 0), (-1, 0, 0), (0, 0, 1)) if kind == "long" else ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        items.append((CN + "\\" + n + "\\" + n + ".SLDPRT", M(*e, (XI + dx, dy, Z_E - 3.43))))
    for n, dx, dy in CX["pression_ar"]:
        items.append((NAT + r"\Raccord_Pression_M5.SLDPRT", M((1, 0, 0), (0, 1, 0), (0, 0, 1), (XI + dx, dy, Z_E))))
    for p_, a in items:
        c = top.AddComponent5(p_, 0, "", False, "", 0, 0, 0)
        if c is None: P("ECHEC", p_); continue
        xf(c, top, a)
    top.EditRebuild3; save(top)
    for c in top.GetComponents(True):
        if base(c) in NEW + REAR + ["Ventilateur_8025_NMB_3110KL", "bsr_drive", "carte_controle", "SLPHIRMTPSR2"]:
            P("TOP", c.Name2, box(c))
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
        P(f"  INT {it.Volume*1e9:9.2f} mm3  {' <> '.join(comps)[:160]}")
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
    shot("V5_arriere.png", 2, H)                        # vue de derriere
    shot("V5_iso.png", 7, H)
    shot("V5_iso_arriere.png", 8, H)
    shot("V5_gauche_sans_toles.png", 3, H + T)
    shot("V5_iso_sans_toles.png", 7, H + T)
    shot("V5_iso_sans_toles_sans_pile.png", 7, H + T + PILE)
    shot("V5_dessous.png", 6, H)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); save(top)
    for NOM in ("Tole_Demi_Octo_Haut", "Tole_Demi_Octo_Bas"):
        e, w = ref(), ref(); d = sw.OpenDoc6(NAT + "\\" + NOM + ".SLDPRT", 1, 1, "", e, w)
        e = ref(); sw.ActivateDoc3(d.GetTitle + ".SLDPRT", False, 0, e); d = sw.ActiveDoc
        dxf = V4 + "\\08_toles\\" + NOM + "_developpe.dxf"
        d._FlagAsMethod("ExportToDWG2")
        ok = d.ExportToDWG2(dxf, d.GetPathName, 1, True, NUL, False, False, 1 | 4 | 8, NUL)
        P("dxf", NOM, ok, os.path.getsize(dxf) if os.path.exists(dxf) else 0)
        e1, w1 = ref(), ref(); P("step", d.Extension.SaveAs3(V4 + "\\08_toles\\" + NOM + ".step", 0, 1, NUL, NUL, e1, w1), e1.value)
        sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
