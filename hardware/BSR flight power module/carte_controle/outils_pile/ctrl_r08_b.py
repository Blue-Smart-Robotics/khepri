"""Carte de controle r08 (etape b) : trou avant HCAV (134,5 ; 33,0) pour l'entretoise de 15 mm vers la PMP retournee."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
f = pcbnew.FOOTPRINT(b); f.SetReference("HCAV"); f.SetValue("MountingHole_3.2mm_M3 (entretoise 15 mm vers la PMP)")
f.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3")); f.SetPosition(V(134.5, 33.0))
p = pcbnew.PAD(f); p.SetNumber(""); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
p.SetSize(V(3.2, 3.2)); p.SetDrillSize(V(3.2, 3.2)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(V(134.5, 33.0)); f.Add(p); b.Add(f)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT B OK")
