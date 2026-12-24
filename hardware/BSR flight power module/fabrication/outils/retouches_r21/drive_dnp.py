import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1]); f = k.fp("J2"); f.SetDNP(True); f.SetExcludedFromPosFiles(True); f.SetValue("SWD 1x6 - NON MONTE (touche le dissipateur)"); k.b.Save(sys.argv[2]); print("ok", f.IsDNP())
