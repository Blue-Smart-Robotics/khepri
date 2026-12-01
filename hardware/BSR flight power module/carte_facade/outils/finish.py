# Ajoute les plans F/B GND si absents, remplit toutes les zones, sauvegarde
import pcbnew
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
P=PRJ+r"\carte_facade.kicad_pcb"
b=pcbnew.LoadBoard(P)
exec(open(PRJ+r'\outils\zones.py').read())
for fp in b.GetFootprints():
    for pd in fp.Pads(): pd.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_INHERITED)
b.BuildConnectivity()
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(P); print('ok', len(b.GetTracks()))
