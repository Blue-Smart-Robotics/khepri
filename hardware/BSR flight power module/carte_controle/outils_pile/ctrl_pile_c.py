"""Carte de controle - etape c : remplissage de toutes les zones (projet KiCad natif)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
zs = [z for z in b.Zones() if not z.GetIsRuleArea()]
print("zones", len(zs), "remplissage", pcbnew.ZONE_FILLER(b).Fill(zs))
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT C OK")
