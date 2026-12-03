"""r06 (a partir de r05) : liaison de pile BSR Drive -> carte de controle sans XT60.
- J9 (XT60 2+4 male) est retiree de la variante instrument : la puissance arrive par les barrettes du bus DC.
- J30 : barrette male 2 x 10 au pas de 2,54 a la place de J9, cote B, Y 103,5 -> 126,36 :
  4 rangees PGND (8 broches, cote USB-C), 4 rangees DCBUS (8 broches), 1 rangee CAN (CAN_L x 80,7 / CAN_H x 83,2),
  1 rangee GND (reference CAN). Elle remplace la XT60 2+4 : puissance ET CAN de la carte de controle, au meme endroit.
  (J3 n'est pas utilisee : cote carte de controle, ses broches 1 a 5 tombent sous le convertisseur 24 V U43/L16/Q18.)
- Les pistes qui ne servaient qu'a J9 (CAN et GND vers les broches 1 a 3) sont supprimees.
- Les remplissages des autres nets sont degages localement autour des nouvelles broches (pas de remplissage complet)."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
LIB = r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints\Connector_PinHeader_2.54mm.pretty"
FPS = {f.GetReference(): f for f in b.GetFootprints()}
# ---- 1. retrait de J9 et de ses pistes
R = (79.0, 103.5, 87.0, 126.5)
inside = lambda p: R[0] <= TM(p.x) <= R[2] and R[1] <= TM(p.y) <= R[3]
if "J9" in FPS:
    b.Remove(FPS["J9"]); print("J9 retiree")
nt = 0
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_TRACK" and t.GetNetname() in ("GND", "CAN_H_1", "CAN_L_1") and t.GetLayer() == pcbnew.F_Cu:
        if inside(t.GetStart()) or inside(t.GetEnd()):
            b.Remove(t); nt += 1
print("pistes de J9 supprimees", nt)
# ---- 2. J30 2 x 8
def connecteur(ref, valeur, cols, rows, modele, fpid):
    """empreinte 2,54 mm construite ici (le chargeur de bibliotheque de pcbnew 9 ne rend pas d'objet utilisable) :
    broche 1 en (0, 0), broche paire a +2,54 en x, rangees en +y, comme la bibliotheque KiCad."""
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(valeur)
    f.SetFPID(pcbnew.LIB_ID(*fpid.split(":")))
    n = 0; f.mes_pads = []
    for r in range(rows):
        for c in range(cols):
            n += 1
            p = pcbnew.PAD(f); p.SetNumber(str(n)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
            p.SetShape(pcbnew.PAD_SHAPE_RECT if n == 1 else pcbnew.PAD_SHAPE_OVAL); p.SetSize(V(1.7, 1.7)); p.SetDrillSize(V(1.0, 1.0))
            p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(2.54 * c, 2.54 * r)); f.Add(p); f.mes_pads.append(p)
    m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KICAD9_3DMODEL_DIR}/" + modele; f.Add3DModel(m)
    return f
fp = connecteur("J30", "PILE 2x10 2,54 (PGND, DCBUS, CAN)", 2, 10, "Connector_PinHeader_2.54mm.3dshapes/PinHeader_2x10_P2.54mm_Vertical.wrl",
                "Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical")
b.Add(fp)
PADS = fp.mes_pads
fp.SetPosition(V(80.706, 104.6))
fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False)
fp.Move(V(0.0, 21.76))      # apres retournement les rangees vont vers -y : pad (c, r) en x 80,706 + 2,54 c, y 126,36 - 2,54 r
NET = {0: ("GND", "GND"), 1: ("CAN_L_1", "CAN_H_1")}
for i, p in enumerate(PADS):
    c, r = i % 2, i // 2
    n = NET[r][c] if r in NET else ("DCBUS" if r <= 5 else "PGND")
    p.SetNet(b.FindNet(n))
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT A OK"); raise SystemExit
# ---- 3. degagement des remplissages des autres nets (meme methode que r05)
clr = 0.3; ncut = 0
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().CuStack():
        fill = z.GetFilledPolysList(l)
        if fill.OutlineCount() == 0: continue
        hole = pcbnew.SHAPE_POLY_SET(); n = 0
        for p in PADS:
            if p.GetNetCode() == z.GetNetCode(): continue
            pp = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(pp, l, 0, FM(0.01), pcbnew.ERROR_OUTSIDE)
            inter = pcbnew.SHAPE_POLY_SET(fill); inter.Unfracture(); inter.BooleanIntersection(pp)
            if inter.Area() < 1e10: continue
            p.TransformShapeToPolygon(hole, l, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE)
            p.TransformHoleToPolygon(hole, FM(clr), FM(0.01), pcbnew.ERROR_OUTSIDE); n += 1
        if n:
            new = pcbnew.SHAPE_POLY_SET(fill); new.Unfracture(); new.BooleanSubtract(hole); new.Fracture()
            z.SetFilledPolysList(l, new); ncut += 1
            print(f"  degage {z.GetNetname()} sur {b.GetLayerName(l)} ({n} broches)")
print("remplissages degages", ncut)
# ---- 4. repere
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.7, 0.7)); s.SetTextThickness(FM(0.1))
s.SetText("r06 : XT60 J9 retiree. Pile -> carte de controle : J30 2x8 (8 PGND cote USB-C, 8 DCBUS) + CAN par J3 (3 CAN_H, 4 CAN_L)")
s.SetPosition(V(150.0, 76.5)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
