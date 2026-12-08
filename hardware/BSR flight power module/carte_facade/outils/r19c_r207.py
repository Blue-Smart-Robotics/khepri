"""r19c : R207 replacé en (160,2 ; 122,75), à gauche de C201, hors du corps du 7211 (pcbnew). Arguments : carte"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM = pcbnew.FromMM
FPS = {f.GetReference(): f for f in b.GetFootprints()}
FPS["R207"].SetPosition(pcbnew.VECTOR2I(FM(160.2), FM(122.75)))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
