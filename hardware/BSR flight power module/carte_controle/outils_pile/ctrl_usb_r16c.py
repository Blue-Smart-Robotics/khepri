"""r16c : J30 (GH 4 à entrée latérale vers J29 de la BSR Drive) recalé au-dessus de la vraie position de J29 (pcbnew, KiCad 9).

r16b avait calé J30 sur la correspondance de repère de la pile r07 (y_carte = X_drive − 30,3489). Depuis r08 la carte de
contrôle est décalée de 16,45 mm : la correspondance actuelle, vérifiée sur les trous HD2 / HD7 et sur l'assemblage
SolidWorks, est x_carte = 38,9714 + y_drive ; y_carte = x_drive − 46,8011 (coordonnées KiCad des deux cartes).
J29 de la Drive (100,9 ; 101,0) se projette donc en (139,97 ; 54,10), et non en (139,97 ; 70,55). En (124 ; 70,55), J30
tombait en outre au-dessus de la barrette J3 de la Drive (ligne x 120,27 de cette carte).
J30 passe en (128,5 ; 54,10), même orientation (ouverture vers +x) : son corps reste à 4 mm de la ligne de J3, la fiche
sort vers J29, à 9 mm de lui ; dessous, côté Drive, seulement des CMS bas (U1, R1, R3, C50, C52).
Arguments : e_dolly.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
FP = {f.GetReference(): f for f in b.GetFootprints()}
f = FP["J30"]
print("J30 avant", round(TM(f.GetPosition().x), 2), round(TM(f.GetPosition().y), 2), f.GetOrientationDegrees())
f.SetPosition(pcbnew.VECTOR2I(FM(128.5), FM(54.10)))
print("PADS J30", [(p.GetNumber(), round(TM(p.GetPosition().x), 3), round(TM(p.GetPosition().y), 3), p.GetNetname()) for p in f.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
