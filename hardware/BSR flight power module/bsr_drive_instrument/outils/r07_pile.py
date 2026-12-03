"""r07 (a partir de r05) : pile BSR Drive -> carte de controle tournee de 180 deg.
- J9 (XT60 2+4) retiree : la puissance monte par l'epine verticale du bus DC (coudes en cuivre visses sur les cartes).
- Les pistes qui ne servaient qu'a J9 (CAN et GND vers les broches 1 a 3) sont supprimees.
- Le CAN passe par J3 (barrette male 1x20 existante) : broches 1 a 5 (VCC non relie, GND, CAN_H, CAN_L, GND)
  recues par une barrette femelle 1x5 haute de 11 mm sous la carte de controle. Aucun autre changement."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
R = (79.0, 103.5, 87.0, 126.5)
inside = lambda p: R[0] <= TM(p.x) <= R[2] and R[1] <= TM(p.y) <= R[3]
f = b.FindFootprintByReference("J9")
if f: b.Remove(f); print("J9 retiree")
nt = 0
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_TRACK" and t.GetNetname() in ("GND", "CAN_H_1", "CAN_L_1") and t.GetLayer() == pcbnew.F_Cu:
        if inside(t.GetStart()) or inside(t.GetEnd()):
            b.Remove(t); nt += 1
print("pistes de J9 supprimees", nt)
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.7, 0.7)); s.SetTextThickness(FM(0.1))
s.SetText("r07 : XT60 J9 retiree (puissance par l'epine du bus DC). CAN vers la carte de controle par J3 broches 1-5 (femelle 1x5 haute 11 mm)")
s.SetPosition(V(150.0, 76.5)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
