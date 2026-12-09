"""r20 : carte façade sans les 16 pièces de l'anneau LED (pcbnew, KiCad 9).
Retire D110 à D117 et C150 à C157, les pistes qui ne servent plus (LED_D1 à LED_D7, début de LED_D0, queues de masse, tronçons de
l'anneau VCC qui ne sont pas sur le chemin d'alimentation de U105/R121/sortie), le via de masse (140,82) qui gênerait les pastilles,
puis pose J108 (3 pastilles de fils AWG30 : VCC, LED_D0, GND, pas 1 mm, sous le trou du capot à 67,5°, r 18,6), relie VCC (tronçon
de 3 mm + dérivation vers la jonction du haut), route LED_D0 de U105 (via de (115,94 ; 103,3)) jusqu'à la pastille du milieu
(étude de routage dans anneau_r20_plan.json : grille 0,1 mm, F.Cu avec un saut sur B.Cu), ajoute un via de masse à côté de
la pastille GND, puis remplit les zones.
Chaque piste retirée est contrôlée (couche, réseau, extrémités) : le script s'arrête si la carte n'est pas celle de l'étude.
Idempotent : sans effet si J108 existe déjà. Les anciens scripts de génération régénèrent le PCB : ne pas les relancer après.
Arguments : carte_facade.kicad_pcb dossier_facade.pretty anneau_r20_plan.json [sortie.kicad_pcb]"""
import pcbnew, sys, json, uuid
src, libdir, planf = sys.argv[1], sys.argv[2], sys.argv[3]
out = sys.argv[4] if len(sys.argv) > 4 else src
FM, TM = pcbnew.FromMM, pcbnew.ToMM
P = json.load(open(planf, encoding="utf-8"))
b = pcbnew.LoadBoard(src)
V = lambda p: pcbnew.VECTOR2I(FM(p[0]), FM(p[1]))
if any(f.GetReference() == "J108" for f in b.GetFootprints()):
    print("RESULT DEJA FAIT"); sys.exit(0)
# références lues avant tout retrait (apres b.Remove(empreinte), b.GetFootprints() n'est plus utilisable)
U105 = next(f for f in b.GetFootprints() if f.GetReference() == "U105")
NSJ = uuid.UUID("5d1c9a3e-7b42-4f0e-9a6d-31c8e2b4a7f1")     # le même que anneau_r20_sch.py
SHEETFILE, SHEETNAME = U105.GetSheetfile(), U105.GetSheetname()
chemin = U105.GetPath().AsString().rsplit("/", 1)[0] + "/" + str(uuid.uuid5(NSJ, "J108"))
# J108 : creee et ajoutee avant tout retrait (apres b.Remove(empreinte), FootprintLoad et b.GetFootprints() ne marchent plus)
def net(nom):
    x = b.FindNet(nom)
    assert x is not None, nom
    return x
F = P["fp"]
j = pcbnew.FootprintLoad(libdir, F["lib"])
j.SetFPID(pcbnew.LIB_ID("facade", F["lib"]))
b.Add(j)
j.SetPosition(V(F["pos"])); j.SetOrientationDegrees(F["orientation"])
j.SetReference(F["ref"]); j.SetValue(F["value"]); j.SetPath(pcbnew.KIID_PATH(chemin))
for k in ("Sheetfile", "Sheetname"):
    try: j.SetSheetfile(SHEETFILE); j.SetSheetname(SHEETNAME)
    except Exception: pass
for p in j.Pads(): p.SetNet(net(F["nets"][p.GetNumber()]))
ZONES = b.Zones()      # lu avant les retraits : b.Zones() plante apres b.Remove(empreinte)
# 2) pistes et vias (indices de l'ordre de b.GetTracks(), identique au releve de l'etude)
tr, vi = [], []
for t in b.GetTracks():
    (vi if t.Type() == pcbnew.PCB_VIA_T else tr).append(t)
bad = []
rm_t = {r["i"]: r["key"] for r in P["remove_tracks"]}
for i, key in rm_t.items():
    t = tr[i]; a, e = t.GetStart(), t.GetEnd()
    cur = [b.GetLayerName(t.GetLayer()), t.GetNetname(), TM(a.x), TM(a.y), TM(e.x), TM(e.y)]
    if cur[0] != key[0] or cur[1] != key[1] or any(abs(cur[k] - key[k]) > 0.002 for k in range(2, 6)): bad.append((i, key, cur))
for r in P["remove_vias"]:
    v = vi[r["i"]]; p = v.GetPosition()
    if v.GetNetname() != r["net"] or abs(TM(p.x) - r["pos"][0]) > 0.002 or abs(TM(p.y) - r["pos"][1]) > 0.002: bad.append((r, v.GetNetname()))
if bad:
    print("CARTE DIFFERENTE DE L'ETUDE :", bad[:3]); sys.exit(2)
# 1) pièces
refs = set(P["remove_fp"]); n_fp = 0
for f in list(b.GetFootprints()):
    if f.GetReference() in refs: b.Remove(f); n_fp += 1
assert n_fp == len(refs), "pieces trouvees : %d / %d" % (n_fp, len(refs))
for i in rm_t: b.Remove(tr[i])
for r in P["remove_vias"]: b.Remove(vi[r["i"]])
print("retire : %d pieces, %d pistes, %d via" % (n_fp, len(rm_t), len(P["remove_vias"])))
# 4) pistes et vias neufs
for t in P["tracks"]:
    o = pcbnew.PCB_TRACK(b); o.SetStart(V(t["a"])); o.SetEnd(V(t["b"])); o.SetWidth(FM(t["w"]))
    o.SetLayer(b.GetLayerID(t["layer"])); o.SetNet(net(t["net"])); b.Add(o)
for v in P["vias"]:
    o = pcbnew.PCB_VIA(b); o.SetPosition(V(v["pos"])); o.SetWidth(FM(v["w"])); o.SetDrill(FM(v["drill"]))
    o.SetViaType(pcbnew.VIATYPE_THROUGH); o.SetNet(net(v["net"])); b.Add(o)
print("ajoute : J108, %d pistes, %d vias" % (len(P["tracks"]), len(P["vias"])))
pcbnew.ZONE_FILLER(b).Fill(ZONES)
pcbnew.SaveBoard(out, b)
print("RESULT OK", out)
