import sys; sys.path.insert(0, "/home/claude/work/lib")
from kb import *
k = K(sys.argv[1]); n = 0
for z in k.b.Zones():
    if str(z.GetNetname()) == "SW_3V3":
        o = z.Outline().Outline(0)
        for i in range(o.PointCount()):
            x, y = ToMM(o.CPoint(i).x), ToMM(o.CPoint(i).y)
            if abs(x-113.95) < .01 and y > 103.9: z.Outline().SetVertex(i, P(113.1, y)); n += 1
print("zone", n); k.via("+3V3", 113.65, 105.68, 0.45, 0.2); k.tr("+3V3", "B", 0.25, (113.65, 105.68), (113.65, 105.9), (113.3, 106.2))
f2 = lambda v: (round(ToMM(v.x), 2), round(ToMM(v.y), 2))
for t in list(k.b.GetTracks()):   # bouts en l'air laisses par la reprise
    if t.GetClass() == "PCB_VIA": continue
    a, b, n = f2(t.GetStart()), f2(t.GetEnd()), str(t.GetNetname())
    if n == "PA_INN_AC" and a == (117.7, 106.4) and b == (117.7, 98.25): t.SetStart(P(117.7, 106.15))
    if n == "PA_INN_AC" and b == (117.7, 106.4) and a == (117.7, 98.25): t.SetEnd(P(117.7, 106.15))
    if n == "USB_N" and a == (119.4, 104.05) and b == (119.4, 111.05): t.SetEnd(P(119.4, 110.3))
    if n == "USB_N" and b == (119.4, 104.05) and a == (119.4, 111.05): t.SetStart(P(119.4, 110.3))
k.save(sys.argv[2])
