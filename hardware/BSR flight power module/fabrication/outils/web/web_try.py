# -*- coding: utf-8 -*-
"""web_try.py : onglet Try it (l'instrument dans son tableau de bord ; bouton, voyant, capot rouge, interieur)"""
import json, math, shapely.geometry as sg, shapely.ops as so
R = "/mnt/user-data/outputs/artifacts/0aec29cf-5df3-451a-b291-a4f8395705ed/project/"
mm = lambda v: 0 if abs(v) < 1e-9 else f"{round(v, 2):g} mm"
NOMS = [l.split(" ")[0].split(".", 1)[1] for l in open("/home/claude/work/web/noms.txt")]
# tableau de bord : contour en champignon, percage exact (O80 en x 17,33 et degagement O56 autour du bouton), en deux moities
trou = sg.Point(17.33, 0).buffer(40, 64).union(sg.Point(0, 0).buffer(28, 64))
haut = [(17.33+118*math.cos(math.radians(a)), -18+100*math.sin(math.radians(a))) for a in range(0, 181, 6)]
plat = sg.Polygon(haut+[(-92, -78), (-74, -96), (109, -96), (127, -78)]).difference(trou)
pan = []
for y0, y1 in ((0, 200), (-200, 0)):
    g = plat.intersection(sg.box(-300, y0, 300, y1)); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != "Polygon" else g
    pan.append({"prism": [[mm(x), mm(z)] for x, z in list(g.simplify(.03).exterior.coords)[:-1]], "width": "3 mm", "color": "#c9cdd1"})
arc = lambda r, z, a0, a1, n=6: [[mm(r*math.cos(math.radians(a0+(a1-a0)*i/n))), mm(r*math.sin(math.radians(a0+(a1-a0)*i/n))), mm(z)] for i in range(n+1)]
props = {"tableau": {"at": [0, "-10.5 mm", 0], "material": "aluminium", "fixed": True, "shapes": pan},
         "pied": {"at": [mm(17.33), "14 mm", "-505 mm"], "material": "aluminium", "fixed": True, "shapes": [{"box": ["150 mm", "40 mm", "820 mm"], "round": "12 mm", "color": "#c9cdd1"}]}}
sur = lambda formes, x=0, y=0, z=0, **k: {"on": "design", "ghost": True, "at": [mm(x), mm(-z), mm(y)], "turn": ["90 deg", 0, 0], **k, "shapes": formes}
LED = math.radians(78.75)                                                    # LED 8 : 11,25 deg a droite de la verticale
props["voyant"] = sur([{"tube": arc(27.7, 13.2, 78.75+10, 78.75-10), "d": "2.6 mm", "color": "#e8ebe8", "finish": "frosted"}])
N = 20; A0, A1 = 225, -45                                                   # jauge ronde : 5 % par segment
for i in range(N):
    a = A0+(A1-A0)*(i+.12)/N; b = A0+(A1-A0)*(i+.88)/N
    props[f"jauge{i}"] = sur([{"tube": arc(20.6, 35.2, a, b, 3), "d": "1.7 mm", "color": "#23272b", "finish": "matte"}])
def ecran(n, x, y, z, l, h, encre): props[n] = sur([{"box": [mm(l), mm(h), "0.3 mm"], "text": "", "color": "#050607", "ink": encre, "finish": "matte"}], x, y, z)
ecran("chiffre", 0, 1.5, 35.1, 25, 11, "#ffffff"); ecran("watts", 0, -7.5, 35.1, 17, 5, "#9aa3ab"); ecran("mode", 0, 10.5, 35.1, 19, 4.5, "#f5b83d")
ecran("titre164", 41, 8, 12.1, 17, 3.6, "#9aa3ab"); ecran("puis164", 41, 2, 12.1, 17, 5.5, "#ffffff")
vert, ambre, rouge = "#22c55e", "#f5b83d", "#f43c28"
sorties = []
for i in range(N):
    c = vert if (i+1)*5 <= 60 else ambre; sorties.append({"change": f"jauge{i}", "when": f"p > {i*5}", "glow": 1, "color": c})
sorties += [{"change": "voyant", "when": "p >= 1", "glow": 1, "color": vert}, {"change": "voyant", "when": "p >= 99", "glow": 1, "color": rouge},
            {"screen": "chiffre", "text": "{p} %"}, {"screen": "watts", "text": "{kw:1} kW"}, {"screen": "titre164", "text": "MOTEURS"}, {"screen": "puis164", "text": "{w} W"}, {"screen": "mode", "when": "p > 58", "text": "OVERRIDE"}]
P = lambda *m: [n for n in dict.fromkeys(NOMS) if any(k in n for k in m)]
boite = P("t_le_du_haut", "t_le_du_bas", "capot_de_fa_ade", "plaque_de_fond", "cadre_du_ventilateur", "fond_arri_re")
T = {"title": "Try it", "show": "world", "format": "4.156", "physics": 8, "result": "illustrated", "scaleProp": False,
     "place": "airfield", "floor": {"z": "-920 mm"},
     "design": {"fixed": True, "flexible": ["all"], "standIns": {"all": []}},
     "joints": {"rotation": {"friction": "0.02 N·m", "sound": "plain"}, "ouverture": {"friction": "0.004 N·m", "sound": "plain"}},
     "grips": {"bouton.bague_tournante": {"kind": "claw", "at": [0, 0, "29 mm"], "from": [.62, -.74, .26], "thumb": [-.74, -.62, 0]},
               "garde.capot_rouge_couvercle": {"kind": "finger", "at": ["-4.1 mm", "6 mm", "23.8 mm"], "from": [-.5, .25, .83]}},
     "props": props, "camera": {"from": ["-20 deg", "9 deg"], "at": ["12 mm", 0, "2 mm"], "span": "205 mm"},
     "electronics": {"sensors": {"bouton": {"joint": "rotation"}}, "loop": {"p": "clamp(round(-bouton / 2.7 deg), 0, 100)", "kw": "p * 0.06", "w": "p * 60"}, "outputs": sorties},
     "scenes": [
      {"title": "Régler la puissance", "duration": "9 s", "expect": ["joint of rotation over -5 deg"], "inputs": ["79 mm <= pieces.capot_de_fa_ade.xsize <= 81 mm"],
       "steps": [{"t": "0.6 s", "for": "2.2 s", "drive": "rotation", "to": "-122 deg", "grip": "bouton.bague_tournante", "steady": True},
                 {"t": "4 s", "for": "2 s", "drive": "rotation", "to": "-270 deg", "hand": False, "button": "Pleine puissance"},
                 {"t": "7 s", "for": "2 s", "drive": "rotation", "to": 0, "hand": False, "button": "Couper le moteur"}]},
      {"title": "Ouvrir la coupure", "duration": "5 s", "expect": ["joint of ouverture under 4 deg"], "inputs": ["79 mm <= pieces.capot_de_fa_ade.xsize <= 81 mm"], "camera": {"from": ["-34 deg", "16 deg"], "at": ["30 mm", "-14 mm", "26 mm"], "span": "120 mm"},
       "steps": [{"t": "0.8 s", "for": "1.2 s", "drive": "ouverture", "to": "92 deg", "grip": "garde.capot_rouge_couvercle", "steady": True, "button": "Soulever le capot rouge"},
                 {"t": "3.2 s", "for": "1.2 s", "drive": "ouverture", "to": 0, "grip": "garde.capot_rouge_couvercle", "steady": True, "button": "Refermer le capot"}]},
      {"title": "Voir l'intérieur", "duration": "7 s", "expect": [], "inputs": ["79 mm <= pieces.capot_de_fa_ade.xsize <= 81 mm"], "camera": {"from": ["118 deg", "16 deg"], "at": ["17 mm", "105 mm", 0], "span": "330 mm"},
       "steps": [*[{"t": "0.8 s", "for": "1.2 s", "change": f"pieces.{n}", "opacity": .07, **({"button": "Boîtier transparent"} if i == 0 else {})} for i, n in enumerate(boite)],
                 *[{"t": "5 s", "for": "1 s", "change": f"pieces.{n}", "opacity": 1, **({"button": "Remettre le boîtier"} if i == 0 else {})} for i, n in enumerate(boite)]]}]}
open(R+"try_it.tab.txt", "w").write(json.dumps(T, ensure_ascii=False, indent=1)); print(len(props), "accessoires", len(sorties), "sorties", boite)
