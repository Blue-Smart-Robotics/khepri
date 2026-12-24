"""kpy modele3d.py entree.kicad_pcb sortie.kicad_pcb REF=chemin [REF=chemin…] : remplace le modele 3D d'une empreinte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for a in sys.argv[3:]:
    r, p = a.split("=", 1); f = b.FindFootprintByReference(r); f.Models().clear()
    if p: m = pcbnew.FP_3DMODEL(); m.m_Filename = p; f.Models().push_back(m)
    print(r, p)
b.Save(sys.argv[2])
