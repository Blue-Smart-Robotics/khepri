"""grp.py drc.json type[,type] [max] : violations groupees par paire d'objets (nets / composants), avec l'isolement le plus faible"""
import json, sys, re, collections
D = json.load(open(sys.argv[1])); ty = sys.argv[2].split(","); mx = int(sys.argv[3]) if len(sys.argv) > 3 else 40
def ab(s):
    s = re.sub(r", length [\d.]+ mm", "", s); s = re.sub(r"Track \[(.*?)\] on (\w+).*", r"piste \1 \2", s); s = re.sub(r"Via \[(.*?)\].*", r"via \1", s)
    s = re.sub(r"(?:PTH |NPTH )?[Pp]ad (\S*) ?\[(.*?)\] of (\S+)(?: on (\S+))?.*", r"\3.\1 \2 \4", s); s = re.sub(r"Zone \[(.*?)\] on (\S+).*", r"zone \1 \2", s); return s[:52]
G = collections.defaultdict(list)
for v in D["violations"]:
    if v["type"] in ty:
        m = re.search(r"actual ([\d.]+)", v["description"]); a = float(m[1]) if m else -1; r = re.search(r"([\d.]+) mm; actual", v["description"])
        G[(v["type"],)+tuple(sorted(ab(i["description"]) for i in v["items"]))].append((a, float(r[1]) if r else -1, v["items"][0]["pos"]))
print(len(G), "groupes")
for k, L in sorted(G.items(), key=lambda q: (q[0][0], min(x[0] for x in q[1])))[:mx]:
    a = min(L, key=lambda q: q[0]); print(f"{k[0][:14]:14s} {a[0]:.3f}/{a[1]:.2f} x{len(L):<3d} ({a[2]['x']:.1f};{a[2]['y']:.1f})  "+"  <>  ".join(k[1:]))
