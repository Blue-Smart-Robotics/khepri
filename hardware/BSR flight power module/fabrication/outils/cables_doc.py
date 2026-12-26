# -*- coding: utf-8 -*-
"""cables_doc.py <sortie> : table des fils, table des faisceaux, STEP couleur du cablage"""
import sys, os, json, csv, re, unicodedata; sys.path[:0] = ["/home/claude/work/fab/outils", "/home/claude/work/cad3"]
OUT = sys.argv[1]+"/cables"; os.makedirs(OUT, exist_ok=True); F = json.load(open("/home/claude/work/cad3/cables/faisceaux.json", encoding="utf-8"))
GH = lambda n: f"JST GHR-{n:02d}V-S + SSHL-002T-P0.2"; PH = lambda n: f"JST PHR-{n} + SPH-002T-P0.5S"
# nom : (longueur de coupe, bout A, bout B, remarque)
D = {
 "W01_Facade_Controle_GH14": (220, GH(14), GH(14), "14 fils de même longueur, gaine tressée 6 mm sur la partie droite"), "W02_Facade_Controle_GH6": (205, GH(6), GH(6), ""),
 "W03_Facade_Ecran_rond": (140, PH(6)+" (6 fils) ; 2 fils libres à souder sur le haut-parleur", GH(8), "faisceau en Y, passe dans l'arbre Ø3 du bouton : enfiler les 8 fils un par un avant de visser le socle, boîtier GH après passage. Environ 35 mm de mou côté écran, rangés en boucle sous la carte ronde. Isolant Ø ≤ 0,7 (AWG 28 et 30, PTFE ou FEP). Broches 7 et 8 : haut-parleur, par le trou H109"),
 "W04a_USB_Facade_NanoFit": (100, "soudé sur J106", "Molex 201444 (fiche mâle volante 2×3) + 201447", "48 V 5 A : AWG 20 souple silicone, gaine sur les soudures"), "W04b_USB_NanoFit_PMP": (45, "Molex 105308-1206 + 105300 + verrou 105325", "soudé sur J10", "48 V 5 A : AWG 20"),
 "W05_Controle_Drive_USB": (100, GH(4), GH(4), "torsader D+ et D−"), "W06_CAN_Drive_Controle": (110, "JST EHR-5 + SEH-001T-P0.6 (contact 1 vide)", PH(4), "torsader CANH et CANL"),
 "W07_Controle_PMP_PH6": (110, PH(6), PH(6), "à brancher sur J8 avant de poser la PMP"), "W08_Ventilateur_Controle": (45, "fils d'origine du ventilateur (30 cm), raccourcis", "fiche d'origine du ventilateur : JST XHP-4 (« XH2.54 »)", "1 noir −, 2 rouge +24 V, 3 jaune tachymètre, 4 bleu PWM : comparer au ventilateur reçu. Raccourcir au milieu : 4 soudures décalées, une gaine sur chacune"),
 "W09_Controle_DTM6": (110, "Molex 43025-0600 + 43030-0007", "Deutsch DTM04-6P-E005 + 0460-202-20141 + WM-6P", "1 = 1 … 6 = 6"), "W10_Moteur_gauche_Drive_M1": (175, "Deutsch DTM04-08PA-E005 + 0460-202-20141 + WM-8P", PH(6), "contact 7 : masse de réserve non câblée, contact 8 : libre. Isolant Ø 1,4 à 1,5 mm pour l'étanchéité du joint DTM ; conducteur AWG 24 replié dans le fût AWG 22"),
 "W11_Moteur_droit_Drive_M0": (115, "Deutsch DTM04-08PB-E005 + 0460-202-20141 + WM-8P", PH(6), "comme W10"), "W12_Moteur_bouton": (55, "fils du stator", "Molex 51021-0300 + 50079-8000", "ordre des phases sans importance (repéré par le firmware)"),
 "W13_Anneau_LED": (20, "soudé sur J108", "soudé sur l'anneau J1", "passe par la fente à 67,5° du capot"),
 "W15_Cellule_haute_J22": (40, "fils du circuit de protection de la cellule", PH(2), "VÉRIFIER LA POLARITÉ au multimètre avant de brancher"), "W16_Cellule_basse_J21": (35, "fils du circuit de protection de la cellule", PH(2), "VÉRIFIER LA POLARITÉ au multimètre avant de brancher"),
 "W17_Antenne_facade": (80, "W.FL / MHF III", "antenne souple 2,4 GHz collée dans le capot, face au bouton", "coaxial 1,13 mm livré avec l'antenne, 80 à 100 mm : le mou fait une boucle entre la carte et la plaque de fond, puis passe par le trou H109"), "W18_Boucle_J27": (25, PH(2), "même boîtier", "bouchon : à remplacer par le vrai bouton d'arrêt si on en monte un"),
 "W19_Bus_plus_JB1": (45, "cosse à œillet M8, 1,5 mm² (AWG 16), languette pliée à 90°", "cosse à œillet M4, 1,5 mm²", "fil silicone AWG 16 rouge ; cosse M8 sous l'écrou mince du goujon +"), "W20_Bus_moins_JB2": (70, "cosse à œillet M8, 1,5 mm² (AWG 16), languette pliée à 90°", "cosse à œillet M4, 1,5 mm², relevée de 30°", "fil silicone AWG 16 noir ; passe au-dessus de J14"),
 "W21_Inverseur_coupure": (20, "soudé dans les trous SW103", "soudé sur les cosses du C&K 7101T", "bleu = pastille 1 (MARCHE), cosse de droite ; noir = pastille 2, cosse du milieu ; blanc = pastille 3 (COUPURE), cosse de gauche. Vérifier à l'ohmmètre : levier à gauche, noir et bleu se touchent"),
 "T1_Pression_totale": (160, "traversée Pt", "embout du HSC à x 1,8", "tube silicone 1,6 × 3,2 mm"), "T2_Energie_totale": (160, "traversée TE", "cloche TE", "tube silicone 1,6 × 3,2 mm"), "T3a_Statique_fond_T": (130, "traversée Ps", "té 1/16\"", "tube silicone 1,6 × 3,2 mm"), "T3b_Statique_T_cloche": (45, "té 1/16\"", "cloche statique", "tube silicone 1,6 × 3,2 mm"), "T3c_Statique_T_HSC": (20, "té 1/16\"", "embout du HSC à x 5,8", "tube silicone 1,6 × 3,2 mm"),
 "N1_Nappe_dalle_175": (None, "dalle AMOLED 1,75\"", "J3 écran rond (FH26-31S)", "nappe fournie avec la dalle, repliée une fois, contacts côté circuit")}
with open(OUT+"/table_des_fils.csv", "w", newline="", encoding="utf-8-sig") as h:
    w = csv.writer(h, delimiter=";"); w.writerow(["Faisceau", "Broche A", "Broche B", "Signal", "AWG", "Couleur", "Longueur 3D (mm)", "Longueur de coupe (mm)"])
    for q in F:
        for f in q["fils"]: w.writerow([q["nom"].split("_")[0], (f["de"]+" "+"+-"[f["b0"]-1]) if "de" in f else f["b0"], f["b1"], f["signal"], f["awg"] or "", f["couleur"], round(f["L"]), D[q["nom"]][0]])
with open(OUT+"/table_des_faisceaux.csv", "w", newline="", encoding="utf-8-sig") as h:
    w = csv.writer(h, delimiter=";"); w.writerow(["Faisceau", "Liaison", "Fils", "Longueur de coupe (mm)", "Bout A", "Bout B", "Remarque"])
    for q in F: d = D[q["nom"]]; w.writerow([q["nom"].split("_")[0], q["desc"], len(q["fils"]) or 31, d[0] or "fournie", d[1], d[2], d[3]])
json.dump({k: v for k, v in D.items()}, open(sys.argv[1]+"/resume_cables.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
C = Counter()
for q in F:
    for f in q["fils"]:
        if f["awg"]: C[(f["awg"], f["couleur"])] += (D[q["nom"]][0] or 0)
print("fil par couleur (m)", {f"AWG{k[0]} {k[1]}": round(v/1000, 2) for k, v in sorted(C.items())}); print("tube", sum(D[q["nom"]][0] for q in F if q["nom"][0] == "T"))
# STEP couleur
from OCP.STEPCAFControl import STEPCAFControl_Writer; from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString; from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType; from OCP.TDataStd import TDataStd_Name; from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB; from OCP.STEPControl import STEPControl_AsIs
from OCP.TopoDS import TopoDS_Shape; from OCP.BRepTools import BRepTools; from OCP.BRep import BRep_Builder; from OCP.IFSelect import IFSelect_RetDone
import metal_step
def step_couleur(L, f):
    d = TDocStd_Document(TCollection_ExtendedString("XmlOcaf")); st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(d.Main())
    import harnais
    def lire(q): s = TopoDS_Shape(); BRepTools.Read_s(s, "/home/claude/work/cad3/ajouts/"+q["fichier"], BRep_Builder()); return s
    R = harnais.groupe(L); [harnais.ajoute_xcaf(st, ct, re.sub(r"[^A-Za-z0-9_.+-]+", "_", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()).strip("_"), [(lire(q), q["c"]) for q in H]) for _, t, H in R]; print(len(R), "faisceaux en une piece chacun")
    STEPCAFControl_Writer(); __import__("OCP.Interface", fromlist=["x"]).Interface_Static.SetIVal_s("write.surfacecurve.mode", 0); w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True); w.Transfer(d, STEPControl_AsIs); print(f, w.Write(f) == IFSelect_RetDone, len(L))
A = json.load(open("/home/claude/work/cad3/ajouts/liste.json", encoding="utf-8")); step_couleur([q for q in A if q.get("cable")], OUT+"/KHEPRI_cablage_3D.step")
