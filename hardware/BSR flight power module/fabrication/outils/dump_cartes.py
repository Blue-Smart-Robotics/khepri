# -*- coding: utf-8 -*-
"""A lancer avec le Python de KiCad 9 (pcbnew). usage : dump_cartes.py <dossier du module> <sortie.json>
   Releve pour chaque carte : composants (repere, valeur, empreinte, position, rotation, face, montage, champs, nets) et cotes de fabrication."""
import pcbnew, sys, json, collections, re, math
mm = pcbnew.ToMM; R = sys.argv[1].rstrip("/")+"/"
P = {"carte_facade": "carte_facade/carte_facade.kicad_pcb", "carte_controle": "carte_controle/khepri_carte_controle.kicad_pcb", "carte_pmp": "carte_pmp/pmp_khepri.kicad_pcb",
     "bsr_drive_instrument": "bsr_drive_instrument/bsr_drive_instrument.kicad_pcb", "ecran_rond_1.75": "ecran_rond_1.75/ecran_rond_1.75.kicad_pcb", "carte_led_anneau": "carte_led_anneau/carte_led_anneau.kicad_pcb"}
O = {}
for n, p in P.items():
    b = pcbnew.LoadBoard(R+p); d = b.GetDesignSettings(); bb = b.GetBoardEdgesBoundingBox(); L = []; H = collections.Counter()
    for f in b.GetFootprints():
        cen = None; pads = list(f.Pads()); a = f.GetPosition()
        for q in pads:
            r = q.GetBoundingBox()
            if q.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_PTH):
                if cen is None: cen = pcbnew.BOX2I(r.GetPosition(), r.GetSize())
                else: cen.Merge(r)
            dx, dy = mm(q.GetDrillSizeX()), mm(q.GetDrillSizeY())
            if dx > 0: H[(round(dx, 2), round(dy, 2), "NPTH" if q.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH")] += 1
        c = cen.GetCenter() if cen else a
        L.append(dict(ref=str(f.GetReference()), val=str(f.GetValue()), fp=str(f.GetFPIDAsString()), x=round(mm(a.x), 4), y=round(mm(a.y), 4), cx=round(mm(c.x), 4), cy=round(mm(c.y), 4), rot=f.GetOrientationDegrees() % 360,
            side="B" if f.IsFlipped() else "F", dnp=f.IsDNP(), nobom=f.IsExcludedFromBOM(), nopos=f.IsExcludedFromPosFiles(), npad=len(pads), th=any(q.GetDrillSizeX() > pcbnew.FromMM(0.45) and q.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for q in pads),
            cms=any(q.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for q in pads), F={str(q.GetName()): str(q.GetText()) for q in f.GetFields() if str(q.GetText()).strip() and str(q.GetName()) not in ("Reference", "Value", "Footprint")},
            nets=sorted({str(q.GetNetname()) for q in pads})))
    V = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]; T = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    cv = collections.Counter((round(mm(t.GetDrillValue()), 2), round(mm(t.GetWidth(pcbnew.F_Cu)), 2)) for t in V)
    O[n] = dict(fichier=p, composants=L, dim=(round(mm(bb.GetWidth()), 1), round(mm(bb.GetHeight()), 1)), epaisseur=round(mm(d.GetBoardThickness()), 2), couches=b.GetCopperLayerCount(), noms=[b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()],
        piste_min=round(min(mm(t.GetWidth()) for t in T), 3), vias=[(k[0], k[1], v) for k, v in sorted(cv.items())], trous=[(*k, v) for k, v in sorted(H.items())])
json.dump(O, open(sys.argv[2], "w"), ensure_ascii=False, indent=0); print({n: len(o["composants"]) for n, o in O.items()})
