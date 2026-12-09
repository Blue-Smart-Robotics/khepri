"""Écrit le schéma et les fichiers de projet KiCad de la carte anneau LED (r20) : carte_led_anneau.kicad_sch, .kicad_pro,
sym-lib-table, fp-lib-table et l'empreinte lib/anneau.pretty/Fils_Anneau_LED.kicad_mod.
Les symboles viennent de la carte façade (SK6812SIDE-A, Device:C) et de haptique.kicad_sch (Conn_01x03). UUID déterministes
(uuid5 de la référence) : le script PCB retrouve les mêmes chemins schéma. Usage : python genere_anneau_sch.py (depuis le dossier de la carte)."""
import json, os, re, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAC = os.path.join(os.path.dirname(ROOT), "carte_facade")
NS = uuid.UUID("0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d")
def U(name): return str(uuid.uuid5(NS, name))
ROOT_UUID = U("racine")
def extract(text, start_marker):
    i = text.find(start_marker); assert i >= 0, start_marker
    d = 0; j = i
    while True:
        c = text[j]
        if c == "(": d += 1
        elif c == ")":
            d -= 1
            if d == 0: return text[i:j + 1]
        j += 1
leds = open(os.path.join(FAC, "leds.kicad_sch"), encoding="utf-8").read()
hapt = open(os.path.join(FAC, "haptique.kicad_sch"), encoding="utf-8").read()
SYM_LED = extract(leds, '(symbol "facade:SK6812SIDE-A"')
SYM_C = extract(leds, '(symbol "Device:C"')
SYM_J = extract(hapt, '(symbol "Connector_Generic:Conn_01x03"')
SYM_FLAG = """(symbol "power:PWR_FLAG" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom no) (on_board no)
  (property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Description" "Special symbol for telling ERC where power comes from" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (symbol "PWR_FLAG_0_0" (pin power_out line (at 0 0 90) (length 0) (name "pwr" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27))))))
  (symbol "PWR_FLAG_0_1" (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none))))
)"""
N = 16
out = []
A = out.append
A('(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "%s") (paper "A3")' % ROOT_UUID)
A('(title_block (title "Anneau de 16 LED SK6812 autour du rotor (r20)") (company "Blue Smart Robotics"))')
A("(lib_symbols")
for s in (SYM_LED, SYM_C, SYM_J, SYM_FLAG): A(s)
A(")")
def eff(sz=1.27, hide=False, just=None):
    return "(effects (font (size %s %s))%s%s)" % (sz, sz, " (justify %s)" % just if just else "", " (hide yes)" if hide else "")
def label(name, x, y, ang, just):
    A('(global_label "%s" (shape passive) (at %s %s %d) (fields_autoplaced yes) (effects (font (size 1.0 1.0)) (justify %s)) '
      '(uuid "%s") (property "Intersheetrefs" "${INTERSHEET_REFS}" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes))))'
      % (name, x, y, ang, just, U("label/%s/%s/%s" % (name, x, y)), x, y))
def symbol(lib, x, y, ref, value, fp, pins, desc=None):
    props = ('(property "Reference" "%s" (at %s %s 0) %s)(property "Value" "%s" (at %s %s 0) %s)'
             '(property "Footprint" "%s" (at %s %s 0) %s)(property "Datasheet" "" (at %s %s 0) %s)'
             % (ref, x, y, eff(), value, x, y, eff(), fp, x, y, eff(hide=True), x, y, eff(hide=True)))
    if desc: props += '(property "Description" "%s" (at %s %s 0) %s)' % (desc, x, y, eff(hide=True))
    pn = "".join('(pin "%s" (uuid "%s"))' % (p, U("pin/%s/%s" % (ref, p))) for p in pins)
    A('(symbol (lib_id "%s") (at %s %s 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "%s") %s %s '
      '(instances (project "carte_led_anneau" (path "/%s" (reference "%s") (unit 1)))))'
      % (lib, x, y, U(ref), props, pn, ROOT_UUID, ref))
x0, y0, dx, dy = 50.8, 50.8, 76.2, 63.5
for k in range(N):
    col, row = k % 4, k // 4
    x, y = round(x0 + col * dx, 2), round(y0 + row * dy, 2)
    ref = "D%d" % (k + 1)
    symbol("facade:SK6812SIDE-A", x, y, ref, "SK6812SIDE-A", "facade:SK6812-SIDE-A", (1, 2, 3, 4),
           "LED %d de la chaine, a %.2f deg (sens trigo vu du pilote) ; LED %d du firmware (sens horaire, i = 15 - k)" % (k, (281.25 + 22.5 * k) % 360, 15 - k))
    label("LED_D%d" % k, round(x - 7.62, 2), y, 180, "right")
    label("VCC", x, round(y - 7.62, 2), 90, "left")
    label("GND", x, round(y + 7.62, 2), 270, "right")
    if k < N - 1: label("LED_D%d" % (k + 1), round(x + 7.62, 2), y, 0, "left")
    else: A('(no_connect (at %s %s) (uuid "%s"))' % (round(x + 7.62, 2), y, U("nc/D16")))
    cref = "C%d" % (k + 1)
    cx = round(x + 27.94, 2)
    symbol("Device:C", cx, y, cref, "100nF", "Capacitor_SMD:C_0402_1005Metric", (1, 2))
    label("VCC", cx, round(y - 3.81, 2), 90, "left")
    label("GND", cx, round(y + 3.81, 2), 270, "right")
jx, jy = 355.6, 50.8
symbol("Connector_Generic:Conn_01x03", jx, jy, "J1", "Fils vers carte façade (5 V, LED_D0, GND)", "anneau:Fils_Anneau_LED", (1, 2, 3),
       "Pastilles des 3 fils AWG30 vers la carte façade, et trou de passage Ø1,6")
for nom, yy in (("VCC", jy - 2.54), ("LED_D0", jy), ("GND", jy + 2.54)):
    label(nom, round(jx - 5.08, 2), round(yy, 2), 180, "right")
# drapeaux d'alimentation : le 5 V et la masse arrivent par les fils de J1
for n, (nom, yy) in enumerate((("VCC", jy - 2.54), ("GND", jy + 2.54)), 1):
    fx, fy = round(jx - 5.08, 2), round(yy, 2)
    ref = "#FLG0%d" % n
    A('(symbol (lib_id "power:PWR_FLAG") (at %s %s 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid "%s") '
      '(property "Reference" "%s" (at %s %s 0) %s)(property "Value" "PWR_FLAG" (at %s %s 0) %s)'
      '(property "Footprint" "" (at %s %s 0) %s)(property "Datasheet" "~" (at %s %s 0) %s) (pin "1" (uuid "%s")) '
      '(instances (project "carte_led_anneau" (path "/%s" (reference "%s") (unit 1)))))'
      % (fx, fy, U(ref), ref, fx, fy, eff(hide=True), fx, fy, eff(hide=True), fx, fy, eff(hide=True), fx, fy, eff(hide=True), U("pin/" + ref), ROOT_UUID, ref))
A('(sheet_instances (path "/" (page "1")))')
A("(embedded_fonts no)")
A(")")
open(os.path.join(ROOT, "carte_led_anneau.kicad_sch"), "w", encoding="utf-8").write("\n".join(out) + "\n")
# tables de bibliothèques : symboles et empreintes de la carte façade, empreinte propre à l'anneau
open(os.path.join(ROOT, "sym-lib-table"), "w").write(
    '(sym_lib_table\n  (version 7)\n  (lib (name "facade")(type "KiCad")(uri "${KIPRJMOD}/../carte_facade/lib/facade.kicad_sym")(options "")(descr "symboles de la carte façade"))\n)\n')
open(os.path.join(ROOT, "fp-lib-table"), "w").write(
    '(fp_lib_table\n  (version 7)\n  (lib (name "facade")(type "KiCad")(uri "${KIPRJMOD}/../carte_facade/lib/facade.pretty")(options "")(descr "empreintes de la carte façade (SK6812-SIDE-A)"))\n'
    '  (lib (name "anneau")(type "KiCad")(uri "${KIPRJMOD}/lib/anneau.pretty")(options "")(descr "empreinte des pastilles de fils de l\'anneau"))\n)\n')
# empreinte des pastilles de fils : origine = centre du trou ; x local = sens trigonométrique, y local = vers l'extérieur
FP = '''(module Fils_Anneau_LED (layer F.Cu) (tedit 6205A40C)
  (descr "Anneau LED r20 : trou de passage de 1,6 mm pour 3 fils AWG30 et 3 pastilles (5 V, LED_D0, GND) a 1,45 mm vers l'exterieur")
  (attr smd)
  (fp_text reference REF** (at 0 -1.6) (layer F.SilkS) hide (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_text value Fils_Anneau_LED (at 0 3.2) (layer F.Fab) hide (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_circle (center 0 0) (end 0.8 0) (layer F.Fab) (width 0.1))
  (pad "" np_thru_hole circle (at 0 0) (size 1.6 1.6) (drill 1.6) (layers *.Cu *.Mask))
  (pad 1 smd rect (at -0.9 1.45) (size 0.8 0.8) (layers F.Cu F.Paste F.Mask))
  (pad 2 thru_hole circle (at 0.1 1.45) (size 0.8 0.8) (drill 0.4) (layers *.Cu *.Mask))
  (pad 3 thru_hole circle (at 1.1 1.45) (size 0.8 0.8) (drill 0.4) (layers *.Cu *.Mask))
)
'''
open(os.path.join(ROOT, "lib", "anneau.pretty", "Fils_Anneau_LED.kicad_mod"), "w", encoding="utf-8").write(FP)
# projet : réglages de la carte façade, bord du cuivre à 0,25 mm, une seule classe de pistes
pro = json.load(open(os.path.join(FAC, "carte_facade.kicad_pro"), encoding="utf-8"))
pro["meta"]["filename"] = "carte_led_anneau.kicad_pro"
pro["sheets"] = [[ROOT_UUID, "Racine"]]
pro["boards"] = []
ds = pro["board"]["design_settings"]
ds["rules"]["min_copper_edge_clearance"] = 0.25
ds["rules"]["min_hole_clearance"] = 0.2
ds["rules"]["min_via_diameter"] = 0.45
for k in ("lib_footprint_issues", "lib_footprint_mismatch", "silk_over_copper", "silk_overlap", "silk_edge_clearance", "footprint_symbol_mismatch"):
    ds["rule_severities"][k] = "ignore"
cl = pro["net_settings"]["classes"][0]
cl["track_width"] = 0.2; cl["via_diameter"] = 0.6; cl["via_drill"] = 0.3
pro["net_settings"]["classes"] = [cl]
pro["net_settings"]["netclass_patterns"] = []
json.dump(pro, open(os.path.join(ROOT, "carte_led_anneau.kicad_pro"), "w"), indent=2)
print("OK", len(out), "lignes")
