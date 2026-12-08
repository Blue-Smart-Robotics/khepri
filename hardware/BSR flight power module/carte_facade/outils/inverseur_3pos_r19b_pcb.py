"""r19b : nettoyage après la pose du 7211 (pcbnew, KiCad 9).
- Pistes et vias des nets SW_COM, SW_MARCHE, SW_SOL, SW_VOL supprimés : bouts laissés par les anciens SW101 / SW102,
  à router de nouveau vers J107 depuis les bornes du 7211.
- Pistes et vias d'autres nets à moins de 1,3 mm du centre d'une borne du 7211 supprimés (MOT_U, VCC, GND autour de la
  borne 1 en (160,41 ; 126,59)) : à reprendre au routage.
- R207 (îlot GND_USB) remonté de 2 mm, son courtyard chevauchait celui du 7211.
Arguments : carte_facade.kicad_pcb"""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); FM, TM = pcbnew.FromMM, pcbnew.ToMM
FPS = {f.GetReference(): f for f in b.GetFootprints()}
sw, r = FPS["SW101"], FPS["R207"]
pos = r.GetPosition()
pads = [(TM(p.GetPosition().x), TM(p.GetPosition().y)) for p in sw.Pads()]
SWN = {"SW_COM", "SW_MARCHE", "SW_SOL", "SW_VOL"}
def dist_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(ax + t * dx - px, ay + t * dy - py)
sup = {}; a_sup = []
for t in list(b.GetTracks()):
    nn = t.GetNetname()
    a, c = t.GetStart(), t.GetEnd()
    ax, ay, cx, cy = TM(a.x), TM(a.y), TM(c.x), TM(c.y)
    w = t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth()
    proche = min(dist_seg(px, py, ax, ay, cx, cy) for px, py in pads) < 1.3 + TM(w) / 2
    if nn in SWN or proche:
        sup[nn] = sup.get(nn, 0) + 1; a_sup.append(t)
for t in a_sup: b.Remove(t)
print("supprimes", sup)
r.SetPosition(pcbnew.VECTOR2I(pos.x, pos.y - FM(2.0))); print("R207", round(TM(pos.x), 2), round(TM(pos.y) - 2, 2))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
