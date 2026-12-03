"""PMP r08 (etape d) : avec les vrais modeles 3D, trois condensateurs de 12,8 mm de la PMP touchaient L16, l'ESP32 et
J3C de la carte de controle -> PMP avancee de 12 mm (tout le contenu du fichier glisse de -12 mm en Y, le repere reste
commun avec la carte de controle). Entretoises vers la carte de controle sur H3, H6 (inchanges) et HM1, HM2 (nouveaux,
l'avant de la PMP est plein de composants). JB3 (BAT) en (157,5 ; 156,0), JB4 (GND) en (137,0 ; 160,0)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
FPS = list(b.GetFootprints()); TRK = list(b.GetTracks()); ZON = list(b.Zones()); DRW = list(b.GetDrawings())
for f in FPS:
    if f.GetReference() in ("HP3", "HP6", "HPAV"): b.Remove(f); print(f.GetReference(), "retire")
FPS = [f for f in FPS if f.GetReference() not in ("HP3", "HP6", "HPAV")]
D = V(0, -12.0)
for it in FPS + TRK + ZON + DRW: it.Move(D)
print("contenu decale de -12 mm en Y :", len(FPS), len(TRK), len(ZON), len(DRW))
for f in FPS:
    if f.GetReference() == "JB3": f.SetPosition(V(157.5, 156.0))
    if f.GetReference() == "JB4": f.SetPosition(V(137.0, 160.0))
for ref, xy in (("HP3", (166.5, 157.29)), ("HP6", (148.1, 147.29)), ("HM1", (136.0, 126.0)), ("HM2", (160.0, 126.0))):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue("MountingHole_3.2mm_M3 (entretoise F-F 15 mm Wurth 970150321)")
    f.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3")); f.SetPosition(V(*xy))
    p = pcbnew.PAD(f); p.SetNumber(""); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(3.2, 3.2)); p.SetDrillSize(V(3.2, 3.2)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(V(*xy)); f.Add(p); b.Add(f); print(ref, xy)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT D OK")
