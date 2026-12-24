import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); f=b.FindFootprintByReference(sys.argv[2]); mm=pcbnew.ToMM
print(f.GetFPIDAsString(), f.GetOrientationDegrees(), f.IsFlipped(), [round(mm(v),3) for v in (f.GetPosition().x,f.GetPosition().y)])
for p in list(f.Pads())[:3]: q=p.GetFPRelativePosition(); print(p.GetNumber(), round(mm(q.x),3), round(mm(q.y),3), round(mm(p.GetPosition().x),3), round(mm(p.GetPosition().y),3))
for m in f.Models(): print(m.m_Filename, (m.m_Offset.x,m.m_Offset.y,m.m_Offset.z), (m.m_Rotation.x,m.m_Rotation.y,m.m_Rotation.z), m.m_Show)
