# isol.py : distances exactes entre conducteurs de potentiels differents (barres, ecrous, vis, bornes, chassis, boitiers de composants)
import sys; sys.argv=["x"]
from trajet import P, boite
import numpy as np, re, pickle
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
S=float(__import__("os").environ.get("SEUIL","3"))
def pot(p):
    n=p["nom"]; c=p["court"]; b=boite(p["s"]); m=(b[:3]+b[3:])/2
    if n.startswith(("F_","T_")): return None
    if "Barrette_DC_Plus" in n or "_Plus" in c: return "DC+"
    if "Barrette_DC_Moins" in n or "_Moins" in c: return "DC-"
    if "REDCUBE" in n and "CMS" in n: return "DC+" if m[0]<17 else "DC-"
    if "REDCUBE" in n and "SMD_enc" in n: return "DC+" if m[0]<17 else "DC-"
    if "Vis_M4x6_ISO7380_Pile" in n: return "DC+" if m[0]<17 else "DC-"
    if "Vis_BusDC" in n: return "DC+" if m[0]<17 else "DC-"
    if re.search(r"Barrette_Phase|Entretoise_Phase|Ecrou_M6|REDCUBE_746600430$",n) or ("Vis" in n and "hase" in n):
        z=m[2]; k=("R1",-74),("B1",-96.5),("O1",-119),("R2",-152.5),("B2",-175),("O2",-197.5)
        if "Barrette" in n: return "PH_"+n[-2:]
        if "REDCUBE" in n or "Vis" in n: k=("R1",-87),("B1",-96.5),("O1",-106),("R2",-165.5),("B2",-175),("O2",-184.5)
        return "PH_"+min(k,key=lambda q:abs(q[1]-z))[0]
    if re.match(r"(Dissipateur|Tole_)",c) or re.match(r"Entretoise_M3",c) or re.match(r"Vis_M[23]",c) or "Visserie" in n: return "CHASSIS"
    if p["src"].startswith(("carte_","bsr","ecran","drive")) or "/" in n: 
        return "COMP"
    return None
L=[]
for p in P:
    try: q=pot(p)
    except Exception as e: q=None
    if q: L.append((q,p,boite(p["s"])))
if __name__=="__main__":
    import collections; print(collections.Counter(q for q,_,_ in L))
    act=[x for x in L if x[0].startswith(("DC","PH"))]; R=[]
    for i,(q,p,b) in enumerate(act):
        for (r,o,c) in L:
            if r==q or o is p: continue
            if r.startswith(("DC","PH")) and P.index(o)<P.index(p): continue
            d=np.maximum(np.maximum(b[:3]-c[3:],c[:3]-b[3:]),0); 
            if np.linalg.norm(d)>S: continue
            e=BRepExtrema_DistShapeShape(p["s"],o["s"]); v=e.Value()
            if v<S:
                a=e.PointOnShape1(1); R.append((round(v,3),q,p["court"][:34],r,o["nom"][-46:],(round(a.X(),1),round(a.Y(),1),round(a.Z(),1))))
    for r in sorted(R,key=lambda k:k[0]): print(*r,sep=" | ")
