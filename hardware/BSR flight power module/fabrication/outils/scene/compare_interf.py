# compare_interf.py avant.pkl avant.txt apres.pkl apres.txt : interférences apparues ou disparues
import pickle, collections, sys
OK=[("Vis","Insert"),("Vis","Tole"),("Vis","REDCUBE"),("Insert",""),("Vis","Dissipateur"),("Vis","Entretoise"),("Entretoise","Entretoise"),("Vis","Vis"),("Vis","Ecrou"),("Ecrou","SL"),("Ecrou","Traversee")]
def lit(pk,tx):
    N=pickle.load(open(pk,"rb")); R=collections.defaultdict(list)
    for l in open(tx):
        a=l.split(); n1,n2=N[int(a[0])][0],N[int(a[1])][0]
        if any((x in n1 and y in n2) or (x in n2 and y in n1) for x,y in OK): continue
        if "_fiche_" in n1+n2 and any(t in n1+n2 for t in ("JST","broches","corps","SOLID","B6B","PinHeader")): continue
        R[tuple(sorted((n1,n2)))].append((float(a[2]),[round(float(v),1) for v in a[7:13]]))
    return R
A,B=lit(*sys.argv[1:3]),lit(*sys.argv[3:5]); print("avant :",sum(map(len,A.values())),"après :",sum(map(len,B.values())))
for t,X,Y in (("apparues",B,A),("disparues",A,B)):
    print("---",t); [print("%5.2f mm"%max(x[0] for x in X[k]),k[0][:60],"<>",k[1][:60],len(X[k]),max(X[k])[1]) for k in sorted(X,key=lambda k:-max(x[0] for x in X[k])) if len(X[k])>len(Y.get(k,[]))]
print("--- liste après"); [print("%5.2f mm"%max(x[0] for x in B[k]),k[0][:60],"<>",k[1][:60],len(B[k])) for k in sorted(B,key=lambda k:-max(x[0] for x in B[k]))]
