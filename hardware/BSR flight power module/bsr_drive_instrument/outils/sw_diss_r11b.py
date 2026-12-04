"""r11b : l'encoche prolongee Usinage_4d du dissipateur n'enlevait que 42 mm3 (la paroi de la tole du bas restait dans
3 153 mm3 de dissipateur). Lit les esquisses, remplace 4d par Usinage_4e : rectangle de l'encoche 4a, bord x pousse a
x_ass 1,53 (paroi -0,57 -> 0,43, conge de pli -> 1,03, + 0,5 de jeu), coupe vers les ailettes (sens choisi d'apres le
volume enleve)."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
NAT = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction")
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(NAT + r"\Dissipateur_Instrument.SLDPRT", 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Dissipateur_Instrument.SLDPRT", False, 0, e); m = sw.ActiveDoc
def vol(): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
def lignes(nom):
    f = m.FeatureByName(nom)
    if f is None: P(nom, "absente"); return []
    sk = f.GetSpecificFeature2; out = []
    for s in (sk.GetSketchSegments or []):
        try:
            a, b = s.GetStartPoint2, s.GetEndPoint2
            out.append(((round(a.X * 1000, 2), round(a.Y * 1000, 2)), (round(b.X * 1000, 2), round(b.Y * 1000, 2))))
        except Exception: pass
    P(nom, out); return out
L4a = lignes("Esquisse_Encoche_Phases"); lignes("Esquisse_Encoche_Prolongee")
f4d = m.FeatureByName("Usinage_4d_encoche_prolongee")
v0 = vol(); P("volume", v0)
if f4d is not None:
    m.ClearSelection2(True); f4d.Select2(False, 0); P("4d supprimee", m.EditSuppress2); m.ClearSelection2(True); P("volume sans 4d", vol())
if m.FeatureByName("Usinage_4e_encoche_paroi_tole") is None and L4a:
    xs = sorted({p[0] for l in L4a for p in l}); ys = sorted({p[1] for l in L4a for p in l})
    P("encoche 4a x", xs, "y", ys)
    # bord de l'encoche cote paroi = x esquisse le plus grand en valeur (dx1 = -17,9) ; x_ass = x_loc + 17,33
    xe = max(xs, key=lambda v: v)           # -17.9 attendu
    x0, x1 = xe - 0.2, 1.53 - 17.33
    y0, y1 = ys[0], ys[-1]
    v1 = vol()
    for flip in (False, True):
        m.ClearSelection2(True); m.FeatureByName("Plan_dessous_semelle").Select2(False, 0)
        sm = m.SketchManager; sm.InsertSketch(True); sm.AddToDB = True
        sm.CreateCornerRectangle(x0 / 1000, y0 / 1000, 0, x1 / 1000, y1 / 1000, 0); sm.AddToDB = False; sm.InsertSketch(True)
        f = m.FirstFeature; sk = None
        while f is not None:
            if f.GetTypeName2 == "ProfileFeature": sk = f
            f = f.GetNextFeature
        sk.Name = f"Esquisse_Encoche_Paroi_{int(flip)}"; m.ClearSelection2(True); sk.Select2(False, 0)
        fe = m.FeatureManager.FeatureCut4(True, False, flip, 0, 0, 0.035, 0, False, False, False, False, 0, 0,
                                          False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        d = round(vol() - v1, 1) if fe is not None else None
        P("flip", flip, "coupe", fe is not None, "delta", d)
        if fe is not None and d is not None and d < -1000:
            fe.Name = "Usinage_4e_encoche_paroi_tole"; sk.Name = "Esquisse_Encoche_Paroi_Tole"; break
        if fe is not None: m.ClearSelection2(True); fe.Select2(False, 0); m.EditDelete; m.ClearSelection2(True)
        m.ClearSelection2(True); sk.Select2(False, 0); m.EditDelete; m.ClearSelection2(True)
m.ForceRebuild3(False); P("volume final", vol(), "boite", [round(x * 1000, 2) for x in m.GetPartBox(True)])
e, w = ref(), ref(); P("save", m.Save3(1, e, w)); P("RESULT OK")
