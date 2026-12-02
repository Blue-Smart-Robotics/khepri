"""Ajoute des modeles 3D de la bibliotheque KiCad aux empreintes importees d'Altium qui n'en ont pas (les corps 3D
Altium ne sont pas convertis). Modeles d'encombrement : position = centre des pastilles (composants centres) ou
pastille 1 (connecteurs), orientation deduite de l'alignement des pastilles."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
M = "${KICAD9_3DMODEL_DIR}/"
CENTRE = {
 "CAPC1608X09L": "Capacitor_SMD.3dshapes/C_0603_1608Metric.step", "CAPC1608X90N": "Capacitor_SMD.3dshapes/C_0603_1608Metric.step",
 "RESC1608X06L": "Resistor_SMD.3dshapes/R_0603_1608Metric.step", "RESC1608X55N": "Resistor_SMD.3dshapes/R_0603_1608Metric.step",
 "RESC3216X60N": "Resistor_SMD.3dshapes/R_1206_3216Metric.step", "RESC6430X80N": "Resistor_SMD.3dshapes/R_2512_6332Metric.step",
 "GRJ31CC72A475KE01K": "Capacitor_SMD.3dshapes/C_1206_3216Metric.step", "CAPC3225X280N": "Capacitor_SMD.3dshapes/C_1210_3225Metric.step",
 "CAPC2012X145N": "Capacitor_SMD.3dshapes/C_0805_2012Metric.step", "EEEFK0J332AQ": "Capacitor_SMD.3dshapes/CP_Elec_10x10.5.step",
 "CAPCP6032X28N": "Capacitor_Tantalum_SMD.3dshapes/CP_EIA-6032-28_Kemet-C.step",
 "TSSOP50P810X120_HS-57N": "Package_SO.3dshapes/HTSSOP-56-1EP_6.1x14mm_P0.5mm_EP3.61x6.35mm.step",
 "STM-LQFP64_N": "Package_QFP.3dshapes/LQFP-64_10x10mm_P0.5mm.step", "SOIC127P600X175-8N": "Package_SO.3dshapes/SOIC-8_3.9x4.9mm_P1.27mm.step",
 "SOT95P280X145-6N": "Package_TO_SOT_SMD.3dshapes/SOT-23-6.step", "SOT96P237X111-3N": "Package_TO_SOT_SMD.3dshapes/SOT-23.step",
 "SOT65P210X110-3N": "Package_TO_SOT_SMD.3dshapes/SOT-323_SC-70.step", "DIOM5436X265N": "Diode_SMD.3dshapes/D_SMB.step",
 "DIOM2717X10N": "Diode_SMD.3dshapes/D_SMA.step", "BLM18SP221SN1B": "Inductor_SMD.3dshapes/L_0603_1608Metric.step",
 "SRR6038220Y": "Inductor_SMD.3dshapes/L_Bourns-SRR6028.step", "SON80P400X80_HS-9N": "Package_SON.3dshapes/Texas_DQK.step",
}
RANGEE = {   # connecteurs : modele avec origine en pastille 1, pastilles alignees suivant +y (en-tetes) ou +x (borniers)
 "HDR1X6": ("Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x06_P2.54mm_Vertical.step", 90.0),
 "HDR1X20": ("Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x20_P2.54mm_Vertical.step", 90.0),
 "1704936": ("TerminalBlock_Phoenix.3dshapes/TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal.step", 0.0),
 "1868076": ("TerminalBlock_Phoenix.3dshapes/TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal.step", 0.0),
}
n = 0
for f in b.GetFootprints():
    name = f.GetFPID().GetLibItemName().wx_str() if hasattr(f.GetFPID().GetLibItemName(), "wx_str") else str(f.GetFPID().GetLibItemName())
    ms = f.Models()
    keep = [m for m in ms if m.m_Filename.lower().endswith((".step", ".stp", ".wrl"))]
    if len(keep) == len(ms) and len(ms): continue
    pads = [p for p in f.Pads() if p.GetNumber()]
    if not pads: continue
    loc = {p.GetNumber(): p.GetFPRelativePosition() for p in pads}
    m = pcbnew.FP_3DMODEL()
    if name in CENTRE:
        xs = [pcbnew.ToMM(v.x) for v in loc.values()]; ys = [pcbnew.ToMM(v.y) for v in loc.values()]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        m.m_Filename = M + CENTRE[name]; m.m_Offset = pcbnew.VECTOR3D(cx, -cy, 0)
        if "1" in loc and "2" in loc and len(loc) <= 3 and name not in ("SOT96P237X111-3N", "SOT65P210X110-3N"):
            v = loc["2"] - loc["1"]; ang = math.degrees(math.atan2(pcbnew.ToMM(v.y), pcbnew.ToMM(v.x)))
            m.m_Rotation = pcbnew.VECTOR3D(0, 0, -ang)
    elif name in RANGEE:
        fn, a0 = RANGEE[name]
        nums = sorted(loc, key=lambda s: int(s) if s.isdigit() else 999)
        p1, pn = loc[nums[0]], loc[nums[-1]]
        ang = math.degrees(math.atan2(pcbnew.ToMM(pn.y - p1.y), pcbnew.ToMM(pn.x - p1.x)))
        m.m_Filename = M + fn; m.m_Offset = pcbnew.VECTOR3D(pcbnew.ToMM(p1.x), -pcbnew.ToMM(p1.y), 0)
        m.m_Rotation = pcbnew.VECTOR3D(0, 0, -(ang - a0))
    elif name.startswith("AMASS_XT60"):
        big = sorted(pads, key=lambda p: -p.GetSize().x)[:2]
        c = (big[0].GetFPRelativePosition() + big[1].GetFPRelativePosition()) / 2
        v = big[1].GetFPRelativePosition() - big[0].GetFPRelativePosition(); ang = math.degrees(math.atan2(pcbnew.ToMM(v.y), pcbnew.ToMM(v.x)))
        m.m_Filename = M + "Connector_AMASS.3dshapes/AMASS_XT60-F_1x02_P7.2mm_Vertical.step"
        m.m_Offset = pcbnew.VECTOR3D(pcbnew.ToMM(c.x) - 3.6, -pcbnew.ToMM(c.y), 0); m.m_Rotation = pcbnew.VECTOR3D(0, 0, -ang)
        ms.clear()
    else:
        continue
    ms.append(m); n += 1
pcbnew.SaveBoard(sys.argv[1], b); print("modeles ajoutes", n); print("RESULT OK")
