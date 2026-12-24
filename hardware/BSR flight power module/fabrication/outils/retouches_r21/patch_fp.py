import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for z in b.Zones():
    if z.GetIsRuleArea() and str(z.GetZoneName()).startswith("Portee_"): z.SetDoNotAllowFootprints(False)
b.Save(sys.argv[2])
