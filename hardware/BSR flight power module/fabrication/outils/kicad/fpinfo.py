"""kc python3 fpinfo.py lib nom : pastilles, encombrement, 3D"""
import pcbnew, sys
f = pcbnew.FootprintLoad(sys.argv[1] if "/" in sys.argv[1] else "/usr/share/kicad/footprints/"+sys.argv[1]+".pretty", sys.argv[2]); mm = pcbnew.ToMM
for p in f.Pads(): print(p.GetNumber(), [round(mm(v), 3) for v in (p.GetPosition().x, p.GetPosition().y, p.GetSize(pcbnew.F_Cu).x, p.GetSize(pcbnew.F_Cu).y, p.GetDrillSize().x)], p.GetAttribute())
for l in (pcbnew.F_CrtYd, pcbnew.F_Fab, pcbnew.F_SilkS):
    b = None
    for g in f.GraphicalItems():
        if g.GetLayer() == l and g.GetClass() == "PCB_SHAPE": bb = g.GetBoundingBox(); b = [min(b[0], bb.GetX()), min(b[1], bb.GetY()), max(b[2], bb.GetRight()), max(b[3], bb.GetBottom())] if b else [bb.GetX(), bb.GetY(), bb.GetRight(), bb.GetBottom()]
    print(pcbnew.LayerName(l), [round(mm(v), 2) for v in b] if b else None)
print([m.m_Filename for m in f.Models()], f.GetLibDescription()[:200])
