# Remplace les pistes signal de etape3_avant par celles de la session, en gardant les vias/tronçons GND/3V3
import pcbnew,sys
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
PW={'GND','3V3'}
S=pcbnew.LoadBoard(PRJ+r"\outils\etape3_avant.kicad_pcb")
print('ses',pcbnew.ImportSpecctraSES(S,PRJ+"\\outils\\"+sys.argv[1]))
data=[]
for t in S.GetTracks():
    if t.GetNetname() in PW: continue
    if t.GetClass()=='PCB_VIA': data.append(('v',t.GetNetname(),t.GetPosition().x,t.GetPosition().y,t.GetWidth(pcbnew.F_Cu),t.GetDrill()))
    else: data.append(('t',t.GetNetname(),t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,t.GetWidth(),t.GetLayer()))
A=pcbnew.LoadBoard(PRJ+r"\outils\etape3_avant.kicad_pcb")
rm=[t for t in A.GetTracks() if t.GetNetname() not in PW]
for t in rm: A.Remove(t)
for d in data:
    net=A.FindNet(d[1])
    if d[0]=='v':
        v=pcbnew.PCB_VIA(A); v.SetPosition(pcbnew.VECTOR2I(d[2],d[3])); v.SetWidth(d[4]); v.SetDrill(d[5]); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(net); A.Add(v)
    else:
        r=pcbnew.PCB_TRACK(A); r.SetStart(pcbnew.VECTOR2I(d[2],d[3])); r.SetEnd(pcbnew.VECTOR2I(d[4],d[5])); r.SetWidth(d[6]); r.SetLayer(d[7]); r.SetNet(net); A.Add(r)
A.Save(PRJ+r"\carte_facade.kicad_pcb"); print('copies',len(data),'retires',len(rm))
