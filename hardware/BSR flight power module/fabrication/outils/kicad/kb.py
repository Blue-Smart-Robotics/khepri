# -*- coding: utf-8 -*-
"""Outils pcbnew communs (KiCad 9, a lancer dans le chroot)"""
import pcbnew, math, fnmatch
from pcbnew import FromMM, ToMM, VECTOR2I
LIB = "/usr/share/kicad/footprints/"
P = lambda x, y: VECTOR2I(FromMM(float(x)), FromMM(float(y)))
class K:
    def __init__(s, path):
        s.b = pcbnew.LoadBoard(path); s.cu = [l for l in s.b.GetEnabledLayers().CuStack()]; s.L = {"F": s.cu[0], "1": s.cu[1], "2": s.cu[2] if len(s.cu) > 2 else None, "B": s.cu[-1]}; s.log = []
    def lay(s, l): return s.L[l] if l in s.L else s.b.GetLayerID(l)
    def net(s, n):
        q = s.b.FindNet(n)
        if q is None: s.b.Add(pcbnew.NETINFO_ITEM(s.b, n)); q = s.b.FindNet(n)
        return q
    def code(s, n): return s.net(n).GetNetCode()
    def fp(s, r): return s.b.FindFootprintByReference(r)
    def pad(s, r, n): return [p for p in s.fp(r).Pads() if p.GetNumber() == n]
    def setnet(s, r, m):
        for p in s.fp(r).Pads():
            if p.GetNumber() in m: p.SetNetCode(s.code(m[p.GetNumber()]))
    def tr(s, n, l, w, *pts):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(s.b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(FromMM(w)); t.SetLayer(s.lay(l)); t.SetNetCode(s.code(n)); s.b.Add(t)
    def via(s, n, x, y, d=0.6, h=0.3):
        v = pcbnew.PCB_VIA(s.b); v.SetPosition(P(x, y)); v.SetDrill(FromMM(h)); v.SetWidth(FromMM(d)); v.SetNetCode(s.code(n)); s.b.Add(v)
    def zone(s, n, layers, pts, prio, clr=0.25, minw=0.25, solid=True, name="", gap=0.3, spoke=0.4, island=None):
        for l in layers:
            z = pcbnew.ZONE(s.b); z.SetLayer(s.lay(l)); z.SetNetCode(s.code(n)); z.SetAssignedPriority(prio); z.SetLocalClearance(FromMM(clr)); z.SetMinThickness(FromMM(minw))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid is True else pcbnew.ZONE_CONNECTION_THERMAL if solid is False else pcbnew.ZONE_CONNECTION_THT_THERMAL)
            z.SetThermalReliefGap(FromMM(gap)); z.SetThermalReliefSpokeWidth(FromMM(spoke)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(name)
            z.Outline().NewOutline()
            for x, y in pts: z.Outline().Append(FromMM(x), FromMM(y))
            s.b.Add(z)
    def zu(s, n, layers, polys, prio, **kw):
        """zone = union de rectangles (4 nombres) ou de polygones"""
        from shapely.geometry import Polygon, box
        from shapely.ops import unary_union
        g = unary_union([box(*p) if len(p) == 4 and not isinstance(p[0], (tuple, list)) else Polygon(p) for p in polys])
        for q in ([g] if g.geom_type == "Polygon" else g.geoms): s.zone(n, layers, [(round(x, 4), round(y, 4)) for x, y in list(q.exterior.coords)[:-1]], prio, **kw)
    def keepout(s, layers, pts, name="", tracks=True, vias=True, pour=True, fps=False, pads=False):
        z = pcbnew.ZONE(s.b); z.SetIsRuleArea(True); ls = pcbnew.LSET()
        for l in layers: ls.AddLayer(s.lay(l))
        z.SetLayerSet(ls); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowPads(pads); z.SetDoNotAllowFootprints(fps)
        try: z.SetDoNotAllowZoneFills(pour)
        except AttributeError: z.SetDoNotAllowCopperPour(pour)
        z.SetZoneName(name); z.Outline().NewOutline()
        for x, y in pts: z.Outline().Append(FromMM(x), FromMM(y))
        s.b.Add(z)
    def flip(s, f): f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    def add(s, lib, name, ref, val, x, y, rot, nets, side="F", fields=None, dnp=False, desc=None):
        path = lib if "/" in lib else LIB+lib+".pretty"
        f = pcbnew.FootprintLoad(path, name)
        if f is None: raise SystemExit(f"empreinte absente : {lib}:{name}")
        f.SetFPIDAsString((lib if "/" not in lib else lib.split("/")[-1].replace(".pretty", ""))+":"+name); s.b.Add(f); f.SetReference(ref); f.SetValue(val); f.SetPosition(P(x, y))
        if side == "B": s.flip(f)
        f.SetOrientationDegrees(rot)
        for p in f.Pads():
            if p.GetNumber() in nets: p.SetNetCode(s.code(nets[p.GetNumber()]))
        for k, v in (fields or {}).items(): f.SetField(k, v); f.GetFieldByName(k).SetVisible(False)
        if dnp: f.SetDNP(True)
        f.Value().SetVisible(False); s.log.append(f"+ {ref} {val}"); return f
    def replace(s, ref, lib, name, x=None, y=None, rot=None, side=None, padmap=None):
        """remplace l'empreinte de ref en gardant nets, valeur, chemin de schema"""
        o = s.fp(ref); nets = {str(p.GetNumber()): str(p.GetNetname()) for p in o.Pads() if p.GetNumber()}; val = str(o.GetValue()); path = str(o.GetPath().AsString()); pos = o.GetPosition()
        attr = o.GetAttributes(); sn, sf = str(o.GetSheetname()), str(o.GetSheetfile()); dn = o.IsDNP()
        if padmap: nets = {padmap.get(k, k): v for k, v in nets.items()}
        sd = side or ("B" if o.IsFlipped() else "F"); r = rot if rot is not None else o.GetOrientationDegrees(); X = x if x is not None else ToMM(pos.x); Y = y if y is not None else ToMM(pos.y)
        s.b.Delete(o); f = s.add(lib, name, ref, val, X, Y, r, nets, sd); f.SetPath(pcbnew.KIID_PATH(path)); f.SetSheetname(sn); f.SetSheetfile(sf); f.SetDNP(dn); return f
    def move(s, ref, x, y, rot=None, side=None):
        f = s.fp(ref); f.SetPosition(P(x, y))
        if side and (side == "B") != f.IsFlipped(): s.flip(f)
        if rot is not None: f.SetOrientationDegrees(rot)
    def rip(s, nets, box=None, inside=True):
        """supprime pistes et vias des nets (motifs) ; box : seulement si les deux bouts sont dedans (inside) ou un bout (False)"""
        n = 0
        for t in list(s.b.GetTracks()):
            if not any(fnmatch.fnmatchcase(str(t.GetNetname()), m) for m in nets): continue
            if box:
                I = [box[0] <= ToMM(q.x) <= box[2] and box[1] <= ToMM(q.y) <= box[3] for q in (t.GetStart(), t.GetEnd())]
                if not (all(I) if inside else any(I)): continue
            s.b.Delete(t); n += 1
        return n
    def ripzone(s, pred):
        n = 0
        for z in list(s.b.Zones()):
            if pred(z): s.b.Delete(z); n += 1
        return n
    def save(s, path): s.b.Save(path); print("\n".join(s.log))
