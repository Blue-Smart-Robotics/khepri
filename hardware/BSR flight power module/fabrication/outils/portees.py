# -*- coding: utf-8 -*-
"""Cuivre non masse sous les tetes de vis, ecrous et entretoises metalliques (le vernis epargne ne suffit pas sous une piece serree)"""
import pcbnew, sys, math, collections
mm = pcbnew.ToMM; R = sys.argv[1].rstrip("/")+"/"; C = pcbnew.FromMM
L = {"carte_controle/khepri_carte_controle.kicad_pcb": [(r, "F", 3.2, "ecrou M3") for r in ("HD2", "HD4", "HD7")]+[(r, "B", 3.2, "entretoise 14") for r in ("HD2", "HD4", "HD7")]+[(r, "F", 3.2, "entretoise 15") for r in ("HM1", "HM2")]+[(r, "B", 2.9, "tete M3") for r in ("HM1", "HM2")]+[(r, "F", 4.5, "rondelle M4") for r in ("JB1", "JB2")],
     "carte_pmp/pmp_khepri.kicad_pcb": [(r, "B", 3.2, "entretoise 15") for r in ("HM1", "HM2")]+[(r, "F", 3.9, "tete M4") for r in ("JB3", "JB4")],
     "bsr_drive_instrument/bsr_drive_instrument.kicad_pcb": [(f"H{i}", "B", 3.2 if i in (2, 4, 7) else 2.9, "entretoise 14" if i in (2, 4, 7) else "tete M3") for i in (2, 3, 4, 5, 6, 7, 8, 9, 10, 12)],
     "carte_facade/carte_facade.kicad_pcb": [(r, "B", 1.65, "tete M1,6") for r in ("H105", "H106", "H107")], "ecran_rond_1.75/ecran_rond_1.75.kicad_pcb": [(r, "B", 1.8, "tete M2") for r in ("H1", "H2", "H3")]}
for p, Q in L.items():
    b = pcbnew.LoadBoard(R+p)
    for r, s, ray, quoi in Q:
        f = b.FindFootprintByReference(r)
        if f is None: print(p, r, "absent"); continue
        c = f.GetPosition(); lay = pcbnew.F_Cu if s == "F" else pcbnew.B_Cu; d = pcbnew.SHAPE_POLY_SET(); pcbnew.TransformCircleToPolygon(d, c, C(ray), C(0.005), pcbnew.ERROR_INSIDE) if hasattr(pcbnew, "TransformCircleToPolygon") else None
        if d.OutlineCount() == 0:
            d.NewOutline(); [d.Append(int(c.x+C(ray)*math.cos(2*math.pi*k/64)), int(c.y+C(ray)*math.sin(2*math.pi*k/64))) for k in range(64)]
        H = collections.Counter(); own = {str(q.GetNetname()) for q in f.Pads()}
        def ajoute(poly, net, nom):
            q = pcbnew.SHAPE_POLY_SET(d); q.BooleanIntersection(poly)
            if q.Area() > 1e9: H[(net, nom)] += q.Area()/1e12
        for t in b.GetTracks():
            if t.GetNetname() in own or t.GetNetname() in ("GND", "PGND", "AGND"): continue
            if t.GetClass() == "PCB_VIA" or t.GetLayer() == lay:
                e = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(e, lay, 0, C(0.005), pcbnew.ERROR_INSIDE); ajoute(e, t.GetNetname(), t.GetClass())
        for g in b.GetFootprints():
            for q in g.Pads():
                if g.GetReference() != r and q.IsOnLayer(lay) and q.GetNetname() not in own and q.GetNetname() not in ("GND", "PGND", "AGND"): e = pcbnew.SHAPE_POLY_SET(); q.TransformShapeToPolygon(e, lay, 0, C(0.005), pcbnew.ERROR_INSIDE); ajoute(e, q.GetNetname(), g.GetReference()+"."+q.GetNumber())
        for z in b.Zones():
            if not z.GetIsRuleArea() and z.IsOnLayer(lay) and z.GetNetname() not in own and z.GetNetname() not in ("GND", "PGND", "AGND"): ajoute(z.GetFilledPolysList(lay), z.GetNetname(), "ZONE")
        print(p.split("/")[0], r, s, quoi, "net", sorted(own), {k: round(v, 2) for k, v in H.items()} or "libre")
