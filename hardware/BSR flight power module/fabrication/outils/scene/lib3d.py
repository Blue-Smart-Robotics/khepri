"""Chargement rapide : L = load(prefix) -> liste de dict(path,color,bbox,nsol,shape)"""
import json
from OCP.BinTools import BinTools
from OCP.TopoDS import TopoDS_Shape, TopoDS_Iterator
def load(prefix="/home/claude/work/asm/instr"):
    s = TopoDS_Shape(); BinTools.Read_s(s, prefix + ".bbrep"); M = json.load(open(prefix + ".json"))
    it = TopoDS_Iterator(s); k = 0
    while it.More(): M[k]["shape"] = it.Value(); k += 1; it.Next()
    return M
