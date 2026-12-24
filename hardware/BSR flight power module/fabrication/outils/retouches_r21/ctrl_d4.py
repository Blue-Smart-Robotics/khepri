# -*- coding: utf-8 -*-
"""D4 en LED 0603 : AR_B1 repasse entre les deux pastilles, D4-A redessine, via GND trop proche retire"""
import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import K, P; import pcbnew
k = K(sys.argv[1]); n = 0
for t in list(k.b.GetTracks()):
    a, c = t.GetStart(), t.GetEnd(); m = str(t.GetNetname())
    if m in ("AR_B1", "Net-(D4-A)"): k.b.Delete(t); n += 1
    elif m == "GND" and t.GetClass() == "PCB_VIA" and abs(pcbnew.ToMM(a.x)-126.0) < .02 and abs(pcbnew.ToMM(a.y)-111.85) < .02: k.b.Delete(t); n += 1
print("retires", n)
k.tr("AR_B1", "F", 0.2, (123.91, 108.8), (124.1, 109.0), (124.425, 109.325), (124.425, 110.3), (124.6, 110.475), (126.675, 110.475), (127.7, 111.5), (127.7, 111.75))
k.tr("Net-(D4-A)", "F", 0.2, (123.55, 110.0), (123.8, 110.25), (123.8, 110.6), (124.35, 111.15), (124.46, 111.2625), (125.3, 111.2625))
pcbnew.SaveBoard(sys.argv[1], k.b)
