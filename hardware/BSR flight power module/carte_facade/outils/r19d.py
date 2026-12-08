"""r19d : valeur de SW101 et net de sa borne 1 alignés sur le schéma (parité). Arguments : carte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
f = {x.GetReference(): x for x in b.GetFootprints()}["SW101"]
f.SetValue("ARRET / SOL / VOL  C&K 7211 K12 AV2")
n = pcbnew.NETINFO_ITEM(b, "unconnected-(SW101A-A1-Pad1)"); b.Add(n)
for p in f.Pads():
    if p.GetNumber() == "1": p.SetNet(b.FindNet("unconnected-(SW101A-A1-Pad1)"))
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
