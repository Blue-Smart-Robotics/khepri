import sys; sys.path[:0] = ["/home/claude/work/cad"]
from cad import *
def orig(n):
    from OCP.BRep import BRep_Builder; s = TopoDS_Shape(); BRepTools.Read_s(s, f"/home/claude/work/cad3/orig/{n}.brep", BRep_Builder()); return s
def verts(s):
    from OCP.TopAbs import TopAbs_VERTEX
    e = TopExp_Explorer(s, TopAbs_VERTEX); o = set()
    while e.More(): p = BRep_Tool.Pnt_s(TopoDS.Vertex(e.Current())); o.add((round(p.X(), 3), round(p.Y(), 3), round(p.Z(), 3))); e.Next()
    return sorted(o)
