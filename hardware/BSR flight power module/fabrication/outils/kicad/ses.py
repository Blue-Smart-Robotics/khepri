"""kc python3 ses.py in.kicad_pcb x.ses out.kicad_pcb : ajoute au circuit d'origine les seules pistes / vias nouvelles du SES"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); print(pcbnew.ImportSpecctraSES(b, sys.argv[2])); b.Save(sys.argv[3])
