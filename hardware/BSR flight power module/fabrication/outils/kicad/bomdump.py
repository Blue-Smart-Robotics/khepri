import pcbnew, sys, json, collections, re
R="/home/claude/khepri/hardware/BSR flight power module/"
O={}
for p in ("carte_facade/carte_facade","carte_controle/khepri_carte_controle","carte_pmp/pmp_khepri","bsr_drive_instrument/bsr_drive_instrument","ecran_rond_1.75/ecran_rond_1.75","carte_led_anneau/carte_led_anneau"):
    b=pcbnew.LoadBoard(R+p+".kicad_pcb"); L=[]; oy=b.GetDesignSettings().GetAuxOrigin()
    for f in b.GetFootprints():
        F={q.GetName():q.GetText() for q in f.GetFields()}
        L.append(dict(ref=f.GetReference(),val=f.GetValue(),fp=f.GetFPIDAsString(),x=pcbnew.ToMM(f.GetPosition().x),y=pcbnew.ToMM(f.GetPosition().y),rot=f.GetOrientationDegrees(),side="B" if f.IsFlipped() else "F",dnp=f.IsDNP(),nobom=f.IsExcludedFromBOM(),nopos=f.IsExcludedFromPosFiles(),bo=f.IsBoardOnly(),attr=f.GetAttributes(),npad=len(list(f.Pads())),th=any(q.GetDrillSizeX()>0 for q in f.Pads()),F={k:v for k,v in F.items() if v.strip() and k not in("Reference","Value","Footprint")}))
    O[p.split("/")[-1]]=L
json.dump(O,open("/home/claude/work/fab/bom.json","w"),ensure_ascii=False)
