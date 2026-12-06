"""r16 (fin) : parité schéma / PCB et sérigraphie du bloc USB de la façade.
- nets « unconnected-(...) » donnés par le schéma posés sur les broches non connectées (U202, U203, J107 MP, SW101.1) ;
- valeurs de D118 et SW103 alignées sur le schéma ;
- références des nouvelles empreintes (petits boîtiers) passées en couche Fab : plus de texte de sérigraphie sur cuivre.
Arguments : carte.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
FP = {f.GetReference(): f for f in b.GetFootprints()}
def net(name):
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); n = b.FindNet(name)
    return n
NC = {("U202", "2"): "unconnected-(U202-FB{slash}DNC-Pad2)", ("U202", "3"): "unconnected-(U202-PG-Pad3)",
      ("U202", "6"): "unconnected-(U202-NC-Pad6)", ("U202", "7"): "unconnected-(U202-DELAY-Pad7)",
      ("U203", "9"): "unconnected-(U203-~{RESET}{slash}CDP-Pad9)", ("J107", "MP"): "unconnected-(J107-MountPin-PadMP)",
      ("SW101", "1"): "unconnected-(SW101-A-Pad1)"}
for (r, num), nm in NC.items():
    for p in FP[r].Pads():
        if p.GetNumber() == num: p.SetNet(net(nm))
FP["D118"].SetValue("SMF54A (à confirmer)")
FP["SW103"].SetValue("COUPURE PROPULSION  C&K 7101 K12 AV2 (capot rouge)")
NEW = ["U201", "U202", "U203", "U204", "Y201"] + [f"R20{i}" for i in range(1, 8)] + [f"C2{i:02d}" for i in range(1, 12)]
for r in NEW:
    f = FP[r]; t = f.Reference()
    t.SetLayer(pcbnew.F_Fab if f.GetLayer() == pcbnew.F_Cu else pcbnew.B_Fab)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.5), pcbnew.FromMM(0.5))); t.SetTextThickness(pcbnew.FromMM(0.08))
    t.SetPosition(f.GetPosition())
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
