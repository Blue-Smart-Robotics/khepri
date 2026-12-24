"""ecran rond r21c : J2 passe en GH 8 (broches 1 a 6 au meme endroit, 7 HP+, 8 HP-), J5 supprimee, TP1 et TP3 decales"""
import gc; gc.disable()
import pcbnew, sys, os
F,S=sys.argv[1:3]; b=pcbnew.LoadBoard(F); MM=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(MM(x),MM(y)); T={f.GetReference():f for f in b.GetFootprints()}; J=[]
a=T["J2"]; nets={p.GetNumber():p.GetNet() for p in a.Pads() if p.GetNetname()}; nets["7"],nets["8"]=b.FindNet("SPK_P"),b.FindNet("SPK_N"); x0=[p.GetPosition().x/1e6 for p in a.Pads() if p.GetNumber()=="1"][0]
n=pcbnew.FootprintLoad("/usr/share/kicad/footprints/Connector_JST.pretty","JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal"); n.SetFPID(pcbnew.LIB_ID("Connector_JST","JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal")); n.SetReference("J2"); n.SetValue("FACADE J102 + HP : D- D+ 5V GND TX RX HP+ HP-"); n.SetPath(a.GetPath()); n.SetSheetname(a.GetSheetname()); n.SetSheetfile(a.GetSheetfile()); n.SetAttributes(a.GetAttributes()); b.Add(n); n.SetOrientationDegrees(180); n.SetPosition(V(111.155,113.25)); 
d=x0-[p.GetPosition().x/1e6 for p in n.Pads() if p.GetNumber()=="1"][0]; print("decalage broche 1",round(d,4)); n.SetPosition(V(111.155+d,113.25))
for p in n.Pads():
    if p.GetNumber() in nets: p.SetNet(nets[p.GetNumber()])
n.SetField("Description","JST GH 8 points couche (SM08B-GHS-TB), broches 1 a 6 vers J102 de la facade (fiche PHR-6) : 1 = D-, 2 = D+, 3 = +5 V, 4 = GND, 5 = TX (GPIO17, sortie ESP32), 6 = RX (GPIO18), 7 = HP+, 8 = HP- (haut-parleur Visaton K 28 WP derriere la facade)")
n.Reference().SetVisible(a.Reference().IsVisible()); n.Value().SetVisible(a.Value().IsVisible()); J+= [a,T["J5"]]
T["TP1"].SetPosition(V(116.75,92.25)); T["TP3"].SetPosition(V(116.75,89.4))
rip=set(sys.argv[3].split(","))
for t in b.GetTracks():
    if t.GetNetname() in rip: J.append(t)
for t in b.GetTracks():
    e=[(round(p.x/1e6,2),round(p.y/1e6,2)) for p in (t.GetStart(),t.GetEnd())]
    if t.GetNetname()=="+3V3" and (107.9,114.15) in e: J.append(t)
# pistes d'autres equipotentielles sous les nouvelles pastilles
for p in n.Pads():
    r=p.GetBoundingBox(); r.Inflate(MM(.15)); q=p.GetNetname()
    for t in b.GetTracks():
        if t.GetNetname() not in rip and t.GetNetname()!=q and t.IsOnLayer(pcbnew.F_Cu) and t.GetBoundingBox().Intersects(r): print("gene",p.GetNumber(),t.GetNetname(),t.GetClass(),[round(v/1e6,2) for v in (t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)])
for j in J: b.Remove(j)
b.Save(S); os._exit(0)
