import pcbnew, sys, collections
R="/home/claude/khepri/hardware/BSR flight power module/"
for p in ("carte_facade/carte_facade","carte_controle/khepri_carte_controle","carte_pmp/pmp_khepri","bsr_drive_instrument/bsr_drive_instrument","ecran_rond_1.75/ecran_rond_1.75","carte_led_anneau/carte_led_anneau"):
    b=pcbnew.LoadBoard(R+p+".kicad_pcb"); c=collections.Counter(); n=0; at=collections.Counter()
    for f in b.GetFootprints():
        n+=1
        for q in f.GetFields():
            if q.GetText().strip(): c[q.GetName()]+=1
        at[("DNP" if f.IsDNP() else "")+(" noBOM" if f.IsExcludedFromBOM() else "")+(" noPOS" if f.IsExcludedFromPosFiles() else "")+(" boardonly" if f.IsBoardOnly() else "")]+=1
    s=b.GetDesignSettings(); print(p.split("/")[-1],n,dict(c.most_common(14)),dict(at),"ep",pcbnew.ToMM(s.GetBoardThickness()),"couches",b.GetCopperLayerCount())
