import pcbnew
b=pcbnew.LoadBoard("/home/claude/work/portee/pmp.b.kicad_pcb")
for z in b.Zones():
    if z.GetIsRuleArea() and str(z.GetZoneName()).startswith("Portee_"): z.SetDoNotAllowFootprints(False)
b.Save("/home/claude/work/portee/pmp.c0.kicad_pcb")
