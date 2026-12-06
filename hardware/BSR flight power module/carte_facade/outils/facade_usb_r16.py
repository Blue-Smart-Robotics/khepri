"""r16 : liaison USB de données par la prise USB-C de façade — PCB (pcbnew, KiCad 9).

Pose sur la carte façade le bloc USB dessiné dans usb.kicad_sch (outils/usb_r16_sch.py) :
- face avant, sous l'écran 1,64" : isolateur U201 (SOIC-16W, rangée basse = côté prise / GND_USB, rangée haute = côté
  instrument), séries R201/R202, ESD U204, régulateur U202 et ses condensateurs, découplage côté instrument C205/C206 ;
- face arrière, à droite du STM32 : hub U203 (CH334R, QSOP-16), quartz Y201, C207 à C211, séries R203/R204 ;
- face arrière, au-dessus de l'ESP32 : R205/R206 (22 ohms) devant IO20/IO19 ;
- J101 : JST GH 12 -> GH 14 (broches 1 à 12 inchangées, 13/14 = USB vers la carte de contrôle), décalé de +0,25 mm
  (broche 1 en x 153,375) ;
- J102 : JST PH 4 -> PH 6 en (146 ; 66,5) : les broches 3 à 6 tombent sur les anciennes 1 à 4 (routage conservé) ;
- J106 : pastilles du faisceau en 2 x 2 (VBUS, GND_USB, CC1, CC2) descendues de 2,8 mm (169 ; 118,8) ;
- pastilles existantes : U4 IO19/IO20 (23/24) et U101 PA11/PA12 (33/34) sur leurs nets USB ;
- zone GND_USB (F.Cu, priorité 1) sur l'îlot côté prise ;
- chemins schéma (path) des nouvelles empreintes et de J105, D118, SW101 à SW103, J107 (feuilles 9 et 10) ;
- retire 7 vias GND de la grille de couture et un bout de piste GND laissé par le déplacement de J101 (r14).
Arguments : carte.kicad_pcb  dossier_projet  dossier_empreintes_KiCad"""
import pcbnew, sys, os, json, math
PCB, PROJ, KFP = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(PCB); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
TB = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
if any(f.GetReference() == "U201" for f in b.GetFootprints()):
    print("RESULT DEJA FAIT"); sys.exit(0)
plan = json.load(open(os.path.join(HERE, "pcb_r16_plan.json"), encoding="utf-8"))
sch = json.load(open(os.path.join(HERE, "sch_r16.json"), encoding="utf-8"))

def net(name):
    if not name: return None
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); n = b.FindNet(name)
    return n
def libdir(lib):
    return os.path.join(PROJ, "lib", lib + ".pretty") if lib in ("facade", "edolly") else os.path.join(KFP, lib + ".pretty")

# chemins des symboles J101 / J102 (feuille 1, inchanges)
old_path = {"J101": "/64692ffe-df76-4d26-a21a-6652f8aae31d/b3118dd9-ed4a-4c63-8320-9e228a3f1157",
            "J102": "/64692ffe-df76-4d26-a21a-6652f8aae31d/166a8fcc-fc88-4bdc-ba28-bdadc9be4354"}
FP = {f.GetReference(): f for f in b.GetFootprints()}
for r in ("J101", "J102", "J106"):
    if r in FP: b.Remove(FP[r]); print("retire", r)

EXTRA_NETS = {
    "J101": {"1": "VCC", "2": "VCC", "3": "VCC", "4": "GND", "5": "CTRL_TX1", "6": "CTRL_RX1", "7": "RXD", "8": "TXD",
             "9": "STM_NRST", "10": "STM_BOOT0", "11": "GND", "12": "GND", "13": "USB_CTRL_DN", "14": "USB_CTRL_DP", "MP": "GND"},
    "J102": {"1": "S175_USB_DN", "2": "S175_USB_DP", "3": "VCC", "4": "GND", "5": "S175_TX", "6": "S175_RX"}}
VALUES = {"J101": "Vers carte de contrôle (J20), GH 14", "J102": "Vers écran 1,75 po (J2), PH 6"}
placed = []
for p in plan["parts"]:
    ref = p["ref"]
    f = pcbnew.FootprintLoad(libdir(p["lib"]), p["name"])
    if f is None: raise SystemExit(f"empreinte introuvable {p['lib']}:{p['name']}")
    f.SetFPID(pcbnew.LIB_ID(p["lib"], p["name"]))
    s = sch["symbols"].get(ref)
    f.SetReference(ref); f.SetValue(VALUES.get(ref, s["value"] if s else ref))
    b.Add(f); f.SetPosition(V(p["x"], p["y"]))
    if p["side"] == "B": f.Flip(f.GetPosition(), TB)
    f.SetOrientationDegrees(p["a"])
    if s:
        f.SetPath(pcbnew.KIID_PATH("/" + s["sheet"] + "/" + s["uuid"]))
        nets = s["nets"]
    else:
        if old_path.get(ref): f.SetPath(pcbnew.KIID_PATH(old_path[ref]))
        nets = EXTRA_NETS[ref]
    for pad in f.Pads():
        nm = nets.get(pad.GetNumber())
        if nm: pad.SetNet(net(nm))
    placed.append(f)

for ref, pad_nets in (("U4", {"23": "ESP_USB_DN", "24": "ESP_USB_DP"}), ("U101", {"33": "STM_USB_DM", "34": "STM_USB_DP"})):
    f = FP[ref]
    for pad in f.Pads():
        if pad.GetNumber() in pad_nets: pad.SetNet(net(pad_nets[pad.GetNumber()])); print(ref, pad.GetNumber(), "->", pad_nets[pad.GetNumber()])

for ref in ("J105", "D118", "SW101", "SW102", "SW103", "J107"):
    s = sch["symbols"][ref]; f = FP[ref]
    f.SetPath(pcbnew.KIID_PATH("/" + s["sheet"] + "/" + s["uuid"]))

# ---- vias de couture et bout de piste a retirer
retire = []
rv = [tuple(v) for v in plan["removed_vias"]]
for t in list(b.GetTracks()):
    if t.Type() == pcbnew.PCB_VIA_T:
        x, y = TM(t.GetPosition().x), TM(t.GetPosition().y)
        if any(abs(x - a) < 0.01 and abs(y - c) < 0.01 for a, c in rv) and t.GetNetname() == "GND":
            retire.append((t, f"via GND ({x:.2f};{y:.2f})"))
    else:
        x0, y0, x1, y1 = TM(t.GetStart().x), TM(t.GetStart().y), TM(t.GetEnd().x), TM(t.GetEnd().y)
        for sx0, sy0, sx1, sy1, nn in plan["removed_segments"]:
            if t.GetNetname() == nn and abs(x0 - sx0) < 0.02 and abs(y0 - sy0) < 0.02 and abs(x1 - sx1) < 0.02 and abs(y1 - sy1) < 0.02:
                retire.append((t, f"piste {nn} ({x0:.2f};{y0:.2f})-({x1:.2f};{y1:.2f})"))
for t, why in retire:
    b.Remove(t); print("retire", why)

# ---- ilot GND_USB sur F.Cu (priorite au-dessus du plan GND de la face avant)
z = pcbnew.ZONE(b); z.SetLayer(pcbnew.F_Cu); z.SetNet(net("GND_USB"))
ol = z.Outline(); ol.NewOutline()
for x, y in plan["zone_gnd_usb"]: ol.Append(FM(x), FM(y))
z.SetAssignedPriority(1); z.SetZoneName("ILOT_GND_USB")
z.SetLocalClearance(FM(0.3)); z.SetMinThickness(FM(0.2))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
b.Add(z)

# ---- reperes F.Fab : barriere d'isolation
def seg(layer, x0, y0, x1, y1, w=0.12):
    s_ = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s_.SetStart(V(x0, y0)); s_.SetEnd(V(x1, y1)); s_.SetLayer(layer); s_.SetWidth(FM(w)); b.Add(s_)
def txt(layer, s_, x, y, h=0.7):
    t = pcbnew.PCB_TEXT(b); t.SetText(s_); t.SetLayer(layer); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(FM(h), FM(h))); t.SetTextThickness(FM(h * 0.14)); b.Add(t)
pts = plan["zone_gnd_usb"] + [plan["zone_gnd_usb"][0]]
for (x0, y0), (x1, y1) in zip(pts, pts[1:]): seg(pcbnew.F_Fab, x0, y0, x1, y1)
txt(pcbnew.F_Fab, "ILOT USB ISOLE (GND_USB)", 166.0, 124.8)
txt(pcbnew.F_Fab, "BARRIERE U201", 166.0, 108.3)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
for f in placed:
    print("PADS", f.GetReference(), f.GetLayerName(), round(f.GetOrientationDegrees(), 1),
          [(p.GetNumber(), round(TM(p.GetPosition().x), 3), round(TM(p.GetPosition().y), 3), p.GetNetname()) for p in f.Pads()])
print("RESULT OK", len(placed), "empreintes posees,", len(retire), "elements retires", flush=True)
