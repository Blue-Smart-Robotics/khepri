# Étape 2 : importe le routage des signaux, réexporte un DSN avec les pistes pour router GND/3V3 vers les plans
import pcbnew,sys
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
b=pcbnew.LoadBoard(PRJ+r"\outils\avant_routage.kicad_pcb")
print('ses',pcbnew.ImportSpecctraSES(b,PRJ+"\\outils\\"+sys.argv[1]))
b.Save(PRJ+r"\carte_facade.kicad_pcb")
print('dsn',pcbnew.ExportSpecctraDSN(b,PRJ+r"\outils\etape2.dsn"), len(b.GetTracks()))
