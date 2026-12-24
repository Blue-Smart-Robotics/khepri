"""kc python3 refill.py in.kicad_pcb out.kicad_pcb"""
import pcbnew, sys, time
b = pcbnew.LoadBoard(sys.argv[1]); t = time.time(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); print("rempli", round(time.time()-t, 1))
