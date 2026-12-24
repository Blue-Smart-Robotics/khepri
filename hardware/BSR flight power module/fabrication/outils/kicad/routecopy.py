"""kc python3 routecopy.py in out.kicad_pcb NET1,NET2,… : copie de routage, zones de puissance interdites aux pistes et vias, pistes verrouillees ; exporte out.dsn"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); pw = set(sys.argv[3].split(","))
for z in list(b.Zones()):
    if not z.GetIsRuleArea() and str(z.GetNetname()) in pw:
        k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetLayerSet(z.GetLayerSet()); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        try: k.SetDoNotAllowZoneFills(False)
        except AttributeError: k.SetDoNotAllowCopperPour(False)
        k.Outline().NewOutline(); o = z.Outline().Outline(0)
        for i in range(o.PointCount()): k.Outline().Append(o.CPoint(i).x, o.CPoint(i).y)
        b.Add(k)
if len(sys.argv) > 4:
    for z in list(b.Zones()):
        if not z.GetIsRuleArea(): b.Delete(z)
for t in b.GetTracks(): t.SetLocked(True)
b.Save(sys.argv[2]); print(pcbnew.ExportSpecctraDSN(b, sys.argv[2].replace(".kicad_pcb", ".dsn")))
