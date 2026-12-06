"""r16 : liaison USB de données par la prise USB-C de façade — schéma.

Ajoute au schéma de la carte façade :
- feuille 9 « USB façade » (usb.kicad_sch) : prise J105, TVS D118, pastilles du faisceau J106 (passées en 2 x 2),
  ESD U204, isolateur USB U201 (ISOUSB111DW ou ADuM3160BRWZ, même empreinte SOIC-16W), régulateur 60 V U202
  (TPS7A1633) qui alimente le côté USB de l'isolateur depuis VBUS, hub 4 ports U203 (CH334R) et son quartz ;
- feuille 10 « Commandes physiques » (commandes.kicad_sch) : SW101 à SW103 et J107, posés en r14 sur le PCB seulement ;
et reprend :
- connecteurs_facade.kicad_sch : J101 passe en JST GH 14 (broches 13/14 = USB vers la carte de contrôle),
  J102 en JST PH 6 (broches 1/2 = USB vers l'écran rond ; 3 à 6 = anciennes 1 à 4) ;
- module.kicad_sch : IO19 / IO20 de l'ESP32-S3 (U4) sur ESP_USB_DN / ESP_USB_DP (drapeaux « non connecté » retirés) ;
- stm32.kicad_sch : PA11 / PA12 du STM32G431 (U101) sur STM_USB_DM / STM_USB_DP ;
- carte_facade.kicad_sch : deux nouvelles feuilles ;
- lib/facade.kicad_sym : symboles ISOUSB111DW, TPS7A16xxDGN et CH334R.

Écrit sch_r16.json (UUID de feuille et de symbole par référence) pour que le script PCB pose les chemins.
Arguments : dossier du projet carte_facade, dossier des bibliothèques de symboles KiCad."""
import os, sys, json, uuid, re
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
SYMDIR = sys.argv[2] if len(sys.argv) > 2 else "/mnt/user-data/uploads/kicad/symbols"
sys.path.insert(0, os.path.join(PROJ, "..", "ecran_rond_1.75", "generateur"))
import sexpdata
from sexpdata import Symbol
import symlib
symlib.LIBDIR = SYMDIR
import kicadsch
from kicadsch import Comp, Sheet, U, q
from customsym import mk

ROOT_UUID = "3a27e73b-7ace-592d-8427-89440e23fdb1"
PROJECT = "carte_facade"

# ------------------------------------------------------------------ symboles propres
SYM = {}
SYM["ISOUSB111DW"] = mk("ISOUSB111DW", "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
    "Isolateur USB 2.0 basse / pleine vitesse, 5 kV (TI ISOUSB111DW) ; ADuM3160BRWZ / ADuM4160BRWZ compatibles broche à broche",
    left=[("1", "VBUS1", "power_in"), ("3", "V3P3V1/VDD1", "power_in"), ("4", "NC/PDEN", "passive"), ("5", "NC/SPU", "passive"),
          ("7", "UD+", "bidirectional"), ("6", "UD-", "bidirectional"), ("2", "GND1", "power_in"), ("8", "GND1", "power_in")],
    right=[("16", "VBUS2", "power_in"), ("14", "V3P3V2/VDD2", "power_in"), ("12", "PIN", "input"), ("13", "NC/SPD", "passive"),
           ("10", "DD+", "bidirectional"), ("11", "DD-", "bidirectional"), ("9", "GND2", "power_in"), ("15", "GND2", "power_in")],
    w=12.7, h=12.7, datasheet="https://www.ti.com/product/ISOUSB111")
SYM["TPS7A16xxDGN"] = mk("TPS7A16xxDGN", "Package_SO:HVSSOP-8-1EP_3x3mm_P0.65mm_EP1.57x1.89mm",
    "Régulateur linéaire 60 V, 100 mA, 5 uA de repos (TI TPS7A16, version fixe), HVSSOP-8 à pad thermique",
    left=[("8", "IN", "power_in"), ("5", "EN", "input"), ("7", "DELAY", "passive"), ("6", "NC", "no_connect")],
    right=[("1", "OUT", "power_out"), ("2", "FB/DNC", "no_connect"), ("3", "PG", "open_collector"), ("4", "GND", "power_in"), ("9", "EP", "passive")],
    w=10.16, h=7.62, datasheet="https://www.ti.com/product/TPS7A16")
SYM["CH334R"] = mk("CH334R", "Package_SO:SSOP-16_3.9x4.9mm_P0.635mm",
    "Hub USB 2.0 4 ports, MTT, quartz 12 MHz, QSOP-16 (WCH CH334R)",
    left=[("11", "DPU", "bidirectional"), ("10", "DMU", "bidirectional"), ("12", "V5", "power_in"), ("13", "VDD33", "power_in"),
          ("9", "~{RESET}/CDP", "input"), ("16", "XI", "input"), ("15", "XO", "output"), ("14", "GND", "power_in")],
    right=[("8", "DP1", "bidirectional"), ("7", "DM1", "bidirectional"), ("6", "DP2", "bidirectional"), ("5", "DM2", "bidirectional"),
           ("4", "DP3", "bidirectional"), ("3", "DM3", "bidirectional"), ("2", "DP4", "bidirectional"), ("1", "DM4", "bidirectional")],
    w=10.16, h=10.16, datasheet="https://www.wch-ic.com/products/CH334.html")
CUSTOM = {"facade": SYM}

R0402, R0603 = "Resistor_SMD:R_0402_1005Metric", "Resistor_SMD:R_0603_1608Metric"
C0402, C0603, C0805 = "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric"
def R(ref, val, a, b, fp=R0402, desc=""): return Comp(ref, "Device:R", val, fp, {"1": a, "2": b}, desc)
def C(ref, val, a, b, fp=C0402, desc=""): return Comp(ref, "Device:C", val, fp, {"1": a, "2": b}, desc)
def FLAG(ref, net): return Comp(ref, "power:PWR_FLAG", "PWR_FLAG", "", {"1": net}, "")

# ------------------------------------------------------------------ feuille 9 : USB
usb = Sheet("9. USB façade : isolateur et hub 4 ports (r16)", "usb.kicad_sch", PROJECT, ROOT_UUID)
usb.text("USB-C DE FAÇADE (J105) : CÔTÉ USB, MASSE GND_USB (reliée à la seule PMP par J106) — ne pas relier à GND", 20, 18)
usb.add(Comp("J105", "Connector:USB_C_Receptacle_USB2.0_16P", "GCT USB4725 (provisoire)", "facade:GCT_USB4725_Verticale_PROVISOIRE",
             {"A1": "GND_USB", "A12": "GND_USB", "B1": "GND_USB", "B12": "GND_USB", "S1": "GND_USB",
              "A4": "VBUS_USB", "A9": "VBUS_USB", "B4": "VBUS_USB", "B9": "VBUS_USB", "A5": "USB_CC1", "B5": "USB_CC2",
              "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN", "A8": None, "B8": None},
             "Prise USB-C verticale IP67 PD EPR 240 W ; D+/D- des deux faces reliées sur la prise"))
usb.add(Comp("D118", "Device:D_TVS", "SMF54A (à confirmer)", "Diode_SMD:D_SOD-123F", {"1": "VBUS_USB", "2": "GND_USB"}, "TVS VBUS"))
usb.add(Comp("J106", "Connector_Generic:Conn_02x02_Odd_Even", "Faisceau USB-C vers PMP (4 fils)", "facade:Pastilles_Faisceau_USB_C_2x2",
             {"1": "VBUS_USB", "2": "GND_USB", "3": "USB_CC1", "4": "USB_CC2"}, "Pastilles du faisceau vers J10 de la PMP : VBUS, GND, CC1, CC2"))
usb.add(Comp("U204", "Power_Protection:USBLC6-2P6", "USBLC6-2P6", "Package_TO_SOT_SMD:SOT-666",
             {"1": "USB_DN", "6": "USB_DN", "3": "USB_DP", "4": "USB_DP", "2": "GND_USB", "5": "3V3_USB"}, "ESD des D+/D- de la prise"))
usb.add(R("R201", "0R (ISOUSB111) / 24R 1% (ADuM3160)", "USB_DP", "USB_ISO_UDP", desc="Série D+ côté prise"))
usb.add(R("R202", "0R (ISOUSB111) / 24R 1% (ADuM3160)", "USB_DN", "USB_ISO_UDN", desc="Série D- côté prise"))
usb.add(R("R207", "47R", "VBUS_USB", "USB_LDO_IN", fp=R0603, desc="Filtre d'entrée du régulateur (VBUS jusqu'à 48 V)"))
usb.add(C("C201", "1uF 100V X7S", "USB_LDO_IN", "GND_USB", fp=C0805))
usb.add(Comp("U202", "facade:TPS7A16xxDGN", "TPS7A1633DGNR", "Package_SO:HVSSOP-8-1EP_3x3mm_P0.65mm_EP1.57x1.89mm",
             {"8": "USB_LDO_IN", "5": "USB_LDO_IN", "7": None, "6": None, "1": "3V3_USB", "2": None, "3": None, "4": "GND_USB", "9": "GND_USB"},
             "3,3 V du côté USB de l'isolateur, pris sur VBUS (5 à 48 V)"))
usb.add(C("C202", "4.7uF 10V", "3V3_USB", "GND_USB", fp=C0603))
usb.add(C("C203", "100nF", "3V3_USB", "GND_USB"))
usb.add(C("C204", "100nF", "3V3_USB", "GND_USB"))
usb.add(FLAG("#FLG201", "GND_USB")); usb.add(FLAG("#FLG202", "VBUS_USB")); usb.add(FLAG("#FLG203", "USB_LDO_IN"))
usb.add(Comp("U201", "facade:ISOUSB111DW", "ISOUSB111DWR (ou ADuM3160BRWZ)", "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
             {"1": "3V3_USB", "3": "3V3_USB", "4": "3V3_USB", "5": "3V3_USB", "7": "USB_ISO_UDP", "6": "USB_ISO_UDN", "2": "GND_USB", "8": "GND_USB",
              "16": "3V3", "14": "3V3", "12": "3V3", "13": "3V3", "10": "USB_ISO_DDP", "11": "USB_ISO_DDN", "9": "GND", "15": "GND"},
             "Barrière : côté 1 = prise (GND_USB), côté 2 = instrument (GND). Broches 4/5/13 : PDEN/SPU/SPD de l'ADuM3160, NC sur l'ISOUSB111"))
usb.add(C("C205", "100nF", "3V3", "GND")); usb.add(C("C206", "1uF", "3V3", "GND"))
usb.add(R("R203", "0R (ISOUSB111) / 24R 1% (ADuM3160)", "USB_ISO_DDP", "HUB_UDP", desc="Série D+ côté instrument"))
usb.add(R("R204", "0R (ISOUSB111) / 24R 1% (ADuM3160)", "USB_ISO_DDN", "HUB_UDN", desc="Série D- côté instrument"))
usb.text("HUB 4 PORTS : 1 = ESP32-S3 (U4), 2 = écran rond (J102), 3 = STM32G431 (U101), 4 = carte de contrôle (J101)", 20, 285)
usb.add(Comp("U203", "facade:CH334R", "CH334R", "Package_SO:SSOP-16_3.9x4.9mm_P0.635mm",
             {"11": "HUB_UDP", "10": "HUB_UDN", "12": "3V3", "13": "3V3", "9": None, "16": "HUB_XI", "15": "HUB_XO", "14": "GND",
              "8": "HUB_DP1", "7": "HUB_DM1", "6": "S175_USB_DP", "5": "S175_USB_DN", "4": "STM_USB_DP", "3": "STM_USB_DM",
              "2": "USB_CTRL_DP", "1": "USB_CTRL_DN"}, "V5 et VDD33 sur le 3,3 V (pas de LDO interne) ; RESET# interne tiré à 3,3 V"))
usb.add(Comp("Y201", "Device:Crystal_GND24", "12MHz 3225", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
             {"1": "HUB_XI", "3": "HUB_XO", "2": "GND", "4": "GND"}, "Quartz 12 MHz +/-20 ppm, CL 12 pF"))
usb.add(C("C210", "18pF C0G", "HUB_XI", "GND")); usb.add(C("C211", "18pF C0G", "HUB_XO", "GND"))
usb.add(C("C207", "100nF", "3V3", "GND")); usb.add(C("C208", "1uF", "3V3", "GND")); usb.add(C("C209", "10uF", "3V3", "GND", fp=C0603))
usb.add(R("R205", "22R", "ESP_USB_DP", "HUB_DP1", desc="Série D+ ESP32-S3 (IO20)"))
usb.add(R("R206", "22R", "ESP_USB_DN", "HUB_DM1", desc="Série D- ESP32-S3 (IO19)"))

# ------------------------------------------------------------------ feuille 10 : commandes physiques (r14)
cmd = Sheet("10. Commandes physiques : inverseurs C&K 7101 K12 et J107 (r14)", "commandes.kicad_sch", PROJECT, ROOT_UUID)
cmd.text("INVERSEURS À LEVIER VERROUILLÉ (tirer pour basculer) — commun SW_COM relié à la GND de la carte de contrôle seulement", 20, 18)
SWFP = "facade:CK_7101_K12_AV2_Vertical"
cmd.add(Comp("SW101", "Switch:SW_SPDT", "MARCHE/ARRET  C&K 7101 K12 AV2", SWFP, {"1": None, "2": "SW_COM", "3": "SW_MARCHE"},
             "MARCHE / ARRÊT de l'instrument (levier en haut = MARCHE)"))
cmd.add(Comp("SW102", "Switch:SW_SPDT", "VOL/SOL  C&K 7101 K12 AV2", SWFP, {"1": "SW_SOL", "2": "SW_COM", "3": "SW_VOL"},
             "VOL / SOL, lu sur les deux contacts"))
cmd.add(Comp("SW103", "Switch:SW_SPDT", "COUPURE PROPULSION  C&K 7101 K12 AV2 (capot rouge)", SWFP,
             {"1": "SW_PROP_MARCHE", "2": "SW_COM", "3": "SW_PROP_COUPE"}, "Coupure propulsion sous capot rouge, lue sur les deux contacts"))
cmd.add(Comp("J107", "Connector_Generic_MountingPin:Conn_01x06_MountingPin", "INVERSEURS vers J29 controle (GH 6)",
             "Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical",
             {"1": "SW_COM", "2": "SW_MARCHE", "3": "SW_VOL", "4": "SW_SOL", "5": "SW_PROP_MARCHE", "6": "SW_PROP_COUPE", "MP": None},
             "Câble GH 1:1 vers J29 de la carte de contrôle"))

for sh in (usb, cmd):
    sh.autoplace(CUSTOM, x0=20.0, y0=26.0, xmax=390.0, margin_x=22.0, margin_y=10.0)
    for c in sh.comps: sh.emit_comp(c, CUSTOM)

def write_sheet(sh, title, comment):
    libs = "".join(kicadsch.symbol_text(*k.split(":"), CUSTOM) for k in sorted(sh.libs_used))
    body = "\n".join(sh.items + sh.texts)
    txt = (f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{sh.uuid}") (paper "{sh.paper}")\n'
           f'(title_block (title {q(title)}) (company "Blue Smart Robotics") (comment 1 {q(comment)}))\n'
           f'(lib_symbols {libs})\n{body}\n)\n')
    open(os.path.join(PROJ, sh.filename), "w", encoding="utf-8").write(txt)
write_sheet(usb, "USB façade : isolateur et hub 4 ports (r16)", "Données USB de la prise de façade vers les 3 ESP32 et les 2 STM32 de l'instrument")
write_sheet(cmd, "Commandes physiques (r14)", "Inverseurs SW101 à SW103 et J107, ajoutés au PCB en r14")

# ------------------------------------------------------------------ outils de reprise des feuilles existantes
def lib_text(lib, name):
    return kicadsch.symbol_text(lib, name, CUSTOM)
def glabel(net, x, y, ang, shape="passive"):
    just = "left" if ang in (0, 90) else "right"
    return (f'(global_label {q(net)} (shape {shape}) (at {x} {y} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) '
            f'(uuid "{U()}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))))')
def find_block(s, start_pat):
    i = s.index(start_pat)
    d = 0
    for j in range(i, len(s)):
        if s[j] == "(": d += 1
        elif s[j] == ")":
            d -= 1
            if d == 0: return i, j + 1
    raise ValueError(start_pat)
def drop_item_at(s, kind, x, y):
    """retire un (no_connect ...) ou (global_label ...) dont le (at x y ...) correspond"""
    pat = re.compile(r"\(" + kind + r" (?:\"[^\"]*\" )?(?:\(shape [a-z_]+\) )?\(at " + re.escape(f"{x}") + " " + re.escape(f"{y}") + r"[ )]")
    m = pat.search(s)
    if not m: raise ValueError(f"{kind} absent en {x} {y}")
    a = m.start(); d = 0; b = None
    for j in range(a, len(s)):
        if s[j] == "(": d += 1
        elif s[j] == ")":
            d -= 1
            if d == 0: b = j + 1; break
    return s[:a] + s[b:].lstrip("\n"), s[a:b]
def add_lib_symbol(s, lib, name):
    full = f'(symbol "{lib}:{name}"'
    if full in s: return s
    i = s.index("(lib_symbols") + len("(lib_symbols")
    return s[:i] + " " + lib_text(lib, name) + s[i:]
def remove_lib_symbol(s, full):
    if f'(symbol "{full}"' not in s: return s
    a, b = find_block(s, f'(symbol "{full}"')
    return s[:a] + s[b:]

# ---- connecteurs_facade : J101 GH 14, J102 PH 6
p = os.path.join(PROJ, "connecteurs_facade.kicad_sch"); s = open(p, encoding="utf-8").read()
if "Conn_01x14_MountingPin" not in s:
    s = add_lib_symbol(s, "Connector_Generic_MountingPin", "Conn_01x14_MountingPin")
    s = add_lib_symbol(s, "Connector_Generic", "Conn_01x06")
    a, b = find_block(s, '(symbol (lib_id "Connector_Generic_MountingPin:Conn_01x12_MountingPin") (at 50.8 57.15 0)')
    blk = s[a:b]
    blk = blk.replace('"Connector_Generic_MountingPin:Conn_01x12_MountingPin") (at 50.8 57.15 0)', '"Connector_Generic_MountingPin:Conn_01x14_MountingPin") (at 50.8 59.69 0)')
    blk = blk.replace("(at 50.8 57.15 0)", "(at 50.8 59.69 0)")
    blk = blk.replace('"Vers carte de contrôle (J20)"', '"Vers carte de contrôle (J20), GH 14"')
    blk = blk.replace("JST_GH_BM12B-GHS-TBT_1x12-1MP_P1.25mm_Vertical", "JST_GH_BM14B-GHS-TBT_1x14-1MP_P1.25mm_Vertical")
    blk = blk.replace('(pin "MP"', f'(pin "13" (uuid "{U()}"))(pin "14" (uuid "{U()}"))(pin "MP"')
    s = s[:a] + blk + s[b:]
    # broche MP : 50.8 77.47 -> 50.8 82.55 (Conn_01x14 : MP en y local -22.86)
    s, lab = drop_item_at(s, "global_label", 50.8, 77.47)
    s = s.replace("(lib_symbols", "(lib_symbols", 1)
    extra = [glabel("GND", 50.8, 82.55, 270), glabel("USB_CTRL_DN", 45.72, 74.93, 180), glabel("USB_CTRL_DP", 45.72, 77.47, 180)]
    # J102 : Conn_01x04 en (90.17 41.91) -> Conn_01x06 en (90.17 39.37) ; broches 3-6 = anciennes 1-4
    a, b = find_block(s, '(symbol (lib_id "Connector_Generic:Conn_01x04") (at 90.17 41.910000000000004 0)')
    blk = s[a:b]
    blk = blk.replace('"Connector_Generic:Conn_01x04") (at 90.17 41.910000000000004 0)', '"Connector_Generic:Conn_01x06") (at 90.17 39.37 0)')
    blk = blk.replace("(at 90.17 41.910000000000004 0)", "(at 90.17 39.37 0)")
    blk = blk.replace("JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical", "JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical")
    blk = blk.replace('"Vers écran 1,75 po (J2)"', '"Vers écran 1,75 po (J2), PH 6"')
    # renumerotation des broches 1-4 -> 3-6 (les UUID suivent), ajout de 1 et 2
    blk = re.sub(r'\(pin "([1-4])" \(uuid', lambda m: f'(pin "X{int(m.group(1)) + 2}" (uuid', blk).replace('(pin "X', '(pin "')
    blk = blk.replace('(pin "3" (uuid', f'(pin "1" (uuid "{U()}"))(pin "2" (uuid "{U()}"))(pin "3" (uuid', 1)
    s = s[:a] + blk + s[b:]
    extra += [glabel("S175_USB_DN", 85.09, 34.29, 180), glabel("S175_USB_DP", 85.09, 36.83, 180)]
    s = s.replace('(title "Connecteurs façade : J20 vers carte de contrôle, J102 vers écran 1,75 po")',
                  '(title "Connecteurs façade : J101 (GH 14) vers J20 de la carte de contrôle, J102 (PH 6) vers l\'écran 1,75 po")')
    i = s.rindex("(sheet_instances") if "(sheet_instances" in s else s.rindex(")")
    s = s[:i] + "\n".join(extra) + "\n" + s[i:]
    s = remove_lib_symbol(s, "Connector_Generic_MountingPin:Conn_01x12_MountingPin")
    s = remove_lib_symbol(s, "Connector_Generic:Conn_01x04") if '(lib_id "Connector_Generic:Conn_01x04")' not in s else s
    open(p, "w", encoding="utf-8").write(s); print("connecteurs_facade : J101 GH 14, J102 PH 6")

# ---- module : IO19 / IO20 (drapeaux NC au bout des fils en x 30,48)
p = os.path.join(PROJ, "module.kicad_sch"); s = open(p, encoding="utf-8").read()
if "ESP_USB_DN" not in s:
    s, _ = drop_item_at(s, "no_connect", 30.48, 139.7)
    s, _ = drop_item_at(s, "no_connect", 30.48, 142.24)
    i = s.rindex(")")
    s = s[:i] + glabel("ESP_USB_DN", 30.48, 139.7, 180, "bidirectional") + "\n" + glabel("ESP_USB_DP", 30.48, 142.24, 180, "bidirectional") + "\n" + s[i:]
    open(p, "w", encoding="utf-8").write(s); print("module : IO19/IO20 -> ESP_USB_DN/DP")

# ---- stm32 : PA11 / PA12
p = os.path.join(PROJ, "stm32.kicad_sch"); s = open(p, encoding="utf-8").read()
if "STM_USB_DM" not in s:
    s, _ = drop_item_at(s, "no_connect", 81.28, 72.39)
    s, _ = drop_item_at(s, "no_connect", 81.28, 74.93)
    i = s.rindex(")")
    s = s[:i] + glabel("STM_USB_DM", 81.28, 72.39, 0, "bidirectional") + "\n" + glabel("STM_USB_DP", 81.28, 74.93, 0, "bidirectional") + "\n" + s[i:]
    open(p, "w", encoding="utf-8").write(s); print("stm32 : PA11/PA12 -> STM_USB_DM/DP")

# ---- racine
p = os.path.join(PROJ, "carte_facade.kicad_sch"); s = open(p, encoding="utf-8").read()
if "usb.kicad_sch" not in s:
    def sheet_sym(sh, x, y, page):
        return (f'(sheet (at {x} {y}) (size 66.04 22.86) (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0)) (uuid "{sh.uuid}") '
                f'(property "Sheetname" {q(sh.name)} (at {x} {y - 0.7} 0) (effects (font (size 1.5 1.5) (bold yes)) (justify left bottom))) '
                f'(property "Sheetfile" {q(sh.filename)} (at {x} {y + 23.46} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
                f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (page "{page}")))))')
    add = sheet_sym(usb, 30.48, 120, 10) + "\n" + sheet_sym(cmd, 114.48, 120, 11) + "\n"
    s = s.replace("(text \"Carte façade KHEPRI", add + "(text \"Carte façade KHEPRI", 1)
    s = s.replace("J101 (JST GH 12) vers J20 de la carte de contrôle ; J102 (JST PH 4) vers l'écran rond 1,75 po.",
                  "J101 (JST GH 14) vers J20 de la carte de contrôle ; J102 (JST PH 6) vers l'écran rond 1,75 po.\\nr16 : USB de données de la prise de façade (J105) -> isolateur U201 -> hub U203 -> ESP32-S3, STM32, écran rond, carte de contrôle.")
    s = s.replace("(at 30.48 140 0) (effects (font (size 1.6 1.6))", "(at 30.48 160 0) (effects (font (size 1.6 1.6))")
    open(p, "w", encoding="utf-8").write(s); print("racine : feuilles 9 et 10")

# ---- bibliotheque de symboles du projet
p = os.path.join(PROJ, "lib", "facade.kicad_sym"); s = open(p, encoding="utf-8").read()
for name, sx in SYM.items():
    if f'(symbol "{name}"' not in s:
        i = s.rindex(")")
        s = s[:i] + sexpdata.dumps(sx, true_as="yes", false_as="no") + "\n" + s[i:]
open(p, "w", encoding="utf-8").write(s)

json.dump({"usb_sheet": usb.uuid, "cmd_sheet": cmd.uuid,
           "symbols": {c.ref: {"sheet": sh.uuid, "uuid": c.uuid, "value": c.value, "footprint": c.footprint, "nets": c.nets}
                       for sh in (usb, cmd) for c in sh.comps if not c.ref.startswith("#")}},
          open(os.path.join(HERE, "sch_r16.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("RESULT OK", len(usb.comps), "+", len(cmd.comps), "composants")
