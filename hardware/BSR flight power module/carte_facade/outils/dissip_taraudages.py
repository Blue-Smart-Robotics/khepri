"""Dissipateur : percages des 10 bossages de la Drive en vrai taraudage M3 - zone filetee D3 sur 6 mm
(Usinage_3e, profondeur 8,5 -> 6) + avant-trou D2,5 jusqu'a 8,5 mm (Usinage_3h). Piece ouverte dans sa propre fenetre."""
import win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
PRT = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction\Dissipateur_Instrument.SLDPRT"
e, w = ref(), ref(); m = sw.OpenDoc6(PRT, 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Dissipateur_Instrument.SLDPRT", False, 0, e); m = sw.ActiveDoc
def vol():
    mp = m.Extension.CreateMassProperty; return round(mp.Volume * 1e9, 2)
P("volume avant", vol())
if m.FeatureByName("Usinage_3h_avant_trous_M3_D2_5") is not None:
    P("deja fait"); raise SystemExit
f = m.FeatureByName("Usinage_3e_percages_bossages")
d = f.GetDefinition; d.AccessSelections(m, NUL); d.SetDepth(True, 0.006); P("profondeur 6", f.ModifyDefinition(d, m, NUL))
f.Name = "Usinage_3e_taraudages_M3_prof6"
# plan de dessus = 2e plan de reference
planes = []; ft = m.FirstFeature
while ft is not None:
    if ft.GetTypeName2 == "RefPlane": planes.append(ft)
    ft = ft.GetNextFeature
top = planes[1]; P("plan", top.Name)
CENT = [(-58, 20.8), (-58, -2.8), (63, -2.8), (63, 20.8), (-15.5, 20.8), (-15.5, -2.8), (23, -2.8), (23, 20.8), (67.5, -21.2), (-68, -21.2)]
m.ClearSelection2(True); top.Select2(False, 0)
sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True
for xr, yr in CENT:
    x, z = -yr + 1.33, 100.0 + xr
    sm.CreateCircleByRadius(x / 1000, -z / 1000, 0, 0.00125)
sm.AddToDB = False; sm.InsertSketch(True)
sk = m.FeatureByPositionReverse(0); sk.Name = "Esquisse_Avant_trous_M3"
m.ClearSelection2(True); sk.Select2(False, 0)
fm = m.FeatureManager
fe = fm.FeatureCut4(True, False, True, 0, 0, 0.0085, 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
if fe is None:
    fe = fm.FeatureCut4(True, False, False, 0, 0, 0.0085, 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False); P("sens inverse")
P("coupe", fe is not None)
if fe is not None: fe.Name = "Usinage_3h_avant_trous_M3_D2_5"
m.ForceRebuild3(False); P("volume apres", vol(), "(attendu : +54 mm3 par rapport a avant)")
e1, w1 = ref(), ref(); P("save", m.Save3(1, e1, w1), e1.value)
sw.CloseDoc(m.GetTitle)
e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc; t.ForceRebuild3(False)
e, w = ref(), ref(); P("save asm", t.Save3(1, e, w), e.value); P("RESULT OK")
