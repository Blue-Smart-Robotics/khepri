"""kc python3 mklib.py sortie.pretty carte1.kicad_pcb … : extrait les empreintes des bibliotheques non KiCad"""
import pcbnew, sys, os
out = sys.argv[1]; std = {d[:-7] for d in os.listdir("/usr/share/kicad/footprints") if d.endswith(".pretty")}; seen = {}
for p in sys.argv[2:]:
    b = pcbnew.LoadBoard(p)
    for f in b.GetFootprints():
        l = str(f.GetFPID().GetLibNickname()); n = str(f.GetFPID().GetLibItemName())
        if l in std: continue
        seen.setdefault((l, n), []).append((os.path.basename(p), f.GetReference()))
for k, v in sorted(seen.items()): print(k, v[:6], len(v))
