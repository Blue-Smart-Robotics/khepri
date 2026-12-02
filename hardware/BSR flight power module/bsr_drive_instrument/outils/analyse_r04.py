import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
H = {f.GetReference(): f.GetPosition() for f in b.GetFootprints() if f.GetReference().startswith("H")}
VIS = [h for h in H if h != "H1"]
print("TROUS", {h: [round(v, 2) for v in mm(H[h])] for h in sorted(H)})
def bbox(f, side_flipped):
    r = f.GetBoundingBox(False)   # sans textes
    return r
print("--- composants cote F (dissipateur) a moins de 3,8 mm du centre d'un trou de vis")
for f in b.GetFootprints():
    if f.IsFlipped() or f.GetReference().startswith("H"): continue
    r = f.GetBoundingBox(False)
    for h in VIS:
        c = H[h]; dx = max(r.GetLeft() - c.x, 0, c.x - r.GetRight()); dy = max(r.GetTop() - c.y, 0, c.y - r.GetBottom())
        d = mm(math.hypot(dx, dy))
        if d < 3.8: print(f"  {h}: {f.GetReference()} {f.GetValue()} d={d:.2f} mm  centre {[round(v,2) for v in mm(f.GetPosition())]}")
print("--- composants cote B (pile) a moins de 3,25 mm (tete de vis)")
for f in b.GetFootprints():
    if not f.IsFlipped() or f.GetReference().startswith("H"): continue
    r = f.GetBoundingBox(False)
    for h in VIS:
        c = H[h]; dx = max(r.GetLeft() - c.x, 0, c.x - r.GetRight()); dy = max(r.GetTop() - c.y, 0, c.y - r.GetBottom())
        d = mm(math.hypot(dx, dy))
        if d < 3.25: print(f"  {h}: {f.GetReference()} {f.GetValue()} d={d:.2f}")
print("--- zone arriere X 180-219, Y 98-124 : composants")
for f in b.GetFootprints():
    x, y = mm(f.GetPosition())
    if 180 <= x <= 219 and 98 <= y <= 124:
        r = f.GetBoundingBox(False)
        print(f"  {f.GetReference():6s} {f.GetValue()[:22]:22s} {'B' if f.IsFlipped() else 'F'} ({x:.2f},{y:.2f}) bbox X {mm(r.GetLeft()):.1f}-{mm(r.GetRight()):.1f} Y {mm(r.GetTop()):.1f}-{mm(r.GetBottom()):.1f}")
print("--- J9 (XT60) et zones DCBUS/PGND")
for f in b.GetFootprints():
    if f.GetReference() == "J9":
        for p in f.Pads(): print("  J9 pad", p.GetNumber(), p.GetNetname(), [round(v,2) for v in mm(p.GetPosition())], [round(v,2) for v in mm(p.GetSize())])
for z in b.Zones():
    if z.GetNetname() in ("DCBUS", "PGND"):
        bb = z.GetBoundingBox(); print("  zone", z.GetNetname(), b.GetLayerName(z.GetLayer()), f"X {mm(bb.GetLeft()):.1f}-{mm(bb.GetRight()):.1f} Y {mm(bb.GetTop()):.1f}-{mm(bb.GetBottom()):.1f}", "remplie" if z.IsFilled() else "vide")
print("--- pistes/vias dans X 200-219 Y 100-123")
from collections import Counter
cnt = Counter()
for t in b.GetTracks():
    x, y = mm(t.GetPosition())
    if 200 <= x <= 219 and 100 <= y <= 123: cnt[(t.GetClass(), b.GetLayerName(t.GetLayer()), t.GetNetname())] += 1
for k, v in cnt.most_common(30): print("  ", k, v)
print("RESULT OK")
