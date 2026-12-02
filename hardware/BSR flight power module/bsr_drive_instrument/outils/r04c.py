"""r04 :
1. zones d'exclusion de composants autour des 10 trous de fixation de la Drive qui tombent sur un bossage du
   dissipateur (H1 n'en a pas : pas de vis, pas de rondelle) : r 4,0 mm cote F (rondelle isolante M3x7x1 + 0,5) et
   r 3,25 mm cote B (tete de vis M3 + 0,5) ; pistes et vias autorises ;
2. languette de 14 mm au bout de la carte (cote oppose au XT60) pour la sortie du bus DC vers des barrettes :
   4 bornes Wurth REDCUBE WP-SMBU 7466005 (M5, D9, h 5, 70 A) cote B, 2 en PGND, 2 en DCBUS ;
   plans internes prolonges (GND -> PGND, Power -> DCBUS sur toute la largeur de la languette), plans exterieurs
   coupes en deux (PGND / DCBUS)."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
X_EDGE, DL = 218.776, 14.0
# ---- 1. bord de carte
for d in b.GetDrawings():
    if isinstance(d, pcbnew.PCB_SHAPE) and d.GetLayer() == pcbnew.Edge_Cuts:
        s, e = d.GetStart(), d.GetEnd(); st = d.GetShape()
        if st == pcbnew.SHAPE_T_SEGMENT:
            if TM(s.x) > X_EDGE - 0.5: d.SetStart(s + V(DL, 0))
            if TM(e.x) > X_EDGE - 0.5: d.SetEnd(e + V(DL, 0))
        elif st == pcbnew.SHAPE_T_RECT:
            if TM(e.x) > TM(s.x): d.SetEnd(e + V(DL, 0))
            else: d.SetStart(s + V(DL, 0))
        elif TM(d.GetCenter().x) > X_EDGE - 3: d.Move(V(DL, 0))
        print("bord", st, [round(v, 2) for v in TM(d.GetStart())], [round(v, 2) for v in TM(d.GetEnd())])
X1 = X_EDGE + DL
# ---- 2. zones de la languette
NEW = []
def zone(net, layer, pts, prio=0, name=""):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net)); z.SetAssignedPriority(prio); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(FM(x), FM(y))
    z.SetLocalClearance(FM(0.5)); z.SetMinThickness(FM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    b.Add(z); NEW.append(z); return z
L_GND, L_PWR = b.GetLayerID("Layer GND"), b.GetLayerID("Layer Power")
xa, xb = 218.0, X1 - 0.5
for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
    zone("PGND", lay, [(xa + 1.0, 80.5), (xb, 80.5), (xb, 105.6), (xa, 105.6), (xa, 102.6), (xa + 1.0, 102.6)], 1, "Languette_PGND")
    zone("DCBUS", lay, [(xa, 106.6), (xb, 106.6), (xb, 129.5), (xa, 129.5)], 1, "Languette_DCBUS")
zone("PGND", L_GND, [(xa, 103.2), (xa, 129.5), (xb, 129.5), (xb, 80.5), (xa + 1.0, 80.5), (xa + 1.0, 103.2)], 2, "Languette_PGND_int")
zone("DCBUS", L_PWR, [(xa, 103.9), (xa, 129.5), (xb, 129.5), (xb, 80.5), (xa + 1.0, 80.5), (xa + 1.0, 103.9)], 2, "Languette_DCBUS_int")
# ---- 3. bornes M5
XT = X_EDGE + 7.0
BORNES = [("JDC1", "PGND", 86.5), ("JDC2", "PGND", 98.5), ("JDC3", "DCBUS", 112.5), ("JDC4", "DCBUS", 124.5)]
for ref, net, y in BORNES:
    n = pcbnew.FOOTPRINT(b); n.SetFPID(pcbnew.LIB_ID("BSR_Instrument", "REDCUBE_WP-SMBU_M5_D9")); n.SetReference(ref); n.SetValue("7466005")
    pos = V(XT, y); n.SetPosition(pos)
    p = pcbnew.PAD(n); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(10.0, 10.0)); p.SetDrillSize(V(5.5, 5.5)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(pos); n.Add(p); p.SetNet(b.FindNet(net))
    b.Add(n); n.Flip(pos, pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False)
    print("borne", ref, net, (XT, y))
# ---- 4. exclusions autour des vis
H = {f.GetReference(): f.GetPosition() for f in b.GetFootprints() if f.GetReference().startswith("H")}
def disque(c, r, n=32): return [(TM(c.x) + r * math.cos(2 * math.pi * k / n), TM(c.y) + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
nk = 0
for h, c in H.items():
    if h == "H1": continue
    for lay, r in ((pcbnew.F_Cu, 4.0), (pcbnew.B_Cu, 3.25)):
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(lay)
        z.SetDoNotAllowFootprints(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); (z.SetDoNotAllowCopperPour(False) if hasattr(z, "SetDoNotAllowCopperPour") else None)
        z.SetZoneName(f"Exclusion_{h}_{'rondelle' if lay == pcbnew.F_Cu else 'tete_vis'}")
        o = z.Outline(); o.NewOutline()
        for x, y in disque(c, r): o.Append(FM(x), FM(y))
        b.Add(z); nk += 1
print("zones d'exclusion", nk)
pcbnew.ZONE_FILLER(b).Fill(NEW)   # seules les zones ajoutees : le remplissage importe d'Altium est garde tel quel
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK")
