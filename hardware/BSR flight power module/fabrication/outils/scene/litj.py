import pickle, sys
N = pickle.load(open(sys.argv[1]+".pkl", "rb")); L = [l.split() for l in open(sys.argv[2])]; L.sort(key=lambda a: float(a[2])); lo, hi = float(sys.argv[3]), float(sys.argv[4])
for a in L:
    p, q = N[int(a[0])], N[int(a[1])]
    if not lo <= float(a[2]) <= hi: continue
    print(f"{float(a[2]):5.2f}  {p[0][:52]:52s} <> {q[0][:52]:52s} ({a[3]};{a[4]};{a[5]})")
