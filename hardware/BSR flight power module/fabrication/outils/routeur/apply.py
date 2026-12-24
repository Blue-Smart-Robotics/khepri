"""kc python3 apply.py in.kicad_pcb routes.txt entree.txt.nets.json out.kicad_pcb [NETS a deposer,…]"""
import pcbnew, sys, json, fnmatch
from pcbnew import FromMM, VECTOR2I
b = pcbnew.LoadBoard(sys.argv[1]); nm = json.load(open(sys.argv[3])); cu = [l for l in b.GetEnabledLayers().CuStack()]; P = lambda x, y: VECTOR2I(FromMM(float(x)), FromMM(float(y)))
rip = [m for m in (sys.argv[5].split(",") if len(sys.argv) > 5 else []) if m]; k = 0
for t in list(b.GetTracks()):
    if any(fnmatch.fnmatchcase(str(t.GetNetname()), m) for m in rip): b.Delete(t); k += 1
nt = nv = 0; F = []
for l in open(sys.argv[2]):
    a = l.split()
    if a[0] == "T":
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(a[2], a[3])); t.SetEnd(P(a[4], a[5])); t.SetWidth(FromMM(float(a[6]))); t.SetLayer(cu[int(a[1])]); t.SetNetCode(b.FindNet(nm[a[7]]).GetNetCode()); b.Add(t); nt += 1
    elif a[0] == "V":
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(a[1], a[2])); v.SetDrill(FromMM(float(a[4]))); v.SetWidth(FromMM(float(a[3]))); v.SetNetCode(b.FindNet(nm[a[5]]).GetNetCode()); b.Add(v); nv += 1
    elif a[0] == "F": F.append(a[2])
b.Save(sys.argv[4]); print(k, "deposees ;", nt, "pistes,", nv, "vias ajoutes ; incomplets :", F)
