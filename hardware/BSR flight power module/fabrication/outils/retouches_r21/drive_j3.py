# -*- coding: utf-8 -*-
"""Drive r22 : J3 recoit une embase JST EH 5 broches (B5B-EH-A) sur les trous 1 a 5 (VCC, GND, CANH, CANL, GND) ; trous 6 a 20 libres"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); f = b.FindFootprintByReference("J3"); f.Models().clear(); m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KICAD9_3DMODEL_DIR}/Connector_JST.3dshapes/JST_EH_B5B-EH-A_1x05_P2.50mm_Vertical.step"; m.m_Offset = pcbnew.VECTOR3D(0.08, 0, 0); m.m_Scale = pcbnew.VECTOR3D(1, 1, 1); m.m_Rotation = pcbnew.VECTOR3D(0, 0, 0); m.m_Show = True; f.Models().push_back(m)
f.SetValue("JST EH 5 (B5B-EH-A) sur les trous 1 a 5"); f.GetFieldByName("Value").SetVisible(False); pcbnew.SaveBoard(sys.argv[1], b); print("J3", f.GetValue())
