# -*- coding: utf-8 -*-
"""kpy sync.py netlist.xml entree.kicad_pcb sortie.kicad_pcb : recale valeurs, nets (y compris « unconnected »), chemins de schema et attributs BOM des empreintes sur le schema ; signale les ecarts"""
import pcbnew, sys, xml.etree.ElementTree as ET, re
T = ET.parse(sys.argv[1]).getroot(); b = pcbnew.LoadBoard(sys.argv[2]); esc = lambda s: s
C = {}; N = {}
for c in T.find("components"):
    pr = {p.get("name"): p.get("value") for p in c.findall("property")}; sp = c.find("sheetpath")
    C[c.get("ref")] = dict(val=c.findtext("value") or "", fp=c.findtext("footprint") or "", path=(sp.get("tstamps") if sp is not None else "/")+(c.findtext("tstamps") or "").split()[0], names=sp.get("names") if sp is not None else "", pr=pr)
for n in T.find("nets"):
    for nd in n.findall("node"): N[(nd.get("ref"), nd.get("pin"))] = n.get("name")
def code(n):
    q = b.FindNet(n)
    if q is None: b.Add(pcbnew.NETINFO_ITEM(b, n)); q = b.FindNet(n)
    return q.GetNetCode()
chg = 0; seen = set(); W = []
for f in b.GetFootprints():
    r = str(f.GetReference()); c = C.get(r)
    if not c: 
        if not (f.GetAttributes() & pcbnew.FP_BOARD_ONLY): W.append(f"absent du schema : {r}")
        continue
    seen.add(r)
    if str(f.GetValue()) != c["val"]: W.append(f'{r} valeur {f.GetValue()} -> {c["val"]}'); f.SetValue(c["val"])
    fid = f'{f.GetFPID().GetLibNickname()}:{f.GetFPID().GetLibItemName()}'
    if c["fp"] and fid != c["fp"]: W.append(f'{r} empreinte carte {fid} / schema {c["fp"]}')
    if str(f.GetPath().AsString()) != c["path"]: f.SetPath(pcbnew.KIID_PATH(c["path"])); chg += 1
    f.SetExcludedFromBOM("exclude_from_bom" in c["pr"]); f.SetDNP("dnp" in c["pr"])
    for p in f.Pads():
        k = p.GetNumber()
        if not k: continue
        w = N.get((r, k)); cur = str(p.GetNetname())
        if w and w.startswith(("unconnected-(", "Net-(")): w = w.replace("/", "{slash}")
        if w is None:
            if cur: W.append(f"{r}.{k} : net {cur} sans broche au schema"); p.SetNetCode(0)
        elif cur != w:
            if not (cur == "" or cur.startswith("unconnected-")) : W.append(f"{r}.{k} : {cur} -> {w}")
            p.SetNetCode(code(w)); chg += 1
for r in C:
    if r not in seen and not r.startswith("#"): W.append(f"absent de la carte : {r} {C[r]['fp']}")
b.Save(sys.argv[3]); print(chg, "corrections"); print("\n".join(W))
