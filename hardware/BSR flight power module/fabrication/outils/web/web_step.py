# -*- coding: utf-8 -*-
"""web_step.py : modele leger pour la page 3D : fabrique.step (pieces a fabriquer et visserie) + maillages STL (cartes, composants achetes, cables)"""
import sys, re, os, json, collections; sys.path[:0] = ["/home/claude/work/cad3", "/home/claude/work/fab/outils"]
from step_assemblage import *
import trimesh, struct, base64
W = "/home/claude/work/web/"; os.makedirs(W+"stl", exist_ok=True)
# nom affiche des pieces en STEP : motif -> (nom, couleur)
ALU, NOIR, CUIVRE, LAITON, ACIER = (.77, .79, .81), (.16, .165, .175), (.80, .45, .22), (.80, .66, .30), (.70, .71, .73)
F = [("Tole_Demi_Octo_Haut", "Tôle du haut", ALU), ("Tole_Demi_Octo_Bas", "Tôle du bas", ALU), ("Dissipateur_Instrument", "Dissipateur", (.62, .64, .67)), ("Capot_Facade_Octo", "Capot de façade", NOIR), ("Plaque_Fond_Octo", "Plaque de fond", NOIR), ("Cadre_Ventilateur", "Cadre du ventilateur", NOIR), ("Fond_Arriere_Octo", "Fond arrière", NOIR),
     ("Montant_Avant", "Montant avant", NOIR), ("Guide_Nappe", "Guide de nappe", NOIR), ("Berceau_Cellules", "Tiroir des cellules", NOIR), ("Bride_DTM_haute", "Bride Deutsch haute", NOIR), ("Bride_DTM_basse", "Bride Deutsch basse", NOIR),
     ("Cloche_MS5611_TE", "Cloche TE", (.86, .87, .84)), ("Cloche_MS5611_Statique", "Cloche statique", (.86, .87, .84)), ("MountBase", "Socle du moteur", NOIR), ("RotorSpacer", "Fourche du bouton", NOIR), ("Support_Ecran", "Support de l'écran rond", NOIR), ("Entretoise_Ecran", "Entretoise de l'écran", NOIR), ("Bague_Rotative", "Bague tournante", (.13, .135, .145)), ("Bande_LED", "Bande diffusante", (.93, .94, .92)), ("Socle_Garde", "Socle de la garde", NOIR), ("MS25224_1_Embase", "Garde etrier", (.07, .07, .075)), ("MS25224_1_Couvercle", "Garde couvercle", (.78, .08, .07)), ("MS25224_1_Axe", "Garde axe", ACIER), ("CK_7101T_Corps", "Inverseur de coupure", (.60, .61, .64)), ("CK_7101T_Levier", "Levier de coupure", ACIER), ("CK_7101T_Ecrou", "Ecrou de coupure", ACIER), ("Marquage_Blanc_Socle", "Lettres du socle", (.96, .96, .95)), ("Marquage_Blanc_Capot", "Lettres du capot", (.96, .96, .95)),
     ("Barrette_DC_Plus", "Barrette DC plus", CUIVRE), ("Barrette_DC_Moins", "Barrette DC moins", CUIVRE), ("Barrette_Phase", "Barrette de phase", CUIVRE), ("Entretoise_Phase", "Entretoise de phase", CUIVRE), ("Traversee_Pneumatique", "Traversée pneumatique", LAITON), ("Guide_Lumiere", "Guide de lumière", (.80, .90, .95))]

SL = {"R": (.75, .07, .06), "B": (.09, .09, .10), "O": (.95, .45, .06)}
def visserie(O):
    """regroupe la visserie par etape de montage"""
    L = []
    for p in O:
        b = p["nom"].split("/")[-1]; n = None; c = ACIER
        if p["src"] in scene.CARTES or p.get("cable"): continue
        bb = bbox(p["s"]) if not p["s"].IsNull() else None; m = [(bb[i]+bb[i+3])/2 for i in range(3)] if bb else None
        if b.startswith("Vis_F_M2_5x6"): 
            if "Joue" in b: n = "Vis M2,5x6 de la joue"
            else:
                haut = m[1] > 17.2 if m[0] > 50 else m[1] > (-23 if m[2] < -220 else -17.2) if m[0] < -15 else m[1] > 0; flanc = -200 < bb[2] < -60; n = "Vis M2,5x6 de la tôle du haut" if haut else "Vis M2,5x6 du dissipateur" if flanc else "Vis M2,5x6 de la tôle du bas"
        elif b.startswith("Vis_F_M3x8"): n = "Vis M3x8 du guide"
        elif b.startswith("Vis_Drive"): n = "Vis M3x8 de la BSR Drive"
        elif b.startswith("Vis_M3x8"): n = "Vis M3x8 des prises de phase"
        elif b.startswith("Vis_M3x10_Montant"): n = "Vis M3x10 du montant"
        elif b.startswith("Vis_M3x10"): n = "Vis M3x10 des brides"
        elif b.startswith("Vis_M3x6_Controle"): n = "Vis M3x6 de la carte de contrôle"
        elif b.startswith("Vis_M3x6_PMP"): n = "Vis M3x6 du tiroir"
        elif b.startswith("Vis_M3x6"): n = "Vis M3x6 des entretoises"
        elif b.startswith("Vis_Phase"): n = "Vis M5x8 des phases"
        elif b.startswith("Vis_BusDC"): n = "Vis M4x6 du bus"
        elif b.startswith("Vis_M4x6_ISO7380_Pile"): n = "Vis M4x6 de la PMP" if m[1] > 28 else "Vis M4x6 de JB1 et JB2"
        elif b.startswith("Vis_M4x8"): n = "Vis M4x8 du tableau de bord" if m[2] > 0 else "Vis M4x8 des prises du bus"
        elif b.startswith("Vis_M2x8"): n = "Vis M2x8 de la plaque de fond"
        elif b.startswith("Vis_M2x4"): n = "Vis M2x4 de l'écran rond"
        elif b.startswith("Vis_M1_6"): n = "Vis M1,6x10 du moteur"
        elif b.startswith("Entretoise_M3_MF"): n = "Entretoise M3x14"
        elif b.startswith("Entretoise_M3_FF"): n = "Entretoise M3x15"
        elif b.startswith("Ecrou_M6"): n, c = "Écrou M6 à collet", LAITON
        elif b.startswith("Rondelle_M5"): n = "Rondelle M5"
        elif b.startswith("Ecrou_M8"): n, c = "Écrou M8", LAITON; p = dict(p, s=cut(p["s"], cyl((m[0], m[1], bb[2]-1), (0, 0, 1), 4.05, bb[5]-bb[2]+2)))      # percage O8,1 : le filet n'est pas dessine
        elif b.startswith("Ecrou_M4"): n, c = "Écrou M4", LAITON
        elif b.startswith("Rondelle_Isolante"): n, c = "Rondelle isolante", (.90, .90, .86)
        elif b.startswith("Rondelles_JB"): n = "Rondelles M4"
        elif b.startswith("SLPHIRM"): n, c = {"R": "Prise de phase rouge", "B": "Prise de phase noire", "O": "Prise de phase orange"}[b[10]], SL[b[10]]
        elif b.startswith("SLPIRBTPSR"): n, c = "Prise du bus plus", SL["R"]
        elif b.startswith("SLPIRBTPSB"): n, c = "Prise du bus moins", SL["B"]
        elif b.startswith("Cellule_LiPo"): n, c = "Cellule LiPo", (.74, .76, .80)
        elif b.startswith("Circuit_PCM"): n, c = "Circuit de protection", (.10, .36, .16)
        elif b.startswith("Mousse_Thermique"): n, c = "Mousse thermique", (.45, .62, .78)
        elif b.startswith("Haut_Parleur"): n, c = "Haut-parleur", (.2, .2, .21)
        elif b.startswith("Antenne_2G4"): n, c = "Antenne 2,4 GHz", (.85, .55, .15)
        elif b.startswith("Vis_Socle"): n = "Vis M2,5x6 du socle"
        elif b.startswith("Raccord_T"): n, c = "Té pneumatique", (.92, .92, .90)
        elif b.startswith("Cosse_M") and "fut" not in b: n, c = "Cosse", (.82, .83, .85)
        elif b.startswith("Cosse_M"): n, c = "Fût de cosse plus" if "Plus" in b else "Fût de cosse moins", SL["R"] if "Plus" in b else SL["B"]
        elif b.startswith("NanoFit"): n, c = "Connecteur Nano-Fit", (.12, .12, .13)
        elif b.startswith("Joint_Traversee"): n, c = "Joint de traversée", (.10, .10, .10)
        elif b.startswith("Dalle_AMOLED"): n, c = 'Dalle ronde 1,75"', (.03, .035, .045)
        elif b.startswith("Rotor") and not b.startswith("RotorSpacer"): n, c = "Rotor du moteur", (.60, .61, .64)
        elif b.startswith("Stator"): n, c = "Stator du moteur", (.72, .45, .25)
        if n: L.append(dict(nom=n, s=p["s"], c=c))
    return L
def ecrire_plat(L, path):
    """STEP a plat : une occurrence par piece, prototypes partages par nom et volume"""
    app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(X_("XmlXCAF")); app.NewDocument(X_("MDTV-XCAF"), doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main()); from OCP.XCAFDoc import XCAFDoc_ShapeTool; from OCP.TDF import TDF_Label
    r = st.NewShape(); TDataStd_Name.Set_s(r, X_("Instrument KHEPRI r21"))
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Copy; vus = []
    for p in L:                    # un prototype par nom : meme forme sous deux noms = deux prototypes
        o = p["s"].Located(TopLoc_Location()); k = next((v for v in vus if v[0] == p["nom"] and v[1].IsPartner(o)), None)
        if k is None: k = (p["nom"], o, BRepBuilderAPI_Copy(o).Shape() if any(v[1].IsPartner(o) for v in vus) else o); vus.append(k)
        c = st.AddComponent(r, k[2].Located(p["s"].Location()), False); TDataStd_Name.Set_s(c, X_(p["nom"], True)); q = TDF_Label(); XCAFDoc_ShapeTool.GetReferredShape_s(c, q); TDataStd_Name.Set_s(q, X_(p["nom"], True)); col = Quantity_Color(*[float(v) for v in p["c"]], Quantity_TOC_sRGB); ct.SetColor(q, col, XCAFDoc_ColorSurf)
    st.UpdateAssemblies(); STEPCAFControl_Writer(); Interface_Static.SetCVal_s("write.step.schema", "AP214IS"); Interface_Static.SetIVal_s("write.surfacecurve.mode", 0); w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True)
    with silence(): w.Transfer(doc, STEPControl_AsIs); e = w.Write(path)
    t = open(path, "rb").read().decode("utf-8", "surrogateescape"); t = re.sub(r"[^\x00-\x7f]", lambda m: "\\X2\\%04X\\X0\\" % ord(m[0]), t); open(path, "w", encoding="ascii").write(t)      # accents selon ISO 10303-21
    return str(e)
if __name__ == "__main__":
    O = pieces(); L = []
    for p in O:
        b = p["nom"].split("/")[-1]
        for m, n, c in F:
            if b.startswith(m): L.append(dict(nom=n, s=p["s"], c=c)); break
    L += visserie(O); C = collections.Counter(q["nom"] for q in L); print(len(L), dict(C)); print(ecrire_plat(L, W+"khepri.step"), os.path.getsize(W+"khepri.step")//1000, "ko")
