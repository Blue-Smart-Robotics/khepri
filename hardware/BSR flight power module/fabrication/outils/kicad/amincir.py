# -*- coding: utf-8 -*-
"""kpy amincir.py carte.kicad_pcb drc.json sortie.kicad_pcb : reduit la largeur des bouts de piste qui mordent un isolement de quelques centiemes (raccords de largeur du routeur)"""
import pcbnew, sys, json, re
b = pcbnew.LoadBoard(sys.argv[1]); D = json.load(open(sys.argv[2])); T = {str(t.m_Uuid.AsString()): t for t in b.GetTracks()}; n = 0; rest = 0
for v in D["violations"]:
    if v["type"] not in ("clearance", "hole_clearance", "copper_edge_clearance"): continue
    m = re.search(r"([\d.]+) mm; actual ([\d.]+) mm", v["description"]) or re.search(r"([\d.]+) mm; .* ([\d.]+) mm", v["description"])
    if not m: rest += 1; continue
    need = float(m[1])-float(m[2])+0.004; ok = False
    for it in v["items"]:
        t = T.get(it["uuid"])
        if t is not None and t.GetClass() == "PCB_TRACK":
            w = pcbnew.ToMM(t.GetWidth()); nw = w-2*need
            if nw >= 0.127: t.SetWidth(pcbnew.FromMM(round(nw, 3))); n += 1; ok = True; break
    if not ok:                                      # via : ecarte de l'autre objet du manque constate
        V = [T[i["uuid"]] for i in v["items"] if i["uuid"] in T and T[i["uuid"]].GetClass() == "PCB_VIA"]; O = [i for i in v["items"] if not (i["uuid"] in T and T[i["uuid"]].GetClass() == "PCB_VIA")]
        if V and O and need < 0.08:
            p = V[0].GetPosition(); q = pcbnew.VECTOR2I(pcbnew.FromMM(O[0]["pos"]["x"]), pcbnew.FromMM(O[0]["pos"]["y"])); dx, dy = p.x-q.x, p.y-q.y; k = max((dx*dx+dy*dy)**0.5, 1)
            V[0].SetPosition(pcbnew.VECTOR2I(int(p.x+dx/k*pcbnew.FromMM(need*1.3)), int(p.y+dy/k*pcbnew.FromMM(need*1.3)))); n += 1; ok = True  # decale
    if not ok: rest += 1; print("reste :", v["description"][:120], [i["description"][:70] for i in v["items"]])
b.Save(sys.argv[3]); print(n, "bouts amincis ou vias decales,", rest, "restants")
