# lanes.py : espace libre entre carte de controle et PMP (hauteur du haut des composants, du bas de la PMP)
import sys, pickle; sys.path[:0]=["/home/claude/work/scene","/home/claude/work/cad3"]
import scene2, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
P=[p for p in scene2.parts(True,False) if len(p["T"])]
xs=np.arange(-23,58,.5); zs=np.arange(-230,-40,.5); H=np.full((len(zs),len(xs)),16.9); K=np.full_like(H,40.)
for p in P:
    T=p["T"]; 
    if p["nom"].startswith(("Tole","Ventilateur","Dissip")): continue
    lo,hi=T.min(1),T.max(1)
    for a,b in zip(lo,hi):
        if b[1]<16.9 or a[1]>40: continue
        i0,i1=np.searchsorted(xs,a[0]-.25),np.searchsorted(xs,b[0]+.25); j0,j1=np.searchsorted(zs,a[2]-.25),np.searchsorted(zs,b[2]+.25)
        if i1<=i0: i1=i0+1
        if j1<=j0: j1=j0+1
        m=(a[1]+b[1])/2
        if p["nom"].startswith("carte_controle") or (a[1]<24 and not p["nom"].startswith("carte_pmp")): H[j0:j1,i0:i1]=np.maximum(H[j0:j1,i0:i1],b[1])
        else: K[j0:j1,i0:i1]=np.minimum(K[j0:j1,i0:i1],a[1])
fig,ax=plt.subplots(1,3,figsize=(19,14))
for a,Q,t,v0,v1 in ((ax[0],H,"haut des composants controle",17,33),(ax[1],K,"dessous PMP / au-dessus",22,40),(ax[2],K-H,"hauteur libre",0,16)):
    im=a.imshow(Q,origin="lower",extent=(xs[0],xs[-1],zs[0],zs[-1]),aspect="equal",vmin=v0,vmax=v1,cmap="nipy_spectral"); a.set_title(t); plt.colorbar(im,ax=a,shrink=.6); a.grid(alpha=.3); a.locator_params(nbins=20)
fig.tight_layout(); fig.savefig("t1.png",dpi=75)
