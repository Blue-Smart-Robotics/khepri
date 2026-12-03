"""PMP r08 (etape b) : trous d'entretoises vers la carte de controle (HP3, HP6 en face de H3 / H6, HPAV a l'avant en
face de HCAV), entrees de puissance JB3 (BAT) / JB4 (GND) posees sur la semelle de l'epine du bus DC (pastille du
dessous contre le cuivre, vis M4 par le dessus taraudee dans la semelle), J8 deplace dans le nouveau contour."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
ALL = list(b.GetFootprints())
j8 = [f for f in ALL if f.GetReference() == "J8"][0]
old = (round(TM(j8.GetPosition().x), 2), round(TM(j8.GetPosition().y), 2)); j8.SetPosition(V(130.0, 145.0)); print("J8", old, "-> (130,0 ; 145,0) face", "B" if j8.IsFlipped() else "F")
def fp(ref, val, lib, name, pos):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(val); f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetPosition(V(*pos)); return f
for ref, xy in (("HP3", (166.5, 157.3)), ("HP6", (148.1, 147.3)), ("HPAV", (134.5, 33.0))):
    f = fp(ref, "MountingHole_3.2mm_M3 (entretoise 15 mm vers la carte de controle)", "MountingHole", "MountingHole_3.2mm_M3", xy)
    p = pcbnew.PAD(f); p.SetNumber(""); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(3.2, 3.2)); p.SetDrillSize(V(3.2, 3.2)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(V(*xy)); f.Add(p); b.Add(f); print(ref, xy)
for ref, net, xy in (("JB3", "BAT", (162.5, 172.0)), ("JB4", "GND", (129.0, 172.0))):
    f = fp(ref, "Entree bus DC " + net + " (semelle de l'epine dessous, vis M4)", "KHEPRI", "BusDC_M4_PTH4.5_D9", xy)
    p = pcbnew.PAD(f); p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(9, 9)); p.SetDrillSize(V(4.5, 4.5)); p.SetLayerSet(pcbnew.PAD.PTHMask()); p.SetPosition(V(*xy)); p.SetNet(b.FindNet(net)); f.Add(p); b.Add(f); print(ref, net, xy)
s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(0.8, 0.8)); s.SetTextThickness(FM(0.12))
s.SetText("r08 : PMP retournee (composants dessous) et decalee de +18 mm en x, contour 123,2 -> 173. J8 deplace (pistes d'origine a refaire). JB3 / JB4 sur la semelle du bus DC.")
s.SetPosition(V(148.0, 25.5)); b.Add(s)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT B OK")
