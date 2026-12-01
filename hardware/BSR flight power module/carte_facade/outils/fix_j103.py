import pcbnew
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
b=pcbnew.LoadBoard(PRJ+r"\carte_facade.kicad_pcb"); T=pcbnew.ToMM
rm=[]
for t in b.GetTracks():
    if t.GetNetname()!='3V3': continue
    if t.GetClass()=='PCB_VIA':
        if abs(T(t.GetX())-124.7)<0.3 and abs(T(t.GetY())-128.7)<0.3: rm.append(t); vx,vy=t.GetX(),t.GetY()
for t in b.GetTracks():
    if t.GetNetname()=='3V3' and t.GetClass()=='PCB_TRACK':
        if (abs(T(t.GetEndX())-124.7)<0.3 and abs(T(t.GetEndY())-128.7)<0.3) or (abs(T(t.GetStartX())-124.7)<0.3 and abs(T(t.GetStartY())-128.7)<0.3): rm.append(t)
for t in rm: b.Remove(t)
b.Save(PRJ+r"\carte_facade.kicad_pcb"); print('retires',len(rm))
