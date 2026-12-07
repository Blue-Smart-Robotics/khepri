"""r16 : report au schéma de la carte de contrôle de tout ce qui a été posé sur le PCB seul (r07 à r16).

Après ce script, le schéma et le PCB sont en parité (« Mettre à jour le PCB depuis le schéma » ne défait plus rien) :
- nouvelle feuille 9 `usb_hub.kicad_sch` : hub U45 (CH334R) + Y1, C85 à C89, J30 (GH 4 vers la BSR Drive), ponts JP2 à JP4
  (CP2102N sur le hub ou sur J14), reset automatique Q20 (MMDT3904) + R122 / R123 ; reliée à la racine par 10 broches
  de feuille (D+, D-, VBUS_USB, EN, IO0 de l'ESP32 / du CP2102N, CP_DTR, CP_RTS, J14_DP, J14_DN, J14_VBUS) ;
- racine : J14 débranché du CP2102N (étiquettes J14_DP / J14_DN / J14_VBUS), DTR / RTS de U7 sur CP_DTR / CP_RTS,
  empreinte de D7 avec son nom de bibliothèque ;
- liaison_ihm : J20 en GH 14 (13 USB_FACADE_DN, 14 USB_FACADE_DP), voies 3 et 4 de U32 sur ces deux nets ;
- faisceau_au : XT60 J17 et trous H3, H5, H6 retirés (pile r07 à r10), broche 1 de R121 (ex-ESTOP_BSR) non connectée ; ajout des trous HD2, HD4, HD7 (entretoises de la
  BSR Drive), HM1, HM2 (entretoises vers la PMP), des pieds de barrette JB1 (+36V) et JB2 (GND), de J31 (ex-J3C du PCB, PH 4, CAN vers
  J3 de la Drive) et de J29 (r14, GH 6 des inverseurs) ; U42 IO0_4 à IO0_7 sur SW_VOL, SW_SOL, SW_PROP_MARCHE,
  SW_PROP_COUPE ; pad central 21 de U43 (LM5146) à la masse ; H4 hors nomenclature comme sur le PCB ;
- alim_secours : SW_SEC passe en étiquette globale (relie J29.2 de la feuille faisceau_au) ;
- bibliothèque khepri : CH334R, MMDT3904, JST_GH_14, broche 21 (EP) du LM5146.
Écrit outils_pile/sch_r16.json (UUID de feuille et de symbole par référence) pour le script PCB qui pose les chemins.
Arguments : dossier carte_controle, dossier des bibliothèques de symboles KiCad (power, Device, Connector_Generic,
Connector_Generic_MountingPin, Jumper)."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
CTRL = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
SYMDIR = sys.argv[2]
sys.path.insert(0, os.path.join(CTRL, "..", "ecran_rond_1.75", "generateur"))
import sexpdata
import symlib
symlib.LIBDIR = SYMDIR
import kicadsch
from kicadsch import Comp, Sheet, U, q
from customsym import mk

ROOT_UUID = "24f972fb-293c-4f12-be82-724e412ef80b"
PROJECT = "e_dolly"
SHEET_UUID = {"liaison_ihm": "6b0387d2-d734-4408-bf2c-c55c62fe318c", "faisceau_au": "dae7e56a-0c25-4b71-a5fa-c2dc6fb6731a",
              "alim_secours": "93ffcfd3-fc60-4070-9410-95dc8c71179d"}
kicadsch.POWER_NETS.update({"GND": ("power", "GND"), "+3.3V": ("power", "+3.3V")})

def P(name): return os.path.join(CTRL, name)
def rd(name): return open(P(name), encoding="utf-8").read()
def wr(name, s): open(P(name), "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ symboles propres (bibliothèque khepri)
SYM = {}
SYM["CH334R"] = mk("CH334R", "Package_SO:SSOP-16_3.9x4.9mm_P0.635mm",
    "Hub USB 2.0 4 ports, quartz 12 MHz, QSOP-16 (WCH CH334R)",
    left=[("11", "DPU", "bidirectional"), ("10", "DMU", "bidirectional"), ("12", "V5", "power_in"), ("13", "VDD33", "power_in"),
          ("9", "~{RESET}/CDP", "input"), ("16", "XI", "input"), ("15", "XO", "output"), ("14", "GND", "power_in")],
    right=[("8", "DP1", "bidirectional"), ("7", "DM1", "bidirectional"), ("6", "DP2", "bidirectional"), ("5", "DM2", "bidirectional"),
           ("4", "DP3", "bidirectional"), ("3", "DM3", "bidirectional"), ("2", "DP4", "bidirectional"), ("1", "DM4", "bidirectional")],
    w=10.16, h=10.16, datasheet="https://www.wch-ic.com/products/CH334.html")
SYM["MMDT3904"] = mk("MMDT3904", "Package_TO_SOT_SMD:SOT-363_SC-70-6",
    "Double NPN 40 V 200 mA (Diodes MMDT3904), SOT-363 : Q1 = 1 E1, 2 B1, 6 C1 ; Q2 = 4 E2, 5 B2, 3 C2",
    left=[("2", "B1", "input"), ("1", "E1", "passive"), ("5", "B2", "input"), ("4", "E2", "passive")],
    right=[("6", "C1", "open_collector"), ("3", "C2", "open_collector")], w=7.62, h=6.35)
CUSTOM = {"khepri": dict(SYM)}
for _e in sexpdata.loads(open(os.path.join(CTRL, "Bibliotheque_kicad/khepri_Symboles/khepri.kicad_sym"), encoding="utf-8").read()):
    if isinstance(_e, list) and len(_e) > 1 and _e[0] == sexpdata.Symbol("symbol") and _e[1] == "FIXATION":
        CUSTOM["khepri"]["FIXATION"] = _e

class HSheet(Sheet):
    """étiquettes « H:nom » -> étiquette hiérarchique ; références d'alimentation préfixées"""
    def __init__(self, *a, pwr_prefix="#PWRU", **k):
        super().__init__(*a, **k); self.pwr_prefix = pwr_prefix
    def glabel(self, net, x, y, angle):
        if net.startswith("H:"):
            just = "left" if angle in (0, 90) else "right"
            self.items.append(f'(hierarchical_label {q(net[2:])} (shape bidirectional) (at {x} {y} {angle}) '
                              f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid "{U()}"))')
        else:
            super().glabel(net, x, y, angle)
    def finish(self):
        self.items = [re.sub(r'"#PWR(\d{3})"', lambda m: f'"{self.pwr_prefix}{m.group(1)}"', it) for it in self.items]

R0402, C0402, C0603 = "Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric"
JPF = "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm_NumberLabels"

# ------------------------------------------------------------------ feuille 9 : hub USB
hub = HSheet("USB façade (r16) : hub, CP2102N, Drive", "usb_hub.kicad_sch", PROJECT, ROOT_UUID, pwr_prefix="#PWRU")
hub.text("USB DE LA FAÇADE (J20.13 / J20.14) -> HUB U45 : PORT 1 = BSR DRIVE (J30), PORT 2 = CP2102N (U7) PAR JP2 / JP3, PORTS 3 ET 4 LIBRES", 20, 18)
hub.text("JP2 / JP3 / JP4 PONTÉS 1-2 D'ORIGINE (HUB, VBUS DU CP2102N SUR +3,3 V) ; 2-3 = J14 (PRISE USB-C DÉPORTÉE, BANC)", 20, 24)
hub.add(Comp("U45", "khepri:CH334R", "CH334R", "Package_SO:SSOP-16_3.9x4.9mm_P0.635mm",
             {"11": "USB_FACADE_DP", "10": "USB_FACADE_DN", "12": "+3.3V", "13": "+3.3V", "9": None, "16": "HUB2_XI", "15": "HUB2_XO",
              "14": "GND", "8": "DRIVE_USB_DP", "7": "DRIVE_USB_DN", "6": "HUB2_DP2", "5": "HUB2_DM2", "4": None, "3": None, "2": None, "1": None},
             "Hub USB 4 ports, amont = port 4 du hub de la façade ; V5 et VDD33 sur le 3,3 V"))
hub.add(Comp("Y1", "Device:Crystal_GND24", "12MHz 3225", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
             {"1": "HUB2_XI", "3": "HUB2_XO", "2": "GND", "4": "GND"}, "Quartz 12 MHz +/-20 ppm, CL 12 pF"))
hub.add(Comp("C88", "Device:C", "18pF C0G", C0402, {"1": "HUB2_XI", "2": "GND"}))
hub.add(Comp("C89", "Device:C", "18pF C0G", C0402, {"1": "HUB2_XO", "2": "GND"}))
hub.add(Comp("C85", "Device:C", "100nF", C0402, {"1": "+3.3V", "2": "GND"}))
hub.add(Comp("C86", "Device:C", "1uF", C0402, {"1": "+3.3V", "2": "GND"}))
hub.add(Comp("C87", "Device:C", "10uF", C0603, {"1": "+3.3V", "2": "GND"}))
hub.add(Comp("J30", "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "USB vers BSR Drive (GH 4 entree laterale)",
             "Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal",
             {"1": "GND", "2": "DRIVE_USB_DP", "3": "DRIVE_USB_DN", "4": "GND", "MP": "GND"},
             "Câble GH 4 1:1 vers J29 de la BSR Drive (USB du STM32F405)"))
hub.add(Comp("JP2", "Jumper:SolderJumper_3_Bridged12", "USB D+ : 1-2 hub / 2-3 J14", JPF, {"1": "HUB2_DP2", "2": "H:CP_DP", "3": "H:J14_DP"}))
hub.add(Comp("JP3", "Jumper:SolderJumper_3_Bridged12", "USB D- : 1-2 hub / 2-3 J14", JPF, {"1": "HUB2_DM2", "2": "H:CP_DN", "3": "H:J14_DN"}))
hub.add(Comp("JP4", "Jumper:SolderJumper_3_Bridged12", "VBUS CP2102N : 1-2 3V3 / 2-3 J14", JPF, {"1": "+3.3V", "2": "H:CP_VBUS", "3": "H:J14_VBUS"}))
hub.add(Comp("Q20", "khepri:MMDT3904", "MMDT3904", "Package_TO_SOT_SMD:SOT-363_SC-70-6",
             {"2": "AR_B1", "1": "H:CP_RTS", "6": "H:ESP_EN", "5": "AR_B2", "4": "H:CP_DTR", "3": "H:ESP_IO0"},
             "Reset automatique de l'ESP32 par DTR / RTS du CP2102N (montage classique)"))
hub.add(Comp("R122", "Device:R", "10k", R0402, {"1": "H:CP_DTR", "2": "AR_B1"}))
hub.add(Comp("R123", "Device:R", "10k", R0402, {"1": "H:CP_RTS", "2": "AR_B2"}))
hub.autoplace(CUSTOM, x0=20.0, y0=34.0, xmax=390.0, margin_x=24.0, margin_y=12.0)
for c in hub.comps: hub.emit_comp(c, CUSTOM)
hub.finish()
jp = {c.uuid for c in hub.comps if c.ref.startswith("JP")}   # ponts de soudure : hors nomenclature, comme leurs empreintes
hub.items = [it.replace("(in_bom yes)", "(in_bom no)", 1) if any(u in it for u in jp) else it for it in hub.items]
libs = "".join(kicadsch.symbol_text(*k.split(":"), CUSTOM) for k in sorted(hub.libs_used))
wr("usb_hub.kicad_sch",
   f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{hub.uuid}") (paper "A3")\n'
   f'(title_block (title "USB de façade (r16) : hub U45, aiguillage du CP2102N, liaison BSR Drive") (company "Blue Smart Robotics") '
   f'(comment 1 "Le hub de la carte façade (U203, port 4) arrive par J20 ; détail dans carte_facade/README.md"))\n'
   f'(lib_symbols {libs})\n' + "\n".join(hub.items + hub.texts) + "\n)\n")
print("usb_hub.kicad_sch :", len(hub.comps), "composants")

# ------------------------------------------------------------------ outils d'édition des feuilles existantes
def blocks(s, pat):
    """(début, fin) des blocs dont le début correspond à la regex pat"""
    out = []
    for m in re.finditer(pat, s):
        out.append((m.start(), block_end_q(s, m.start())))
    return out

def block_end_q(s, i):
    d, j, n = 0, i, len(s)
    while j < n:
        c = s[j]
        if c == '"':
            j += 1
            while s[j] != '"':
                j += 2 if s[j] == "\\" else 1
        elif c == "(": d += 1
        elif c == ")":
            d -= 1
            if d == 0: return j + 1
        j += 1
    raise ValueError("bloc non fermé")

def remove(s, pat, expect=1, why=""):
    bl = blocks(s, pat)
    if len(bl) != expect: raise SystemExit(f"{why} : {len(bl)} bloc(s) pour {pat!r} (attendu {expect})")
    for a, b in reversed(bl):
        a2 = s.rfind("\n", 0, a) + 1
        if s[a2:a].strip() == "": a = a2
        if b < len(s) and s[b] == "\n": b += 1
        s = s[:a] + s[b:]
    return s

def insert_items(s, items):
    txt = "\n".join(items) + "\n"
    m = re.search(r"\n\s*\(sheet_instances", s)
    i = m.start() + 1 if m else s.rstrip().rindex(")")
    return s[:i] + txt + s[i:]

def add_lib(s, text):
    i = s.index("(lib_symbols") + len("(lib_symbols")
    return s[:i] + " " + text + s[i:]

def lib_text(lib, name): return kicadsch.symbol_text(lib, name, CUSTOM)

def wire(x1, y1, x2, y2):
    return f'(wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid "{U()}"))'
def glabel(net, x, y, ang, shape="bidirectional"):
    just = "left" if ang in (0, 90) else "right"
    return (f'(global_label {q(net)} (shape {shape}) (at {x} {y} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) '
            f'(uuid "{U()}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))))')
def label(net, x, y, ang):
    just = "left bottom" if ang in (0, 90) else "right bottom"
    return f'(label {q(net)} (at {x} {y} {ang}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) (uuid "{U()}"))'
def junction(x, y): return f'(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid "{U()}"))'
def pwr(lib_name, ref, x, y, sheet_uuid, value):
    return (f'(symbol (lib_id {q(lib_name)}) (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U()}") '
            f'(property "Reference" {q(ref)} (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Value" {q(value)} (at {x} {y + 2.54} 0) (effects (font (size 1.27 1.27)))) '
            f'(property "Footprint" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Datasheet" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            f'(property "Description" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))) (pin "1" (uuid "{U()}")) '
            f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}/{sheet_uuid}" (reference {q(ref)}) (unit 1)))))')
N = lambda v: re.escape(v)

# ------------------------------------------------------------------ racine
s = rd("e_dolly.kicad_sch")
if "usb_hub.kicad_sch" not in s:
    # J14 débranché du CP2102N
    s = s.replace('(label "D+"\n\t\t(at 368.3 236.22 0)', '(label "J14_DP"\n\t\t(at 368.3 236.22 0)', 1)
    s = s.replace('(label "D-"\n\t\t(at 368.3 238.76 0)', '(label "J14_DN"\n\t\t(at 368.3 238.76 0)', 1)
    assert '"J14_DP"' in s and '"J14_DN"' in s
    s = remove(s, r'\(wire\s+\(pts\s+\(xy 372\.11 247\.65\) \(xy 368\.3 247\.65\)', why="fil J14.1")
    s = remove(s, r'\(wire\s+\(pts\s+\(xy 368\.3 247\.65\) \(xy 368\.3 246\.38\)', why="fil J14.1 b")
    s = remove(s, r'\(junction\s+\(at 372\.11 247\.65\)', why="jonction VBUS")
    s = remove(s, r'\(no_connect\s+\(at 312\.42 198\.12\)', why="NC DTR")
    s = remove(s, r'\(no_connect\s+\(at 312\.42 190\.5\)', why="NC RTS")
    new = [label("J14_VBUS", 368.3, 246.38, 0), label("CP_DTR", 312.42, 198.12, 0), label("CP_RTS", 312.42, 190.5, 0)]
    # D7 : empreinte avec le nom de bibliothèque
    assert s.count('"SOT-323-3_2P2X1P35_ONS"') >= 1
    s = s.replace('"SOT-323-3_2P2X1P35_ONS"', '"edolly_empreinte:SOT-323-3_2P2X1P35_ONS"')
    # symbole de la feuille 9 et ses 10 broches
    X, Y, W, H = 215.9, 111.76, 40.64, 30.48
    pins = [("CP_DP", "D+"), ("CP_DN", "D-"), ("CP_VBUS", "VBUS_USB"), ("ESP_EN", "EN"), ("ESP_IO0", "IO0"),
            ("CP_DTR", "CP_DTR"), ("CP_RTS", "CP_RTS"), ("J14_DP", "J14_DP"), ("J14_DN", "J14_DN"), ("J14_VBUS", "J14_VBUS")]
    ptxt = ""
    for k, (pn, root) in enumerate(pins):
        py = round(Y + 2.54 + 2.54 * k, 2)
        ptxt += f' (pin {q(pn)} bidirectional (at {X} {py} 180) (uuid "{U()}") (effects (font (size 1.27 1.27)) (justify left)))'
        new += [wire(X, py, round(X - 5.08, 2), py), label(root, round(X - 5.08, 2), py, 180)]
    new.append(f'(sheet (at {X} {Y}) (size {W} {H}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) '
               f'(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid "{hub.uuid}") '
               f'(property "Sheetname" {q(hub.name)} (at {X} {Y - 0.71} 0) (effects (font (size 1.27 1.27)) (justify left bottom))) '
               f'(property "Sheetfile" "usb_hub.kicad_sch" (at {X} {Y + H + 0.59} 0) (effects (font (size 1.27 1.27)) (justify left top)))'
               f'{ptxt} (instances (project "{PROJECT}" (path "/{ROOT_UUID}" (page "9")))))')
    s = insert_items(s, new)
    wr("e_dolly.kicad_sch", s); print("racine : J14 / U7, D7, feuille 9")

# ------------------------------------------------------------------ liaison_ihm : J20 GH 14, U32 voies 3 et 4
s = rd("liaison_ihm.kicad_sch")
if "khepri:JST_GH_14" not in s:
    a = s.index('(symbol "khepri:JST_GH_12"'); b = block_end_q(s, a)
    gh = s[a:b]
    gh14 = gh.replace("JST_GH_12", "JST_GH_14").replace("BM12B-GHS-TBT_1x12", "BM14B-GHS-TBT_1x14")
    gh14 = gh14.replace("(end 3.81 -16.51)", "(end 3.81 -21.59)").replace('(at -3.81 -17.78 0)', '(at -3.81 -22.86 0)')
    extra = "".join(f'(pin passive line (at -6.35 {yy} 0) (length 2.54) (name "P{n}" (effects (font (size 1.27 1.27)))) '
                    f'(number "{n}" (effects (font (size 1.27 1.27))))) ' for n, yy in ((13, -16.51), (14, -19.05)))
    gh14 = gh14.replace('(number "12" (effects (font (size 1.27 1.27))))) ', '(number "12" (effects (font (size 1.27 1.27))))) ' + extra, 1)
    assert 'number "14"' in gh14
    s = s[:a] + gh14 + s[b:]
    a = s.index('(symbol (lib_id "khepri:JST_GH_12") (at 215.90 109.22 0)'); b = block_end_q(s, a)
    j20 = s[a:b].replace('"khepri:JST_GH_12"', '"khepri:JST_GH_14"').replace('"JST GH 12 IHM"', '"JST GH 14 IHM (USB r16)"')
    j20 = j20.replace("JST_GH_BM12B-GHS-TBT_1x12-1MP_P1.25mm_Vertical", "JST_GH_BM14B-GHS-TBT_1x14-1MP_P1.25mm_Vertical")
    j20 = j20.replace("(instances", f'(pin "13" (uuid "{U()}"))(pin "14" (uuid "{U()}"))(instances', 1)
    s = s[:a] + j20 + s[b:]
    s = remove(s, r'\(no_connect \(at 171\.45 140\.97\)', why="NC U32.4")
    s = remove(s, r'\(no_connect \(at 171\.45 143\.51\)', why="NC U32.5")
    s = insert_items(s, [wire(209.55, 125.73, 207.01, 125.73), glabel("USB_FACADE_DN", 207.01, 125.73, 180),
                         wire(209.55, 128.27, 207.01, 128.27), glabel("USB_FACADE_DP", 207.01, 128.27, 180),
                         wire(171.45, 140.97, 168.91, 140.97), glabel("USB_FACADE_DN", 168.91, 140.97, 180),
                         wire(171.45, 143.51, 168.91, 143.51), glabel("USB_FACADE_DP", 168.91, 143.51, 180)])
    wr("liaison_ihm.kicad_sch", s); print("liaison_ihm : J20 GH 14, U32")

# ------------------------------------------------------------------ faisceau_au
s = rd("faisceau_au.kicad_sch")
fsh = HSheet("Faisceau AU tiges", "faisceau_au.kicad_sch", PROJECT, ROOT_UUID, pwr_prefix="#PWRF")
fsh.uuid = SHEET_UUID["faisceau_au"]
if '"JB1"' not in s:
    # J17 (XT60) et son câblage
    s = remove(s, r'\(symbol \(lib_id "XT30PW-M:XT_60_\(2\+4\)"\) \(at 40\.64 60\.96 0\)', why="J17")
    for y in ("63.5", "66.04", "68.58", "71.12", "73.66", "76.2"):
        s = remove(s, rf'\(wire \(pts \(xy 38\.1 {N(y)}\) \(xy 33\.02 {N(y)}\)\)', why=f"fil J17 {y}")
    for y in ("63.5", "66.04", "73.66"):
        s = remove(s, rf'\(symbol \(lib_id "power:[^"]+"\) \(at 33\.02 {N(y)} 0\)', why=f"alim J17 {y}")
    s = remove(s, r'\(global_label "CANL" \(shape [a-z_]+\) \(at 33\.02 68\.58 ', why="CANL J17")
    s = remove(s, r'\(global_label "CANH" \(shape [a-z_]+\) \(at 33\.02 71\.12 ', why="CANH J17")
    s = remove(s, r'\(label "ESTOP_BSR" \(at 33\.02 76\.2 ', why="ESTOP J17")
    # R121 : ESTOP_BSR n'a plus de destination depuis le retrait de J17 (r07) -> broche 1 non connectée
    s = remove(s, r'\(label "ESTOP_BSR" \(at 60\.96 80\.01 ', why="ESTOP R121")
    s = remove(s, r'\(wire \(pts \(xy 60\.96 82\.55\) \(xy 60\.96 80\.01\)\)', why="fil R121")
    s = remove(s, r'\(symbol "XT30PW-M:XT_60_\(2\+4\)"', why="lib J17")
    # trous retirés du PCB
    for x in ("20.32", "45.72", "58.42"):
        s = remove(s, rf'\(symbol \(lib_id "khepri:FIXATION"\) \(at {N(x)} 203\.20 0\)', why=f"trou {x}")
    a = s.index('(symbol (lib_id "khepri:FIXATION") (at 33.02 203.20 0)'); b = block_end_q(s, a)
    s = s[:a] + s[a:b].replace("(in_bom yes)", "(in_bom no)", 1) + s[b:]
    # U42 : IO0_4 à IO0_7
    new = []
    for y, net in (("123.19", "SW_VOL"), ("125.73", "SW_SOL"), ("128.27", "SW_PROP_MARCHE"), ("130.81", "SW_PROP_COUPE")):
        s = remove(s, rf'\(no_connect \(at 313\.69 {N(y)}\)', why=f"NC U42 {y}")
        new += [wire(313.69, float(y), 316.23, float(y)), glabel(net, 316.23, float(y), 0, "input")]
    # U43 : pad central 21 (EP) à la masse
    a = s.index('(symbol "khepri:LM5146"'); b = block_end_q(s, a)
    lm = s[a:b]
    ep = ('(pin passive line (at 2.54 -16.51 90) (length 2.54) (name "EP" (effects (font (size 1.27 1.27)))) '
          '(number "21" (effects (font (size 1.27 1.27))))) ')
    k = lm.index('(pin passive line (at 0.00 -16.51 90)')
    s = s[:a] + lm[:k] + ep + lm[k:] + s[b:]
    a = s.index('(symbol (lib_id "khepri:LM5146") (at 101.60 121.92 0)'); b = block_end_q(s, a)
    s = s[:a] + s[a:b].replace("(instances", f'(pin "21" (uuid "{U()}"))(instances', 1) + s[b:]
    new += [wire(104.14, 138.43, 104.14, 140.97), wire(104.14, 140.97, 101.6, 140.97), junction(101.6, 140.97)]
    new.append(f'(no_connect (at 60.96 82.55) (uuid "{U()}"))')
    # nouvelles pièces (posées sur le PCB en r07 à r14)
    HOLE = "MountingHole:MountingHole_3.2mm_M3"
    for ref, val in (("HD2", "MountingHole_3.2mm_M3 (entretoise BSR Drive)"), ("HD4", "MountingHole_3.2mm_M3 (entretoise BSR Drive)"),
                     ("HD7", "MountingHole_3.2mm_M3 (entretoise BSR Drive)"), ("HM1", "MountingHole_3.2mm_M3 (entretoise F-F 15 mm vers la PMP)"),
                     ("HM2", "MountingHole_3.2mm_M3 (entretoise F-F 15 mm vers la PMP)")):
        fsh.add(Comp(ref, "khepri:FIXATION", val, HOLE, {}, "Trou M3 de la pile (r07 à r10)"))
    fsh.add(Comp("JB1", "Connector_Generic:Conn_01x01", "Entree bus DC +36V (coude cuivre dessous, vis M4)", "KHEPRI:BusDC_M4_PTH4.5_D9",
                 {"1": "+36V"}, "Pied du coude en cuivre du bus DC, +36V (pile r07 / r10)"))
    fsh.add(Comp("JB2", "Connector_Generic:Conn_01x01", "REDCUBE 746600430 CMS M4 (GND, pied de la barrette du bus DC)",
                 "KHEPRI:REDCUBE_746600430_SMD", {"1": "GND"}, "Pied de la barrette GND du bus DC"))
    # J3C du PCB (r08) devient J31 : une référence qui finit par une lettre passe pour « non annotée » dans KiCad
    fsh.add(Comp("J31", "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "JST PH 4 CMS (cable CAN vers J3 BSR Drive)",
                 "Connector_JST:JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical",
                 {"1": "GND", "2": "CANH", "3": "CANL", "4": "GND", "MP": "GND"}, "CAN vers J3 de la BSR Drive (remplace J17 / J3B)"))
    fsh.add(Comp("J29", "Connector_Generic_MountingPin:Conn_01x06_MountingPin", "INVERSEURS facade (GH 6, cable 1:1 vers J107)",
                 "Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical",
                 {"1": "GND", "2": "SW_SEC", "3": "SW_VOL", "4": "SW_SOL", "5": "SW_PROP_MARCHE", "6": "SW_PROP_COUPE", "MP": "GND"},
                 "Inverseurs de la façade (r14) : SW_SEC en parallèle de J23, les trois autres lus par U42"))
    fsh.text("PILE r07 À r16 : PIÈCES POSÉES SUR LE PCB (TROUS DE LA PILE, PIEDS DU BUS DC, CAN VERS LA DRIVE, INVERSEURS DE FAÇADE)", 20.32, 222.25)
    fsh.autoplace(CUSTOM, x0=20.0, y0=226.0, xmax=400.0, margin_x=20.0, margin_y=8.0)
    for c in fsh.comps: fsh.emit_comp(c, CUSTOM)
    fsh.finish()
    holes = {c.uuid for c in fsh.comps if c.ref.startswith("H")}
    items = [it.replace("(in_bom yes)", "(in_bom no)", 1) if any(u in it for u in holes) else it for it in fsh.items]
    s = insert_items(s, new + items + fsh.texts)
    for lid in ("Connector_Generic:Conn_01x01", "Connector_Generic_MountingPin:Conn_01x04_MountingPin",
                "Connector_Generic_MountingPin:Conn_01x06_MountingPin"):
        if f'(symbol "{lid}"' not in s: s = add_lib(s, lib_text(*lid.split(":")))
    wr("faisceau_au.kicad_sch", s); print("faisceau_au : J17, H3/H5/H6 retirés ; trous, JB1, JB2, J31, J29, U42, U43")

# ------------------------------------------------------------------ alim_secours : SW_SEC global
s = rd("alim_secours.kicad_sch")
if '(global_label "SW_SEC"' not in s:
    for x, y in (("195.58", "49.53"), ("208.28", "80.01")):
        s = remove(s, rf'\(label "SW_SEC" \(at {N(x)} {N(y)} 0\)', why=f"SW_SEC {x}")
    s = insert_items(s, [glabel("SW_SEC", 195.58, 49.53, 0, "input"), glabel("SW_SEC", 208.28, 80.01, 0, "input")])
    wr("alim_secours.kicad_sch", s); print("alim_secours : SW_SEC global")

# ------------------------------------------------------------------ bibliothèque khepri
p = "Bibliotheque_kicad/khepri_Symboles/khepri.kicad_sym"; s = rd(p)
for name, sx in SYM.items():
    if f'(symbol "{name}"' not in s:
        i = s.rstrip().rindex(")")
        s = s[:i] + sexpdata.dumps(sx, true_as="yes", false_as="no") + "\n" + s[i:]
if '(symbol "JST_GH_14"' not in s:
    li = rd("liaison_ihm.kicad_sch")
    a = li.index('(symbol "khepri:JST_GH_14"'); b = block_end_q(li, a)
    gh = li[a:b].replace('(symbol "khepri:JST_GH_14"', '(symbol "JST_GH_14"', 1)
    i = s.rstrip().rindex(")")
    s = s[:i] + gh + "\n" + s[i:]
if '(number "21"' not in s[s.index('(symbol "LM5146"'):block_end_q(s, s.index('(symbol "LM5146"'))]:
    a = s.index('(symbol "LM5146"'); b = block_end_q(s, a)
    lm = s[a:b]
    k = lm.rindex("(pin "); e = block_end_q(lm, k)
    ep = ('(pin passive line (at 2.54 -16.51 90) (length 2.54) (name "EP" (effects (font (size 1.27 1.27)))) '
          '(number "21" (effects (font (size 1.27 1.27)))))')
    s = s[:a] + lm[:e] + "\n" + ep + lm[e:] + s[b:]
wr(p, s); print("bibliothèque khepri à jour")

json.dump({"hub_sheet": hub.uuid,
           "symbols": {**{c.ref: {"sheet": hub.uuid, "uuid": c.uuid} for c in hub.comps if not c.ref.startswith("#")},
                       **{c.ref: {"sheet": SHEET_UUID["faisceau_au"], "uuid": c.uuid} for c in fsh.comps if not c.ref.startswith("#")}}},
          open(os.path.join(HERE, "sch_r16.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("RESULT OK")
