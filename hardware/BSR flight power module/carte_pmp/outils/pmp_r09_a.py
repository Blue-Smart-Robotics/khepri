"""PMP r09 : la barrette + (piece unique, pleine largeur X 148 -> 168,5) passe sous la PMP de Y 137,5 a 192,5.
- retire les trous HP3 (166,5 ; 157,29) et HP6 (148,1 ; 147,29) : ils tombaient sur la barrette, leurs entretoises F-F
  15 mm sont supprimees (la PMP repose sur HM1, HM2 et sur les deux barrettes vissees a JB3 / JB4) ;
- supprime 3 bouts de piste GND en l'air de la couche du dessous (heritage de l'import Altium, extremites non
  connectees) qui passaient sous la barrette + et raccourcit le 4e a Y 134,5."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); TM = pcbnew.ToMM; FM = pcbnew.FromMM
TRK = list(b.GetTracks()); FPS = list(b.GetFootprints())     # listes prises AVANT toute modification (proxys SWIG)
for f in FPS:
    if f.GetReference() in ("HP3", "HP6"):
        print("retire", f.GetReference(), TM(f.GetPosition().x), TM(f.GetPosition().y)); b.Remove(f)
def P(v): return (round(TM(v.x), 2), round(TM(v.y), 2))
SUPPR = [((168.25, 139.8), (166.25, 141.8)), ((178.05, 139.8), (168.25, 139.8)), ((178.1, 139.85), (178.05, 139.8))]
n = 0
for t in TRK:
    if t.GetClass() != "PCB_TRACK": continue
    a, e = P(t.GetStart()), P(t.GetEnd())
    for s in SUPPR:
        if {a, e} == {s[0], s[1]}:
            print("piste retiree", a, e, t.GetNetname(), b.GetLayerName(t.GetLayer())); b.Remove(t); n += 1; break
    else:
        if {a, e} == {(164.25, 144.05), (164.25, 127.0)}:
            if a == (164.25, 144.05): t.SetStart(pcbnew.VECTOR2I(FM(164.25), FM(134.5)))
            else: t.SetEnd(pcbnew.VECTOR2I(FM(164.25), FM(134.5)))
            print("piste raccourcie a Y 134,5", t.GetNetname()); n += 1
print("modifications pistes", n)
try:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); print("zones remplies")
except Exception as ex: print("remplissage zones", ex)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT R09A OK")
