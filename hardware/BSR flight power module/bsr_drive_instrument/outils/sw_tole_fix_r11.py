"""r11 : reprise des coupes de la tole du bas (dans une piece de tolerie la derniere fonction est l'etat deplie : le
script precedent avait renomme / selectionne l'etat deplie au lieu de l'esquisse)."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
NAT = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction")
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
e, w = ref(), ref(); sw.OpenDoc6(NAT + r"\Tole_Demi_Octo_Bas.SLDPRT", 1, 0, "", e, w); e = ref(); sw.ActivateDoc3("Tole_Demi_Octo_Bas.SLDPRT", False, 0, e); m = sw.ActiveDoc
def vol(): return round(m.Extension.CreateMassProperty.Volume * 1e9, 2)
fp = m.FeatureByName("Esquisse_Percages_Aile")
if fp is not None and fp.GetTypeName2 == "FlatPattern": fp.Name = "Etat_deplie"; P("etat deplie renomme")
o = m.FeatureByName("Esquisse8")
if o is not None: m.ClearSelection2(True); o.Select2(False, 0); P("Esquisse8 supprimee", m.EditDelete); m.ClearSelection2(True)
for old, new in (("Esquisse25", "Esquisse_Coin_45_joue_avant"), ("Esquisse26", "Esquisse_Coin_45_joue_arriere"), ("Esquisse27", "Esquisse_Percages_Aile")):
    f = m.FeatureByName(old)
    if f is not None: f.Name = new
def cut(sk_name, nom, d1, t0, off, flipoff, through):
    if m.FeatureByName(nom) is not None: P(nom, "deja la"); return
    v0 = vol()
    for flip in (False, True):
        m.ClearSelection2(True); m.FeatureByName(sk_name).Select2(False, 0)
        fe = m.FeatureManager.FeatureCut4(not through, False, flip, 1 if through else 0, 1 if through else 0, d1 / 1000, 0, False, False, False, False, 0, 0,
                                          False, False, False, False, False, True, True, True, True, False, t0, off / 1000, flipoff, False)
        if fe is not None:
            fe.Name = nom; P(nom, "flip", flip, "delta", round(vol() - v0, 2)); return
    P(nom, "ECHEC")
cut("Esquisse_Coin_45_joue_avant", "Coin_45_joue_avant", 1.05, 3, 61.9, True, False)
cut("Esquisse_Coin_45_joue_arriere", "Coin_45_joue_arriere", 1.05, 3, 210.95, True, False)
cut("Esquisse_Percages_Aile", "Percages_aile_embases", 0, 0, 0, False, True)
m.ForceRebuild3(False)
b = [round(x * 1000, 2) for x in m.GetPartBox(True)]; P("boite", b, "volume", vol())
f = m.FirstFeature; t = []
while f is not None: t.append(f.Name); f = f.GetNextFeature
P("fin de l'arbre", t[-10:])
e, w = ref(), ref(); P("save", m.Save3(1, e, w)); P("RESULT OK")
