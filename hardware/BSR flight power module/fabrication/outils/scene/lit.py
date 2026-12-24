import pickle, sys, collections
N = pickle.load(open(sys.argv[1]+".pkl", "rb")); L = [l.split() for l in open(sys.argv[2])]; L.sort(key=lambda a: -float(a[2])); mx = int(sys.argv[3]) if len(sys.argv) > 3 else 80
OK = [("Vis", "Insert"), ("Vis", "Tole"), ("Vis", "REDCUBE"), ("Insert", ""), ("Vis", "Dissipateur"), ("Vis", "Entretoise"), ("Entretoise", "Entretoise"), ("Vis", "Vis"), ("Vis", "Ecrou"), ("Ecrou", "SL"), ("Ecrou", "Traversee")]
k = 0
for a in L:
    p, q = N[int(a[0])], N[int(a[1])]; n1, n2 = p[0]+(" "+str(p[1])[:0]), q[0]
    if any((x in n1 and y in n2) or (x in n2 and y in n1) for x, y in OK): continue
    if ("_fiche_" in n1+n2) and any(t in n1+n2 for t in ("JST", "broches", "corps", "SOLID", "B6B", "PinHeader")): continue      # fiche accouplee dans son embase
    k += 1
    if k <= mx: print(f"{float(a[2]):5.2f}  {n1[:58]:58s} <> {n2[:58]:58s} ({a[3]};{a[4]};{a[5]})  [{a[7]}..{a[10]}; {a[8]}..{a[11]}; {a[9]}..{a[12]}]")
print(k)
