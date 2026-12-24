"""kc python3 savefp.py lib.pretty carte REF[=NOM] … : enregistre des empreintes de carte dans une bibliotheque (face avant, 0 deg, sans net)"""
import pcbnew, sys, os
lib, brd = sys.argv[1:3]; b = pcbnew.LoadBoard(brd); os.makedirs(lib, exist_ok=True)
for a in sys.argv[3:]:
    r, _, n = a.partition("="); f = pcbnew.FOOTPRINT(b.FindFootprintByReference(r))
    if f.IsFlipped(): f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(0); f.SetPosition(pcbnew.VECTOR2I(0, 0)); n = n or str(f.GetFPID().GetLibItemName())
    for p in f.Pads(): p.SetNetCode(0)
    f.SetReference("REF**"); f.SetValue(n); f.SetPath(pcbnew.KIID_PATH()); f.SetFPIDAsString(n); f.SetDNP(False)
    for x in ("MPN",):
        if f.HasField(x): f.RemoveField(x) if hasattr(f, "RemoveField") else None
    pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP).FootprintSave(os.path.abspath(lib), f); print(n, [(p.GetNumber(), round(pcbnew.ToMM(p.GetPosition().x), 2), round(pcbnew.ToMM(p.GetPosition().y), 2)) for p in f.Pads()][:8])
