"""Triangule chaque feuille : instr.npz (listes concaténées) — une seule triangulation par forme de base, transformée"""
import sys, json, time, numpy as np
sys.path.insert(0, "/home/claude/work/asm")
import lib3d
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
def tri(shape, defl=0.08, ang=0.35):
    BRepMesh_IncrementalMesh(shape, defl, False, ang, False)
    V, F = [], []; n0 = 0
    e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current()) if hasattr(TopoDS, "Face") else TopoDS.Face_s(e.Current()); loc = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, loc)
        if t is not None:
            tr = loc.Transformation(); rev = f.Orientation() == TopAbs_REVERSED
            P = [t.Node(i).Transformed(tr) for i in range(1, t.NbNodes()+1)]
            V += [(p.X(), p.Y(), p.Z()) for p in P]
            for i in range(1, t.NbTriangles()+1):
                a, b, c = t.Triangle(i).Get() if not hasattr(t.Triangle(i), "Value") else (t.Triangle(i).Value(1), t.Triangle(i).Value(2), t.Triangle(i).Value(3))
                F.append((n0+a-1, n0+c-1, n0+b-1) if rev else (n0+a-1, n0+b-1, n0+c-1))
            n0 += t.NbNodes()
        e.Next()
    return np.array(V, dtype=np.float32).reshape(-1, 3), np.array(F, dtype=np.int32).reshape(-1, 3)
if __name__ == "__main__":
    pre = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/asm/instr"
    L = lib3d.load(pre); t0 = time.time(); VV, FF, vo, fo = [], [], [0], [0]
    for i, x in enumerate(L):
        v, f = tri(x["shape"]); VV.append(v); FF.append(f); vo.append(vo[-1]+len(v)); fo.append(fo[-1]+len(f))
        if i % 200 == 0: print(i, round(time.time()-t0), vo[-1], fo[-1], flush=True)
    np.savez(pre + "_mesh.npz", V=np.concatenate(VV), F=np.concatenate(FF), vo=np.array(vo), fo=np.array(fo)); print("fin", round(time.time()-t0), vo[-1], fo[-1])
