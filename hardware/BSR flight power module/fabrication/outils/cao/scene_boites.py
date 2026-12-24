import sys, json; sys.path.insert(0, "/home/claude/work/scene")
import scene
R = {}
for p in scene.parts():
    if p["src"] in scene.CARTES and len(p["T"]): T = p["T"].reshape(-1, 3); R.setdefault(p["src"], []).append((p["nom"], [round(float(v), 3) for v in (*T.min(0), *T.max(0))]))
json.dump(R, open("/home/claude/work/cad3/boites.json", "w"))
