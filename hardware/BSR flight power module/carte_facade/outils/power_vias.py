# Pose une via vers le plan (In1 GND / In2 3V3) à côté de chaque pastille CMS GND/3V3, avec un court tronçon.
import pcbnew, math, sys
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
P=PRJ+r"\carte_facade.kicad_pcb"
b=pcbnew.LoadBoard(P)
mm=pcbnew.FromMM; T=pcbnew.ToMM
VD,VH,CL,SW=0.45,0.2,0.13,0.2
ONLY=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None   # via diam, perçage, isolement, largeur tronçon
X0,Y0,X1,Y1=110,60,190,140
OCT=47.5*math.sqrt(2)   # contour octogonal : |dx|+|dy| <= OCT autour de (150,100)
NETS=['GND','3V3']
LAY={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu}
def obstacles(netname, infl):
    ps={k:pcbnew.SHAPE_POLY_SET() for k in LAY}
    for k,l in LAY.items():
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                if pd.GetNetname()==netname or not pd.IsOnLayer(l): continue
                pd.TransformShapeToPolygon(ps[k],l,mm(infl),mm(0.005),pcbnew.ERROR_OUTSIDE)
        for t in b.GetTracks():
            if t.GetNetname()==netname or not t.IsOnLayer(l): continue
            t.TransformShapeToPolygon(ps[k],l,mm(infl),mm(0.005),pcbnew.ERROR_OUTSIDE)
    return ps
holes=[]
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetDrillSize().x>0: holes.append((T(pd.GetPosition().x),T(pd.GetPosition().y),T(pd.GetDrillSize().x)/2))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': holes.append((T(t.GetPosition().x),T(t.GetPosition().y),T(t.GetDrill())/2))
netinfo={n:b.FindNet(n) for n in NETS}
added=0; failed=[]
newvias=[]   # (x,y,net)
for n in NETS:
    obV=obstacles(n,CL+VD/2)      # pour le centre de la via
    obS=obstacles(n,CL+SW/2)      # pour l'axe du tronçon
    def free(x,y,ob):
        return not ob.Contains(pcbnew.VECTOR2I(mm(x),mm(y)))
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname()!=n or pd.GetDrillSize().x>0: continue
            if ONLY and fp.GetReference()+'.'+pd.GetNumber() not in ONLY: continue
            side='F' if pd.IsOnLayer(pcbnew.F_Cu) else 'B'
            px,py=T(pd.GetPosition().x),T(pd.GetPosition().y)
            sx,sy=T(pd.GetSize().x),T(pd.GetSize().y)
            if min(sx,sy)>1.6:   # pastille thermique : vias dans la pastille
                cand=[(px,py)]; stub=False
            else:
                cand=[]; stub=True
                r0=max(sx,sy)/2+VD/2+0.15
                for r in [r0+0.1*i for i in range(0,30)]:
                    for k in range(32):
                        a=2*math.pi*k/32; cand.append((px+r*math.cos(a),py+r*math.sin(a)))
            ok=None
            for (x,y) in cand:
                if x<X0+0.6 or x>X1-0.6 or y<Y0+0.6 or y>Y1-0.6 or abs(x-150)+abs(y-100)>OCT-0.9: continue
                if not (free(x,y,obV['F']) and free(x,y,obV['B'])):
                    if stub: continue
                    # pastille thermique : la face de la pastille est forcément libre, tester l'autre face
                    if not free(x,y,obV['B' if side=='F' else 'F']): continue
                if any(math.hypot(x-hx,y-hy)<hr+VH/2+0.3 for hx,hy,hr in holes): continue
                if any(math.hypot(x-vx,y-vy)<VD+CL and vn!=n for vx,vy,vn in newvias): continue
                if any(math.hypot(x-vx,y-vy)<VD+0.2 for vx,vy,vn in newvias): continue
                if stub:
                    L=math.hypot(x-px,y-py); bad=False
                    for i in range(1,21):
                        t=i/20; qx,qy=px+(x-px)*t,py+(y-py)*t
                        if pd.HitTest(pcbnew.VECTOR2I(mm(qx),mm(qy))): continue
                        if not free(qx,qy,obS[side]): bad=True;break
                        if any(math.hypot(qx-vx,qy-vy)<VD/2+SW/2+CL and vn!=n for vx,vy,vn in newvias): bad=True;break
                    if bad: continue
                ok=(x,y);break
            if not ok: failed.append(fp.GetReference()+'.'+pd.GetNumber()+':'+n); continue
            x,y=ok
            v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y))); v.SetWidth(mm(VD)); v.SetDrill(mm(VH)); v.SetNet(netinfo[n]); v.SetViaType(pcbnew.VIATYPE_THROUGH); b.Add(v)
            newvias.append((x,y,n)); holes.append((x,y,VH/2))
            if stub:
                tr=pcbnew.PCB_TRACK(b); tr.SetStart(pd.GetPosition()); tr.SetEnd(pcbnew.VECTOR2I(mm(x),mm(y))); tr.SetWidth(mm(SW)); tr.SetLayer(LAY[side]); tr.SetNet(netinfo[n]); b.Add(tr)
            added+=1
if ONLY:
    b.Save(P); print('vias',added,'echecs',failed); sys.exit()
# couture GND entre faces : grille 4 mm là où c'est libre
obV=obstacles('GND',CL+VD/2)
st=0
for gx in range(112,190,4):
    for gy in range(62,140,4):
        x,y=gx+0.0,gy+0.0
        if abs(x-150)+abs(y-100)>OCT-0.9: continue
        if not(obV['F'].Contains(pcbnew.VECTOR2I(mm(x),mm(y))) or obV['B'].Contains(pcbnew.VECTOR2I(mm(x),mm(y)))):
            if any(math.hypot(x-hx,y-hy)<hr+VH/2+0.4 for hx,hy,hr in holes): continue
            if any(math.hypot(x-vx,y-vy)<VD/2+0.6 for vx,vy,vn in newvias): continue
            v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y))); v.SetWidth(mm(VD)); v.SetDrill(mm(VH)); v.SetNet(netinfo['GND']); b.Add(v); st+=1
            newvias.append((x,y,'GND'))
b.Save(P)
print('vias pastilles',added,'couture',st,'echecs',len(failed),failed)
