# pos.py carte x0 y0 x1 y1 : empreintes dont le centre est dans la boite
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); x0, y0, x1, y1 = map(float, sys.argv[2:6]); mm = pcbnew.ToMM
for f in b.GetFootprints():
    p = f.GetPosition(); x, y = mm(p.x), mm(p.y)
    if x0 <= x <= x1 and y0 <= y <= y1: print(f.GetReference(), "|", f.GetValue(), "|", f.GetFPIDAsString().split(":")[-1], "|", (round(x, 2), round(y, 2)), f.GetOrientationDegrees(), "B" if f.IsFlipped() else "F", "DNP" if f.IsDNP() else "", "|", [m.m_Filename.split("/")[-1] for m in f.Models()][:2], "|", ",".join(sorted({str(q.GetNetname()) for q in f.Pads()})[:6]))
