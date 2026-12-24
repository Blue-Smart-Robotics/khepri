# -*- coding: utf-8 -*-
"""Carte de controle r25 : references fabricant fausses corrigees (schema + PCB), D3/D4 passent en vraie empreinte LED 0603.
   usage : ctrl_bom.py sch  fichier.kicad_sch      (python normal)
           ctrl_bom.py pcb  fichier.kicad_pcb      (pcbnew)"""
import sys, re
NOUV = {
 "U1":  {"MPN": "MP2565DQ-LF-Z", "Manufacturer": "Monolithic Power Systems", "LCSC": ""},
 "R7":  {"MPN": "RC0603FR-07470KL", "Manufacturer": "YAGEO", "LCSC": ""},
 "R22": {"MPN": "RC0402FR-073K3L", "Manufacturer": "YAGEO", "LCSC": ""},
 "D1":  {"MPN": "B340B-13-F", "Manufacturer": "Diodes Inc.", "MANUFACTURER": "", "LCSC": ""},
 "D3":  {"Value": "LED verte", "Footprint": "LED_SMD:LED_0603_1608Metric", "MPN": "LTST-C190KGKT", "Manufacturer": "LITEON", "LCSC": ""},
 "D4":  {"Value": "LED verte", "Footprint": "LED_SMD:LED_0603_1608Metric", "MPN": "LTST-C190KGKT", "Manufacturer": "LITEON", "LCSC": ""},
 "C8":  {"Value": "22u 25V", "MPN": "CL31A226KAHNNNE", "Manufacturer": "Samsung Electro-Mechanics", "LCSC": ""},
 "C10": {"Value": "10u 50V", "MPN": "GRM21BR61H106KE43L", "Manufacturer": "Murata", "LCSC": ""},
}
if sys.argv[1] == "sch":
    p = sys.argv[2]; s = open(p, encoding="utf-8").read()
    for r, ch in NOUV.items():
        i = s.find('(property "Reference" "%s"' % r); assert i > 0, r
        a = s.rfind("\n\t(symbol\n", 0, i); e = s.find("\n\t)\n", i); blk = s[a:e]
        for k, v in ch.items():
            n = len(re.findall(r'\(property "%s" "' % re.escape(k), blk)); assert n == 1, (r, k, n)
            blk = re.sub(r'(\(property "%s" ")[^"]*(")' % re.escape(k), lambda m: m.group(1)+v+m.group(2), blk)
        s = s[:a]+blk+s[e:]; print(r, "ok")
    open(p, "w", encoding="utf-8").write(s)
else:
    sys.path.insert(0, "/home/claude/work/lib"); from kb import K; import pcbnew
    k = K(sys.argv[2])
    for r, ch in NOUV.items():
        f = k.fp(r)
        if "Footprint" in ch and str(f.GetFPIDAsString()) != ch["Footprint"]:
            champs = {str(q.GetName()): str(q.GetText()) for q in f.GetFields() if str(q.GetName()) not in ("Reference", "Value", "Footprint")}
            rp = f.Reference(); tp = (rp.GetPosition(), rp.GetTextAngle(), rp.IsVisible(), rp.GetTextSize(), rp.GetTextThickness(), rp.GetLayer())
            lib, n = ch["Footprint"].split(":"); f = k.replace(r, lib, n)
            for a, v in champs.items():
                f.SetField(a, v); f.GetFieldByName(a).SetVisible(False)
            rp = f.Reference(); rp.SetPosition(tp[0]); rp.SetTextAngle(tp[1]); rp.SetVisible(tp[2]); rp.SetTextSize(tp[3]); rp.SetTextThickness(tp[4]); rp.SetLayer(tp[5])
        for a, v in ch.items():
            if a == "Footprint": continue
            if a == "Value": f.SetValue(v)
            else: f.SetField(a, v)
        print(r, f.GetValue(), f.GetFPIDAsString())
    pcbnew.SaveBoard(sys.argv[2], k.b)
