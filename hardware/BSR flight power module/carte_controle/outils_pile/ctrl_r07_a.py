"""Carte de controle r07 (etape a) - carte tournee de 180 deg au-dessus de la BSR Drive (repere KiCad local inchange :
x_local = 38,9714 + Y_drive ; y_local = X_drive - 30,3489).
- J17 (XT60 2+4 femelle) et H5 retires.
- J3B : barrette femelle 1x5 2,54 haute (11 mm), cote B, en face des broches 1-5 de J3 de la BSR Drive : NC, GND, CANH, CANL, GND.
- H2, H7, H8 : nouveaux trous M3 en face des entretoises de la BSR Drive (H3, H4, H6 gardes pour les entretoises carte -> PMP).
- JB1 (+36V) et JB2 (GND) : entrees de puissance, trou metallise 4,5 mm, pastille 9 mm, coude du bus DC dessous, vis M4 par-dessus.
- J25 (ventilateur) deplace vers le bord avant, broche 1 en (168,0 ; 33,0)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(FM(x), FM(y))
FLIP = pcbnew.FLIP_DIRECTION_TOP_BOTTOM if hasattr(pcbnew, "FLIP_DIRECTION_TOP_BOTTOM") else False
# ventilateur (avant tout ajout : les nouvelles empreintes cassent les proxys de GetFootprints)
f = [g for g in b.GetFootprints() if hasattr(g, "GetReference") and g.GetReference() == "J25"][0]; old = (TM(f.GetPosition().x), TM(f.GetPosition().y))
f.SetPosition(V(168.0, 33.0)); f.SetOrientationDegrees(0); print("J25", old, "-> (168.0, 33.0)")
for r in ("J17", "H5"):
    f = ([g for g in b.GetFootprints() if g.GetReference() == r] or [None])[0]
    if f: b.Remove(f); print(r, "retire")
def fp(ref, val, lib, name, pos, model=None):
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(val); f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetPosition(V(*pos))
    if model:
        m = pcbnew.FP_3DMODEL(); m.m_Filename = "${KICAD9_3DMODEL_DIR}/" + model; f.Add3DModel(m)
    return f
def pad(f, num, pos, size, drill, pth=True, net=None, shape=None):
    p = pcbnew.PAD(f); p.SetNumber(num)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH if pth else pcbnew.PAD_ATTRIB_NPTH)
    p.SetShape(shape if shape is not None else pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(V(size, size)); p.SetDrillSize(V(drill, drill))
    p.SetLayerSet(pcbnew.PAD.PTHMask() if pth else pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(V(*pos))
    if net: p.SetNet(b.FindNet(net))
    f.Add(p); return p
# trous M3
for ref, xy in (("H2", (139.88, 141.40)), ("H7", (163.48, 102.90)), ("H8", (163.48, 60.40))):
    f = fp(ref, "MountingHole_3.2mm_M3 (entretoise BSR Drive)", "MountingHole", "MountingHole_3.2mm_M3", xy)
    pad(f, "", xy, 3.2, 3.2, pth=False); b.Add(f); print(ref, xy)
# barrette femelle 1x5 cote B
x0, y0 = 120.27, 60.70
f = fp("J3B", "Femelle 1x5 2,54 haute 11 mm (CAN BSR Drive J3)", "Connector_PinSocket_2.54mm", "PinSocket_1x05_P2.54mm_Vertical", (x0, y0),
       "Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x05_P2.54mm_Vertical.wrl")
f.Models()[0].m_Rotation = pcbnew.VECTOR3D(0, 0, 180)   # broches construites vers -y avant retournement (modele 3D : corps standard 8,5 mm, la piece reelle fait 11 mm)
NETS = [None, "GND", "CANH", "CANL", "GND"]
for k in range(5):
    pad(f, str(k + 1), (x0, y0 - 2.54 * k), 1.7, 1.0, net=NETS[k], shape=pcbnew.PAD_SHAPE_RECT if k == 0 else pcbnew.PAD_SHAPE_OVAL)
b.Add(f); f.Flip(f.GetPosition(), FLIP)
# entrees de puissance
for ref, net, xy in (("JB1", "+36V", (158.0, 146.0)), ("JB2", "GND", (115.5, 143.0))):
    f = fp(ref, "Entree bus DC " + net + " (coude cuivre dessous, vis M4)", "KHEPRI", "BusDC_M4_PTH4.5_D9", xy)
    pad(f, "1", xy, 9.0, 4.5, net=net); b.Add(f); print(ref, net, xy)
# ventilateur
def txt(t, xy, size=0.8):
    s = pcbnew.PCB_TEXT(b); s.SetLayer(pcbnew.Cmts_User); s.SetTextSize(V(size, size)); s.SetTextThickness(FM(0.12))
    s.SetText(t); s.SetPosition(V(*xy)); b.Add(s)
txt("r07 : carte tournee de 180 deg sur la BSR Drive. XT60 J17 et H5 retires. CAN par J3B (1x5 femelle haute, cote B).", (144.0, 25.5))
txt("Puissance : JB1 +36V / JB2 GND (coudes du bus DC sous la carte, vis M4 par-dessus). Trous H2/H7/H8 = entretoises BSR Drive.", (144.0, 24.3))
txt("J25 ventilateur deplace ici depuis (107,75 ; 174,5) - pistes d'origine laissees pour reprise", (150.0, 30.0), 0.6)
txt("ancien J25 (deplace en 168 ; 33)", (111.5, 177.3), 0.6)
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT A OK")
