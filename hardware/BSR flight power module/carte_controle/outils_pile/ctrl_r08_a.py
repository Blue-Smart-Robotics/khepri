"""Carte de controle r08 : pile reculee de 16,45 mm vers les connecteurs batterie (meme repere KiCad local ; les reperes
lies a la BSR Drive glissent de -16,45 mm en y : y_carte = X_drive - 46,7989).
- J3B (femelle 1x5 sur J3 de la Drive) retiree : a cet endroit elle tomberait sous L10. Le CAN passe par un cable
  court : femelle 1x5 2,54 sur J3 broches 1-5 de la Drive -> J3C, JST PH 4 voies CMS sur le dessus (GND, CANH, CANL, GND).
- Trous en face des entretoises de la Drive : H2, H7, H8 r07 retires ; HD2 (139,87 ; 124,95), HD4 (121,47 ; 169,45),
  HD7 (163,47 ; 86,45) (trous H2, H4, H7 de la Drive).
- JB1, JB2, J25, H3, H4, H6 inchanges (les coudes du bus DC suivent)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
ALL = list(b.GetFootprints())
for f in [g for g in ALL if g.GetReference() in ("J3B", "H2", "H7", "H8")]:
    print(f.GetReference(), "retire"); b.Remove(f)
def fp(ref, val, lib, name, pos):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(val); f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetPosition(V(*pos)); return f
def pad(f, num, pos, sx, sy, drill=0.0, net=None, npth=False, shape=pcbnew.PAD_SHAPE_RECT):
    p = pcbnew.PAD(f); p.SetNumber(num)
    if npth:
        p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(sx, sx)); p.SetDrillSize(V(drill, drill)); p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
    else:
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(shape); p.SetSize(V(sx, sy)); p.SetLayerSet(pcbnew.PAD.SMDMask())
    p.SetPosition(V(*pos))
    if net: p.SetNet(b.FindNet(net))
    f.Add(p)
for ref, xy in (("HD2", (139.87, 124.95)), ("HD4", (121.47, 169.45)), ("HD7", (163.47, 86.45))):
    f = fp(ref, "MountingHole_3.2mm_M3 (entretoise BSR Drive)", "MountingHole", "MountingHole_3.2mm_M3", xy)
    pad(f, "", xy, 3.2, 3.2, 3.2, npth=True); b.Add(f); print(ref, xy)
# J3C : JST PH 4 voies CMS vertical (B4B-PH-SM4-TB), broches au pas de 2 mm le long de x, patte de fixation de chaque cote
x0, y0 = 126.0, 54.5
f = fp("J3C", "JST PH 4 CMS (cable CAN vers J3 BSR Drive)", "Connector_JST", "JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical", (x0, y0))
m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KICAD9_3DMODEL_DIR}/Connector_JST.3dshapes/JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical.wrl"; f.Add3DModel(m)
for k, net in enumerate(("GND", "CANH", "CANL", "GND")):
    pad(f, str(k + 1), (x0 - 3.0 + 2.0 * k, y0 - 2.75), 1.0, 3.5, net=net)
for s in (-1, 1):
    pad(f, "MP", (x0 + s * 5.35, y0 + 2.9), 1.6, 3.0, net="GND")
b.Add(f); print("J3C", (x0, y0))
def txt(t, xy, size=0.8):
    s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(size, size)); s.SetTextThickness(FM(0.12)); s.SetText(t); s.SetPosition(V(*xy)); b.Add(s)
txt("r08 : pile reculee de 16,45 mm vers les connecteurs batterie. J3B retiree (sous L10) -> CAN par cable J3 Drive -> J3C (PH4). Trous HD2/HD4/HD7 = entretoises Drive.", (144.0, 23.1))
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT A OK")
