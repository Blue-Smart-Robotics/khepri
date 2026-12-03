"""Captures de controle : embases de phase (dessous) et DC (arriere), zoom sur les composants."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
OUT = BASE + r"\_tmp"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
comps = {c.Name2: c for c in t.GetComponents(True)}
def vis(names, show):
    t.ClearSelection2(True)
    for n in names: comps[n].Select4(True, NUL, False)
    if names: (t.ShowComponent2() if show else t.HideComponent2())
    t.ClearSelection2(True)
def shot(name, view, hide, zoom):
    vis(hide, False); t.ShowNamedView2("", view); t.ClearSelection2(True)
    for n in comps:
        if n.startswith(zoom): comps[n].Select4(True, NUL, False)
    t.ViewZoomToSelection(); t.ClearSelection2(True)
    e, w = ref(), ref(); P("img", name, t.Extension.SaveAs3(OUT + "\\" + name, 0, 1, NUL, NUL, e, w)); vis(hide, True)
args = sys.argv[1:] or ["ph", "dc"]
FICHES = [n for n in comps if n.startswith("Fiche_")]
TOLES = [n for n in comps if n.startswith(("Tole_Demi_Octo", "Tableau_de_bord"))]
if "ph" in args:
    shot("R_phases_dessous.png", 6, TOLES + FICHES, ("SLPHIRMTPS",))
    shot("R_phases_dessous_avec_fiches.png", 6, TOLES, ("SLPHIRMTPS",))
if "dc" in args:
    shot("R_dc_arriere.png", 2, [], ("SLPIRB", "Fond_Arriere"))
    shot("R_dc_iso_arriere.png", 8, TOLES, ("SLPIRB",))
P("RESULT OK")
