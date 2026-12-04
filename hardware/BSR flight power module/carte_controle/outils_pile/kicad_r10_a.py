"""r10 : barrettes DC fendues en deux (demi-barrette PMP / demi-barrette carte de controle cote a cote).
Carte de controle (e_dolly) : JB1 (+36V, pied de la demi-barrette +) (158 ; 146) -> (153 ; 141) ; trous H3 / H6 retires
(plus d'entretoise F-F depuis r09, H6 genait JB1). PMP : JB3 (BAT) (157,5 ; 156) -> (163,5 ; 152) (JB1 et JB3 etaient
au meme x, il faut une demi-barrette chacun). JB2 / JB4 (barrette -) restent en (127,5 ; 160) / (137 ; 160)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM; TM = pcbnew.ToMM
FPS = list(b.GetFootprints())
ctrl = "e_dolly" in sys.argv[1]
NEW = {"JB1": (153.0, 141.0)} if ctrl else {"JB3": (163.5, 152.0)}
RETIRE = ("H3", "H6") if ctrl else ()
for f in FPS:
    r = f.GetReference()
    if r in NEW:
        print(r, (TM(f.GetPosition().x), TM(f.GetPosition().y)), "->", NEW[r]); f.SetPosition(pcbnew.VECTOR2I(FM(NEW[r][0]), FM(NEW[r][1])))
    elif r in RETIRE:
        print("retire", r, (TM(f.GetPosition().x), TM(f.GetPosition().y))); b.Remove(f)
try:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); print("zones remplies")
except Exception as ex: print("remplissage zones", ex)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT R10A OK")
