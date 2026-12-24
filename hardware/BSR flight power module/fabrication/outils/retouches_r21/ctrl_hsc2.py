# -*- coding: utf-8 -*-
"""carte de controle r22 : la cour de U26 est ramenee au corps et aux pastilles, les embouts passent 3,5 mm au-dessus de U20 / U23"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; F = pcbnew.FromMM; f = b.FindFootprintByReference("U26"); c = f.GetPosition(); n = 0
for g in list(f.GraphicalItems()):
    if g.GetLayer() == pcbnew.F_CrtYd: print(g.GetShapeStr() if hasattr(g, "GetShapeStr") else "", [round(mm(v), 2) for v in (g.GetStart().x, g.GetStart().y, g.GetEnd().x, g.GetEnd().y)]); f.Remove(g); n += 1
s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_RECT); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(F(.05)); s.SetStart(pcbnew.VECTOR2I(c.x-F(6.95), c.y-F(5.4))); s.SetEnd(pcbnew.VECTOR2I(c.x+F(6.95), c.y+F(5.4))); f.Add(s)
pcbnew.SaveBoard(sys.argv[2], b)
