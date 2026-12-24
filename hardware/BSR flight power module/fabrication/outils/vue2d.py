# -*- coding: utf-8 -*-
"""Vues 2D (lignes vues / cachees) par HLR OpenCascade"""
import sys; sys.path[:0] = ["/home/claude/work/fab/outils"]
from orientation import *
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
def lignes(c, tol=0.05):
    O = []
    if c is None or c.IsNull(): return O
    BRepLib.BuildCurves3d_s(c); e = TopExp_Explorer(c, TopAbs_EDGE)
    while e.More():
        a = BRepAdaptor_Curve(TopoDS.Edge(e.Current())); e.Next(); q = GCPnts_QuasiUniformDeflection(a, tol)
        if q.IsDone(): O.append(np.array([(q.Value(i).X(), q.Value(i).Y()) for i in range(1, q.NbPoints()+1)]))
    return O
def vue(s, n, u):
    """n : direction de l'observateur vers... (normale du plan, vers l'observateur) ; u : axe horizontal de la vue. -> (vues, cachees) en coordonnees (p.u, p.(n x u))"""
    A = HLRBRep_Algo(); A.Add(s); A.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*u)))); A.Update(); A.Hide(); T = HLRBRep_HLRToShape(A); V, C = [], []
    for f in (T.VCompound, T.Rg1LineVCompound, T.OutLineVCompound):
        try: V += lignes(f())
        except Exception: pass
    for f in (T.HCompound, T.OutLineHCompound):
        try: C += lignes(f())
        except Exception: pass
    return V, C
