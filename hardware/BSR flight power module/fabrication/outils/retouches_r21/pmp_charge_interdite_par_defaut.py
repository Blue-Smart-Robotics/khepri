# PMP : la charge devient interdite par defaut. Q12 passe en serie dans la commande d'autorisation (entre R1 et Q2) :
# PMP_CHG_EN haut = charge permise ; bas, en l'air ou carte de controle eteinte = charge interdite. Aucun composant ajoute.
import gc; gc.disable()
import pcbnew, os
p="/home/claude/khepri/hardware/BSR flight power module/carte_pmp/pmp_khepri.kicad_pcb"; b=pcbnew.LoadBoard(p); mm=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
n=pcbnew.NETINFO_ITEM(b,"CHG_SW"); b.Add(n); N={k:b.FindNet(k) for k in ("CHG_SW","NetQ2_5","PP_EN")}; assert all(N.values())
pad=lambda r,k: next(q for q in b.FindFootprintByReference(r).Pads() if q.GetNumber()==k)
pad("Q12","3").SetNet(N["NetQ2_5"]); pad("Q12","2").SetNet(N["CHG_SW"]); pad("Q2","6").SetNet(N["CHG_SW"])
u=lambda v:round(v/1e6,3); ote=[]
for t in b.GetTracks():
    if t.GetClass()=="PCB_VIA": continue
    s,e=(u(t.GetStart().x),u(t.GetStart().y)),(u(t.GetEnd().x),u(t.GetEnd().y))
    if t.GetNetname()=="NetQ2_5" and s in ((143.916,48.108),(143.916,48.566)): ote.append(t)
    if t.GetNetname()=="PP_EN" and t.GetLayer()==pcbnew.B_Cu and s in ((142.75,49.75),(141.6,50.9)) and e in ((141.6,50.9),(140.9,51.01)): ote.append(t)
assert len(ote)==4, [(u(t.GetStart().x),u(t.GetStart().y)) for t in ote]
def piste(net,L,w,*q):
    for a,c in zip(q,q[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(L); t.SetNet(N[net]); b.Add(t)
def via(net,x,y):
    t=pcbnew.PCB_VIA(b); t.SetPosition(V(x,y)); t.SetWidth(mm(.45)); t.SetDrill(mm(.2)); t.SetNet(N[net]); b.Add(t)
piste("NetQ2_5",pcbnew.B_Cu,.2,(143.281,50.216),(142.497,51.0),(140.9,51.0))
piste("CHG_SW",pcbnew.B_Cu,.2,(143.916,48.108),(143.758,48.108),(143.4,47.75)); via("CHG_SW",143.4,47.75)
piste("CHG_SW",pcbnew.F_Cu,.2,(143.4,47.75),(143.25,47.9),(142.2,47.9),(141.2,48.9),(141.2,52.15),(140.75,52.6)); via("CHG_SW",140.75,52.6)
piste("CHG_SW",pcbnew.B_Cu,.2,(140.75,52.6),(139.95,52.6))
for t in ote: b.Remove(t)
b.Save(p); os._exit(0)
