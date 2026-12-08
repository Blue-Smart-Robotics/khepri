"""r19 : SW101 (7101) et SW102 (7101) remplacés sur le PCB par un seul C&K 7211 K12 AV2 (pcbnew, KiCad 9), centré
entre leurs anciennes places : KiCad (162,95 ; 130,4), assemblage (30,28 ; -30,4), même orientation que l'ancien SW101.
Bornes : 1 en l'air, 2 SW_COM, 3 SW_MARCHE (pôle 1) ; 4 SW_SOL, 5 SW_COM, 6 SW_VOL (pôle 2). Le chemin de schéma de
l'ancien SW101 (unité A du symbole à deux unités) est repris.
Arguments : carte_facade.kicad_pcb dossier_facade.pretty"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
FP = {f.GetReference(): f for f in b.GetFootprints()}
if FP["SW101"].GetFPID().GetLibItemName() == "CK_7211_K12_AV2_Vertical":
    print("RESULT DEJA FAIT"); sys.exit(0)
a, s2 = FP["SW101"], FP.get("SW102")
n = pcbnew.FootprintLoad(sys.argv[2], "CK_7211_K12_AV2_Vertical")
n.SetFPID(pcbnew.LIB_ID("facade", "CK_7211_K12_AV2_Vertical"))
b.Add(n)
n.SetPosition(pcbnew.VECTOR2I(FM(162.95), FM(130.4))); n.SetOrientation(a.GetOrientation())
if a.IsFlipped() != n.IsFlipped(): n.Flip(n.GetPosition(), False)
n.SetReference("SW101"); n.SetValue("ARRET / SOL / VOL  C&K 7211 K12 AV2")
n.SetPath(a.GetPath())
for k in ("Sheetfile", "Sheetname"):
    try: n.SetSheetfile(a.GetSheetfile()); n.SetSheetname(a.GetSheetname())
    except Exception: pass
def net(nom):
    x = b.FindNet(nom)
    if x is None: x = pcbnew.NETINFO_ITEM(b, nom); b.Add(x)
    return x
NETS = {"2": "SW_COM", "3": "SW_MARCHE", "4": "SW_SOL", "5": "SW_COM", "6": "SW_VOL"}
for p in n.Pads():
    if p.GetNumber() in NETS: p.SetNet(net(NETS[p.GetNumber()]))
    else: p.SetNet(net("unconnected-(SW101-A-Pad1)"))
print("ancien SW101", round(TM(a.GetPosition().x), 2), round(TM(a.GetPosition().y), 2), a.GetOrientationDegrees(),
      "SW102", round(TM(s2.GetPosition().x), 2) if s2 else None)
b.Remove(a)
if s2: b.Remove(s2)
print("pastilles", [(p.GetNumber(), round(TM(p.GetPosition().x), 3), round(TM(p.GetPosition().y), 3), p.GetNetname()) for p in n.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
