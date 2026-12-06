"""r16 : USB de la BSR Drive (STM32F405) reliée au hub de la carte de contrôle (pcbnew, KiCad 9).

Ajoute J29, JST GH 4 vertical CMS sur la face B (côté carte de contrôle), à 15 mm de la prise USB-C J1, hors des
zones d'exclusion des têtes de vis (H12) :
1 GND, 2 USB1_1_P, 3 USB1_1_N, 4 GND, ergots GND. Câble GH 4 1:1 vers J30 de la carte de contrôle.
J29 se branche sur les nets côté prise (avant l'ESD U7 et la self de mode commun L1) : il profite des mêmes protections
que J1. Ne pas brancher J1 et J29 en même temps. À router : deux pistes d'environ 15 mm vers J1 / U7.
Arguments : bsr_drive_instrument.kicad_pcb  dossier_empreintes_KiCad"""
import pcbnew, sys, os
PCB, KFP = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(PCB); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
if any(f.GetReference() == "J29" for f in b.GetFootprints()):
    print("RESULT DEJA FAIT"); sys.exit(0)
f = pcbnew.FootprintLoad(os.path.join(KFP, "Connector_JST.pretty"), "JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical")
f.SetFPID(pcbnew.LIB_ID("Connector_JST", "JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical"))
f.SetReference("J29"); f.SetValue("USB vers carte de controle (GH 4)")
b.Add(f); f.SetPosition(V(100.9, 101.0)); f.Flip(f.GetPosition(), TB); f.SetOrientationDegrees(0)
nets = {"1": "GND", "2": "USB1_1_P", "3": "USB1_1_N", "4": "GND", "MP": "GND"}
for p in f.Pads():
    p.SetNet(b.FindNet(nets[p.GetNumber()]))
print("PADS J29", f.GetLayerName(), [(p.GetNumber(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in f.Pads()])
# pas de remplissage des zones : la carte garde ses remplissages d'origine (le remplissage par pcbnew change la connectivité)
pcbnew.SaveBoard(PCB, b); print("RESULT OK", flush=True)
