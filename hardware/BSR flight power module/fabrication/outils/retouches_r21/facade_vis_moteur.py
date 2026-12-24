# trous des 3 vis M1,6 du moteur : 1,7 -> 1,9 mm (jeu moyen ISO 273 plus la tolerance de percage) ; le cuivre ne change pas
import gc; gc.disable()
import pcbnew, os
p="/home/claude/khepri/hardware/BSR flight power module/carte_facade/carte_facade.kicad_pcb"; b=pcbnew.LoadBoard(p)
for r in ("H105","H106","H107"):
    for a in b.FindFootprintByReference(r).Pads(): a.SetDrillSize(pcbnew.VECTOR2I(1900000,1900000))
b.Save(p); os._exit(0)
