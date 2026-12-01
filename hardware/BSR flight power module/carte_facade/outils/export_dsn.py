import pcbnew,sys
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
b=pcbnew.LoadBoard(PRJ+r"\carte_facade.kicad_pcb")
print('dsn',pcbnew.ExportSpecctraDSN(b,PRJ+"\\outils\\"+sys.argv[1]))
