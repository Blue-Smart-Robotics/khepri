"""Modeles 3D (pile r08) : complete les empreintes sans modele valide.
- PMP : les modeles Altium embarques (ALTIUM_EMBEDDED_MODELS, extraits du PcbDoc PMP41115) sont deja references ;
  les empreintes generiques Altium (0201 ... 1206, radial 10 mm, barrettes) recoivent le modele KiCad equivalent.
- Carte de controle : modeles KiCad manquants dans la bibliotheque installee remplaces par l'equivalent le plus
  proche ; encombrements (paves) pour Micro-Fit, Honeywell HSC, inductances 7,1 x 6,6, bornes REDCUBE."""
import pcbnew, sys, math, os
b = pcbnew.LoadBoard(sys.argv[1]); TM = pcbnew.ToMM
K = "${KICAD9_3DMODEL_DIR}/"; E = "${KIPRJMOD}/Bibliotheque_kicad/edolly_3D/"
KD = r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\3dmodels"
PRJ = os.path.dirname(os.path.abspath(sys.argv[1]))
def exists(fn):
    p = fn.replace("${KICAD9_3DMODEL_DIR}", KD).replace("${KIPRJMOD}", PRJ).replace("/", "\\")
    return os.path.exists(p) or os.path.exists(os.path.splitext(p)[0] + ".step")
SIZE = {"0201": "0201_0603Metric", "0201L": "0201_0603Metric", "0201_033L": "0201_0603Metric",
        "0402": "0402_1005Metric", "0402L": "0402_1005Metric", "0402_070": "0402_1005Metric",
        "0603": "0603_1608Metric", "0603_HV": "0603_1608Metric", "0603L": "0603_1608Metric",
        "0805_HV": "0805_2012Metric", "0805_150": "0805_2012Metric", "0805L": "0805_2012Metric", "CAPC2012X145N": "0805_2012Metric",
        "1206_180": "1206_3216Metric"}
FAM = {"R": ("Resistor_SMD", "R_"), "C": ("Capacitor_SMD", "C_"), "L": ("Inductor_SMD", "L_")}
CENTRE = {"SM_RADIAL_10BMM": K + "Capacitor_SMD.3dshapes/CP_Elec_10x10.5.step",
          "ONSemi_SO-8FL_488AA": K + "Package_SO.3dshapes/SOIC-8_5.3x5.3mm_P1.27mm.step",
          "Texas_R-PDSO-G8_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias": K + "Package_SO.3dshapes/Texas_HTSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias.step",
          "TDFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm": K + "Package_DFN_QFN.3dshapes/DFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm.step",
          "Fuse_1812_4532Metric": K + "Resistor_SMD.3dshapes/R_1812_4532Metric.step",
          "ESP32-WROOM-32UE": K + "RF_Module.3dshapes/ESP32-WROOM-32U.step",
          "SW2_SKRKAEE020_ALPS": K + "Button_Switch_SMD.3dshapes/SW_Push_SPST_NO_Alps_SKRK.step",
          "Honeywell_HSC_SMT_RR_PROVISOIRE": E + "Honeywell_HSC_SMT_RR_encombrement.step",
          "L_7.1x6.6mm": E + "L_7.1x6.6mm_h3_encombrement.step",
          "BusDC_M4_PTH4.5_D9": E + "REDCUBE_746600430_SMD_encombrement.step", "REDCUBE_746600430_SMD": E + "REDCUBE_746600430_SMD_encombrement.step"}
ORIGINE = {"Molex_Micro-Fit_3.0_43045-0612_2x03_P3.00mm_Vertical": E + "Molex_Micro-Fit_3.0_43045-0612_encombrement.step",
           "ESP32-WROOM-32UE": K + "RF_Module.3dshapes/ESP32-WROOM-32U.step"}
RANGEE = {"CONN_PEC05DAAN": (K + "Connector_PinHeader_2.54mm.3dshapes/PinHeader_2x05_P2.54mm_Vertical.step", 2),
          "CONN_PEC03SAAN": (K + "Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x03_P2.54mm_Vertical.step", 1)}
for nn in (2, 4, 6):
    RANGEE[f"JST_PH_B{nn}B-PH-SM4-TB_1x0{nn}-1MP_P2.00mm_Vertical"] = (K + f"Connector_JST.3dshapes/JST_PH_B{nn}B-PH-K_1x0{nn}_P2.00mm_Vertical.step", "SM4")
ALL = list(b.GetFootprints()); n = 0; skip = []
for f in ALL:
    name = str(f.GetFPID().GetLibItemName()); ref = f.GetReference()
    ms = f.Models()
    if any(exists(m.m_Filename) for m in ms) and name != "BusDC_M4_PTH4.5_D9": continue
    if name == "BusDC_M4_PTH4.5_D9" and ref in ("JB3", "JB4"): continue          # PMP : pastille nue
    if name.startswith("MountingHole"): continue
    pads = [p for p in f.Pads() if p.GetNumber()]
    flip = -1.0 if f.IsFlipped() else 1.0
    loc = {}
    for p in f.Pads():
        v = p.GetFPRelativePosition(); loc.setdefault(p.GetNumber(), (TM(v.x), flip * TM(v.y)))
    m = pcbnew.FP_3DMODEL()
    if name in SIZE and ref[:1] in FAM:
        d, pre = FAM[ref[:1]]; fn = f"{K}{d}.3dshapes/{pre}{SIZE[name]}.step"
    elif name in CENTRE: fn = CENTRE[name]
    elif name in ORIGINE: fn = ORIGINE[name]
    elif name in RANGEE: fn = RANGEE[name][0]
    else: skip.append((ref, name)); continue
    pts = [loc[k] for k in loc if k and k != "MP"] or [(0.0, 0.0)]
    if name in ORIGINE:
        pass
    elif name in RANGEE:
        kind = RANGEE[name][1]
        nums = sorted([k for k in loc if k.isdigit()], key=int)
        p1 = loc[nums[0]]
        if kind == 2: pl = loc[nums[-2]]
        else: pl = loc[nums[-1]]
        ang = math.degrees(math.atan2(pl[1] - p1[1], pl[0] - p1[0]))
        oy = p1[1]
        if kind == "SM4" and "MP" in loc: oy = (p1[1] + loc["MP"][1]) / 2
        m.m_Offset = pcbnew.VECTOR3D(p1[0], -oy, 0); m.m_Rotation = pcbnew.VECTOR3D(0, 0, -ang)
    else:
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        m.m_Offset = pcbnew.VECTOR3D(cx, -cy, 0)
        if "1" in loc and "2" in loc and len(pts) == 2:
            v = (loc["2"][0] - loc["1"][0], loc["2"][1] - loc["1"][1]); m.m_Rotation = pcbnew.VECTOR3D(0, 0, -math.degrees(math.atan2(v[1], v[0])))
    m.m_Filename = fn
    ms.clear(); ms.append(m); n += 1
    if not exists(fn): print("  ATTENTION fichier introuvable", ref, fn)
print("modeles poses", n); print("sans correspondance", skip)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
