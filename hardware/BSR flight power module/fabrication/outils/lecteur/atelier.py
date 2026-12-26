"""atelier.py : scenes de fabrication (plateau plat) pour l'animation autonome : laser + pliage, fraiseuse, tour, imprimantes 3D"""
import numpy as np, ezdxf, ezdxf.path, trimesh, os, glob
from shapely.geometry import Polygon, LineString, box, MultiPolygon; from shapely.ops import unary_union, split; from shapely import affinity
S=os.environ.get("SORTIE","/home/claude/work/fab/sortie")
def dxf(n):
    d=ezdxf.readfile(f"{S}/tolerie_et_cuivre/{n}.dxf"); L=[]; pl=[]
    for e in d.modelspace():
        if e.dxf.layer=="DECOUPE": L.append(np.array([(p.x,p.y) for p in ezdxf.path.make_path(e).flattening(.05)]))
        elif e.dxf.layer=="PLIAGE": pl.append(np.array([(e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y)],float))
    P=sorted((Polygon(c) for c in L if len(c)>3),key=lambda p:-p.area); ext=P[0].buffer(0)
    for q in P[1:]: ext=ext.difference(q.buffer(0))
    contours=[np.array(p.exterior.coords) for p in P[1:]]+[np.array(P[0].exterior.coords)]; return ext,contours,pl
def ext(p,h):
    M=[trimesh.creation.extrude_polygon(q,h) for q in (p.geoms if hasattr(p,"geoms") else [p]) if q.area>.05]; return trimesh.util.concatenate(M)
def yhaut(V): V=np.asarray(V,float); return np.c_[V[:,0],V[:,2],-V[:,1]]                 # Z de la CAO -> Y vers le haut
def scenes(put,corps):
    """put(V, F) -> indice de forme ; corps(id) -> (sommets monde, faces, couleur)"""
    O=[]
    def feuille(nom,ep,coul,x,z,angle,final=None,tourne=None):
        p,C,pl=dxf(nom); 
        if len(pl):
            v=np.array([(q[1]-q[0])/np.linalg.norm(q[1]-q[0]) for q in pl]); lg=np.array([np.linalg.norm(q[1]-q[0]) for q in pl]); u=v[lg.argmax()]; ang=-np.degrees(np.arctan2(u[1],u[0]))
        else: ang=0; u=np.array([1.,0])
        R=lambda a:(np.c_[a[:,0]*np.cos(np.radians(ang))-a[:,1]*np.sin(np.radians(ang)),a[:,0]*np.sin(np.radians(ang))+a[:,1]*np.cos(np.radians(ang))])
        p=affinity.rotate(p,ang,origin=(0,0)); c=np.array(p.envelope.centroid.coords[0]); p=affinity.translate(p,-c[0],-c[1]); C=[R(a)-c for a in C]; pl=[R(q)-c for q in pl]
        if final: p=affinity.scale(p,-1,1,origin=(0,0)); C=[a*[-1,1] for a in C]; pl=[q*[-1,1] for q in pl]       # le developpe est vu de l'exterieur
        b=p.bounds
        lignes=sorted({round(float(q[:,1].mean()),2) for q in pl if abs(q[0,1]-q[1,1])<.05 and abs(q[0,0]-q[1,0])>.45*(b[2]-b[0])}); Y=[b[1]-1]+lignes+[b[3]+1]; bandes=[]
        for y0,y1 in zip(Y,Y[1:]):
            q=p.intersection(box(b[0]-1,y0,b[2]+1,y1)); m=ext(q,ep); bandes.append(put(yhaut(m.vertices),m.faces))
        o=dict(k="laser",nom=nom,c=coul,x=x,z=z,ep=ep,b=[float(v) for v in b],plis=[-y for y in lignes],angle=angle,bandes=bandes,traits=[[round(float(v),2) for q in simp(a) for v in q] for a in C])
        if final:
            V,F,_=corps(final); V=V@np.array(tourne,float).T; V=V-np.array([(V[:,0].min()+V[:,0].max())/2,V[:,1].min(),(V[:,2].min()+V[:,2].max())/2]); o["final"]=put(V,F)
        return o
    def simp(a): return np.array(LineString(a).simplify(.05).coords)
    ALU,CU,PA="#c4c9ce","#cc7a45","#3a3d42"; T1=[[0,0,-1],[0,1,0],[1,0,0]]; T2=[[0,0,-1],[0,-1,0],[-1,0,0]]
    O.append(dict(titre="Découper et plier les 2 tôles",note="Aluminium 5754 H111 de 1 mm.\nLa découpe laser suit le contour et tous les trous, puis la plieuse forme les pans à 45°.\nTôle du bas : une seule feuille, plier d'abord les 2 joues de l'encoche.",machine="laser",items=[feuille("Tole_Demi_Octo_Haut_developpe",1,ALU,0,-95,45,"pieces.t_le_du_haut",T2),feuille("Tole_Demi_Octo_Bas_developpe",1,ALU,0,95,45,"pieces.t_le_du_bas",T1)]))
    it=[feuille("Barrette_DC_Plus_r21_developpe",3,CU,-62,0,90),feuille("Barrette_DC_Moins_r21_developpe",3,CU,-32,0,90)]
    for i,c in enumerate(("rouge","noire","orange")):
        for j in (0,1): it.append(feuille("Barrette_Phase_"+c,2,CU,24+34*j,-34+34*i,0))
    O.append(dict(titre="Découper et plier le cuivre",note="Cuivre Cu-ETP : 3 mm pour les 2 barrettes du bus, 2 mm pour les 6 barrettes de phase.\nLes barrettes du bus ont 2 plis à 90°. Tarauder M4 le trou de Ø 3,3.\nÉbavurer les deux faces.",machine="laser",items=it))
    V,F,_=corps("pieces.dissipateur"); V=V@np.array([[0,0,1],[0,1,0],[-1,0,0]],float).T; V-=np.array([(V[:,0].min()+V[:,0].max())/2,V[:,1].min(),(V[:,2].min()+V[:,2].max())/2]); d=V.max(0)-V.min(0)
    O.append(dict(titre="Fraiser le dissipateur",note="Aluminium 6061, fraiseuse à commande numérique, d'après le STEP et le plan de fabrication/usinage.\nLe plateau doit être plan : il refroidit les transistors de la BSR Drive.",machine="fraise",items=[dict(k="fraise",c="#b9bfc5",x=0,z=0,f=put(V,F),d=[float(v) for v in d])]))
    it=[]
    for i,(n,c) in enumerate([("pieces.entretoise_de_phase_36",CU)]*3+[("pieces.travers_e_pneumatique[0]","#c9a84c")]*3):
        V,F,_=corps(n); V=V-(V.max(0)+V.min(0))/2; a=int(np.argmax(np.ptp(V,0))) if i>2 else None
        if a is None:                                  # entretoise : axe = direction du trou, ici la plus isolee des trois etendues
            e=np.ptp(V,0); a=int(np.argmax([abs(e[k]-np.median(e)) for k in range(3)]))
        V=V[:,[a,(a+1)%3,(a+2)%3]]; V=V-(V.max(0)+V.min(0))/2; d=np.ptp(V,0); it.append(dict(k="tour",c=c,x=-50+50*(i%3),z=-20+40*(i//3),f=put(V,F),d=[float(v) for v in d]))
    O.append(dict(titre="Tourner entretoises et traversées",note="Au tour : 6 entretoises de phase en cuivre, 6 écrous à collet et 3 traversées à double embout en laiton.\nPlans dans fabrication/usinage et fabrication/tolerie_et_cuivre.",machine="tour",items=it))
    def plateau(titre,note,L,c=PA,larg=250):
        x=z=0; ran=0; it=[]
        for n in L:
            m=trimesh.load(f"{S}/impression_3d/STL/{n}.stl"); V=yhaut(m.vertices); V=V-np.array([V[:,0].min(),V[:,1].min(),V[:,2].min()]); d=V.max(0)
            if x+d[0]>larg: x=0; z+=ran+8; ran=0
            it.append(dict(k="imp",c="#e9ebe6" if n.startswith(("Cloche","Bande")) else c,x=float(x),z=float(z),f=put(V,m.faces),d=[float(v) for v in d],nom=n)); x+=d[0]+8; ran=max(ran,d[2])
        lx=max(i["x"]+i["d"][0] for i in it); lz=max(i["z"]+i["d"][2] for i in it)
        for i in it: i["x"]-=lx/2; i["z"]-=lz/2
        O.append(dict(titre=titre,note=note,machine="imprimante",items=it,lit=[float(lx)+24,float(lz)+24]))
    plateau("Imprimer le boîtier","Vue simplifiée d'une imprimante 3D. Conseillé : commander en PA12 (MJF ou SLS), noir.\nFond arrière et tiroir des cellules : PA12 ignifugé, UL 94 V-0.\nFichiers déjà orientés dans fabrication/impression_3d/STL.",["Capot_Facade_Octo","Plaque_Fond_Octo","Fond_Arriere_Octo","Cadre_Ventilateur","Berceau_Cellules","Bride_DTM_haute","Bride_DTM_basse"])
    plateau("Imprimer le bouton et les petites pièces","Bague, fourche, supports d'écran, socle du moteur, montant et guide : PA12 noir.\nBande lumineuse en PETG translucide, les 2 cloches en résine étanche.\nSocle de la garde : seulement après avoir mesuré la garde MS25224-1 reçue.",["Bague_Rotative_175_TDB","MountBase","Support_Ecran_175","Entretoise_Ecran_175","RotorSpacer_TDB","Bande_LED","Montant_Avant","Socle_Garde","Guide_Nappe_Gauche","Cloche_MS5611_TE","Cloche_MS5611_Statique"],larg=200)
    return O
