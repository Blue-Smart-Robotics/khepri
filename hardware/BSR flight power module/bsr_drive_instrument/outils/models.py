import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
from collections import defaultdict
miss = defaultdict(list); ext = defaultdict(list)
for f in b.GetFootprints():
    ms = list(f.Models())
    fp = f.GetFPIDAsString()
    if not ms: miss[fp].append(f.GetReference())
    else:
        for m in ms:
            e = m.m_Filename.rsplit(".", 1)[-1].lower()
            if e not in ("step", "stp", "wrl"): ext[(fp, m.m_Filename)].append(f.GetReference())
print("SANS MODELE"); [print(" ", k, len(v), v[:6]) for k, v in sorted(miss.items(), key=lambda x: -len(x[1]))]
print("MODELE NON STEP"); [print(" ", k, v[:6]) for k, v in ext.items()]
print("RESULT OK")
