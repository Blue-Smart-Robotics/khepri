"""r02 : variante instrument. Borniers a vis J14, J19 (phases) et J23 (DC) en DNP : cote MOSFET, au bord de la carte,
ils tomberaient contre le dissipateur ; les phases et le DC arrivent par les pastilles a cosse M3 (J11-J13, J16-J18,
J21, J22). Corrige aussi l'orientation du modele 3D de J3 (en-tete 1x20 au dos)."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    r = f.GetReference()
    if r in ("J14", "J19", "J23"):
        f.SetDNP(True); f.SetExcludedFromBOM(True); print("DNP", r)
    if r == "J3":
        for m in f.Models():
            m.m_Rotation = pcbnew.VECTOR3D(m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z + 180.0)
            print("J3 rotation", m.m_Rotation.z)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
