"""r16 : pastilles USB D+/D- de l'écran rond pour le hub de la carte façade — schéma (mcu.kicad_sch).

J2 (JST PH 4 : 5 V, GND, TX, RX) ne peut pas passer en PH 6 sans refaire le placement (face F pleine autour de J2) :
deux pastilles CMS TP5 (USB_P) et TP6 (USB_N), à côté de J2, reçoivent la paire D+/D- du faisceau venant de J102 de
la façade (broches 2 et 1). Écrit rond_r16.json (UUID) pour le script PCB.
Arguments : dossier ecran_rond_1.75, dossier des bibliothèques de symboles KiCad."""
import os, sys, json
PROJ = sys.argv[1]; SYMDIR = sys.argv[2]
sys.path.insert(0, os.path.join(PROJ, "generateur"))
import symlib; symlib.LIBDIR = SYMDIR
import kicadsch
from kicadsch import Comp, Sheet
ROOT = "7315b642-5c96-4fff-8b44-fdc41a6e7d42"; MCU = "4e2aa9e4-e115-4d71-bccf-aa3a3e2140bd"
p = os.path.join(PROJ, "mcu.kicad_sch"); s = open(p, encoding="utf-8").read()
if '"TP5"' in s:
    print("RESULT DEJA FAIT"); sys.exit(0)
sh = Sheet("MCU", "mcu.kicad_sch", "ecran_rond_1.75", ROOT); sh.uuid = MCU
TPFP = "TestPoint:TestPoint_Pad_1.5x1.5mm"
tp5 = Comp("TP5", "Connector:TestPoint", "USB_P", TPFP, {"1": "USB_P"}, "Fil D+ du faisceau vers J102.2 de la façade (hub, port 2)")
tp6 = Comp("TP6", "Connector:TestPoint", "USB_N", TPFP, {"1": "USB_N"}, "Fil D- du faisceau vers J102.1 de la façade (hub, port 2)")
tp5.x, tp5.y = 381.0, 121.92; tp6.x, tp6.y = 398.78, 121.92
for c in (tp5, tp6): sh.emit_comp(c, {})
sh.text("r16 : TP5 / TP6 = paire USB vers le hub de la carte façade (fils torsadés soudés, J102 broches 2 / 1)", 330.2, 110.49, 1.5)
i = s.rindex(")")
s = s[:i] + "\n".join(sh.items + sh.texts) + "\n" + s[i:]
open(p, "w", encoding="utf-8").write(s)
json.dump({"TP5": {"path": f"/{MCU}/{tp5.uuid}"}, "TP6": {"path": f"/{MCU}/{tp6.uuid}"}},
          open(os.path.join(PROJ, "outils", "rond_r16.json"), "w"), indent=1)
print("RESULT OK")
