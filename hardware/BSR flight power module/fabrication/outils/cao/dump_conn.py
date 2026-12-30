import pcbnew, json, sys
R = "/home/claude/khepri/hardware/BSR flight power module/"
C = {"facade": "carte_facade/carte_facade", "controle": "carte_controle/khepri_carte_controle", "pmp": "carte_pmp/pmp_khepri", "drive": "bsr_drive_instrument/bsr_drive_instrument", "rond": "ecran_rond_1.75/ecran_rond_1.75", "anneau": "carte_led_anneau/carte_led_anneau"}
mm = pcbnew.ToMM; O = {}
for k, p in C.items():
    b = pcbnew.LoadBoard(R+p+".kicad_pcb"); d = O[k] = {}
    for f in b.GetFootprints():
        q = f.GetPosition(); r = f.GetReference()
        d[r] = dict(x=round(mm(q.x), 4), y=round(mm(q.y), 4), rot=f.GetOrientationDegrees(), side="B" if f.IsFlipped() else "F", val=str(f.GetValue()), fp=str(f.GetFPIDAsString()), dnp=bool(f.IsDNP()),
                    pads=[[str(a.GetNumber()), round(mm(a.GetPosition().x), 4), round(mm(a.GetPosition().y), 4), str(a.GetNetname()), round(mm(a.GetDrillSizeX()), 3)] for a in f.Pads()])
json.dump(O, open("/home/claude/work/cad3/cartes.json", "w"))
print({k: len(v) for k, v in O.items()})
