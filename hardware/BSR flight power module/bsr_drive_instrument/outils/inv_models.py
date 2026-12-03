"""Inventaire des modeles 3D : pour chaque empreinte, nom, valeur, face, taille des pastilles, modeles et existence."""
import pcbnew, sys, os, json, collections
b = pcbnew.LoadBoard(sys.argv[1]); TM = pcbnew.ToMM
ENV = {"KICAD9_3DMODEL_DIR": r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\3dmodels",
       "KIPRJMOD": os.path.dirname(os.path.abspath(sys.argv[1]))}
def res(fn):
    for k, v in ENV.items(): fn = fn.replace("${%s}" % k, v)
    fn = fn.replace("/", "\\")
    if not os.path.isabs(fn): fn = os.path.join(ENV["KIPRJMOD"], fn)
    for ext in ("", ".step", ".stp"):
        if os.path.exists(fn): return True
        alt = os.path.splitext(fn)[0] + ".step"
        if os.path.exists(alt): return True
    return False
out = []
for f in list(b.GetFootprints()):
    name = str(f.GetFPID().GetLibItemName()); lib = str(f.GetFPID().GetLibNickname())
    pads = list(f.Pads())
    xs = [TM(p.GetPosition().x) for p in pads] or [0]; ys = [TM(p.GetPosition().y) for p in pads] or [0]
    ms = [(m.m_Filename, res(m.m_Filename), m.m_Show) for m in f.Models()]
    out.append(dict(ref=f.GetReference(), val=f.GetValue(), lib=lib, fp=name, side="B" if f.IsFlipped() else "F", n=len(pads),
                    w=round(max(xs) - min(xs), 2), h=round(max(ys) - min(ys), 2), models=ms))
json.dump(out, open(sys.argv[1] + ".models.json", "w"), indent=0)
bad = [o for o in out if not any(ok for _, ok, _ in o["models"])]
print("empreintes", len(out), "sans modele valide", len(bad))
c = collections.Counter((o["fp"]) for o in bad)
for k, v in c.most_common(80): print(v, k)
print("RESULT OK")
