"""Texture de marquage des inverseurs de l'instrument KHEPRI (r19 : un inverseur à trois positions + la coupure propulsion) : PNG transparent, texte blanc, à poser sur la face avant.

Repère : assemblage SolidWorks SmartKnob_KHEPRI_175_TDB (mm), vue de face : x vers la droite, y vers le haut, z vers le
pilote. La face du capot et le dessus du tableau de bord sont tous deux en z = 12. La texture couvre exactement le tableau
de bord : x de -52,7 à 87,3, y de -70 à 70 (140 x 140 mm), 25 px/mm.
Les libellés sont sur le carbone, juste hors de l'ouverture du tableau (disque O79,6 centré en (17,33 ; 0)) : dans
l'ouverture, la place autour des canons est prise par l'écran 1,64", les anneaux de verrouillage et le capot rouge.
Règles de D. Colin : ON en haut, fonction lisible sans ambiguïté, une seule logique (nom de la fonction, puis ▲ position
haute, ▼ position basse, pour les trois). Le mode SOL s'appelle MAINT (maintenance), à la demande de D. Colin (9 déc. 2026)."""
import json
from PIL import Image, ImageDraw, ImageFont
X0, Y0, L, PX = -52.7, -70.0, 140.0, 25
N = int(L * PX)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
def px(x, y): return ((x - X0) * PX, (Y0 + L - y) * PX)
def police(h): return ImageFont.truetype(F, round(h / 0.73 * PX))
H, H_FN, PAS = 1.6, 1.8, 2.5                 # hauteur des majuscules (positions, fonction), interligne, mm
SW = {"SW101": (30.28, -30.4), "SW103": (29.63, 32.0)}
BLOCS = [  # inverseur, fonction, positions de haut en bas, y de la 1re ligne
    ("SW101", "INSTRUMENT", [("▲", "VOL"), ("●", "MAINT"), ("▼", "ARRÊT")], -42.0),
    ("SW103", "PROPULSION", [("▲", "MARCHE"), ("▼", "COUPURE")], 48.5),
]
LIB = []
for k, fn, pos, y in BLOCS:
    x = SW[k][0]
    LIB.append((fn, x, y, H_FN))
    LIB += [(sym + " " + t, x, y - (i + 1) * PAS, H) for i, (sym, t) in enumerate(pos)]
def dessine(fond):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0) if not fond else (52, 52, 56, 255)); d = ImageDraw.Draw(im)
    if fond:   # contrôle : ouverture du tableau, bague, écran 1,64", trous de canon, capot rouge, vis du tableau
        def cerc(x, y, r, **k):
            cx, cy = px(x, y); d.ellipse([cx - r * PX, cy - r * PX, cx + r * PX, cy + r * PX], **k)
        def rect(x0, y0, x1, y1, **k):
            a, b = px(x0, y1), px(x1, y0); d.rectangle([a[0], a[1], b[0], b[1]], **k)
        cerc(17.33, 0, 39.8, fill=(8, 8, 8, 255)); cerc(0, 0, 27, outline=(110, 110, 110, 255), width=6)
        rect(25.3, -21.3, 52.0, 20.3, outline=(110, 110, 110, 255), width=6)
        for x, y in SW.values(): cerc(x, y, 5.0, outline=(140, 140, 140, 255), width=6)
        for x, y in ((-14.1, -31.5), (-14.1, 31.5), (48.8, -31.5), (48.8, 31.5)): cerc(x, y, 3.8, outline=(140, 140, 140, 255), width=6)
        rect(22.83, 24.95, 36.43, 41.5, outline=(210, 30, 30, 255), width=8)
    for t, x, y, h in LIB:
        d.text(px(x, y), t, font=police(h), fill=(255, 255, 255, 255), anchor="mm")
    return im
dessine(False).save("marquage_facade_r19.png")
c = dessine(True); c.crop((int(20 * PX), int(10 * PX), int(110 * PX), int(130 * PX))).resize((900, 1200)).save("marquage_facade_r19_controle.png")
json.dump({"repere": "assemblage SolidWorks SmartKnob_KHEPRI_175_TDB, mm ; x droite, y haut, z vers le pilote ; face en z = 12",
           "texture": {"fichier": "marquage_facade_r19.png", "x_min": X0, "x_max": X0 + L, "y_min": Y0, "y_max": Y0 + L,
                       "px_par_mm": PX, "taille_px": [N, N], "fond": "transparent", "texte": "blanc"},
           "plan": {"centre_mm": [X0 + L / 2, Y0 + L / 2, 12.05], "largeur_mm": L, "hauteur_mm": L, "normale": [0, 0, 1]},
           "reperes_de_controle_mm": {k: list(v) for k, v in SW.items()},
           "libelles": [{"texte": t, "x": x, "y": y, "hauteur_majuscules": h} for t, x, y, h in LIB]},
          open("marquage_facade_r19.json", "w"), ensure_ascii=False, indent=1)
print("ok", N)
