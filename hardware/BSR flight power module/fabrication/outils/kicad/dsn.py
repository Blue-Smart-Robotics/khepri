"""kc python3 dsn.py in.kicad_pcb out.dsn [lock] : exporte le DSN, pistes existantes verrouillees si 'lock'"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
if "lock" in sys.argv[3:]:
    for t in b.GetTracks(): t.SetLocked(True)
print(pcbnew.ExportSpecctraDSN(b, sys.argv[2]))
