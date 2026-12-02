import math
def loop(pts, plane="xz"):
    """closed loop; pts: list of 2D points or ('A', mid2d, end2d). plane maps 2D->3D"""
    m = {"xz": lambda p: (p[0], 0.0, p[1]), "xy": lambda p: (p[0], p[1], 0.0), "yz": lambda p: (0.0, p[0], p[1])}[plane]
    items = []
    cur = pts[0]
    seq = pts[1:] + [pts[0]]
    for p in seq:
        if isinstance(p, tuple) and len(p) == 3 and p[0] == "A":
            _, mid, end = p
            items.append(("A", m(cur), m(mid), m(end)))
            cur = end
        else:
            if (abs(p[0] - cur[0]) > 1e-9) or (abs(p[1] - cur[1]) > 1e-9):
                items.append(("L", m(cur), m(p)))
            cur = p
    return items
def rect(x0, y0, x1, y1, plane="xy"):
    return loop([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], plane)
def rrect(x0, y0, x1, y1, r, plane="xy"):
    """rounded rectangle"""
    c = r * (1 - math.sqrt(0.5))
    pts = [(x0 + r, y0), (x1 - r, y0), ("A", (x1 - c, y0 + c), (x1, y0 + r)), (x1, y1 - r), ("A", (x1 - c, y1 - c), (x1 - r, y1)),
           (x0 + r, y1), ("A", (x0 + c, y1 - c), (x0, y1 - r)), (x0, y0 + r), ("A", (x0 + c, y0 + c), (x0 + r, y0))]
    return loop(pts, plane)
def circ(x, y, r, z=0.0):
    return ("C", (x, y, z), r)
def pol2(r, deg):
    a = math.radians(deg); return (r * math.cos(a), r * math.sin(a))
def arc_mid(c, r, a0, a1):
    """midpoint of arc around center c from angle a0 to a1 (deg, ccw)"""
    am = math.radians((a0 + a1) / 2); return (c[0] + r * math.cos(am), c[1] + r * math.sin(am))
def axis_z():
    return ("CL", (0, 0, -100), (0, 0, 100))
