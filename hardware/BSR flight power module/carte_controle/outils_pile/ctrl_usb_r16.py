"""r16 : USB de données depuis la façade — carte de contrôle (pcbnew, KiCad 9). Placement grossier, à router.

- J20 : JST GH 12 -> GH 14 (broches 1 à 12 inchangées ; 13 = USB_FACADE_DN, 14 = USB_FACADE_DP, câble 1:1 avec J101
  de la façade, qui porte le port 4 du hub de façade) ; ESD sur les deux voies libres de U32 (pastilles 4 et 5) ;
- hub U45 (CH334R, QSOP-16, face B) : amont = J20, port 1 = BSR Drive (J30), port 2 = CP2102N (U7) par JP2 / JP3,
  ports 3 et 4 libres ; quartz Y1 12 MHz, C85 à C89 ;
- JP2 / JP3 / JP4 (ponts de soudure 3 plots, 1-2 pontés d'origine = mode hub) : D+ / D- / VBUS du CP2102N soit vers
  le hub (VBUS du CP2102N sur le +3,3 V, montage auto-alimenté), soit vers J14 (prise USB-C déportée, banc) ;
  les pistes /D+, /D- et /VBUS_USB existantes sont retirées (à reprendre par les ponts) ;
- reset automatique de l'ESP32 par DTR / RTS du CP2102N : Q20 (MMDT3904) et R122 / R123 vers EN et IO0 ;
- J30 (JST GH 4, face B) : câble 1:1 vers J29 de la BSR Drive (1 GND, 2 D+, 3 D-, 4 GND).
Les nouvelles empreintes n'ont pas encore de symbole au schéma (à ajouter par Halil).
Arguments : e_dolly.kicad_pcb  dossier_empreintes_KiCad"""
import pcbnew, sys, os
PCB, KFP = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(PCB); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
FP = {f.GetReference(): f for f in b.GetFootprints()}
if "U45" in FP and FP["U45"].GetValue() == "CH334R":
    print("RESULT DEJA FAIT"); sys.exit(0)
def net(name):
    if not name: return None
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); n = b.FindNet(name)
    return n
def add(ref, lib, name, val, side, x, y, a, nets, path=None):
    f = pcbnew.FootprintLoad(os.path.join(KFP, lib + ".pretty"), name)
    f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetReference(ref); f.SetValue(val)
    b.Add(f); f.SetPosition(V(x, y))
    if side == "B": f.Flip(f.GetPosition(), TB)
    f.SetOrientationDegrees(a)
    if path: f.SetPath(pcbnew.KIID_PATH(path))
    for p in f.Pads():
        if nets.get(p.GetNumber()): p.SetNet(net(nets[p.GetNumber()]))
    print("PADS", ref, f.GetLayerName(), [(p.GetNumber(), round(TM(p.GetPosition().x), 2), round(TM(p.GetPosition().y), 2), p.GetNetname()) for p in f.Pads()])
    return f

# ---- J20 GH 12 -> GH 14
old = FP["J20"]; oldnets = {p.GetNumber(): p.GetNetname() for p in old.Pads()}; b.Remove(old)
n20 = {k: v for k, v in oldnets.items() if k != "MP"}; n20.update({"13": "USB_FACADE_DN", "14": "USB_FACADE_DP"})
add("J20", "Connector_JST", "JST_GH_BM14B-GHS-TBT_1x14-1MP_P1.25mm_Vertical", "JST GH 14 IHM (USB r16)", "F", 180.7, 86.75, 90, n20,
    "/6b0387d2-d734-4408-bf2c-c55c62fe318c/bb934af9-5782-4d1c-b619-11c6329f9005")
for p in FP["U32"].Pads():
    if p.GetNumber() == "4": p.SetNet(net("USB_FACADE_DN"))
    if p.GetNumber() == "5": p.SetNet(net("USB_FACADE_DP"))

# ---- pistes /D+ /D- /VBUS_USB entre J14 et U7 : retirees (les ponts s'intercalent)
rm = [t for t in b.GetTracks() if t.GetNetname() in ("/D+", "/D-", "/VBUS_USB")]
for t in rm: b.Remove(t)
print("pistes et vias retires :", len(rm))
for p in FP["J14"].Pads():
    m = {"5": "J14_DP", "4": "J14_DN", "1": "J14_VBUS"}
    if p.GetNumber() in m: p.SetNet(net(m[p.GetNumber()]))
for p in FP["U7"].Pads():
    if p.GetNumber() == "28": p.SetNet(net("CP_DTR"))
    if p.GetNumber() == "24": p.SetNet(net("CP_RTS"))

K = "Connector_JST"; JPF = "SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm_NumberLabels"
add("JP2", "Jumper", JPF, "USB D+ : 1-2 hub / 2-3 J14", "F", 120.3, 119.0, 90, {"1": "HUB2_DP2", "2": "/D+", "3": "J14_DP"})
add("JP3", "Jumper", JPF, "USB D- : 1-2 hub / 2-3 J14", "F", 117.8, 123.1, 90, {"1": "HUB2_DM2", "2": "/D-", "3": "J14_DN"})
add("JP4", "Jumper", JPF, "VBUS CP2102N : 1-2 3V3 / 2-3 J14", "F", 117.9, 127.7, 90, {"1": "+3.3V", "2": "/VBUS_USB", "3": "J14_VBUS"})
add("Q20", "Package_TO_SOT_SMD", "SOT-363_SC-70-6", "MMDT3904", "F", 127.7, 110.8, 90,
    {"1": "CP_RTS", "2": "AR_B1", "3": "/IO0", "4": "CP_DTR", "5": "AR_B2", "6": "/EN"})
add("R122", "Resistor_SMD", "R_0402_1005Metric", "10k", "F", 123.4, 108.8, 0, {"1": "CP_DTR", "2": "AR_B1"})
add("R123", "Resistor_SMD", "R_0402_1005Metric", "10k", "F", 129.6, 110.8, 90, {"1": "CP_RTS", "2": "AR_B2"})
add("U45", "Package_SO", "SSOP-16_3.9x4.9mm_P0.635mm", "CH334R", "B", 152.0, 95.0, 0,
    {"11": "USB_FACADE_DP", "10": "USB_FACADE_DN", "12": "+3.3V", "13": "+3.3V", "16": "HUB2_XI", "15": "HUB2_XO", "14": "GND",
     "8": "DRIVE_USB_DP", "7": "DRIVE_USB_DN", "6": "HUB2_DP2", "5": "HUB2_DM2"})
add("Y1", "Crystal", "Crystal_SMD_3225-4Pin_3.2x2.5mm", "12MHz 3225", "B", 152.0, 100.0, 0, {"1": "HUB2_XI", "3": "HUB2_XO", "2": "GND", "4": "GND"})
add("C88", "Capacitor_SMD", "C_0402_1005Metric", "18pF C0G", "B", 149.4, 100.0, 90, {"1": "HUB2_XI", "2": "GND"})
add("C89", "Capacitor_SMD", "C_0402_1005Metric", "18pF C0G", "B", 154.6, 100.0, 90, {"1": "HUB2_XO", "2": "GND"})
add("C85", "Capacitor_SMD", "C_0402_1005Metric", "100nF", "B", 156.0, 94.0, 90, {"1": "+3.3V", "2": "GND"})
add("C86", "Capacitor_SMD", "C_0402_1005Metric", "1uF", "B", 156.0, 96.0, 90, {"1": "+3.3V", "2": "GND"})
add("C87", "Capacitor_SMD", "C_0603_1608Metric", "10uF", "B", 156.2, 98.4, 90, {"1": "+3.3V", "2": "GND"})
add("J30", K, "JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical", "USB vers BSR Drive (GH 4)", "B", 131.0, 62.0, 0,
    {"1": "GND", "2": "DRIVE_USB_DP", "3": "DRIVE_USB_DN", "4": "GND", "MP": "GND"})
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b); print("RESULT OK", flush=True)
