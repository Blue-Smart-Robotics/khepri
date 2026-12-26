# -*- coding: utf-8 -*-
"""nomenclature.py cartes.json <dossier circuits> : ecrit pour chaque carte la nomenclature complete, la nomenclature au format JLCPCB et le fichier de placement"""
import json, sys, re, csv, os, collections
from references import *
CJ, OUT = sys.argv[1], sys.argv[2]; D = json.load(open(CJ, encoding="utf-8"))
K = lambda r: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", r)]
FAB = [(r"^(GRM|GCM|GCJ|GRJ|BLM|NCP)", "Murata"), (r"^(C\d{4}X|CGA|MCZ)", "TDK"), (r"^HMK", "Taiyo Yuden"), (r"^C0\d{3}[CX]\d", "KEMET"), (r"^0[468]0[23][Y136]", "Kyocera AVX"), (r"^08051", "Kyocera AVX"), (r"^CL\d\d[AB]", "Samsung"), (r"^PCR1J", "Nichicon"), (r"^(EEH|ERJ)", "Panasonic"), (r"^(CRCW|WSL|SIR|V1FM)", "Vishay"), (r"^(RC0|RT0)", "YAGEO"), (r"^RG1608", "Susumu"), (r"^RC1005F", "Samsung"), (r"^(TPS|TPD|BQ|CSD|LM7)", "Texas Instruments"), (r"^CAT24", "onsemi"), (r"^EMC", "Microchip"), (r"^(7427|8850|7466)", "Würth Elektronik"), (r"^CMLB", "Cyntec"), (r"^PEC05", "Sullins"), (r"^2N7002", "Diodes Inc."), (r"^SK6812", "Opsco")]
fab = lambda m: next((f for r, f in FAB if re.match(r, m)), "")
REM = {"carte_pmp": {"U3": "EEPROM de configuration du TPS26750 : à programmer (outil TI « Application Customization ») avant ou après montage", "J3": "NON MONTÉ : barrette de programmation, trop haute dans l'instrument ; les trous restent accessibles", "Q12": "ajout KHEPRI"},
       "bsr_drive_instrument": {**{f"C{i}": "10 x 10,2 mm OBLIGATOIRE (hauteur ≤ 10,5 mm). Les EEE-FK1K101AQ d'origine (12,5 x 13,5 mm) toucheraient la carte de contrôle. À défaut : EEE-FN1J101P (100 µF 63 V, 10 x 10,2)" for i in range(11, 19)}, "J3": "embase 5 points sur les trous 1 à 5 ; trous 6 à 20 libres", "J2": "NON MONTÉ : toucherait le dissipateur (souder 5 fils ou pointer pour programmer)"},
       "carte_facade": {"SW101": "à souder après essai à blanc dans le capot", "SW103": "pas sur la carte : monté sous la garde, 3 fils W21 dans ces trous"}, "carte_controle": {}, "ecran_rond_1.75": {}, "carte_led_anneau": {}}
SPEC_D = {}   # specification courte des composants de la Drive
def ligne(bd, f):
    """-> (specification, reference, fabricant, lcsc, remarque)"""
    val, fp, F = f["val"], f["fp"].split(":")[-1], f["F"]; m = F.get("MPN", "").strip(); l = F.get("LCSC", "").strip(); mf = F.get("Manufacturer", "").strip(); t = taille(fp); r = f["ref"]
    if bd == "carte_pmp":
        if re.match(r"^[A-Z0-9][A-Z0-9/\-]{5,}$", val) and not re.search(r" ", val): return "", val, fab(val), "", ""
    if bd == "bsr_drive_instrument": return "" if m == val else val.replace("uF", " µF").replace("uOhm", " µΩ"), m, mf or fab(m), "", ""
    if m: return val, m, mf or fab(m), l, ""
    for rx, s, ref, fa, q in V:
        if re.search(rx, val): return s, ref, fa, "", q
    for rx, s, ref, fa, q in E:
        k = re.search(rx, fp)
        if k: g = k.groups() or ("",); return s.format(g[0].lstrip("0")), ref.format(*g), fa, "", q
    if re.match(r"R\d", r):
        q = resistance(val, t)
        if q: return q[0], q[1], q[2], "", ""
    if re.match(r"C\d", r):
        q = condensateur(val, t)
        if q: return q[0], q[1], q[2], "", ""
    if re.match(r"^[A-Z0-9][A-Z0-9/\-]{5,}$", val): return "", val, fab(val), "", ""
    return "??", "", "", "", ""
for bd, o in D.items():
    d = os.path.join(OUT, bd); os.makedirs(d, exist_ok=True); G = collections.OrderedDict(); NM = []; pos = []
    for f in sorted(o["composants"], key=lambda f: K(f["ref"])):
        fp = f["fp"].split(":")[-1]
        if SANS.search(fp) or fp == "" or f["val"] in ("FIDUCIAL", "TESTPOINT") or not f["npad"]: continue
        s, m, fa, l, q = ligne(bd, f); q = REM[bd].get(f["ref"], q)
        if f["dnp"] or f["nobom"]: NM.append((f["ref"], f["val"], fp, q if q.startswith("NON") else "NON MONTÉ")); continue
        if s == "??": print("A COMPLETER", bd, f["ref"], f["val"], fp)
        G.setdefault((f["val"], fp, s, m, fa, l, q, "CMS" if f["val"] == "7466005R" or f["cms"] and not f["th"] else "traversant" if f["th"] and not f["cms"] else "CMS + picots"), []).append((f["ref"], f["side"]))
        x, y = (f["cx"], f["cy"]) if fp.startswith("L_7.1x6.6mm") else (f["x"], f["y"]); pos.append((f["ref"], f["val"], fp, x, -y, round(f["rot"], 2), "top" if f["side"] == "F" else "bottom", f["cms"]))
    with open(f"{d}/{bd}_nomenclature.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h, delimiter=";"); w.writerow(["Quantité", "Repères", "Valeur", "Spécification", "Référence fabricant", "Fabricant", "Code LCSC", "Empreinte", "Montage", "Face", "Remarque"])
        for (v, fp, s, m, fa, l, q, mt), r in G.items(): w.writerow([len(r), " ".join(a for a, _ in r), v, s, m, fa, l, fp, mt, "/".join(sorted({"dessus" if c == "F" else "dessous" for _, c in r})), q])
        w.writerow([]); w.writerow(["0", "NON MONTÉS"])
        for r, v, fp, q in NM: w.writerow([0, r, v, "", "", "", "", fp, "", "", q])
    with open(f"{d}/{bd}_jlcpcb_bom.csv", "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h); w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #", "Manufacturer Part"])
        for (v, fp, s, m, fa, l, q, mt), r in G.items(): w.writerow([(s or v), ",".join(a for a, _ in r), fp, l, m])
    with open(f"{d}/{bd}_jlcpcb_placement.csv", "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation", "Comment", "Package"])
        for r, v, fp, x, y, a, l, c in pos: w.writerow([r, f"{x:.4f}mm", f"{y:.4f}mm", l, f"{a:g}", v, fp])
    n = sum(len(r) for r in G.values()); sr = sum(1 for k in G if not k[3]); print(bd, "lignes", len(G), "composants", n, "non montes", len(NM), "lignes sans reference", sr, [k[0][:22] for k in G if not k[3]])
