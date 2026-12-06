"""r16 : schéma de principe de l'USB de façade (doc/usb_r16_architecture.svg et .png).

Usage : python3 schema_usb_r16.py [dossier_doc]   (par défaut ../doc à côté de ce script)"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DOC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "doc")
BLEU, GRIS, ORANGE, ENCRE, DOUX = "#2563eb", "#9aa3ad", "#d97706", "#1f2933", "#52606d"

fig = plt.figure(figsize=(16, 9.6))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 160); ax.set_ylim(0, 96); ax.axis("off")

def panneau(x0, y0, x1, y1, titre, fond, bord):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fond, ec=bord, lw=1.2, zorder=0))
    ax.text(x0 + 2, y1 - 2.2, titre, fontsize=11, color=DOUX, va="top", ha="left")

def boite(x0, y0, x1, y1, titre, sous="", sous2="", fond="white", bord=ENCRE):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fond, ec=bord, lw=1.8, zorder=2))
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    lignes = [l for l in (sous, sous2) if l]
    dy = 1.6 if lignes else 0
    ax.text(xc, yc + dy, titre, fontsize=11, weight="bold", color=ENCRE, ha="center", va="center", zorder=3)
    for k, l in enumerate(lignes):
        ax.text(xc, yc - 1.6 - 2.3 * k, l, fontsize=9 if k == 0 else 7.5, color=DOUX, ha="center", va="center", zorder=3)

def fil(pts, couleur=BLEU, lw=2.2, ls="-"):
    xs, ys = zip(*pts); ax.plot(xs, ys, ls, color=couleur, lw=lw, zorder=1, solid_joinstyle="miter")

def note(x, y, s, ha="left", va="center", size=8, couleur=DOUX):
    ax.text(x, y, s, fontsize=size, color=couleur, ha=ha, va=va, zorder=3)

ax.text(2, 93.5, "USB de façade (r16) : un câble USB-C sur la façade donne accès aux 3 ESP32 et aux 2 STM32 de l'instrument",
        fontsize=14, weight="bold", color=ENCRE, va="center")

# ---------------------------------------------------------------- carte façade
panneau(18, 40, 112, 89, "CARTE FAÇADE", "#f3f6fb", "#c7d2e3")
boite(2, 57, 14, 69, "PC", "USB-C")
boite(20, 57, 35, 69, "J105 + U204", "prise IP67, ESD", fond="#eef4ff", bord=BLEU)
boite(39, 55, 63, 71, "", fond="#fff7ed", bord=ORANGE)
ax.text(51, 67.6, "U201 isolateur USB", fontsize=11, weight="bold", color=ENCRE, ha="center", va="center", zorder=3)
ax.text(51, 64.9, "ISOUSB111 ou ADuM3160", fontsize=9, color=DOUX, ha="center", va="center", zorder=3)
ax.plot([51, 51], [56, 62.8], "--", color=ORANGE, lw=1.4, zorder=3)
note(50.2, 58, "GND_USB", ha="right", couleur=ORANGE); note(51.8, 58, "GND", couleur=ORANGE)
boite(25, 43, 41, 51, "U202", "TPS7A1633, 60 V", fond="#f8f9fa", bord=GRIS)
boite(68, 57, 84, 69, "U203", "hub CH334R", "4 ports", fond="#eef4ff", bord=BLEU)
boite(90, 76, 109, 85, "U4 ESP32-S3", "écran 1,64\"")
boite(90, 60, 109, 69, "U101 STM32G431", "bouton, DFU")
boite(118, 50, 140, 60, "Écran rond 1,75\"", "ESP32-S3")
boite(1, 40, 17, 48, "PMP", "TPS26750 + BQ25756")

fil([(14, 63), (20, 63)]); fil([(35, 63), (39, 63)]); fil([(63, 63), (68, 63)])
fil([(29, 57), (29, 51)], GRIS, 1.4); note(30, 54, "VBUS 5 à 48 V", size=7.5)
fil([(41, 47), (45, 47), (45, 55)], GRIS, 1.4); note(46, 49.5, "3V3_USB", size=7.5)
fil([(84, 67), (86.5, 67), (86.5, 80.5), (90, 80.5)]); note(86, 74, "port 1", ha="right")
fil([(84, 64.5), (90, 64.5)]); note(87.2, 63.6, "port 3", ha="center", va="top", size=7.5)
fil([(84, 59), (86.5, 59), (86.5, 55), (118, 55)]); note(88, 53.8, "port 2 : J102 (PH 6) → fils → TP5 / TP6", va="top")
# faisceau de charge vers la PMP
fil([(22, 57), (22, 44), (17, 44)], GRIS, 1.6, "--")
note(1, 38.6, "faisceau J106 → J10 : 4 fils", va="top", size=7.5)
note(1, 36.4, "(VBUS, GND, CC1, CC2)", va="top", size=7.5)

# ---------------------------------------------------------------- carte de contrôle
panneau(18, 4, 92, 34, "CARTE DE CONTRÔLE", "#f6f6f4", "#d6d6d0")
fil([(76, 57), (76, 37), (40, 37), (40, 26)])
note(77, 47, "port 4 : J101 (GH 14, broches 13 / 14) → J20")
boite(28, 12, 44, 26, "U45", "hub CH334R", fond="#eef4ff", bord=BLEU)
boite(56, 16.5, 84, 27.5, "U7 CP2102N", "ESP32, reset auto Q20", "JP2 / JP3 / JP4 : hub ou J14 (banc)")
fil([(44, 21.5), (56, 21.5)]); note(50, 22.4, "port 2", ha="center", va="bottom", size=7.5)
note(28, 8.5, "ports 3 et 4 libres", size=7.5)
boite(110, 9, 134, 20, "BSR Drive", "STM32F405, J29 (GH 4)")
fil([(44, 14), (110, 14)]); note(47, 12.8, "port 1 : J30 (GH 4 à entrée latérale) → câble GH 4 → J29", va="top", size=7.5)

# ---------------------------------------------------------------- légende
fil([(118, 33), (124, 33)]); note(125, 33, "données USB, pleine vitesse (12 Mbit/s)")
fil([(118, 29), (124, 29)], GRIS, 1.6, "--"); note(125, 29, "faisceau de charge (USB-C PD jusqu'à 48 V)")
ax.plot([118, 124], [25, 25], "--", color=ORANGE, lw=1.4); note(125, 25, "barrière d'isolement (masse GND_USB / GND)")

for ext in ("svg", "png"):
    fig.savefig(os.path.join(DOC, "usb_r16_architecture." + ext), dpi=100, facecolor="white")
print("ok")
