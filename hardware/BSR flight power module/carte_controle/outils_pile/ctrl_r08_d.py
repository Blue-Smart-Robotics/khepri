"""Carte de controle r08 (etape d) : HCAV retire (la PMP avancee de 12 mm a des composants a cet endroit) ; trous
HM1 (136 ; 126) et HM2 (160 ; 126) pour les entretoises F-F 15 mm vers la PMP (avec H3 et H6)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
for f in [g for g in list(b.GetFootprints()) if g.GetReference() == "HCAV"]: b.Remove(f); print("HCAV retire")
for ref, xy in (("HM1", (136.0, 126.0)), ("HM2", (160.0, 126.0))):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue("MountingHole_3.2mm_M3 (entretoise F-F 15 mm vers la PMP)")
    f.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3")); f.SetPosition(V(*xy))
    p = pcbnew.PAD(f); p.SetNumber(""); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(3.2, 3.2)); p.SetDrillSize(V(3.2, 3.2)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(V(*xy)); f.Add(p); b.Add(f); print(ref, xy)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT D OK")
