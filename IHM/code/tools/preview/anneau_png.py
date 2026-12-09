#!/usr/bin/env python3
"""Dessine le CSV de ./anneau : une ligne par situation, une colonne par instant. LED 0 à 11,25° du bas, sens horaire."""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

rows = {}
order = []
for line in open(sys.argv[1], encoding="utf-8"):
    name, t, mot, motrgb, leds = line.rstrip("\n").split(";")
    if name not in rows:
        rows[name] = []
        order.append(name)
    rows[name].append((int(t), int(mot), tuple(map(int, motrgb.split())),
                       [tuple(map(int, c.split())) for c in leds.split(",")]))

CELL, LABEL, TOP = 150, 440, 34
cols = len(rows[order[0]])
W, H = LABEL + cols * CELL, TOP + len(order) * CELL
img = Image.new("RGB", (W, H), (10, 12, 16))
d = ImageDraw.Draw(img)
try:
    f = ImageFont.truetype("DejaVuSans.ttf", 15)
    fs = ImageFont.truetype("DejaVuSans.ttf", 12)
except OSError:
    f = fs = ImageFont.load_default()
for c, (t, *_r) in enumerate(rows[order[0]]):
    d.text((LABEL + c * CELL + CELL // 2 - 20, 9), f"t = {t} ms", fill=(170, 176, 190), font=fs)
for r, name in enumerate(order):
    y0 = TOP + r * CELL
    d.text((12, y0 + CELL // 2 - 9), name, fill=(225, 228, 236), font=f)
    for c, (t, mot, mrgb, leds) in enumerate(rows[name]):
        cx, cy = LABEL + c * CELL + CELL // 2, y0 + CELL // 2
        R = 52
        d.ellipse([cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14], outline=(34, 38, 48), width=1)
        for i, (rr, gg, bb) in enumerate(leds):
            th = math.radians(11.25 + 22.5 * i)  # sens horaire depuis le bas de l'écran
            x, y = cx - R * math.sin(th), cy + R * math.cos(th)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(rr, gg, bb), outline=(52, 56, 66))
        # LED unique « moteur » : au centre, petit disque (la place réelle reste à fixer sur la carte)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=mrgb, outline=(52, 56, 66))
        if c == 0:
            d.text((cx - 18, cy + 14), "LED moteur", fill=(110, 116, 130), font=fs)
img.save(sys.argv[2])
