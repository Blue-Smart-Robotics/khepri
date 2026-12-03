"""Pile r09 : barrettes DC d'une seule piece (pleine largeur), fixation complete des embases SurLok, PMP sans HP3/HP6.
a : import du STEP de la PMP r09 (SolidWorks fraichement lance)
d : demontage dans l'assemblage (barrettes r05 + boucles r08, entretoises F-F de H3/H6, toutes les vis M3x6, PMP r08,
    pieces r09 d'un passage precedent) ; transformation de la PMP notee dans _tmp/r09_transfo.json ; ferme tout
m : macros des pieces r09 (barrettes, visserie, inserts) + couleurs
b : pose ; chaque vis / insert est recale d'apres sa boite reelle (la r08 avait des tetes de vis M3x6 dans les cartes)
v : vues V5i_*"""
import os, sys, json, time, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
V4 = BASE + r"\V4_Carte_facade"; PILE = V4 + r"\09_pile_BSR"; TOP = V4 + r"\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
CO = V4 + r"\10_connecteurs\Colonnes"; MAC = BASE + r"\Outils\macros_busdc_r09"; TMP = BASE + r"\_tmp"
PMP_STEP = BASE + r"\BSR_Drive_KiCad\step_r09\PMP_r09.step"; PMP_ASM = PILE + r"\carte_pmp_r09\carte_pmp_r09.SLDASM"
CU, ACIER, LAITON = (0.85, 0.45, 0.2), (0.25, 0.25, 0.28), (0.8, 0.65, 0.25)
PARTS = {"Barrette_DC_Plus_r09": CU, "Barrette_DC_Moins_r09": CU, "Vis_M3x8_ISO7380": ACIER, "Vis_M4x8_ISO7380": ACIER,
         "Vis_M4x6_ISO7380_Pile": ACIER, "Insert_M4_L5_D5_6": LAITON}
SUPPR = ("Barrette_DC_Plus_r05", "Barrette_DC_Moins_r05", "Barrette_DC_Boucle_Plus_r08", "Barrette_DC_Boucle_Moins_r08", "Vis_M3x6_ISO7380") + tuple(PARTS)
FF_RETIRES = {"H3": (-5.17, -186.84), "H6": (13.23, -176.84)}
FF_GARDES = {"HM1": (24.83, -173.05), "HM2": (5.33, -154.05)}
B9 = {"Plus": dict(rc=(3.33, -175.55), pmp=(3.83, -185.55)), "Moins": dict(rc=(33.83, -189.55), pmp=(24.33, -189.55))}
Y_CTRL_B, Y_CTRL_H, Y_PMP_H, Y_PIED_H = 15.4, 17.0, 33.51, 23.0
Z_FOND_AR, T_PLATINE_DC = -234.1, 3.0
CX = json.load(open(BASE + r"\Outils\connexions_r09.json"))   # copie de carte_facade/outils/connexions.json du depot (le connexions.json du PC est celui de la V4)
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
mu = sw.GetMathUtility; mu._FlagAsMethod("CreateTransform")
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 3) for v in c.GetBox(False, False)]
    except Exception: return None
def T(a): return mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, a))
def xf(c, doc, a):
    c.Select4(False, NUL, False); doc.UnfixComponent(); doc.ClearSelection2(True)
    c.Transform2 = T(a)
    c.Select4(False, NUL, False); doc.FixComponent(); doc.ClearSelection2(True)
def topdoc():
    for d in (sw.GetDocuments or []):
        if d.GetPathName.lower() == TOP.lower():
            e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); return sw.ActiveDoc
    e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); return sw.ActiveDoc
def ajoute(top, path, a):
    sw.DocumentVisible(False, 2 if path.lower().endswith("sldasm") else 1); e, w = ref(), ref()
    sw.OpenDoc6(path, 2 if path.lower().endswith("sldasm") else 1, 1, "", e, w); sw.DocumentVisible(True, 1); sw.DocumentVisible(True, 2)
    top = topdoc(); c = top.AddComponent5(path, 0, "", False, "", 0, 0, 0)
    if c is None: P("ECHEC ajout", path); return top, None
    xf(c, top, a); return top, c
UP = [1, 0, 0, 0, 0, -1, 0, 1, 0]      # axe local z -> +y
DOWN = [1, 0, 0, 0, 0, 1, 0, -1, 0]    # axe local z -> -y
BACK = [1, 0, 0, 0, -1, 0, 0, 0, -1]   # axe local z -> -z
FWD = [1, 0, 0, 0, 1, 0, 0, 0, 1]      # axe local z -> +z
AX = {id(UP): (1, 1), id(DOWN): (1, -1), id(BACK): (2, -1), id(FWD): (2, 1)}
def pose_cale(top, nom, rot, o, lo_hi):
    """pose la piece `nom` (axe local z oriente par rot) a l'origine o, puis la recale le long de son axe pour que sa
    boite occupe exactement lo_hi sur cet axe (le modele peut avoir son origine ailleurs que sous la tete)."""
    k, sgn = AX[id(rot)]
    o = list(o)
    top, c = ajoute(top, CO + "\\" + nom + ".SLDPRT", rot + [v / 1000 for v in o] + [1.0, 0, 0, 0])
    if c is None: return top, None
    b = box(c); d = lo_hi[0] - b[k]
    if abs(d) > 0.005:
        o[k] += d; xf(c, top, rot + [v / 1000 for v in o] + [1.0, 0, 0, 0]); b = box(c)
    ok = abs(b[k] - lo_hi[0]) < 0.02 and abs(b[k + 3] - lo_hi[1]) < 0.02
    P("pose", c.Name2, "OK" if ok else "ECART", [round(v, 2) for v in b])
    return top, c
def comps_top(top): return list(top.GetComponents(True))
step = sys.argv[1] if len(sys.argv) > 1 else "a"
if step == "a":
    os.makedirs(os.path.dirname(PMP_ASM), exist_ok=True)
    t = time.time(); imp = sw.GetImportFileData(PMP_STEP); err = ref(); d = sw.LoadFile4(PMP_STEP, "r", imp, err)
    P("import PMP r09", d is not None, err.value, round(time.time() - t, 1))
    if d is not None:
        e, w = ref(), ref(); P("  save", d.Extension.SaveAs3(PMP_ASM, 0, 1, NUL, NUL, e, w), e.value); sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "d":
    top = topdoc(); rec = {}
    try: rec = json.load(open(TMP + r"\r09_transfo.json"))
    except Exception: pass
    for c in comps_top(top):
        n = c.Name2; base = n.rsplit("-", 1)[0]
        if base in ("carte_pmp_r08", "carte_pmp_r09"):
            rec["pmp"] = list(c.Transform2.ArrayData); P("transfo PMP", n, [round(v, 5) for v in rec["pmp"]])
    json.dump(rec, open(TMP + r"\r09_transfo.json", "w"))
    for c in comps_top(top):
        n = c.Name2; base = n.rsplit("-", 1)[0]; b = box(c); kill = False
        if base in SUPPR or base in ("carte_pmp_r08", "carte_pmp_r09"): kill = True
        if base == "Entretoise_M3_FF_15_Wurth_970150321" and b:
            cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
            kill = any(abs(cx - x) < 1.5 and abs(cz - z) < 1.5 for x, z in FF_RETIRES.values())
        if kill:
            c.Select4(False, NUL, False); top.EditDelete(); top.ClearSelection2(True); P("retire", n)
    top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value)
    sw.CloseAllDocuments(True); P("RESULT OK")
if step == "m":
    for n, col in PARTS.items():
        err = ref(); ok = sw.RunMacro2(MAC + "\\" + n + ".swb", "", "main", 1, err)
        e, w = ref(), ref(); d = sw.OpenDoc6(CO + "\\" + n + ".SLDPRT", 1, 1, "", e, w)
        if d is None: P("ECHEC", n, ok, err.value); continue
        d.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(col) + [0.5, 0.8, 0.6, 0.4, 0.0, 0.0])
        e1, w1 = ref(), ref(); d.Save3(1, e1, w1)
        try: P(n, ok, [round(v * 1000, 2) for v in d.GetPartBox(True)])
        except Exception: P(n, ok, "boite ?")
        sw.CloseDoc(d.GetTitle)
    P("RESULT OK")
if step == "b":
    rec = json.load(open(TMP + r"\r09_transfo.json"))
    top = topdoc()
    seul_dc = "dc" in sys.argv[2:]                    # reprise : seulement les inserts et vis des embases DC
    if not seul_dc:
      top, c = ajoute(top, PMP_ASM, rec["pmp"]); P("PMP r09", c.Name2 if c else None, box(c) if c else None)
      for pol in ("Plus", "Moins"):
          top, c = ajoute(top, CO + f"\\Barrette_DC_{pol}_r09.SLDPRT", FWD + [0, 0, 0, 1.0, 0, 0, 0]); P("barrette", pol, box(c) if c else None)
      # entretoises F-F gardees (HM1, HM2) : vis M3x6 dessous la carte de controle (tete en bas) et dessus la PMP
      for h, (x, z) in FF_GARDES.items():
          top, _ = pose_cale(top, "Vis_M3x6_ISO7380", DOWN, (x, Y_CTRL_B, z), (Y_CTRL_B - 1.65, Y_CTRL_B + 6.0))
          top, _ = pose_cale(top, "Vis_M3x6_ISO7380", UP, (x, Y_PMP_H, z), (Y_PMP_H - 6.0, Y_PMP_H + 1.65))
      # pieds des barrettes (borne REDCUBE de la carte de controle) et PMP (taraudage M4 de la barrette)
      for pol, d in B9.items():
          top, _ = pose_cale(top, "Vis_M4x6_ISO7380_Pile", UP, (d["rc"][0], Y_PIED_H, d["rc"][1]), (Y_PIED_H - 6.0, Y_PIED_H + 2.2))
          top, _ = pose_cale(top, "Vis_M4x6_ISO7380_Pile", UP, (d["pmp"][0], Y_PMP_H, d["pmp"][1]), (Y_PMP_H - 6.0, Y_PMP_H + 2.2))
      # embases de phase : 2 vis M3x8 par platine, tete sous la platine (y -16), dans les taraudages du dissipateur
      for c in comps_top(top):
          if c.Name2.startswith("SLPHIRMTPS"):
              b = box(c); x, z = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
              for s in (1, -1):
                  top, _ = pose_cale(top, "Vis_M3x8_ISO7380", DOWN, (x + s * 6.5, -16.0, z + s * 6.5), (-16.0 - 1.65, -16.0 + 8.0))
    # embases DC du fond : 4 inserts M4 + 4 vis M4x8 par platine (tete sur la platine, cote exterieur)
    for c in comps_top(top):
        if c.Name2.startswith("SLPIRBTPS"):
            b = box(c); x, y = (b[0] + b[3]) / 2, CX["dc_ar"][0][2]
            for sx in (1, -1):
                for sy in (1, -1):
                    hx, hy = x + sx * 10.5, y + sy * 10.5
                    top, _ = pose_cale(top, "Insert_M4_L5_D5_6", FWD, (hx, hy, Z_FOND_AR), (Z_FOND_AR, Z_FOND_AR + 5.0))
                    zt = Z_FOND_AR - T_PLATINE_DC
                    top, _ = pose_cale(top, "Vis_M4x8_ISO7380", BACK, (hx, hy, zt), (zt - 2.2, zt + 8.0))
    top = topdoc(); top.EditRebuild3; e, w = ref(), ref(); P("save", top.Save3(1, e, w), e.value); P("RESULT OK")
if step == "v":
    top = topdoc()
    comps = {c.Name2: c for c in top.GetComponents(True)}
    def vis(names, show):
        top.ClearSelection2(True)
        for n in names:
            if n in comps: comps[n].Select4(True, NUL, False)
        if names: (top.ShowComponent2() if show else top.HideComponent2())
        top.ClearSelection2(True)
    def shot(name, view, hide, zoom=None):
        vis(hide, False); top.ShowNamedView2("", view)
        if zoom:
            top.ClearSelection2(True)
            for n in comps:
                if n.startswith(zoom): comps[n].Select4(True, NUL, False)
            top.ViewZoomToSelection(); top.ClearSelection2(True)
        else: top.ViewZoomtofit2()
        e, w = ref(), ref(); P("img", name, top.Extension.SaveAs3(V4 + "\\" + name, 0, 1, NUL, NUL, e, w)); vis(hide, True)
    H = [n for n in comps if n.startswith(("Tableau_de_bord", "Tole_Demi_Octo", "Fond_Arriere", "Capot", "Plaque_Fond", "Carte_facade", "Vis_F_M2", "Insert_M2"))]
    TOLES = [n for n in comps if n.startswith(("Tole_Demi_Octo", "Tableau_de_bord"))]
    PMP = [n for n in comps if n.startswith("carte_pmp_r09")]
    CTRL = [n for n in comps if n.startswith("carte_controle")]
    FICHES = [n for n in comps if n.startswith("Fiche_")]
    BAR = ("Barrette_DC_Plus_r09", "Barrette_DC_Moins_r09")
    shot("V5i_pile_r09_gauche.png", 3, H, ("Barrette_DC", "carte_", "bsr_drive_instrument_r07"))
    shot("V5i_barrettes_r09_iso_arriere.png", 8, H + PMP, BAR)
    shot("V5i_barrettes_r09_seules_gauche.png", 3, H + PMP + CTRL, BAR)
    shot("V5i_barrettes_r09_iso.png", 7, H + PMP, BAR)
    shot("V5i_embases_phases_dessous_vis.png", 6, TOLES + FICHES, ("SLPHIRMTPS",))
    shot("V5i_embases_DC_arriere_vis.png", 2, [n for n in comps if n.startswith("Tableau_de_bord")], ("SLPIRB",))
    shot("V5i_instrument_iso.png", 7, [])
    top.ShowNamedView2("", 7); top.ViewZoomtofit2(); e, w = ref(), ref(); P("save", top.Save3(1, e, w)); P("RESULT OK")
