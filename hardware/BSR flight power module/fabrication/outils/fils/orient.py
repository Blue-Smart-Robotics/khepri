import sys; sys.path[:0]=["/home/claude/work/scene","/home/claude/work/cad3","/home/claude/work/cad"]
import scene2, numpy as np
P=[p for p in scene2.parts(True,False) if len(p["T"])]
bad=0; neg=0; tot=0; L=[]
for p in P:
    T=p["T"].astype(np.float64); V=np.einsum("ij,ij->i",T[:,0],np.cross(T[:,1],T[:,2])).sum()/6
    q=np.round(T.reshape(-1,3)*2000).astype(np.int64); u,i=np.unique(q,axis=0,return_inverse=True); i=i.reshape(-1,3)
    E=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]); E=E[E[:,0]!=E[:,1]]; k=E[:,0]*len(u)+E[:,1]; r=E[:,1]*len(u)+E[:,0]
    f=np.isin(k,r).mean(); tot+=len(T); L.append((p["nom"],V,f,len(T)))
print(len(P),tot, "volume negatif:",sum(1 for l in L if l[1]<0),"aretes appariees <0.98:",sum(1 for l in L if l[2]<.98))
for l in sorted(L,key=lambda l:l[2])[:25]: print(l)
print([l for l in L if l[1]<0][:20])
