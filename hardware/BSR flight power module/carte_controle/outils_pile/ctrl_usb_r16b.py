"""r16b : J30 (USB vers la BSR Drive) passe en JST GH 4 à entrée latérale (pcbnew, KiCad 9).

En r16, J30 était un GH 4 vertical (BM04B-GHS-TBT) face B, en face de J29 de la Drive (GH 4 vertical, face B) : les
deux faces B se regardent à 14 mm d'écart (Drive face B y 1,4, carte de contrôle face B y 15,4). Embase GH verticale :
4,2 mm (modèle 3D KiCad) ; fiche comprise, de l'ordre de 5,7 mm. Entre les deux dos de fiche il ne restait que
2 à 3 mm pour faire tourner le câble : trop peu.

J30 devient un SM04B-GHS-TB (entrée latérale, 4,24 mm de haut), toujours face B, en (124 ; 70,55), ouverture tournée
vers +x, c'est-à-dire vers J29 de la Drive, qui se projette en (139,97 ; 70,55) sur la carte de contrôle. Le câble sort
à plat à ≈ 2 mm sous la carte de contrôle, file vers +x et plonge dans J29 : un seul coude de ≈ 6 mm de rayon.
Montage : brancher le câble sur J29 (Drive, par le dessus), puis sur J30 (carte de contrôle tenue en main), poser la
carte de contrôle ; le mou reste dans l'entre-deux, libre de composants à cet endroit côté carte de contrôle.
Mêmes nets qu'en r16 : 1 GND, 2 DRIVE_USB_DP, 3 DRIVE_USB_DN, 4 GND, ergots GND (câble GH 4 1:1 vers J29 de la Drive).
Arguments : e_dolly.kicad_pcb  dossier_empreintes_KiCad"""
import pcbnew, sys, os, math
PCB, KFP = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(PCB); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
NAME = "JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal"
FP = {f.GetReference(): f for f in b.GetFootprints()}
old = FP["J30"]
if "SM04B" in str(old.GetFPID().GetLibItemName()):
    print("RESULT DEJA FAIT"); sys.exit(0)
b.Remove(old)
f = pcbnew.FootprintLoad(os.path.join(KFP, "Connector_JST.pretty"), NAME)
f.SetFPID(pcbnew.LIB_ID("Connector_JST", NAME))
f.SetReference("J30"); f.SetValue("USB vers BSR Drive (GH 4 entree laterale)")
b.Add(f); f.SetPosition(V(124.0, 70.55)); f.Flip(f.GetPosition(), TB)

def ouverture():
    """direction de l'ouverture = des pastilles de signal vers les ergots (MP), dans le plan de la carte"""
    sig = [p.GetPosition() for p in f.Pads() if p.GetNumber() in ("1", "2", "3", "4")]
    mp = [p.GetPosition() for p in f.Pads() if p.GetNumber() == "MP"]
    sx = sum(TM(p.x) for p in sig) / len(sig); sy = sum(TM(p.y) for p in sig) / len(sig)
    mx = sum(TM(p.x) for p in mp) / len(mp); my = sum(TM(p.y) for p in mp) / len(mp)
    n = math.hypot(mx - sx, my - sy)
    return (mx - sx) / n, (my - sy) / n

choix = None
for a in (0, 90, 180, 270):
    f.SetOrientationDegrees(a)
    dx, dy = ouverture()
    print("rotation", a, "ouverture", round(dx, 2), round(dy, 2))
    if dx > 0.95:
        choix = a; break
if choix is None:
    raise SystemExit("aucune rotation ne tourne l'ouverture vers +x")
f.SetOrientationDegrees(choix)
nets = {"1": "GND", "2": "DRIVE_USB_DP", "3": "DRIVE_USB_DN", "4": "GND", "MP": "GND"}
for p in f.Pads():
    p.SetNet(b.FindNet(nets[p.GetNumber()]))
print("PADS J30", f.GetLayerName(), choix, [(p.GetNumber(), round(TM(p.GetPosition().x), 3), round(TM(p.GetPosition().y), 3), p.GetNetname()) for p in f.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b); print("RESULT OK", flush=True)
