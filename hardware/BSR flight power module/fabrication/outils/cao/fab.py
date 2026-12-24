import pcbnew, sys, glob, os
mm = pcbnew.ToMM; L = "/usr/share/kicad/footprints/"
def dump(lib, n):
    f = pcbnew.FootprintLoad(lib if "/" in lib else L+lib+".pretty", n); print("==", n)
    for lay in (pcbnew.F_Fab, pcbnew.F_SilkS, pcbnew.F_CrtYd):
        s = [g for g in f.GraphicalItems() if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == lay]
        if s: bb = [min(mm(q.x) for g in s for q in (g.GetStart(), g.GetEnd())), min(mm(q.y) for g in s for q in (g.GetStart(), g.GetEnd())), max(mm(q.x) for g in s for q in (g.GetStart(), g.GetEnd())), max(mm(q.y) for g in s for q in (g.GetStart(), g.GetEnd()))]; print("  ", pcbnew.LayerName(lay) if hasattr(pcbnew, "LayerName") else lay, [round(v, 2) for v in bb])
        if lay == pcbnew.F_Fab: print("     ", [(g.GetShapeStr(), round(mm(g.GetStart().x), 2), round(mm(g.GetStart().y), 2), round(mm(g.GetEnd().x), 2), round(mm(g.GetEnd().y), 2)) for g in s][:26])
    print("   pads", [(p.GetNumber(), round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2), round(mm(p.GetSizeX()), 2), round(mm(p.GetSizeY()), 2)) for p in f.Pads()])
dump("Connector_JST", "JST_PH_B2B-PH-SM4-TB_1x02-1MP_P2.00mm_Vertical"); dump("Connector_JST", "JST_PH_B6B-PH-SM4-TB_1x06-1MP_P2.00mm_Vertical"); dump("Connector_Molex", "Molex_Micro-Fit_3.0_43045-0600_2x03_P3.00mm_Horizontal"); dump("Connector_JST", "JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical"); dump("Connector_JST", "JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal"); dump("Connector_JST", "JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical"); dump("Connector_Molex", "Molex_PicoBlade_53398-0271_1x02-1MP_P1.25mm_Vertical")
