"""r19 : SW101 + SW102 remplacés par un seul inverseur à trois positions verrouillées (ARRÊT en bas, SOL au milieu,
VOL en haut) : C&K 7211 K12 AV2 (bipolaire ON-ON-ON, levier verrouillable K12, même série et même canon 1/4-40 que les
7101, même anneau de verrouillage). Proposition d'Antoine, retenue le 8 déc. 2026 (règles de D. Colin, CS-22, AC 20-175).

Contacts (fiche C&K, tableau « connected terminals » du 7211 : haut 2-3 / 5-6, milieu 2-3 / 5-4, bas 2-1 / 5-4 ;
ordre haut / bas à confirmer sur le plan, la convention de la série étant « levier en haut = 2-3 » comme sur les 7101) :
  pôle 1 : 2 SW_COM, 3 SW_MARCHE, 1 en l'air   -> MARCHE au milieu et en haut, ARRÊT en bas ;
  pôle 2 : 5 SW_COM, 6 SW_VOL, 4 SW_SOL        -> VOL en haut, SOL au milieu (et en bas, instrument éteint).
Mêmes nets qu'avant (SW_MARCHE, SW_VOL, SW_SOL) : J107, carte de contrôle et logiciel inchangés.

Ce script (sans KiCad) écrit l'empreinte facade:CK_7211_K12_AV2_Vertical (bornes en deux rangées de 3 au pas de 3,81,
rangées à 5,08 l'une de l'autre, corps 10 x 13 : PROVISOIRE, à caler sur le plan C&K du 7211 avant routage), le symbole
facade:SW_DPDT_ON-ON-ON (2 unités) et modifie commandes.kicad_sch (SW102 devient l'unité B de SW101).
Le PCB est repris par inverseur_3pos_r19_pcb.py (pcbnew)."""
import re, sys, uuid, os
D = sys.argv[1] if len(sys.argv) > 1 else "."
U = lambda: str(uuid.uuid4())
# ---------------- empreinte ----------------
src = open(os.path.join(D, "lib/facade.pretty/CK_7101_K12_AV2_Vertical.kicad_mod")).read()
fp = src.replace('(footprint "CK_7101_K12_AV2_Vertical"', '(footprint "CK_7211_K12_AV2_Vertical"')
fp = fp.replace('"C&K 7101 K12 AV2"', '"C&K 7211 K12 AV2 (ON-ON-ON)"').replace('"C&K 7101 K12"', '"C&K 7211 K12"')
fp = fp.replace("CK_7101_K12_encombrement.step", "CK_7211_K12_encombrement.step")
for a, b in (("-3.6 ", "-5.15 "), (" 3.6 ", " 5.15 "), ("(start 3.6 ", "(start 5.15 "), ("(end 3.6 ", "(end 5.15 "),
             ("-3.75 ", "-5.3 "), ("(start 3.75 ", "(start 5.3 "), ("(end 3.75 ", "(end 5.3 "),
             ("-3.45 ", "-5.0 "), ("(start 3.45 ", "(start 5.0 "), ("(end 3.45 ", "(end 5.0 ")):
    fp = fp.replace(a, b)
i = fp.index('\t(pad "1"'); j = fp.index("\t(embedded_fonts")
def pad(n, x, y, rect=False):
    return (f'\t(pad "{n}" thru_hole {"rect" if rect else "circle"}\n\t\t(at {x} {y})\n\t\t(size 1.8 1.8)\n\t\t(drill 1)\n'
            f'\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers no)\n\t\t(uuid "{U()}")\n\t)\n')
pads = "".join(pad(n, x, y, n == "1") for n, x, y in
               (("1", -2.54, -3.81), ("2", -2.54, 0), ("3", -2.54, 3.81), ("4", 2.54, -3.81), ("5", 2.54, 0), ("6", 2.54, 3.81)))
fp = fp[:i] + pads + fp[j:]
fp = re.sub(r'\(uuid "[0-9a-f-]+"\)', lambda m: f'(uuid "{U()}")', fp)
open(os.path.join(D, "lib/facade.pretty/CK_7211_K12_AV2_Vertical.kicad_mod"), "w").write(fp)
# ---------------- symbole (2 unités, dessin du SW_SPDT de KiCad) ----------------
NOM = "SW_DPDT_ON-ON-ON"
def corps(n):
    return (f'(symbol "{NOM}_0_1" (circle (center -2.032 0) (radius 0.4572) (stroke (width 0) (type default)) (fill (type none))) '
            '(polyline (pts (xy -1.651 0.254) (xy 1.651 2.286)) (stroke (width 0) (type default)) (fill (type none))) '
            '(circle (center 2.032 2.54) (radius 0.4572) (stroke (width 0) (type default)) (fill (type none))) '
            '(circle (center 2.032 -2.54) (radius 0.4572) (stroke (width 0) (type default)) (fill (type none))) '
            '(polyline (pts (xy 0.5 1.27) (xy 0.5 -1.6)) (stroke (width 0) (type dash)) (fill (type none))))')
def unite(u, c, a, b):
    return (f'(symbol "{NOM}_{u}_1" (rectangle (start -3.175 3.81) (end 3.175 -3.81) (stroke (width 0) (type default)) (fill (type background))) '
            f'(pin passive line (at -5.08 0 0) (length 2.54) (name "C{u}" (effects (font (size 1.27 1.27)))) (number "{c}" (effects (font (size 1.27 1.27))))) '
            f'(pin passive line (at 5.08 2.54 180) (length 2.54) (name "A{u}" (effects (font (size 1.27 1.27)))) (number "{a}" (effects (font (size 1.27 1.27))))) '
            f'(pin passive line (at 5.08 -2.54 180) (length 2.54) (name "B{u}" (effects (font (size 1.27 1.27)))) (number "{b}" (effects (font (size 1.27 1.27))))))')
def symbole(prefixe):
    return (f'(symbol "{prefixe}{NOM}" (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes) '
            '(property "Reference" "SW" (at 0 5.08 0) (effects (font (size 1.27 1.27)))) '
            '(property "Value" "SW_DPDT_ON-ON-ON" (at 0 -5.08 0) (effects (font (size 1.27 1.27)))) '
            '(property "Footprint" "facade:CK_7211_K12_AV2_Vertical" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            '(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            '(property "Description" "Inverseur bipolaire a trois positions ON-ON-ON (C&K 7211) : haut 2-3 / 5-6, milieu 2-3 / 5-4, bas 2-1 / 5-4" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            '(property "ki_keywords" "switch dpdt on-on-on 3 positions" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
            + corps(0) + " " + unite(1, 2, 1, 3) + " " + unite(2, 5, 4, 6) + " (embedded_fonts no))")
lib = open(os.path.join(D, "lib/facade.kicad_sym")).read()
if NOM not in lib:
    k = lib.rstrip().rfind(")"); lib = lib[:k] + symbole("") + "\n)\n"; open(os.path.join(D, "lib/facade.kicad_sym"), "w").write(lib)
# ---------------- schéma ----------------
p = os.path.join(D, "commandes.kicad_sch"); s = open(p).read()
if NOM not in s:
    s = s.replace("(lib_symbols ", "(lib_symbols " + symbole("facade:"), 1)
    L = s.split("\n")
    for n, l in enumerate(L):
        if '(property "Reference" "SW101"' in l:
            l = l.replace('(lib_id "Switch:SW_SPDT")', f'(lib_id "facade:{NOM}")')
            l = l.replace('"MARCHE/ARRET  C&K 7101 K12 AV2"', '"ARRET / SOL / VOL  C&K 7211 K12 AV2 "')
            l = l.replace('"facade:CK_7101_K12_AV2_Vertical"', '"facade:CK_7211_K12_AV2_Vertical"')
            l = l.replace("MARCHE / ARRÊT de l'instrument (levier en haut = MARCHE)",
                          "Inverseur à trois positions verrouillées : ARRÊT en bas, SOL au milieu, VOL en haut. Pôle 1 : MARCHE au milieu et en haut")
            L[n] = l
        if '(property "Reference" "SW102"' in l:
            l = l.replace('(lib_id "Switch:SW_SPDT")', f'(lib_id "facade:{NOM}")').replace("(unit 1)", "(unit 2)")
            l = l.replace('(property "Reference" "SW102"', '(property "Reference" "SW101"').replace('(reference "SW102")', '(reference "SW101")')
            l = l.replace('"VOL/SOL  C&K 7101 K12 AV2"', '"ARRET / SOL / VOL  C&K 7211 K12 AV2"')
            l = l.replace('"facade:CK_7101_K12_AV2_Vertical"', '"facade:CK_7211_K12_AV2_Vertical"')
            l = l.replace("VOL / SOL, lu sur les deux contacts", "Pôle 2 : VOL en haut, SOL au milieu (et en bas, instrument éteint), lu sur les deux contacts")
            l = l.replace('(pin "2" ', '(pin "5" ').replace('(pin "1" ', '(pin "4" ').replace('(pin "3" ', '(pin "6" ')
            L[n] = l
    s = "\n".join(L); open(p, "w").write(s)
print("ok", s.count(NOM))
