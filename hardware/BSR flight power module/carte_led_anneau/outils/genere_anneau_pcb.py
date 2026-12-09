"""Construit carte_led_anneau.kicad_pcb avec pcbnew (KiCad 9) : 16 LED SK6812-SIDE-A + 16 condensateurs 0402 sur la face F (face
tournée vers le pilote), anneau 5 V en face F (intérieur), arcs de chaîne en face F (extérieur), anneau de masse et piste LED_D0 en
face B, contour en deux cercles, pastilles de fils et trou de 1,6 mm.
Usage (Python de KiCad 9) : python genere_anneau_pcb.py sortie.kicad_pcb dossier_facade.pretty dossier_anneau.pretty dossier_Capacitor_SMD.pretty"""
import math, os, sys, uuid
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anneau_geo import *
out, FAC_PRETTY, RING_PRETTY, CAP_PRETTY = sys.argv[1:5]
FM, TM = pcbnew.FromMM, pcbnew.ToMM
def V(pt): return pcbnew.VECTOR2I(FM(pt[0]), FM(pt[1]))
NS = uuid.UUID("0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d")
def U(name): return str(uuid.uuid5(NS, name))
ROOT_UUID = U("racine")
b = pcbnew.CreateEmptyBoard()
NET = {}
def net(name):
    if name not in NET:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); NET[name] = n
    return NET[name]
for nm in ["VCC", "GND"] + ["LED_D%d" % k for k in range(N)]: net(nm)
def place(libdir, libname, name, ref, value, pos, angle):
    fp = pcbnew.FootprintLoad(libdir, name)
    fp.SetFPID(pcbnew.LIB_ID(libname, name))
    b.Add(fp)
    fp.SetPosition(V(pos)); fp.SetOrientationDegrees(angle)
    fp.SetReference(ref); fp.SetValue(value)
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.SetPath(pcbnew.KIID_PATH("/" + U(ref)))
    return fp
def track(layer, nm, p0, p1, w):
    t = pcbnew.PCB_TRACK(b); t.SetStart(V(p0)); t.SetEnd(V(p1)); t.SetWidth(FM(w)); t.SetLayer(layer); t.SetNet(net(nm)); b.Add(t)
def arc_piece(layer, nm, R, a0, a1, w, p0=None, p1=None):
    s = p0 or polar(R, a0); e = p1 or polar(R, a1); m = polar(R, (a0 + a1) / 2)
    t = pcbnew.PCB_ARC(b); t.SetStart(V(s)); t.SetMid(V(m)); t.SetEnd(V(e)); t.SetWidth(FM(w)); t.SetLayer(layer); t.SetNet(net(nm)); b.Add(t)
def arc(layer, nm, R, a0, a1, w, p0=None, p1=None):
    """Arc du cercle de rayon R de l'angle a0 à a1 (le signe de a1 - a0 donne le sens), coupé en morceaux d'au plus 60°."""
    n = max(1, int(math.ceil(abs(a1 - a0) / 60.0)))
    for i in range(n):
        u0, u1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        arc_piece(layer, nm, R, u0, u1, w, p0 if i == 0 else None, p1 if i == n - 1 else None)
def via(nm, pt):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(pt)); v.SetWidth(FM(VIA_D)); v.SetDrill(FM(VIA_H)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetNet(net(nm)); b.Add(v)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
# contour : deux cercles (le trou de 1,6 mm est dans l'empreinte J1)
for R in (R_OUT, R_IN):
    c = pcbnew.PCB_SHAPE(b); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetCenter(V((CX, CY))); c.SetEnd(V((CX + R, CY)))
    c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(FM(0.05)); b.Add(c)
# LED, condensateurs, pistes locales
ang_led = {}
for k in range(N):
    a = ALPHA(k); th = a + 90.0
    d = place(FAC_PRETTY, "facade", "SK6812-SIDE-A", "D%d" % (k + 1), "SK6812SIDE-A", P(a, S_PAD[1], R_ROW), th)
    for p in d.Pads():
        n = p.GetNumber()
        if n == "1": p.SetNet(net("LED_D%d" % k))
        elif n == "2": p.SetNet(net("VCC"))
        elif n == "3" and k < N - 1: p.SetNet(net("LED_D%d" % (k + 1)))
        elif n == "3": p.SetNet(net("unconnected-(D16-DOUT-Pad3)"))
        elif n == "4": p.SetNet(net("GND"))
    c = place(CAP_PRETTY, "Capacitor_SMD", "C_0402_1005Metric", "C%d" % (k + 1), "100nF", P(a, CAP_S, CAP_R), th)
    for p in c.Pads():
        p.SetNet(net("VCC" if p.GetNumber() == "1" else "GND"))
    # VDD -> condensateur (pastille 1)
    track(F, "VCC", P(a, -0.68, 19.4), P(a, -0.68, 18.7), 0.2)
    # condensateur (pastille 1) -> anneau 5 V
    track(F, "VCC", P(a, CAP_PAD_S[0], 18.5), P(a, CAP_PAD_S[0], r_on_circle(R_VCC, CAP_PAD_S[0])), W_TAP)
    # condensateur (pastille 2) et VSS -> via de masse
    vp = P(a, GND_VIA_S, GND_VIA_R)
    track(F, "GND", P(a, CAP_PAD_S[1], CAP_R), vp, 0.25)
    track(F, "GND", vp, P(a, 1.5, 19.4), 0.25)
    via("GND", vp)
# chaîne : DOUT k (côté trigo de la LED k) -> arc extérieur trigo -> DIN k+1 (côté horaire de la LED k+1), sans croisement
S_OUT, S_IN = S_PAD[3], S_PAD[1] + 0.21        # départ à la pastille 3, arrivée sur la partie haute de la pastille 1
for k in range(N - 1):
    a0, a1 = ALPHA(k), ALPHA(k + 1)
    q0 = P(a0, S_OUT, r_on_circle(R_CHAIN, S_OUT)); q1 = P(a1, S_IN, r_on_circle(R_CHAIN, S_IN))
    nm = "LED_D%d" % (k + 1)
    track(F, nm, P(a0, S_OUT, 20.2), q0, W_CHAIN)
    u0, u1 = psi_of(q0), psi_of(q1)
    while u1 < u0: u1 += 360.0
    arc(F, nm, R_CHAIN, u0, u1, W_CHAIN, q0, q1)
    track(F, nm, q1, P(a1, S_IN, 20.2), W_CHAIN)
# anneau 5 V (face F) : départ à la pastille 5 V du trou, sens horaire, une prise par LED, fin à la LED 7
S_V = -1.2
qf = P(ALPHA_H, S_V, r_on_circle(R_VCC, S_V))
track(F, "VCC", P(ALPHA_H, S_V, PADS_R - 0.35), qf, 0.3)
angs = [psi_of(qf)]
for k in [6, 5, 4, 3, 2, 1, 0, 15, 14, 13, 12, 11, 10, 9, 8, 7]:
    pk = P(ALPHA(k), CAP_PAD_S[0], r_on_circle(R_VCC, CAP_PAD_S[0]))
    u = psi_of(pk)
    while u > angs[-1]: u -= 360.0
    angs.append(u)
for i in range(len(angs) - 1):
    arc(F, "VCC", R_VCC, angs[i], angs[i + 1], W_VCC,
        qf if i == 0 else None, None)
# anneau de masse (face B) : départ à la pastille GND du trou, sens trigonométrique, passe par les vias de masse des LED 7 à 6
psi_g0 = ALPHA_H + 5.0
angs = [psi_g0]
for k in [7, 8, 9, 10, 11, 12, 13, 14, 15, 0, 1, 2, 3, 4, 5, 6]:
    u = psi_of(P(ALPHA(k), GND_VIA_S, GND_VIA_R))
    while u < angs[-1]: u += 360.0
    angs.append(u)
for i in range(len(angs) - 1):
    arc(B, "GND", R_GND, angs[i], angs[i + 1], W_GND)
pad_gnd = P(ALPHA_H, S_WIRE[2], PADS_R)
track(B, "GND", pad_gnd, polar(R_GND, psi_g0), 0.5)
# LED_D0 : pastille 1 de la LED 0 -> via côté horaire -> piste face B (sens trigonométrique) -> pastille LED_D0 du trou
S_V0 = S_PAD[1] - 1.34
v0 = P(ALPHA(0), S_V0, r_on_circle(R_D0, S_V0))
track(F, "LED_D0", P(ALPHA(0), S_PAD[1] + 0.3, R_ROW), v0, 0.2)
via("LED_D0", v0)
pad_d0 = P(ALPHA_H, S_WIRE[1], PADS_R)
a_start = ALPHA_H
a_end = psi_of(v0)
while a_end > a_start: a_end -= 360.0
arc(B, "LED_D0", R_D0, a_start, a_end, W_D0, pad_d0, v0)
# pastilles de fils et trou (orientation : x local = sens trigo, y local = vers l'extérieur)
j = place(RING_PRETTY, "anneau", "Fils_Anneau_LED", "J1", "Fils vers carte façade (5 V, LED_D0, GND)", P(ALPHA_H, 0.0, HOLE_R), ALPHA_H + 90.0)
for p in j.Pads():
    n = p.GetNumber()
    if n == "1": p.SetNet(net("VCC"))
    elif n == "2": p.SetNet(net("LED_D0"))
    elif n == "3": p.SetNet(net("GND"))
# contrôles géométriques : sens de la chaîne et position des pastilles
bad = 0
fps = {f.GetReference(): f for f in b.GetFootprints()}
def padpos(ref, num):
    for p in fps[ref].Pads():
        if p.GetNumber() == num: return (TM(p.GetPosition().x), TM(p.GetPosition().y))
for k in range(N):
    a = ALPHA(k)
    for n in (1, 2, 3, 4):
        e = padpos("D%d" % (k + 1), str(n)); w = P(a, S_PAD[n], R_ROW)
        if math.hypot(e[0] - w[0], e[1] - w[1]) > 0.01: bad += 1; print("ECART pastille", k, n, e, w)
    # émission vers l'extérieur : le barycentre de la sérigraphie est plus loin de l'axe que le rang de pastilles
    sx = sy = 0; m = 0
    for g in fps["D%d" % (k + 1)].GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS:
            sx += TM(g.GetStart().x); sy += TM(g.GetStart().y); m += 1
    r_silk = math.hypot(sx / m - CX, sy / m - CY)
    if r_silk < R_ROW + 0.3: bad += 1; print("EMISSION vers l'interieur ?", k, r_silk)
    if k < N - 1:
        dout = padpos("D%d" % (k + 1), "3"); din1 = padpos("D%d" % (k + 2), "1")
        da = (psi_of(din1) - psi_of(dout)) % 360.0
        if not (5.0 < da < 25.0): bad += 1; print("SENS DE CHAINE", k, da)
for k in range(N): print("D%d : LED de chaine %d a %.2f deg, LED du firmware i = %d" % (k + 1, k, ALPHA(k) % 360, 15 - k))
print("controles:", "OK" if bad == 0 else "%d ecarts" % bad)
b.SetCopperLayerCount(2)
b.GetDesignSettings().SetBoardThickness(FM(1.0))
tb = b.GetTitleBlock(); tb.SetTitle("Anneau de 16 LED SK6812 autour du rotor (r20)"); tb.SetCompany("Blue Smart Robotics")
pcbnew.SaveBoard(out, b)
print("RESULT OK", out, flush=True)
