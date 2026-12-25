"""BSR Drive instrument r23 : bornes de phase M4 50 A (746600430) -> M5 70 A (Wurth 7466005R), pas 9,5 -> 10,8 mm.
J14 et J19 (borniers d'origine, non montes, a la meme place) retires ; C94 descendu de 1,4 mm. Deja applique : ne pas relancer."""
import gc; gc.disable()
import pcbnew, sys, os, math
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(mm(x),mm(y)); T={f.GetReference():f for f in b.GetFootprints()}; Y=124.6; J=[T["J14"],T["J19"]]
POS={"J18":102.2,"J17":113.0,"J16":123.8,"J13":180.7,"J12":191.5,"J11":202.3}
for r,x in POS.items():
    f=T[r]; f.SetPosition(V(x,Y)); f.SetValue("7466005R"); f.SetAttributes(pcbnew.FP_SMD); f.SetFPID(pcbnew.LIB_ID("KHEPRI","REDCUBE_7466005R_M5_D9")); f.SetField("MPN","7466005R"); f.SetField("Description","borne Wurth REDCUBE SMT M5, 70 A, 2,2 N.m ; trou metallise 6,2 fini (la phase arrive par la face Top)")
    p=list(f.Pads())[0]; p.SetDrillSize(V(6.2,6.2)); ps=p.Padstack(); ps.SetMode(pcbnew.PADSTACK.MODE_FRONT_INNER_BACK if hasattr(pcbnew.PADSTACK,"MODE_FRONT_INNER_BACK") else 1)
    for l,d in ((pcbnew.F_Cu,7.6),(pcbnew.In1_Cu,7.6),(pcbnew.B_Cu,9.8)): p.SetSize(l,V(d,d))
    L=p.GetLayerSet(); L.RemoveLayer(pcbnew.F_Mask); p.SetLayerSet(L); p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL); p.SetLocalClearance(mm(.29))
    for g in list(f.GraphicalItems()):
        if g.GetLayer()==pcbnew.B_CrtYd: g.SetEnd(V(x+4.95,Y))
    def forme(lay,w,**k):
        s=pcbnew.PCB_SHAPE(f); s.SetLayer(lay); s.SetWidth(mm(w)); return s
    c=forme(pcbnew.B_Fab,.1); c.SetShape(pcbnew.SHAPE_T_CIRCLE); f.Add(c); c.SetCenter(V(x,Y)); c.SetEnd(V(x+4.5,Y))
    for q in range(4):          # pochoir : 4 secteurs, diametres 6,6 a 9,6
        a0,a1=[math.radians(90*q+e) for e in (7,83)]; n=16; P=[(x+R*math.cos(a0+(a1-a0)*i/n),Y+R*math.sin(a0+(a1-a0)*i/n)) for R,I in ((4.8,range(n+1)),(3.3,range(n,-1,-1))) for i in I]
        s=forme(pcbnew.B_Paste,0); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetFilled(True); f.Add(s); s.SetPolyPoints([V(*q_) for q_ in P])
c=T["C94"]; c.SetPosition(V(99.35,128.6)); print("C94",[(p.GetNumber(),round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2)) for p in c.Pads()])
m=lambda v:round(v/1e6,2)
for t in b.GetTracks():
    s,e=t.GetStart(),t.GetEnd(); via=t.Type()==pcbnew.PCB_VIA_T; n=t.GetNetname()
    if n.startswith("SH_") and ((via and m(s.y)>125) or (not via and any(math.hypot(m(q.x)-x,m(q.y)-Y)<4.6 for q in (s,e) for x in POS.values()))): J.append(t)
    if n=="NetC94_1" and not via and m(s.y)>127: J.append(t)
t=pcbnew.PCB_TRACK(b); t.SetNet(b.FindNet("NetC94_1")); t.SetLayer(pcbnew.F_Cu); t.SetWidth(mm(.5)); t.SetStart(V(97.35,127.8)); t.SetEnd(V(97.6,128.35)); b.Add(t)
t=pcbnew.PCB_TRACK(b); t.SetNet(b.FindNet("NetC94_1")); t.SetLayer(pcbnew.F_Cu); t.SetWidth(mm(.5)); t.SetStart(V(97.6,128.35)); t.SetEnd(V(98.65,128.6)); b.Add(t)
print(len(J),"retires"); [b.Remove(j) for j in J]; b.Save(sys.argv[2]); os._exit(0)
