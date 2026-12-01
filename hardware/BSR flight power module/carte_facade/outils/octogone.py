# Passe la carte facade au contour octogonal : carre 80 x 80 aux coins coupes a 45 deg, 95 mm entre pans coupes opposes.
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
# 1) contour
for d in list(b.GetDrawings()):
    if d.GetLayer()==pcbnew.Edge_Cuts: b.Remove(d)
for i in range(8):
    a=VERT[i]; c=VERT[(i+1)%8]
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetStart(pcbnew.VECTOR2I(mm(CX+a[0]),mm(CY+a[1]))); s.SetEnd(pcbnew.VECTOR2I(mm(CX+c[0]),mm(CY+c[1]))); b.Add(s)
# 2) zones
for z in b.Zones():
    o=z.Outline(); o.RemoveAllContours(); o.NewOutline()
    for (x,y) in VERT: o.Append(mm(CX+x),mm(CY+y))
    z.UnFill()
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
# 3) composants hors contour (marge 0,3) -> a deplacer
TARGET={'H103':(184.0,82.0),'H104':(184.0,118.0)}
move=[]
for fp in b.GetFootprints():
    bb=bbox(fp)
    if not all(inside(x,y,0.3) for x,y in corners(bb)) or fp.GetReference() in TARGET: move.append(fp)
print('a deplacer',[f.GetReference() for f in move])
# 4) pistes : hors contour, ou touchant un composant deplace
mvset=set(f.GetReference() for f in move)
padboxes=[]
for fp in move:
    for p in fp.Pads(): padboxes.append(p.GetBoundingBox())
def touches(t):
    pts=[t.GetPosition()] if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()]
    for pt in pts:
        for r in padboxes:
            if r.Contains(pt): return True
    return False
dele=0
for t in list(b.GetTracks()):
    pts=[t.GetPosition()] if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()]
    w=T(t.GetWidth()) if t.GetClass()!='PCB_VIA' else T(t.GetWidth(pcbnew.F_Cu))
    out=any(not inside(T(p.x),T(p.y),0.3+w/2) for p in pts)
    if out or touches(t): b.Remove(t); dele+=1
print('pistes/vias effaces',dele)
b.Save(P); b=pcbnew.LoadBoard(P)
move=[b.FindFootprintByReference(r) for r in sorted(mvset)]
# 5) nouvelle place : recherche en spirale, sans chevauchement de composant ni de piste
def bad(fp,bb):
    if not all(inside(x,y,0.3) for x,y in corners(bb)): return True
    th=tht(fp)
    for o in b.GetFootprints():
        if o is fp: continue
        if not th and not tht(o) and o.IsFlipped()!=fp.IsFlipped(): continue
        c=bbox(o)
        if bb[0]<c[2]+0.25 and bb[2]>c[0]-0.25 and bb[1]<c[3]+0.25 and bb[3]>c[1]-0.25: return True
    for t in b.GetTracks():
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
            fp.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y)))
            if not bad(fp,bbox(fp)): ok=(x,y); break
        if ok: break
    if not ok: fp.SetPosition(pcbnew.VECTOR2I(mm(x0),mm(y0))); print('PAS DE PLACE',ref)
    else: print('deplace',ref,(round(x0,2),round(y0,2)),'->',(round(ok[0],2),round(ok[1],2)))
b.Save(P); print('ok')
