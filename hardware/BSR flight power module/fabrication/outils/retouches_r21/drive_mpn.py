# -*- coding: utf-8 -*-
"""Drive r22 : references fabricant de la nomenclature de reference (bsr-drive-v3.7/BOM.csv) reportees dans le PCB de l'instrument,
   avec les changements propres a l'instrument (condensateurs de bus 10 x 10,2 mm : les 12,5 x 13,5 mm d'origine toucheraient la carte de controle)."""
import csv, sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); M = {}
for r in csv.reader(open(sys.argv[2], encoding="utf-8-sig", errors="replace")):
    if len(r) > 6 and r[3]:
        for d in r[3].split(","): M[d.strip()] = (r[6].strip(), r[5].strip(), r[2].strip().replace("\n", " "))
SP = {f"C{i}": ("EEHZC1J560P", "Panasonic", "56uF 63V hybride 10x10.2") for i in range(11, 19)}
SP.update({"J3": ("B5B-EH-A(LF)(SN)", "JST", None), "J29": ("BM04B-GHS-TBT(LF)(SN)(N)", "JST", None), "J2": ("", "", None)})
SP.update({r: ("746600430", "Würth Elektronik", None) for r in ("J11", "J12", "J13", "J16", "J17", "J18", "JDC1", "JDC2", "JDC3", "JDC4", "JDC5", "JDC6")})
SP.update({r: ("GRM188R61E225KA12D", "Murata", None) for r in ("C23", "C32", "C35", "C37", "C43", "C47", "C50", "C52", "C58", "C61", "C65")})   # GRM035 de la nomenclature d'origine = boitier 0201, empreinte 0603
SP["C104"] = ("GRM155R61E105KA12D", "Murata", None)   # MC0603X105K160 = boitier 0603, empreinte 0402
sans = []
for f in b.GetFootprints():
    r = str(f.GetReference()); q = SP.get(r) or (M[r][0], M[r][1], None) if (r in SP or r in M) else None
    if not q or not q[0]:
        if f.Pads() and not r.startswith(("H", "TP", "NT", "FID")): sans.append(r+"="+str(f.GetValue())[:24])
        continue
    for n, v in (("MPN", q[0]), ("Manufacturer", q[1])): f.SetField(n, v); f.GetFieldByName(n).SetVisible(False)
    if q[2]: f.SetValue(q[2])
pcbnew.SaveBoard(sys.argv[1], b); print("sans reference:", sans)
