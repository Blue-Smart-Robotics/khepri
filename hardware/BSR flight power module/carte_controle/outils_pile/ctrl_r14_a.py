"""r14 : arrivee des inverseurs de la facade sur la carte de controle.
- J29 : JST GH 6 vertical CMS (BM06B-GHS-TBT), face avant, en (161,5 ; 64), cable GH 1:1 depuis J107 de la facade :
  1 GND (commun des inverseurs, SW_COM facade), 2 /Alimentation secours/SW_SEC (MARCHE / ARRET : contact ferme a la
  masse = marche, en parallele de J23), 3 SW_VOL, 4 SW_SOL, 5 SW_PROP_MARCHE, 6 SW_PROP_COUPE.
- U42 (PCA9555) : IO0_4 a IO0_7 (pattes 8 a 11, libres, rappels internes, INT sur INT_PWR) = SW_VOL, SW_SOL,
  SW_PROP_MARCHE, SW_PROP_COUPE. Inverseurs a deux contacts lus tous les deux : les deux ouverts = fil coupe.
- Reste au schema (Halil) : J29 et les 4 nets, EN de U2 (TPS54560) pilote par SW_SEC pour que l'arret coupe aussi le bus.
Arguments : carte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
KFP = r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints"
if b.FindFootprintByReference("J29") is not None:
    print("RESULT DEJA FAIT"); sys.exit(0)
def net(name):
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return b.FindNet(name)
J29 = {"1": "GND", "2": "/Alimentation secours/SW_SEC", "3": "SW_VOL", "4": "SW_SOL", "5": "SW_PROP_MARCHE", "6": "SW_PROP_COUPE"}
for v in J29.values():
    if v.startswith(("GND", "/")) and (b.FindNet(v) is None or b.FindNet(v).GetNetCode() <= 0):
        print("RESULT ECHEC net absent", v); sys.exit(1)
N = {v: net(v) for v in J29.values()}
j = pcbnew.FootprintLoad(KFP + r"\Connector_JST.pretty", "JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical")
b.Add(j); j.SetPosition(V(161.5, 64.0))
j.SetReference("J29"); j.SetValue("INVERSEURS facade (GH 6, cable 1:1 vers J107)")
for p in [q for q in b.GetPads() if q.GetParentFootprint().GetReference() == "J29"]:
    if p.GetNumber() in J29: p.SetNet(N[J29[p.GetNumber()]])
    elif p.GetNumber() == "MP": p.SetNet(N["GND"])
    print("J29", p.GetNumber(), p.GetNetname(), round(pcbnew.ToMM(p.GetPosition().x), 3), round(pcbnew.ToMM(p.GetPosition().y), 3))
u = b.FindFootprintByReference("U42")
U42 = {"8": "SW_VOL", "9": "SW_SOL", "10": "SW_PROP_MARCHE", "11": "SW_PROP_COUPE"}
for p in [u.FindPadByNumber(k) for k in U42]:
    if p.GetNumber() in U42:
        print("U42", p.GetNumber(), p.GetNetname(), "->", U42[p.GetNumber()]); p.SetNet(N[U42[p.GetNumber()]])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
