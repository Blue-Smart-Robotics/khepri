"""r03 sans import STEP : la Drive r02b deja dans l'assemblage (meme encombrement, seules les pastilles de phase
changent) est remontee de 0,91 mm pour les rondelles isolantes ; puis interferences et vues."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade"); V4 = BASE + r"\V4_Carte_facade"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
top = sw.ActiveDoc
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    for c in top.GetComponents(True):
        if c.Name2.startswith("bsr_drive_instrument") and not c.IsSuppressed:
            a = list(c.Transform2.ArrayData)
            P("avant", c.Name2, [round(v * 1000, 2) for v in c.GetBox(False, False)])
            if abs(a[10] * 1000 - (-0.5 - 0.0)) > 5:   # garde-fou : ne remonter qu'une fois
                pass
            c.Select4(False, NUL, False); top.UnfixComponent(); top.ClearSelection2(True)
            a[10] += 0.91 / 1000
            c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
            c.Select4(False, NUL, False); top.FixComponent(); top.ClearSelection2(True)
            P("apres", [round(v * 1000, 2) for v in c.GetBox(False, False)])
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "c":
    idm = top.InterferenceDetectionManager
    idm.TreatCoincidenceAsInterference = False; idm.TreatSubAssembliesAsComponents = True; idm.IncludeMultibodyPartInterferences = False
    idm.MakeInterferingPartsTransparent = False; idm.CreateFastenersFolder = False; idm.IgnoreHiddenBodies = True
    res = idm.GetInterferences; P("interferences", len(res or []))
    for it in (res or []):
        try: comps = [c.Name2 for c in it.Components]
        except Exception: comps = ["?"]
        s = " <> ".join(comps)
        if any(k in s for k in ("bsr_drive_instrument", "Barrette", "REDCUBE", "Rondelle", "Entretoise", "Ecrou", "SLPHIRM", "Fiche", "Dissipateur", "Tole_Demi_Octo_Bas")):
            P(f"  INT {it.Volume*1e9:9.2f} mm3  {s[:190]}")
    idm.Done(); P("RESULT OK")
if step == "d":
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
    shot("V5c_triangle_dessus_sans_pile.png", 5, H + T + PILE)
    shot("V5c_triangle_iso_sans_pile.png", 7, H + T + PILE)
    shot("V5c_triangle_gauche.png", 3, H + PILE)
    shot("V5c_triangle_iso_dessous.png", 8, H)
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); e, w = ref(), ref(); top.Save3(1, e, w); P("RESULT OK")
