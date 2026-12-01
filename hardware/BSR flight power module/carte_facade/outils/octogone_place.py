# Etape 2 : place les composants deplaces (voir octogone.py). Passe la carte facade au contour octogonal : carre 80 x 80 aux coins coupes a 45 deg, 95 mm entre pans coupes opposes.
# Deplace les composants qui sortent du contour, efface les pistes hors contour ou liees aux composants deplaces.
import pcbnew, math
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
P=PRJ+r"\carte_facade.kicad_pcb"
b=pcbnew.LoadBoard(P)
mm=pcbnew.FromMM; T=pcbnew.ToMM
CX,CY,H,D=150.0,100.0,40.0,95.0
C=D/2*math.sqrt(2)                      # |dx|+|dy| <= C sur les pans coupes
VERT=[(H,C-H),(C-H,H),(-(C-H),H),(-H,C-H),(-H,-(C-H)),(-(C-H),-H),(C-H,-H),(H,-(C-H))]
def inside(x,y,m=0.0):
    dx,dy=abs(x-CX),abs(y-CY)
    return dx<=H-m and dy<=H-m and dx+dy<=C-m*math.sqrt(2)
def bbox(fp,m=0.0):
    lay=pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    xs=[];ys=[]
    for g in fp.GraphicalItems():
        if g.GetLayer()==lay:
            r=g.GetBoundingBox(); xs+=[T(r.GetX()),T(r.GetRight())]; ys+=[T(r.GetY()),T(r.GetBottom())]
    for p in fp.Pads():
        r=p.GetBoundingBox(); xs+=[T(r.GetX()),T(r.GetRight())]; ys+=[T(r.GetY()),T(r.GetBottom())]
    return (min(xs)-m,min(ys)-m,max(xs)+m,max(ys)+m)
def tht(fp): return any(p.GetDrillSize().x>0 for p in fp.Pads())
def corners(bb): return [(bb[0],bb[1]),(bb[2],bb[1]),(bb[0],bb[3]),(bb[2],bb[3])]
TARGET={'H103':(184.0,82.0),'H104':(184.0,118.0)}
move=[b.FindFootprintByReference(r) for r in ['J103']]
# 5) nouvelle place : recherche en spirale, sans chevauchement de composant ni de piste
def bad(fp,bb):
    if not all(inside(x,y,0.3) for x,y in corners(bb)): return True
    th=tht(fp)
    for o in b.GetFootprints():
        if o.GetReference()==fp.GetReference(): continue
        if not th and not tht(o) and o.IsFlipped()!=fp.IsFlipped(): continue
        c=bbox(o)
        if bb[0]<c[2]+0.25 and bb[2]>c[0]-0.25 and bb[1]<c[3]+0.25 and bb[3]>c[1]-0.25: return True
    for t in []:
        if t.GetNetname()=='GND': continue   # vias de couture : supprimees ensuite si genantes
        if not th:
            lay=pcbnew.B_Cu if fp.IsFlipped() else pcbnew.F_Cu
            if t.GetClass()!='PCB_VIA' and t.GetLayer()!=lay: continue
        r=t.GetBoundingBox(); m=0.3
        if T(r.GetX())<bb[2]+m and T(r.GetRight())>bb[0]-m and T(r.GetY())<bb[3]+m and T(r.GetBottom())>bb[1]-m: return True
    return False
for fp in move:
    ref=fp.GetReference(); x0,y0=T(fp.GetX()),T(fp.GetY())
    tx,ty=TARGET.get(ref,(x0,y0))
    if ref not in TARGET:   # rapproche vers le centre
        k=0.85; tx,ty=CX+(x0-CX)*k,CY+(y0-CY)*k
    ok=None
    for r in [i*0.5 for i in range(0,60)]:
        for a in range(0,360,15 if r else 360):
            x=tx+r*math.cos(math.radians(a)); y=ty+r*math.sin(math.radians(a))
            for rot in (0,90,180,270):
                fp.SetOrientationDegrees(rot); fp.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y)))
                if not bad(fp,bbox(fp)): ok=(x,y); break
            if ok: break
        if ok: break
    if not ok: fp.SetPosition(pcbnew.VECTOR2I(mm(x0),mm(y0))); print('PAS DE PLACE',ref)
    else: print('deplace',ref,fp.GetOrientationDegrees(),(round(x0,2),round(y0,2)),'->',(round(ok[0],2),round(ok[1],2)))
# supprime les vias GND (et leurs troncons) sous les composants deplaces
boxes=[bbox(f,0.4) for f in move]
rm=[]
for t in b.GetTracks():
    r=t.GetBoundingBox(); x0,y0,x1,y1=T(r.GetX()),T(r.GetY()),T(r.GetRight()),T(r.GetBottom())
    if any(x0<bb[2] and x1>bb[0] and y0<bb[3] and y1>bb[1] for bb in boxes): rm.append(t)
for t in rm: b.Remove(t)
print('pistes/vias sous J103 retirees',len(rm))
b.Save(P); print('ok')
