# Réapplique les classes de nets du projet (pcbnew.Save() réécrit le .kicad_pro avec les valeurs par défaut)
import json,copy
p=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade\carte_facade.kicad_pro"
d=json.load(open(p,encoding='utf-8'))
c=d['net_settings']['classes']; de=[x for x in c if x['name']=='Default'][0]
de.update(clearance=0.125,track_width=0.15,via_diameter=0.45,via_drill=0.2)
def mk(n,tw,cl,pr):
    x=copy.deepcopy(de); x.update(name=n,track_width=tw,clearance=cl,priority=pr); return x
d['net_settings']['classes']=[de,mk('Puissance',0.3,0.15,0),mk('Moteur',0.3,0.15,1)]
d['net_settings']['netclass_patterns']=[{"netclass":"Puissance","pattern":"VCC"},{"netclass":"Puissance","pattern":"*BUCK_SW"},{"netclass":"Moteur","pattern":"MOT_*"}]
r=d['board']['design_settings']['rules']; r.update(min_clearance=0.125,min_track_width=0.127,min_copper_edge_clearance=0.3,min_via_diameter=0.45,min_through_hole_diameter=0.2,min_via_annular_width=0.1)
json.dump(d,open(p,'w',encoding='utf-8'),indent=2); print('pro ok')
