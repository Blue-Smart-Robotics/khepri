# -*- coding: utf-8 -*-
"""PMP : R22, R23, R26, R27 portent un identifiant Altium (CMP-0027004-2) au lieu d'une valeur. Leur place (alimentation de U5, sortie de U6, EN de U4 et U6 tires a l'entree) impose 0 ohm."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for r in ("R22", "R23", "R26", "R27"):
    f = b.FindFootprintByReference(r); assert str(f.GetValue()).startswith(("CMP-", "RC0402JR")); f.SetValue("RC0402JR-070RL")
b.Save(sys.argv[1]); print("ok")
