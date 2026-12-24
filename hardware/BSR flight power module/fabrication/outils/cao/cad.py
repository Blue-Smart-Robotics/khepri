# -*- coding: utf-8 -*-
"""Petite boite a outils CAO sur OpenCascade (OCP 8), en mm."""
import math, numpy as np
from OCP.gp import gp_Pnt, gp_Dir, gp_Vec, gp_Ax1, gp_Ax2, gp_Trsf, gp_Pln, gp_Circ, gp_Ax3
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeRevol, BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut, BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_Copy
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet, BRepFilletAPI_MakeChamfer
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool, BRep_Builder
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_EDGE, TopAbs_SOLID, TopAbs_REVERSED, TopAbs_SHELL
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Compound, TopoDS_Shape, TopoDS_Iterator
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepTools import BRepTools
from OCP.BinTools import BinTools
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.Geom import Geom_BSplineCurve
from OCP.GeomAPI import GeomAPI_PointsToBSpline
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell, BRepOffsetAPI_MakePipe
import contextlib, os
@contextlib.contextmanager
def silence():
    import sys; sys.stdout.flush(); a = os.dup(1); n = os.open(os.devnull, os.O_WRONLY); os.dup2(n, 1)
    try: yield
    finally: os.dup2(a, 1); os.close(a); os.close(n)
P = lambda p: gp_Pnt(*map(float, p)); V = lambda p: gp_Vec(*map(float, p)); Dr = lambda p: gp_Dir(*map(float, p))
def box(x0, y0, z0, x1, y1, z1): return BRepPrimAPI_MakeBox(P((min(x0, x1), min(y0, y1), min(z0, z1))), P((max(x0, x1), max(y0, y1), max(z0, z1)))).Shape()
def cyl(c, d, r, h): return BRepPrimAPI_MakeCylinder(gp_Ax2(P(c), Dr(d)), float(r), float(h)).Shape()
def cone(c, d, r1, r2, h): return BRepPrimAPI_MakeCone(gp_Ax2(P(c), Dr(d)), float(r1), float(r2), float(h)).Shape()
def sphere(c, r): return BRepPrimAPI_MakeSphere(P(c), float(r)).Shape()
def _op(cls, a, b):
    o = cls(a, b); o.SetFuzzyValue(1e-5) if hasattr(o, "SetFuzzyValue") else None; o.Build(); return o.Shape()
def fuse(a, *B):
    for b in B: a = _op(BRepAlgoAPI_Fuse, a, b)
    return a
def cut(a, *B):
    for b in B: a = _op(BRepAlgoAPI_Cut, a, b)
    return a
def common(a, b): return _op(BRepAlgoAPI_Common, a, b)
def unify(s): u = ShapeUpgrade_UnifySameDomain(s, True, True, False); u.Build(); return u.Shape()
def move(s, x=0, y=0, z=0): t = gp_Trsf(); t.SetTranslation(V((x, y, z))); return BRepBuilderAPI_Transform(s, t, True).Shape()
def rot(s, axis, deg, c=(0, 0, 0)): t = gp_Trsf(); t.SetRotation(gp_Ax1(P(c), Dr(axis)), math.radians(deg)); return BRepBuilderAPI_Transform(s, t, True).Shape()
def mirror(s, c, n): t = gp_Trsf(); t.SetMirror(gp_Ax2(P(c), Dr(n))); return BRepBuilderAPI_Transform(s, t, True).Shape()
def matrix(s, M):
    t = gp_Trsf(); M = np.asarray(M, float); t.SetValues(*[float(v) for v in M[:3, :4].reshape(-1)]); return BRepBuilderAPI_Transform(s, t, True).Shape()
def face(pts, holes=()):
    """face plane d'un polygone 3D ; trous = polygones"""
    m = BRepBuilderAPI_MakePolygon()
    for p in pts: m.Add(P(p))
    m.Close(); f = BRepBuilderAPI_MakeFace(m.Wire(), True)
    for h in holes:
        w = BRepBuilderAPI_MakePolygon()
        for p in h: w.Add(P(p))
        w.Close(); q = w.Wire(); q.Reverse(); f.Add(q)
    return f.Face()
def prism(pts, d): return BRepPrimAPI_MakePrism(face(pts), V(d)).Shape()
def poly(pts2, axis, a, b):
    """prisme d'un contour 2D : axis z -> (x,y), y -> (x,z), x -> (y,z), de a a b"""
    k = {"z": lambda u, v, w: (u, v, w), "y": lambda u, v, w: (u, w, v), "x": lambda u, v, w: (w, u, v)}[axis]; d = {"z": (0, 0, 1), "y": (0, 1, 0), "x": (1, 0, 0)}[axis]
    return prism([k(u, v, a) for u, v in pts2], tuple((b-a)*q for q in d))
def rrect(x0, y0, x1, y1, r, n=8):
    o = []
    for cx, cy, a0 in ((x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180), (x1-r, y0+r, 270)):
        for i in range(n+1): a = math.radians(a0+90*i/n); o.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return o
def slab(x0, y0, x1, y1, r, z0, z1):
    """plaque a coins arrondis (vrais arcs), selon z"""
    return fillet(box(x0, y0, z0, x1, y1, z1), min(r, 0.4999*min(abs(x1-x0), abs(y1-y0))), lambda b: b[5]-b[2] > 1e-6+0.5*abs(z1-z0) and b[3]-b[0] < 1e-3 and b[4]-b[1] < 1e-3) if r > 0 else box(x0, y0, z0, x1, y1, z1)
def bbox(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b, True) if hasattr(BRepBndLib, "Add_s") else BRepBndLib.Add(s, b); a, c = b.CornerMin(), b.CornerMax(); return [a.X(), a.Y(), a.Z(), c.X(), c.Y(), c.Z()]
def volume(s): g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
def centre(s): g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); c = g.CentreOfMass(); return (c.X(), c.Y(), c.Z())
def valide(s): return BRepCheck_Analyzer(s).IsValid()
def solids(s):
    o = []; e = TopExp_Explorer(s, TopAbs_SOLID)
    while e.More(): o.append(e.Current()); e.Next()
    return o
def edges(s):
    o = []; e = TopExp_Explorer(s, TopAbs_EDGE)
    while e.More(): o.append(TopoDS.Edge(e.Current())); e.Next()
    return o
def compound(L):
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
    for s in L: b.Add(c, s)
    return c
def fillet(s, r, sel):
    f = BRepFilletAPI_MakeFillet(s); n = 0; vu = []
    for e in edges(s):
        if any(e.IsSame(q) for q in vu): continue
        vu.append(e); b = bbox(e)
        if sel(b): f.Add(float(r), e); n += 1
    if not n: return s
    f.Build()
    if not f.IsDone(): print("conge impossible", r); return s
    return f.Shape()
def mesh(s, d=0.1, a=0.35):
    """triangles (n,3,3) orientes vers l'exterieur"""
    BRepMesh_IncrementalMesh(s, float(d), False, float(a), True); out = []; e = TopExp_Explorer(s, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face(e.Current()); L = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, L)
        if t is not None:
            T = L.Transformation(); n = t.NbNodes(); A = np.empty((n+1, 3))
            for i in range(1, n+1): p = t.Node(i).Transformed(T); A[i] = (p.X(), p.Y(), p.Z())
            m = t.NbTriangles(); I = np.empty((m, 3), int)
            for i in range(1, m+1): q = t.Triangle(i); I[i-1] = (q.Value(1), q.Value(2), q.Value(3))
            if f.Orientation() == TopAbs_REVERSED: I = I[:, ::-1]
            out.append(A[I])
        e.Next()
    return np.concatenate(out) if out else np.zeros((0, 3, 3))
def stl(s, path, d=0.05, a=0.2):
    T = mesh(s, d, a).astype("<f4"); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    R = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]); R["n"] = N; R["v"] = T
    with open(path, "wb") as f: f.write(b"KHEPRI".ljust(80, b" ")); f.write(np.uint32(len(T)).tobytes()); f.write(R.tobytes())
def spline(pts):
    from OCP.collections import Array1_gp_Pnt as A1
    a = A1(1, len(pts))
    for i, p in enumerate(pts): a.SetValue(i+1, P(p))
    return GeomAPI_PointsToBSpline(a, 3, 8, __import__("OCP.GeomAbs", fromlist=["x"]).GeomAbs_C2, 0.02).Curve()
def write_step(items, path):
    """items = [(nom, shape, (r,g,b) ou None), …] -> STEP AP214 nomme et colore"""
    from OCP.STEPCAFControl import STEPCAFControl_Writer; from OCP.TDocStd import TDocStd_Document; from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorGen, XCAFDoc_ColorSurf
    from OCP.TCollection import TCollection_ExtendedString; from OCP.TDataStd import TDataStd_Name; from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB; from OCP.XCAFApp import XCAFApp_Application
    from OCP.STEPControl import STEPControl_AsIs; from OCP.Interface import Interface_Static
    app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(TCollection_ExtendedString("XmlXCAF")); app.NewDocument(TCollection_ExtendedString("MDTV-XCAF"), doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for n, s, c in items:
        l = st.AddShape(s, False); TDataStd_Name.Set_s(l, TCollection_ExtendedString(n))
        if c: ct.SetColor(l, Quantity_Color(*[float(v) for v in c], Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
    STEPCAFControl_Writer(); Interface_Static.SetCVal_s("write.step.schema", "AP214IS"); Interface_Static.SetIVal_s("write.surfacecurve.mode", 0); w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True); 
    with silence(): w.Transfer(doc, STEPControl_AsIs); r = w.Write(path)
    return str(r).endswith('RetDone')
def read_step(path):
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    with silence(): r.ReadFile(path); r.TransferRoots()
    return r.OneShape()
