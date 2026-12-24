# -*- coding: utf-8 -*-
"""Drive : retire les vias perces dans (ou a moins de 0,15 mm de) le trou metallise d'une borne du meme net
   (REDCUBE deplacees en y 124,5, trous des borniers non montes)
   usage : drive_vias.py entree.kicad_pcb sortie.kicad_pcb"""
import pcbnew, sys, math
from pcbnew import ToMM as mm
b = pcbnew.LoadBoard(sys.argv[1])
T = [(mm(p.GetPosition().x), mm(p.GetPosition().y), max(mm(p.GetDrillSizeX()), mm(p.GetDrillSizeY()))/2, p.GetNetCode(), f.GetReference())
     for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSizeX() > 0]
n = 0
for t in list(b.GetTracks()):
    if t.GetClass() != "PCB_VIA": continue
    x, y, r = mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetDrillValue())/2
    for X, Y, R, c, ref in T:
        if math.hypot(x-X, y-Y)-r-R < 0.15:
            assert c == t.GetNetCode(), (ref, x, y)
            print("via", t.GetNetname(), round(x, 2), round(y, 2), "->", ref); b.Delete(t); n += 1; break
print("retires", n)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
