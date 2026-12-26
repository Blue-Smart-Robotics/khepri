# -*- coding: utf-8 -*-
"""Regroupe les solides d'un meme faisceau (fils + fiches) en UNE piece a plusieurs corps, couleurs gardees"""
import re
NOMS = {"W01": "W01 Façade - Contrôle, 14 fils", "W02": "W02 Inverseurs, 6 fils", "W03": "W03 Écran rond et haut-parleur, 8 fils", "W04a": "W04a USB-C 5 A, côté façade", "W04b": "W04b USB-C 5 A, côté PMP", "W05": "W05 USB Contrôle - Drive", "W06": "W06 CAN Drive - Contrôle", "W07": "W07 Contrôle - PMP", "W08": "W08 Ventilateur", "W09": "W09 Contrôle - DTM 6",
        "W10": "W10 Moteur gauche, capteurs", "W11": "W11 Moteur droit, capteurs", "W12": "W12 Moteur du bouton", "W13": "W13 Anneau de LED", "W15": "W15 Cellule haute", "W16": "W16 Cellule basse", "W17": "W17 Antenne 2,4 GHz", "W18": "W18 Bouchon J27", "W19": "W19 Bus plus", "W20": "W20 Bus moins", "W21": "W21 Inverseur de coupure, 3 fils"}
def cle(nom):
    m = re.match(r"F_([WT]\d+[a-c]?)_", nom.split("/")[-1]); return None if not m else {"W14": "W03"}.get(m[1], m[1])
def groupe(L, nom=lambda p: p["nom"]):
    """[(cle, titre, [pieces])] dans l'ordre"""
    G = {}
    for p in L: G.setdefault(cle(nom(p)) or nom(p).split("/")[-1], []).append(p)
    return [(k, NOMS.get(k, ("Tube "+k) if re.match(r"T\d", k) else k), v) for k, v in sorted(G.items())]
def compose(formes):
    from OCP.TopoDS import TopoDS_Compound; from OCP.BRep import BRep_Builder; c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
    for s in formes: b.Add(c, s)
    return c
def ajoute_xcaf(st, ct, titre, corps, parent=None):
    """corps = [(forme, couleur)] : une seule piece STEP, couleur par corps. Rend l'etiquette du produit (et la place dans parent)"""
    from OCP.XCAFDoc import XCAFDoc_ColorSurf; from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB; from OCP.TDataStd import TDataStd_Name; from OCP.TCollection import TCollection_ExtendedString; from OCP.TopLoc import TopLoc_Location
    l = st.AddShape(compose([s for s, _ in corps]), False); TDataStd_Name.Set_s(l, TCollection_ExtendedString(titre, True))
    for s, c in corps:
        q = st.AddSubShape(l, s)
        if not q.IsNull(): ct.SetColor(q, Quantity_Color(*[float(v) for v in c], Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
    if parent is not None: k = st.AddComponent(parent, l, TopLoc_Location()); TDataStd_Name.Set_s(k, TCollection_ExtendedString(titre, True))
    return l
