"""r17 : SW103 (coupure propulsion) tourné d'un demi-tour autour de l'axe du canon (pcbnew, KiCad 9).

Remarque de D. Colin (7 déc.) : ON en haut sur la face avant. SW103 donnait COUPURE levier en haut. Tourné de 180°, ses
bornes 1 et 3 changent de place : levier en haut = commun relié à SW_PROP_MARCHE, levier en bas = SW_PROP_COUPE ; nets
inchangés. L'ergot de son anneau de verrouillage passe ainsi sous le canon (au-dessus, il tombait hors de la face).
Le capot rouge est retourné dans SolidWorks (charnière en bas : fermé, il tient le levier en haut, sur MARCHE).
Arguments : carte_facade.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); TM = pcbnew.ToMM
f = [x for x in b.GetFootprints() if x.GetReference() == "SW103"][0]
av = [(p.GetNumber(), round(TM(p.GetPosition().x), 3), round(TM(p.GetPosition().y), 3), p.GetNetname()) for p in f.Pads()]
f.SetOrientationDegrees((f.GetOrientationDegrees() + 180) % 360)
print("avant", av)
print("apres", [(p.GetNumber(), round(TM(p.GetPosition().x), 3), round(TM(p.GetPosition().y), 3), p.GetNetname()) for p in f.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
