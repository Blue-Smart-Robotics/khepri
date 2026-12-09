"""r20 : schéma de la carte façade sans les 16 pièces de l'anneau LED.
Retire D110 à D117 et C150 à C157 (avec leurs étiquettes globales et le no_connect de D117) de leds.kicad_sch, retire
le symbole SK6812 devenu inutile, ajoute J108 (3 pastilles de fils vers la carte carte_led_anneau : VCC, LED_D0, GND),
met à jour les titres. U105 (tampon 5 V), C149, U106 (VEML7700) et C158 restent.
Idempotent : sans effet si J108 est déjà dans la feuille. Usage : python anneau_r20_sch.py (depuis le dossier de la carte façade)."""
import os, re, uuid, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDS = os.path.join(ROOT, "leds.kicad_sch")
TOP = os.path.join(ROOT, "carte_facade.kicad_sch")
HAPT = os.path.join(ROOT, "haptique.kicad_sch")
NS = uuid.UUID("5d1c9a3e-7b42-4f0e-9a6d-31c8e2b4a7f1")
def U(n): return str(uuid.uuid5(NS, n))
def extract(text, marker):
    i = text.find(marker); assert i >= 0, marker
    d = 0; j = i
    while True:
        c = text[j]
        if c == "(": d += 1
        elif c == ")":
            d -= 1
            if d == 0: return text[i:j + 1], i, j + 1
        j += 1

txt = open(LEDS, encoding="utf-8").read()
if '"J108"' in txt:
    print("déjà fait"); sys.exit(0)
lines = txt.split("\n")
# 1) groupes : chaque symbole est suivi de ses étiquettes ; on retire ceux de D110-D117 et C150-C157
first = next(i for i, l in enumerate(lines) if l.startswith("(symbol (lib_id"))
head, body = lines[:first], lines[first:]
groups, cur = [], None
for l in body:
    if l.startswith("(symbol (lib_id"):
        cur = [l]; groups.append(cur)
    elif l.startswith("(global_label") or l.startswith("(no_connect"):
        cur.append(l)
    else:                                   # fin de fichier (parenthèse finale, ligne vide...)
        groups.append([l]); cur = None
RM = {"D%d" % k for k in range(110, 118)} | {"C%d" % k for k in range(150, 158)}
kept, removed = [], []
for g in groups:
    m = re.search(r'\(property "Reference" "([A-Z]+\d+)"', g[0])
    if g[0].startswith("(symbol (lib_id") and m and m.group(1) in RM: removed.append(m.group(1))
    else: kept.append(g)
assert sorted(removed) == sorted(RM), sorted(set(RM) - set(removed))
txt = "\n".join(l for g in kept for l in g)
# on rassemble la tête (lib_symbols compris) avec les groupes gardés
txt = "\n".join(head) + "\n" + txt
# 2) symbole SK6812 devenu inutile ; Conn_01x03 ajouté
sk, a, b = extract(txt, '(symbol "facade:SK6812SIDE-A"')
assert txt.count("facade:SK6812SIDE-A") == 1, "SK6812SIDE-A encore utilisé"
txt = txt[:a].rstrip() + txt[b:]
hap = open(HAPT, encoding="utf-8").read()
conn = extract(hap, '(symbol "Connector_Generic:Conn_01x03"')[0]
i = txt.index('(symbol "facade:VEML7700"')
txt = txt[:i] + conn + " " + txt[i:]
# 3) J108 à la place de l'ancienne D110 (même zone de la feuille), étiquettes sur les broches
PATH = re.search(r'\(path "(/[0-9a-f-]+/[0-9a-f-]+)" \(reference "U105"\)', txt).group(1)
jx, jy = 138.43, 44.45
def eff(h=False): return "(effects (font (size 1.27 1.27))%s)" % (" (hide yes)" if h else "")
props = ('(property "Reference" "J108" (at %s %s 0) %s)(property "Value" "Fils anneau LED" (at %s %s 0) %s)'
         '(property "Footprint" "facade:Pastilles_Fils_Anneau_3" (at %s %s 0) %s)(property "Datasheet" "" (at %s %s 0) %s)'
         '(property "Description" "3 pastilles de fils AWG30 vers la carte carte_led_anneau (5 V IHM, LED_D0, masse), sous le trou du capot a 67,5 deg" (at %s %s 0) %s)'
         % (jx, jy, eff(), jx, jy, eff(), jx, jy, eff(True), jx, jy, eff(True), jx, jy, eff(True)))
pins = "".join('(pin "%d" (uuid "%s"))' % (p, U("pin/J108/%d" % p)) for p in (1, 2, 3))
sym = ('(symbol (lib_id "Connector_Generic:Conn_01x03") (at %s %s 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "%s") %s %s '
       '(instances (project "carte_facade" (path "%s" (reference "J108") (unit 1)))))' % (jx, jy, U("J108"), props, pins, PATH))
def label(nom, x, y):
    return ('(global_label "%s" (shape passive) (at %s %s 180) (fields_autoplaced yes) (effects (font (size 1.0 1.0)) (justify right)) (uuid "%s") '
            '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes))))' % (nom, x, y, U("label/J108/" + nom), x, y))
new = [sym, label("VCC", round(jx - 5.08, 2), round(jy - 2.54, 2)), label("LED_D0", round(jx - 5.08, 2), jy),
       label("GND", round(jx - 5.08, 2), round(jy + 2.54, 2))]
# insertion juste avant la dernière parenthèse du fichier
k = txt.rstrip().rfind(")")
txt = txt[:k].rstrip("\n") + "\n" + "\n".join(new) + "\n" + txt[k:]
# 4) titres
txt = txt.replace('(title "Anneau de 8 LED SK6812 et capteur de lumière VEML7700")',
                  '(title "Liaison vers la carte anneau LED (16 LED, r20) et capteur de lumière VEML7700")')
open(LEDS, "w", encoding="utf-8").write(txt)
top = open(TOP, encoding="utf-8").read()
old = "4. Anneau de 8 LED SK6812 et capteur de lumière VEML7700"
assert old in top
open(TOP, "w", encoding="utf-8").write(top.replace(old, "4. Liaison anneau LED (carte dédiée, 16 LED) et capteur de lumière VEML7700"))
print("retirés :", " ".join(sorted(removed)), "; ajouté J108")
