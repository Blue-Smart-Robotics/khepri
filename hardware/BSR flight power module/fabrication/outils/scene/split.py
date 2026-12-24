import sys, time, json
sys.path.insert(0, "/home/claude/work/asm")
import asm
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.TCollection import TCollection_ExtendedString
from OCP.BinTools import BinTools
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
def step_leaves(path):
    app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(TCollection_ExtendedString("BinXCAF"))
    app.NewDocument(TCollection_ExtendedString("BinXCAF"), doc)
    rd = STEPCAFControl_Reader(); rd.SetNameMode(True); rd.SetColorMode(True); rd.ReadFile(path); rd.Transfer(doc)
    asm._keep = getattr(asm, "_keep", []) + [(app, doc, rd)]
    return asm.tree(doc)
if __name__ == "__main__":
    t = time.time(); L = step_leaves(sys.argv[1]); print(len(L), "feuilles", round(time.time()-t))
    B = BRep_Builder(); C = TopoDS_Compound(); B.MakeCompound(C); meta = []
    for x in L:
        B.Add(C, x["shape"]); meta.append({"path": x["path"], "color": x["color"], "bbox": asm.bbox(x["shape"]), "nsol": asm.nsolids(x["shape"])})
    BinTools.Write_s(C, sys.argv[2] + ".bbrep"); json.dump(meta, open(sys.argv[2] + ".json", "w"))
    print("ok", round(time.time()-t))
