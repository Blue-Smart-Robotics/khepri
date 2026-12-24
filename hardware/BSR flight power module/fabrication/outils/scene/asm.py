"""Accès à l'assemblage (instr.xbf) : arbre, feuilles, formes placées"""
import sys, time
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool, XCAFDoc_ColorTool, XCAFDoc_ColorType
from OCP.BinXCAFDrivers import BinXCAFDrivers
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.Quantity import Quantity_Color
def load(path="/home/claude/work/asm/instr.xbf"):
    app = XCAFApp_Application.GetApplication_s(); BinXCAFDrivers.DefineFormat_s(app)
    doc = TDocStd_Document(TCollection_ExtendedString("BinXCAF"))
    app.Open(TCollection_ExtendedString(path), doc)
    globals().setdefault("_keep", []).append((app, doc))
    return doc
def name(l):
    n = TDataStd_Name()
    return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), n) else ""
def tree(doc):
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    out = []
    def rec(l, loc, path, depth):
        ref = TDF_Label()
        nm = name(l); cur = l
        if XCAFDoc_ShapeTool.IsReference_s(l):
            loc = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); XCAFDoc_ShapeTool.GetReferredShape_s(l, ref); cur = ref
        p = path + [(nm, name(cur))]
        if XCAFDoc_ShapeTool.IsAssembly_s(cur):
            ch = TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(cur, ch, False)
            for i in range(1, ch.Length()+1): rec(ch.Value(i), loc, p, depth+1)
        else:
            s = XCAFDoc_ShapeTool.GetShape_s(cur).Moved(loc)
            col = Quantity_Color(); c = None
            for t in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
                if XCAFDoc_ColorTool.GetColor_s(cur, t, col): c = (col.Red(), col.Green(), col.Blue()); break
            out.append({"path": p, "shape": s, "color": c, "label": cur})
    for i in range(1, roots.Length()+1): rec(roots.Value(i), TopLoc_Location(), [], 0)
    return out
def bbox(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False) if False else BRepBndLib.Add_s(s, b); 
    if b.IsVoid(): return None
    p, q = b.CornerMin(), b.CornerMax(); return (round(p.X(),3), round(p.Y(),3), round(p.Z(),3), round(q.X(),3), round(q.Y(),3), round(q.Z(),3))
def nsolids(s):
    e = TopExp_Explorer(s, TopAbs_SOLID); n = 0
    while e.More(): n += 1; e.Next()
    return n
if __name__ == "__main__":
    t = time.time(); d = load(); L = tree(d); print(len(L), "feuilles", round(time.time()-t))
    import collections
    top = collections.OrderedDict()
    for x in L:
        k = x["path"][1][0] if len(x["path"]) > 1 else x["path"][0][0]
        top.setdefault(k, []).append(x)
    for k, v in top.items():
        bbs = [bbox(x["shape"]) for x in v]; bbs = [b for b in bbs if b]
        bb = [min(b[i] for b in bbs) for i in range(3)] + [max(b[i] for b in bbs) for i in range(3, 6)] if bbs else None
        print(f"{k[:52]:<53}{len(v):>5} x[{bb[0]:.1f},{bb[3]:.1f}] y[{bb[1]:.1f},{bb[4]:.1f}] z[{bb[2]:.1f},{bb[5]:.1f}]" if bb else (k, len(v)))
