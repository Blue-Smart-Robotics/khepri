import pcbnew, sys, os
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src, pcbnew.PCB_IO_MGR.ALTIUM_DESIGNER)
fp = list(b.GetFootprints()); tr = list(b.GetTracks()); nets = b.GetNetCount()
print("footprints", len(fp), "tracks+vias", len(tr), "nets", nets, "zones", b.GetAreaCount(), "layers", b.GetCopperLayerCount())
for f in fp:
    if f.GetReference() in ("J1","R84","R85","J11","J12","J13","J16","J17"):
        print(f.GetReference(), f.GetFPIDAsString(), pcbnew.ToMM(f.GetPosition()), "dessous" if f.IsFlipped() else "dessus")
pcbnew.SaveBoard(dst, b); print("RESULT saved", dst, os.path.getsize(dst))
