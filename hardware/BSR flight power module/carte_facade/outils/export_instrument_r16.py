"""Export de l'instrument (pile r16) pour la maquette : tableau de bord en carbone, façade noire (capot, bague du bouton,
inverseurs, vis du tableau), puis STEP AP214 avec couleurs, essai GLB (garde la texture) et vues PNG.
c : apparences (niveau assemblage, enregistré) ; s : STEP ; g : GLB ; v : vues ; x : chercher les apparences carbone"""
import os, sys, math, time, glob, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
OUT = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\export_site\r16")
os.makedirs(OUT, exist_ok=True)
NOM = "instrument_KHEPRI_r16"
e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
P("config", t.ConfigurationManager.ActiveConfiguration.Name)
NOIR = [0.03, 0.03, 0.03, 0.5, 0.8, 0.35, 0.3, 0.0, 0.0]          # noir satiné
CARBONE = [0.13, 0.13, 0.14, 0.5, 0.8, 0.8, 0.7, 0.0, 0.0]        # couleur de repli du carbone (STEP)
FACADE = ("Capot_Facade_Octo-1", "Ensemble_Bague_TDB-1", "Visserie_Fixation_Tableau-1")
TDB = "Tableau_de_bord_ep3-1"
def carbones():
    racines = [os.path.dirname(sw.GetExecutablePath), r"C:\Program Files\SOLIDWORKS Corp", r"C:\Program Files\Dassault Systemes",
               r"C:\ProgramData\SOLIDWORKS"]
    r = []
    for ra in racines:
        for dp, dn, fn in os.walk(ra):
            r += [os.path.join(dp, f) for f in fn if f.lower().endswith(".p2m") and "carbon" in (dp + f).lower()]
    return sorted(set(r))
step = sys.argv[1] if len(sys.argv) > 1 else "x"
if step == "x":
    for p in carbones(): P("P2M", p)
    P("RESULT OK")
if step == "c":
    cs = {c.Name2: c for c in t.GetComponents(False) if not c.IsSuppressed}
    cibles = [n for n in cs if n in FACADE or n.endswith("/CK_7101_K12_encombrement_1.step-1") or
              n.endswith("/CK_7101_K12_encombrement_1.step-4") or n.endswith("/CK_7101_K12_encombrement_1.step-5")]
    for n in cibles: P("noir", n, cs[n].SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, NOIR), 2, None))
    c = cs[TDB]; P("carbone (couleur)", c.SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, CARBONE), 2, None))
    p2m = [p for p in carbones() if "weave" in p.lower() or "fiber" in p.lower() or "fibre" in p.lower()]
    P("p2m", p2m[:6])
    if p2m:
        choix = ([p for p in p2m if "epoxy" in p.lower() or "eproxy" in p.lower()] or p2m)[0]
        rm = t.Extension.CreateRenderMaterial(choix)
        if rm is not None:
            try: rm.MappingType = 0
            except Exception: pass
            for attr, v in (("Width", 0.012), ("Height", 0.012), ("FixedAspectRatio", True)):
                try: setattr(rm, attr, v)
                except Exception: pass
            P("ajout entite", rm.AddEntity(c))
            i1, i2 = ref(), ref()
            P("texture carbone", choix, t.Extension.AddDisplayStateSpecificRenderMaterial(rm, 2, None, i1, i2))
    t.GraphicsRedraw2(); t.EditRebuild3
    e, w = ref(), ref(); P("save", t.Save3(1, e, w), e.value); P("RESULT OK")
if step == "s":
    sw.SetUserPreferenceIntegerValue(75, 214); sw.SetUserPreferenceToggle(787, True); sw.SetUserPreferenceToggle(397, True)
    tt = time.time(); f = OUT + "\\" + NOM + ".step"
    e, w = ref(), ref(); ok = t.Extension.SaveAs3(f, 0, 3, NUL, NUL, e, w)
    P("step", ok, e.value, w.value, round(time.time() - tt, 1), os.path.getsize(f) if os.path.exists(f) else None); P("RESULT OK")
if step == "g":
    for ext in (".glb", ".gltf", ".3mf"):
        f = OUT + "\\" + NOM + ext; tt = time.time()
        e, w = ref(), ref(); ok = t.Extension.SaveAs3(f, 0, 3, NUL, NUL, e, w)
        P(ext, ok, e.value, round(time.time() - tt, 1), os.path.getsize(f) if os.path.exists(f) else None)
        if ok and os.path.exists(f): break
    P("RESULT OK")
if step == "v":
    old = (sw.GetUserPreferenceIntegerValue(6), sw.GetUserPreferenceIntegerValue(9), sw.GetUserPreferenceToggle(28))
    sw.SetUserPreferenceIntegerValue(6, 1); sw.SetUserPreferenceIntegerValue(9, 200); sw.SetUserPreferenceToggle(28, True)
    def shot(nom, view, roty=0.0, k=0.85):
        t.ShowNamedView2("", view)
        if roty: t.ActiveView.RotateAboutCenter(0.0, roty)
        t.ViewZoomtofit2(); mv = t.ActiveView; mv.Scale2 = mv.Scale2 * k; t.GraphicsRedraw2()
        e, w = ref(), ref(); P("img", nom, t.Extension.SaveAs3(OUT + "\\" + nom, 0, 3, NUL, NUL, e, w), e.value)
    shot(NOM + "_iso_avant.png", 7)
    shot(NOM + "_face.png", 1)
    shot(NOM + "_iso_arriere.png", 7, math.pi)
    shot(NOM + "_cote_droit.png", 4)
    sw.SetUserPreferenceIntegerValue(6, old[0]); sw.SetUserPreferenceIntegerValue(9, old[1]); sw.SetUserPreferenceToggle(28, old[2])
    t.ShowNamedView2("", 7); t.ViewZoomtofit2(); P("RESULT OK")
if step == "r":     # remplace une apparence carbone posée par erreur (aramide) par le carbone époxy
    bon = [p for p in carbones() if "eproxy" in p.lower() or "epoxy" in p.lower()][0]
    mats = t.Extension.GetRenderMaterials2(1, None) or []
    P("apparences", len(mats))
    for rm in mats:
        f = rm.FileName; P(" ", f, rm.GetEntitiesCount if hasattr(rm, "GetEntitiesCount") else "")
        if "aramid" in f.lower():
            try:
                rm.FileName = bon; P("   remplacée par", rm.FileName)
            except Exception as ex: P("   echec FileName", ex)
            try: P("   maj", t.Extension.UpdateRenderMaterialsInSceneGraph(False))
            except Exception as ex: P("   maj ?", ex)
    t.GraphicsRedraw2(); e, w = ref(), ref(); P("save", t.Save3(1, e, w), e.value); P("RESULT OK")
if step == "r2":    # retire toute apparence carbone, repose le carbone époxy ; écrans en verre noir
    bon = [p for p in carbones() if "eproxy" in p.lower() or "epoxy" in p.lower()][0]
    cs = {c.Name2: c for c in t.GetComponents(False) if not c.IsSuppressed}
    for rm in (t.Extension.GetRenderMaterials2(1, None) or []):
        if "carbon" in rm.FileName.lower():
            try: P("retire entites", rm.FileName, rm.RemoveAllEntities())
            except Exception as ex: P("echec retrait", ex)
    try: P("maj", t.Extension.UpdateRenderMaterialsInSceneGraph(False))
    except Exception: pass
    rm = t.Extension.CreateRenderMaterial(bon); P("nouvelle", rm.FileName)
    for attr, v in (("Width", 0.012), ("Height", 0.012), ("FixedAspectRatio", True)):
        try: setattr(rm, attr, v)
        except Exception: pass
    P("ajout", rm.AddEntity(cs[TDB])); i1, i2 = ref(), ref()
    P("pose", t.Extension.AddDisplayStateSpecificRenderMaterial(rm, 2, None, i1, i2))
    VERRE = [0.02, 0.02, 0.025, 0.5, 0.8, 1.0, 0.9, 0.0, 0.0]
    for n in cs:
        if n.endswith("/Dalle_AMOLED_175-1") or n.endswith("/MS-DO0164FMST02-1"):
            P("verre noir", n, cs[n].SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, VERRE), 2, None))
    for rm in (t.Extension.GetRenderMaterials2(1, None) or []): P("  reste", rm.FileName)
    t.GraphicsRedraw2(); e, w = ref(), ref(); P("save", t.Save3(1, e, w), e.value); P("RESULT OK")
if step == "r3":    # pièces du bouton vues par la tranche (entretoise et support de l'écran rond, rotor) en noir
    cs = {c.Name2: c for c in t.GetComponents(False) if not c.IsSuppressed}
    for n in cs:
        if n.split("/")[-1].rsplit("-", 1)[0] in ("Entretoise_Ecran_175", "Support_Ecran_175", "RotorSpacer_TDB", "Bague_Rotative_175_TDB", "Vis_M2_92095A451"):
            P("noir", n, cs[n].SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, NOIR), 2, None))
    t.GraphicsRedraw2(); e, w = ref(), ref(); P("save", t.Save3(1, e, w), e.value); P("RESULT OK")
if step == "p":     # mêmes apparences posées dans les pièces (faces), pour que le STEP les emporte
    noires = ("Capot_Facade_Octo", "Bague_Rotative_175_TDB", "RotorSpacer_TDB", "Support_Ecran_175", "Entretoise_Ecran_175",
              "Vis_M2_92095A451", "Vis_M4x6_ISO7380", "CK_7101_K12_encombrement_1.step",
              "CK_7211_K12_encombrement.step", "CK_7101_K12_encombrement.step",
              "CK_7211_K12_encombrement_1.step")
    verres = ("Dalle_AMOLED_175", "MS-DO0164FMST02")
    VERRE = [0.02, 0.02, 0.025, 0.5, 0.8, 1.0, 0.9, 0.0, 0.0]
    chemins = {}
    for c in t.GetComponents(False):
        if c.IsSuppressed: continue
        p = c.GetPathName; b = os.path.basename(p).rsplit(".", 1)[0]
        if p.lower().endswith(".sldprt") and (b in noires or b in verres or b == "Tableau_de_bord_ep3" or b.startswith("CK_7")): chemins[b] = p
    if len(sys.argv) > 2: chemins = {k: v for k, v in chemins.items() if any(k.startswith(a) for a in sys.argv[2:])}   # seulement les pièces nommées
    P("pieces", list(chemins))
    bon = [q for q in carbones() if "eproxy" in q.lower() or "epoxy" in q.lower()][0]
    for b, p in chemins.items():
        e, w = ref(), ref(); d = sw.OpenDoc6(p, 1, 1, "", e, w)
        if d is None: P("ECHEC ouverture", p); continue
        e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); d = sw.ActiveDoc
        v = VERRE if b in verres else (CARBONE if b == "Tableau_de_bord_ep3" else NOIR)
        va = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, v); nf = 0
        d.MaterialPropertyValues = va
        for bo in (d.GetBodies2(-1, False) or []):
            try: bo.MaterialPropertyValues2 = va
            except Exception: pass
            for f in (bo.GetFaces() or []):
                f.MaterialPropertyValues = va; nf += 1
        if b == "Tableau_de_bord_ep3":
            rm = d.Extension.CreateRenderMaterial(bon)
            for attr, val in (("Width", 0.012), ("Height", 0.012), ("FixedAspectRatio", True)):
                try: setattr(rm, attr, val)
                except Exception: pass
            for bo in d.GetBodies2(-1, False): rm.AddEntity(bo)
            i1, i2 = ref(), ref(); P("  texture", d.Extension.AddDisplayStateSpecificRenderMaterial(rm, 2, None, i1, i2))
        e1, w1 = ref(), ref(); P(b, "faces", nf, "save", d.Save3(1, e1, w1), e1.value)
        sw.CloseDoc(d.GetTitle)
    e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
    t.EditRebuild3; e, w = ref(), ref(); P("save asm", t.Save3(1, e, w)); P("RESULT OK")
if step == "a":     # réaffiche les pièces cachées (le cache rond du bouton, Bague_Rotative_175_TDB, l'était)
    for c in t.GetComponents(False):
        if c.IsSuppressed: continue
        if c.Visible == 0:
            t.ClearSelection2(True); c.Select4(False, NUL, False); t.ShowComponent2(); t.ClearSelection2(True); P("affiche", c.Name2, c.Visible)
    P("encore caches", [c.Name2 for c in t.GetComponents(False) if not c.IsSuppressed and c.Visible == 0])
    t.EditRebuild3; e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
if step == "droites":   # même export avec les fiches droites (configuration « Fiches droites »), suffixe _droites
    P("config", t.ShowConfiguration2("Fiches droites"), t.ConfigurationManager.ActiveConfiguration.Name)
    for c in t.GetComponents(False):
        if not c.IsSuppressed and c.Visible == 0:
            t.ClearSelection2(True); c.Select4(False, NUL, False); t.ShowComponent2(); t.ClearSelection2(True); P("affiche", c.Name2)
    t.EditRebuild3
    sw.SetUserPreferenceIntegerValue(75, 214); sw.SetUserPreferenceToggle(787, True); sw.SetUserPreferenceToggle(397, True)
    N = NOM + "_droites"
    for ext in (".step", ".glb"):
        tt = time.time(); e, w = ref(), ref(); ok = t.Extension.SaveAs3(OUT + "\\" + N + ext, 0, 3, NUL, NUL, e, w)
        P(ext, ok, e.value, round(time.time() - tt, 1), os.path.getsize(OUT + "\\" + N + ext) if ok else None)
    old = (sw.GetUserPreferenceIntegerValue(6), sw.GetUserPreferenceIntegerValue(9), sw.GetUserPreferenceToggle(28))
    sw.SetUserPreferenceIntegerValue(6, 1); sw.SetUserPreferenceIntegerValue(9, 200); sw.SetUserPreferenceToggle(28, True)
    for nom, view, roty in (("_iso_avant.png", 7, 0.0), ("_iso_arriere.png", 7, math.pi)):
        t.ShowNamedView2("", view)
        if roty: t.ActiveView.RotateAboutCenter(0.0, roty)
        t.ViewZoomtofit2(); mv = t.ActiveView; mv.Scale2 = mv.Scale2 * 0.85; t.GraphicsRedraw2()
        e, w = ref(), ref(); P("img", t.Extension.SaveAs3(OUT + "\\" + N + nom, 0, 3, NUL, NUL, e, w))
    sw.SetUserPreferenceIntegerValue(6, old[0]); sw.SetUserPreferenceIntegerValue(9, old[1]); sw.SetUserPreferenceToggle(28, old[2])
    P("retour", t.ShowConfiguration2("Fiches coudées")); t.ShowNamedView2("", 7); t.ViewZoomtofit2()
    e, w = ref(), ref(); P("save", t.Save3(1, e, w)); P("RESULT OK")
