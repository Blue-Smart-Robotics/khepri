"""r16 : pastilles USB D+/D- de l'écran rond (TP5 USB_P, TP6 USB_N) à côté de J2 — PCB (pcbnew, KiCad 9).
Arguments : ecran_rond_1.75.kicad_pcb  dossier_empreintes_KiCad  rond_r16.json"""
import pcbnew, sys, os, json
PCB, KFP, J = sys.argv[1], sys.argv[2], sys.argv[3]
b = pcbnew.LoadBoard(PCB); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
if any(f.GetReference() == "TP5" for f in b.GetFootprints()):
    print("RESULT DEJA FAIT"); sys.exit(0)
paths = json.load(open(J))
for ref, net, x, y in (("TP5", "USB_P", 112.4, 114.1), ("TP6", "USB_N", 111.6, 116.6)):
    f = pcbnew.FootprintLoad(os.path.join(KFP, "TestPoint.pretty"), "TestPoint_Pad_1.5x1.5mm")
    f.SetFPID(pcbnew.LIB_ID("TestPoint", "TestPoint_Pad_1.5x1.5mm")); f.SetReference(ref); f.SetValue(net)
    b.Add(f); f.SetPosition(V(x, y)); f.SetPath(pcbnew.KIID_PATH(paths[ref]["path"]))
    for p in f.Pads(): p.SetNet(b.FindNet(net))
    print("PADS", ref, [(p.GetNumber(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in f.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b); print("RESULT OK", flush=True)
