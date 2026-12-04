"""Vues r12 des capteurs de pression : dessus et iso, PMP et capot caches, zoom sur cloches + HSC."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; TOP = V4 + r"\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
cs = {c.Name2: c for c in top.GetComponents(True)}
cache = [n for n in cs if n.startswith(("Tableau_de_bord", "Tole_Demi_Octo_Haut", "Capot", "Plaque_Fond", "Carte_facade", "Vis_F_M2", "Insert_M2", "Cadre_Ventilateur", "Ventilateur", "Ensemble_", "MountBase", "Moteur_BLDC", "Module_AMOLED", "Visserie_Fixation", "carte_pmp"))]
def vis(show):
    top.ClearSelection2(True)
    for n in cache:
        if not cs[n].IsSuppressed: cs[n].Select4(True, NUL, False)
    (top.ShowComponent2() if show else top.HideComponent2()); top.ClearSelection2(True)
vis(False)
cible = [n for n in cs if n.startswith(("Cloche_MS5611",))]
hsc = [n for n in cs if "Honeywell_HSC" in n]
P("hsc", hsc)
for nom, v in (("V5l_capteurs_pression_dessus.png", 5), ("V5l_capteurs_pression_zoom_iso.png", 7)):
    top.ShowNamedView2("", v); top.ClearSelection2(True)
    for n in cible + hsc: cs[n].Select4(True, NUL, False)
    top.ViewZoomToSelection(); top.ClearSelection2(True)
    e, w = ref(), ref(); P(nom, top.Extension.SaveAs3(V4 + "\\" + nom, 0, 1, NUL, NUL, e, w))
vis(True); top.ShowNamedView2("", 7); top.ViewZoomtofit2()
e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
