# -*- coding: utf-8 -*-
"""step_assemblage.py sortie.step : tout l'instrument r21 en un seul STEP (cartes avec composants, pieces, vis, cables), noms et couleurs, un sous-ensemble par groupe"""
import sys, re, time; sys.path[:0] = ["/home/claude/work/cad3"]
from cao_complete import *
from OCP.STEPCAFControl import STEPCAFControl_Writer; from OCP.TDocStd import TDocStd_Document; from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorSurf
from OCP.TCollection import TCollection_ExtendedString as X_; from OCP.TDataStd import TDataStd_Name; from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB; from OCP.XCAFApp import XCAFApp_Application
from OCP.STEPControl import STEPControl_AsIs; from OCP.Interface import Interface_Static
import unicodedata
G = [("Carte_facade", lambda p: p["src"] == "carte_facade"), ("Carte_controle", lambda p: p["src"] == "carte_controle"), ("Carte_PMP", lambda p: p["src"] == "carte_pmp"), ("BSR_Drive_instrument", lambda p: p["src"] == "bsr_drive"), ("Ecran_rond_1_75", lambda p: p["src"] == "ecran_rond"), ("Anneau_LED", lambda p: p["src"] == "carte_led_anneau"),
     ("Cablage", lambda p: p.get("cable")), ("Visserie", lambda p: re.match(r"(Vis_|Insert_|Ecrou_|Entretoise_M3|Rondelle|Visserie)", p["nom"].split("/")[-1]) or "Visserie" in p["nom"]), ("Fiches_cote_avion", lambda p: p["nom"].startswith("Fiche_SLP")), ("Tableau_de_bord", lambda p: "Tableau" in p["nom"]), ("Mecanique", lambda p: True)]
def ascii_(n): return re.sub(r"[^A-Za-z0-9_.+-]+", "_", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()).strip("_") or "piece"
def ecrire(P, path, schema="AP214IS"):
    app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(X_("XmlXCAF")); app.NewDocument(X_("MDTV-XCAF"), doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    nom = lambda l, n: TDataStd_Name.Set_s(l, X_(n)); r = st.NewShape(); nom(r, "Instrument_KHEPRI_r22"); from OCP.XCAFDoc import XCAFDoc_ShapeTool; from OCP.TDF import TDF_Label; k = 0
    for g, L in P:
        a = st.NewShape(); nom(a, g)
        if g == "Cablage":
            import harnais
            for _, titre, H in harnais.groupe(L): harnais.ajoute_xcaf(st, ct, ascii_(titre), [(q["s"], q["c"]) for q in H], a); k += 1
            l = st.AddComponent(r, a, TopLoc_Location()); nom(l, g); continue
        for p in L:
            if p["s"].IsNull() or not faces(p["s"]): continue
            c = st.AddComponent(a, p["s"], False); n = ascii_(p["nom"].split("/")[-1]); nom(c, n); q = TDF_Label()
            if XCAFDoc_ShapeTool.GetReferredShape_s(c, q): nom(q, n)
            if p["c"]: ct.SetColor(c, Quantity_Color(*[float(v) for v in p["c"]], Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
            if p["c"] and not q.IsNull() and not ct.IsSet(q, XCAFDoc_ColorSurf): ct.SetColor(q, Quantity_Color(*[float(v) for v in p["c"]], Quantity_TOC_sRGB), XCAFDoc_ColorSurf)      # aussi sur le prototype : SolidWorks ignore la couleur des occurrences
            k += 1
        l = st.AddComponent(r, a, TopLoc_Location()); nom(l, g)
    st.UpdateAssemblies(); STEPCAFControl_Writer(); Interface_Static.SetCVal_s("write.step.schema", schema); Interface_Static.SetIVal_s("write.surfacecurve.mode", 0); w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True)
    with silence(): w.Transfer(doc, STEPControl_AsIs); e = w.Write(path)
    return k, str(e)
def faces(s):
    from OCP.TopAbs import TopAbs_FACE; return TopExp_Explorer(s, TopAbs_FACE).More()
def groupes(O):
    R = [(g, []) for g, _ in G]
    for p in O:
        for i, (g, f) in enumerate(G):
            if f(p): R[i][1].append(p); break
    return [(g, L) for g, L in R if L]
if __name__ == "__main__":
    t = time.time(); O = pieces(); P = groupes(O); print([(g, len(L)) for g, L in P]); print(ecrire(P, sys.argv[1]), round(time.time()-t), "s", os.path.getsize(sys.argv[1])//1000000, "Mo")
