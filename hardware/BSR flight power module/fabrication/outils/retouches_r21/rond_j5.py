# -*- coding: utf-8 -*-
"""ecran rond r22 : J5 (haut-parleur) non monte, les deux fils se soudent sur ses pastilles (aucune place pour une fiche sous le porte-ecran)"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); f = b.FindFootprintByReference("J5"); f.SetDNP(True); f.SetExcludedFromPosFiles(True); f.SetValue("HP 8R 2W, fils soudes"); pcbnew.SaveBoard(sys.argv[1], b)
