import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    if f.GetReference() == "J3":
        ms = f.Models(); m0 = ms[0]
        m = pcbnew.FP_3DMODEL(); m.m_Filename = m0.m_Filename; m.m_Offset = pcbnew.VECTOR3D(0, 0, 0); m.m_Rotation = pcbnew.VECTOR3D(0, 0, 270.0)
        ms.clear(); ms.append(m); print("J3", [x.m_Rotation.z for x in f.Models()])
    if f.GetReference() in ("J14", "J19", "J23"): print(f.GetReference(), "DNP", f.IsDNP())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
