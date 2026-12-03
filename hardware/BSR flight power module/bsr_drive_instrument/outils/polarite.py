"""Controle de polarite des entrees de puissance (pile r08) : pour chaque pastille JB*, net, position, x dans
l'assemblage (x = 161,33 - X) et barrette du bus DC qui la touche (+ : x -7,17 -> 13,33 / - : x 21,33 -> 41,83) ;
liste des composants relies au net (pour verifier que c'est bien le + batterie)."""
import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1]); TM = pcbnew.ToMM
ALL = list(b.GetFootprints())
nets = collections.defaultdict(list)
for f in ALL:
    for p in f.Pads():
        nets[p.GetNetname()].append(f"{f.GetReference()}.{p.GetNumber()}")
for f in ALL:
    r = f.GetReference()
    if not r.startswith("JB"): continue
    for p in f.Pads():
        X, Y = TM(p.GetPosition().x), TM(p.GetPosition().y); xa = 161.33 - X
        barre = "+ (DCBUS, SurLok rouge)" if -7.17 <= xa <= 13.33 else ("- (PGND, SurLok noir)" if 21.33 <= xa <= 41.83 else "HORS BANDE")
        n = p.GetNetname()
        print(f"{r} net {n} X {X:.2f} Y {Y:.2f} -> x_ass {xa:.2f} barrette {barre} | {len(nets[n])} pastilles : {' '.join(sorted(nets[n])[:14])}")
print("RESULT OK")
