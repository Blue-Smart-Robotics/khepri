# trajectoires (execute par cables.py)
F = lambda n0, L: [(n0+i, n0+i, *q) for i, q in enumerate(L)]
# --- 1. J101 facade -> J20 controle, GH 14 fils 1:1
a, b = conn("facade", "J101", "GHV"), conn("controle", "J20", "GHV")
G14 = F(1, [("+5V_IHM", 26, .95, ROUGE), ("+5V_IHM", 26, .95, ROUGE), ("+5V_IHM", 26, .95, ROUGE), ("GND", 26, .95, NOIRF), ("CTRL_TX1", 28, .8, JAUNE), ("CTRL_RX1", 28, .8, ORANGE), ("CTRL_TX2", 28, .8, VERT), ("CTRL_RX2", 28, .8, BLEU), ("STM_NRST", 28, .8, VIOLET), ("STM_BOOT0", 28, .8, GRIS), ("GND", 28, .8, NOIRF), ("GND", 28, .8, NOIRF), ("USB_D-", 28, .8, BLANCF), ("USB_D+", 28, .8, VERT)])
S = [sec((-0.5, -28.9, -10.6), (-1, .22, 0), (.22, 1, 0), 5, 3, .92), sec((-9.6, -26.9, -10.3), (-1, .05, 0), (0, .2, 1), 5, 3, .90), sec(coin(-1, -1, -1.35, 46.05, -15.5), (0, 0, -1), (-1, 1, 0), 7, 2, .9), sec(coin(-1, -1, -1.35, 46.05, -41.0), (0, 0, -1), (-1, 1, 0), 7, 2, .9),
     sec((-17.0, -14, -49.25), (0, 1, 0), (-1, 0, 0), 7, 2, .9, .87), sec((-17.0, -3, -49.25), (0, 1, 0), (-1, 0, 0), 7, 2, .9, .87), sec((-20.4, 20.3, -57.5), (-.3, .12, -1), (0, 1, 0), 7, 2, .84), sec((-21.7, 20.9, -68), (0, 0, -1), (0, 1, 0), 7, 2, .84), sec((-21.7, 20.9, -95), (0, 0, -1), (0, 1, 0), 7, 2, .84)]
cable("W01_Facade_Controle_GH14", "J101 facade -> J20 controle", G14, a, b, S, pre=arc(lambda k: (-1+.065*k, .25+.06*k, 0), 2.0, .3), post=retour(arc((0, .15, 1), 2.6, .5)))
# --- 2. J107 facade -> J29 controle, GH 6 (inverseurs)
a, b = conn("facade", "J107", "GHV"), conn("controle", "J29", "GHV")
G6 = F(1, [("SW_COM (GND)", 28, .8, NOIRF), ("SW_MARCHE", 28, .8, ROUGE), ("SW_VOL", 28, .8, JAUNE), ("SW_SOL", 28, .8, VERT), ("SW_PROP_MARCHE", 28, .8, BLEU), ("SW_PROP_COUPE", 28, .8, BLANCF)])
S = [sec((2.0, -25.2, -7.0), (-1, 0, .05), (0, 1, 0), 3, 2), sec((-11.5, -26.6, -6.6), (-1, -.05, 0), (0, 1, 0), 3, 2), sec(coin(-1, -1, -6.4, 46.05, -15.5), (0, 0, -1), (-1, 1, 0), 3, 2), sec(coin(-1, -1, -6.4, 46.05, -41.0), (0, 0, -1), (-1, 1, 0), 3, 2),
     sec((-17.0, -14, -47.4), (0, 1, 0), (-1, 0, 0), 3, 2), sec((-17.0, -3, -47.4), (0, 1, 0), (-1, 0, 0), 3, 2), sec((-19.0, 12, -46.4), (0, 1, 0), (-1, 0, 0), 3, 2), sec((-16.2, 27.4, -52.0), (.6, .25, -.8), (0, 1, 0), 3, 2), sec((-4.5, 27.4, -74.0), (.30, 0, -1), (1, 0, 0), 3, 2)]
cable("W02_Facade_Controle_GH6", "J107 facade -> J29 controle", G6, a, b, S, pre=arc((-1, .1, 0), 2.0, .3), post=retour(arc((0, 0, 1), 2.4, .3)))
# --- 3. J102 facade -> J2 ecran rond, par l'arbre du bouton (PH 6 -> GH 6)
a, b = conn("facade", "J102", "PHT", e2=(0, -1, 0)), conn("rond", "J2", "GHH")
G = F(1, [("USB_D-", 30, .7, BLANCF), ("USB_D+", 30, .7, VERT), ("+5V", 28, .7, ROUGE), ("GND", 28, .7, NOIRF), ("S175_TX", 30, .7, JAUNE), ("S175_RX", 30, .7, BLEU)])
c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30)); q45 = 1/Q; az = [-60, -36, -12, 12, 36, 60]
def rose(z, ang, r, ta):          # fils en eventail au bord de l'arbre creux (rayon r), ta = (radial, z)
    return (lambda k, n: v(r*math.cos(math.radians(ang+az[k])), r*math.sin(math.radians(ang+az[k])), z), lambda k: (ta[0]*math.cos(math.radians(ang+az[k])), ta[0]*math.sin(math.radians(ang+az[k])), ta[1]))
AN = [-144, -72, 0, None, 72, 144]
def toron(z, ang): return (lambda k, n: v(0, 0, z) if AN[k] is None else v(.74*math.cos(math.radians(ang+AN[k])), .74*math.sin(math.radians(ang+AN[k])), z), v(0, 0, 1))
AN = [-154, -103, 0, None, 103, 154]            # 8 fils dans l'arbre : 1 au centre, 7 autour (W03 : 6, haut-parleur : 2)
def toron(z, ang, an=AN): return (lambda k, n: v(0, 0, z) if an[k] is None else v(.83*math.cos(math.radians(ang+an[k])), .83*math.sin(math.radians(ang+an[k])), z), v(0, 0, 1))
q45 = -1/Q          # sortie a 225 deg, puis boucle de reserve sous la carte ronde jusqu'a J2
BO = lambda c, t, r=0: sec(c, t, (t[1], -t[0], 0), 3, 2, .8, .8) if not r else sec(c, t, (t[1], -t[0], 0), 6, 1, 1.15)
S = [sec((18.4, 29.3, 7.9), (.02, -.8, -.8), (1, 0, 0), 6, 1, 1.4), sec((19.4, 23.5, 1.5), (-.1, -1, -.12), (1, 0, 0), 6, 1, .85), sec((15.8*c30, 15.8*s30, .85), (-c30, -s30, 0), (s30, -c30, 0), 6, 1, .74), sec((4.4*c30, 4.4*s30, 1.3), (-c30, -s30, .2), (s30, -c30, 0), 6, 1, .72),
     rose(2.95, 30, 1.45, (-.75, .66)), toron(5.5, 30), toron(19.0, 30), sec((1.6*q45, 1.6*q45, 23.0), (q45, q45, .5), (q45, -q45, 0), 6, 1, .72), sec((6.0*q45, 6.0*q45, 23.7), (q45, q45, 0), (q45, -q45, 0), 3, 2, .8),
     BO((-3.6, -10.4, 23.9), (.75, -.66, 0)), BO((4.5, -12.6, 24.1), (1, .1, 0)), BO((11.5, -8.0, 24.3), (.45, .9, 0)), sec((12.4, .5, 24.6), (.05, .95, .3), (1, -.1, 0), 6, 1, 1.1)]
cable("W03_Facade_Ecran_rond", "J102 facade -> J2 ecran rond, broches 1 a 6 (dans l'arbre)", G, a, b, S, lead=(.35, .3))
# --- 4. USB-C : pastilles J106 (facade) -> Nano-Fit -> pastilles J10 (PMP)
p6 = {q[0]: BR["facade"][0](q[1], q[2], 0, "B") for q in J["facade"]["J106"]["pads"]}; p10 = {q[0]: BR["pmp"][0](q[1], q[2], 0, "B") for q in J["pmp"]["J10"]["pads"] if q[0]}
U4 = [("VBUS_C (48 V, 5 A)", 20, 1.8, ROUGE), ("GND_USB (5 A)", 20, 1.8, NOIRF), ("CC1", 26, 1.0, JAUNE), ("CC2", 26, 1.0, BLEU)]
NX, NY0, NY1, NZ = 51.55, -1.0, 22.0, -47.3; nf = [(-2.5, 1.25), (0, 1.25), (-2.5, -1.25), (0, -1.25)]
a = libre([p6[k] for k in "1234"], (0, 0, -1), "facade.J106"); m1 = libre([(NX+x, NY0, NZ+z) for x, z in nf], (0, -1, 0), "NanoFit.bas"); m2 = libre([(NX+x, NY1, NZ+z) for x, z in nf], (0, 1, 0), "NanoFit.haut"); b = libre([p10[k] for k in "1234"], (0, -1, 0), "pmp.J10")
sl = [(-1.95, 0), (0.0, 0), (1.55, .55), (1.55, -.55)]
S = [sec((41.5, -23.4, -8.2), (.75, -.65, 0), (-.65, -.75, 0), 1, slots=[(1.0, -.9), (1.0, .95), (-1.0, -.9), (-1.0, .5)]), sec((46.6, -27.2, -8.0), (.95, -.25, -.05), (-.25, -.95, 0), 1, slots=[(.95, -.9), (.95, .95), (-.6, -.9), (-.6, .3)]), sec(coin(1, -1, -4.0, 46.0, -13.6), (.12, -.08, -1), (1, 1, 0), 1, slots=sl), sec(coin(1, -1, -4.0, 46.05, -41.0), (0, 0, -1), (1, 1, 0), 1, slots=sl), sec((52.4, -14, -47.0), (0, 1, 0), (1, 0, 0), 1, slots=sl)]
cable("W04a_USB_Facade_NanoFit", "J106 facade -> fiche Nano-Fit", F(1, U4), a, m1, S, lead=(2.4, 2.0))
S = [sec((44.0, 28.4, -48.6), (-1, .25, -.05), (0, 0, 1), 1, slots=[(1.6, 0), (-.3, 0), (.9, -1.5), (-1.2, -1.45)]), sec((37.0, 28.4, -50.1), (-1, .05, 0), (0, 0, 1), 1, slots=[(1.6, 0), (-.3, 0), (.9, -1.5), (-1.2, -1.45)])]
cable("W04b_USB_NanoFit_PMP", "prise Nano-Fit -> J10 PMP", F(1, U4), m2, b, S, lead=(2.0, .8))
# --- 5. J30 controle -> J29 Drive, USB, GH 4 (boucle de mou de 80 mm pour brancher avant de poser la carte)
a, b = conn("controle", "J30", "GHH"), conn("drive", "J29", "GHV")
G = F(1, [("GND", 28, .8, NOIRF), ("USB_D+", 28, .8, VERT), ("USB_D-", 28, .8, BLANCF), ("GND", 28, .8, NOIRF)])
S = [sec((22.5, 13.3, -89), (-.35, 0, -1), (0, 1, 0), 2, 2), sec((19.6, 12.4, -108), (.05, 0, -1), (0, 1, 0), 2, 2), sec((23.6, 11.6, -117), (1, 0, 0), (0, 1, 0), 2, 2), sec((27.6, 11.0, -108), (0, 0, 1), (0, 1, 0), 2, 2), sec((25.8, 11.8, -91), (-.35, .05, 1), (0, 1, 0), 2, 2)]
cable("W05_Controle_Drive_USB", "J30 controle -> J29 BSR Drive", G, a, b, S, pre=arc((0, 0, -1), 2.2, .3), post=retour(arc((.35, 0, -1), 2.2, .3)))
# --- 0. tubes pneumatiques 1,6 x 3,2 mm (silicone) : traversees du fond -> capteurs ; poses en premier, ce sont les moins souples
tube = lambda nom, c: [(1, 1, nom, 0, 3.2, c)]
def port(p, d, ref): return libre([p], d, ref)
TB = dict(R0=2.2, rmin=4.0, fixe=(5.0, 5.0), conv=6)
PS = (.60, .72, .92)
auto("T3c_Statique_T_HSC", "raccord en T -> capteur HSC (embout x 5,8)", tube("Ps", PS), port((7.6, 22.4, -88.4), Z_, "T.avant"), port((5.83, 21.7, -77.75), (0, 0, -1), "HSC.x5,8"), L0=2, L1=2, r=1.65, jeu=.35, R0=2.2, rmin=4.0, fixe=(2, 2), conv=1)
auto("T3b_Statique_T_cloche", "raccord en T -> cloche statique", tube("Ps", PS), port((15.7, 22.4, -96.5), X_, "T.droite"), port((36.65, 20.9, -77.1), (0, 0, -1), "cloche.Ps"), L0=4, L1=4, r=1.65, jeu=.35, **TB)
auto("T3a_Statique_fond_T", "traversee Ps -> raccord en T", tube("Ps", PS), port((23.0, 36.0, -217.8), Z_, "traversee.Ps"), port((7.6, 22.4, -104.6), (0, 0, -1), "T.arriere"), L0=5, L1=5, r=1.65, jeu=.35, **TB)
auto("T2_Energie_totale", "traversee TE -> cloche TE", tube("TE", (.60, .80, .62)), port((13.0, 36.0, -217.8), Z_, "traversee.TE"), port((20.35, 20.9, -77.1), (0, 0, -1), "cloche.TE"), L0=5, L1=7, r=1.65, jeu=.35, **TB)
auto("T1_Pression_totale", "traversee Pt -> capteur HSC (embout x 1,8)", tube("Pt", (.85, .85, .88)), port((3.0, 36.0, -217.8), Z_, "traversee.Pt"), port((1.83, 21.7, -77.75), (0, 0, -1), "HSC.x1,8"), L0=5, L1=4, r=1.65, jeu=.35, **TB)
# --- 6. bus CAN : J3 Drive (JST EH 5, broches 2 a 5) -> J31 controle (PH 4), par devant la carte de controle
N_ = lambda L: [(a, b, *q) for a, b, *q in L]
a, b = conn("drive", "J3", "EH", e2=(1, 0, 0), pins=(1, 2, 3, 4, 5)), conn("controle", "J31", "PHS")
auto("W06_CAN_Drive_Controle", "J3 BSR Drive (JST EH 5) -> J31 controle (PH 4)", N_([(2, 1, "GND", 26, 1.0, NOIRF), (3, 2, "CANH", 26, 1.0, JAUNE), (4, 3, "CANL", 26, 1.0, VERT), (5, 4, "GND", 26, 1.0, NOIRF)]), a, b, via=[(46.5, 11.6, -70), (45.5, 14.0, -55.3), (45.0, 24.0, -60)], b0=(1, 0, 0), b1=(.3, 0, 1), L0=2.6, L1=2.6)
# --- 7. J24 controle -> J8 PMP (I2C, 3,3 V, inhibition de charge), PH 6 / PH 6, fils 1:1
a, b = conn("controle", "J24", "PHS"), conn("pmp", "J8", "PHS")
auto("W07_Controle_PMP_PH6", "J24 controle -> J8 PMP", F(1, [("GND", 26, 1.0, NOIRF), ("+3.3V", 26, 1.0, ROUGE), ("I2C_PMP_SDA", 26, 1.0, BLEU), ("I2C_PMP_SCL", 26, 1.0, JAUNE), ("INT_PWR", 26, 1.0, VERT), ("PMP_CHG_EN", 26, 1.0, BLANCF)]), a, b, via=[(46, 27.6, -100), (42, 25, -150)], b0=(-1, 0, 0), b1=(1, 0, 0), L0=2.6, L1=2.6)
# --- 8. ventilateur 24 V 4 fils -> J25 controle (XH 4)
b = conn("controle", "J25", "XH"); a = libre([(-6.1, 37.4, -38.5), (-7.2, 36.4, -38.5), (-8.3, 35.4, -38.5), (-8.15, 37.35, -38.5)], (0, 0, -1), "ventilateur")
auto("W08_Ventilateur_Controle", "ventilateur 80 x 25, 24 V, 4 fils -> J25 controle (XH 4)", N_([(1, 1, "GND", 26, 1.3, NOIRF), (2, 2, "+24V", 26, 1.3, ROUGE), (3, 3, "FAN_TACH", 26, 1.3, JAUNE), (4, 4, "FAN_PWM", 26, 1.3, BLEU)]), a, b, L0=2.5, L1=2.2, b1=(0, 0, 1), via=[(-10.4, 28.6, -53.5)])
# --- 9. J26 controle (Micro-Fit 2 x 3) -> embase Deutsch DTM 6 : +24 V et CAN des chaussettes
DT = lambda x0, n, ys: [(x0-3.56, y) for y in ys]+[(x0+3.57, y) for y in reversed(ys)]
D6 = DT(17.33, 6, (-12.7, -16.9, -21.1)); D8 = (-11.7, -15.9, -20.0, -24.2)
a = microfit("controle", "J26"); b = libre([(x, y, -234.6) for x, y in D6], Z_, "DTM04-6P")
auto("W09_Controle_DTM6", "J26 controle -> DTM04-6P (chaussettes : 24 V et CAN)", F(1, [("+24V_EXT", 20, 1.8, ROUGE), ("+24V_EXT", 20, 1.8, ROUGE), ("GND", 20, 1.8, NOIRF), ("GND", 20, 1.8, NOIRF), ("CANH", 22, 1.6, JAUNE), ("CANL", 22, 1.6, VERT)]), a, b, L0=4.0, L1=11.0, via=[(-15, 4, -223)], b0=(0, -1, 0), b1=(-1, .5, 0), l1=6.6)
# --- 10, 11. codeurs et thermistances des moteurs : DTM 8 -> J4 (M1, gauche, cle A) et J8 (M0, droit, cle B)
SM = [("GND", 24, 1.45, NOIRF), ("ENC_Z", 24, 1.45, BLANCF), ("ENC_A", 24, 1.45, BLEU), ("ENC_B", 24, 1.45, VERT), ("Thermistance", 24, 1.45, JAUNE), ("+5V", 24, 1.45, ROUGE)]
b = conn("drive", "J8", "PHT", e2=(1, 0, 0)); a = libre([(x, y, -234.6) for x, y in DT(39.33, 8, D8)], Z_, "DTM04-08PB")
auto("W11_Moteur_droit_Drive_M0", "DTM04-08PB (moteur droit, cle B) -> J8 BSR Drive (M0)", F(1, SM), a, b, L0=11.0, L1=3.2, via=[(46.5, 3.5, -207), (49.0, 11.6, -181)], b0=(.6, 1, 0), b1=(1, 0, 0), l0=6.6)
b = conn("drive", "J4", "PHT", e2=(1, 0, 0)); a = libre([(x, y, -234.6) for x, y in DT(-4.67, 8, D8)], Z_, "DTM04-08PA")
auto("W10_Moteur_gauche_Drive_M1", "DTM04-08PA (moteur gauche, cle A) -> J4 BSR Drive (M1)", F(1, SM), a, b, L0=11.0, L1=3.2, via=[(48, -5.5, -215.5), (53.8, 3.5, -205), (54.0, 9, -185), (50.0, 11.6, -164)], b0=(1, .3, 0), b1=(1, 0, 0), l0=6.6)
# --- 12. moteur du bouton : fils du stator, trou H108 de la facade -> J104 (PicoBlade 3), derriere la plaque de fond
b = conn("facade", "J104", "PB"); sl = [(.564, .323), (0, -.65), (-.562, .326)]; b1 = un((.6, -.8, 0)); w1 = v(-.8, -.6, 0); pl = [(1.2, 0), (0, 0), (-1.2, 0)]; H = v(-5.25, 9.09, 0)
S = [sec(H+v(0, 0, -2.2), (0, 0, -1), w1, 1, slots=sl), sec(H+b1*3.4+v(0, 0, -6.3), b1, w1, 1, slots=sl), sec((3.6, -2.7, -6.4), (.62, -.77, 0), w1, 1, slots=sl), sec((8.4, -8.3, -4.7), (.68, -.68, .25), (-.707, -.707, 0), 1, slots=pl)]
cable("W12_Moteur_bouton", "stator du moteur -> J104 facade (par H108)", F(1, [("MOT_W", 26, 1.1, JAUNE), ("MOT_V", 26, 1.1, BLANCF), ("MOT_U", 26, 1.1, ROUGE)]), libre([H+w1*x-b1*y+v(0, 0, 7.6) for x, y in sl], (0, 0, -1), "stator"), b, S, lead=(6, 1.0)); CABLES["W12_Moteur_bouton"].update(fixe=(9.2, .7), rmin=3)
# --- 13. trois fils facade -> anneau de LED
pa = lambda bb, r, s: [BR[bb][0](q[1], q[2], 0, s) for q in sorted(J[bb][r]["pads"], key=lambda q: q[0]) if q[0] in "123"]
cable("W13_Anneau_LED", "J108 facade -> J1 anneau de LED (3 fils soudes)", F(1, [("+5V", 26, 1.0, ROUGE), ("LED_D0", 26, 1.0, JAUNE), ("GND", 26, 1.0, NOIRF)]), libre(pa("facade", "J108", "F"), Z_, "facade.J108"), libre(pa("anneau", "J1", "B"), (0, 0, -1), "anneau.J1"), [], lead=(1.5, 1.5))
SW103_PADS = [("1", 162.3, 71.81), ("2", 162.3, 68.0), ("3", 162.3, 64.19)]
# --- 21. inverseur de coupure deporte : cosses -> trous SW103 ; levier a gauche (MARCHE) = commun + cosse de droite = pastille 1
import garde as gd; SWP = {p[0]: (p[1], p[2]) for p in SW103_PADS}
cable("W21_Inverseur_coupure", "SW103 facade (3 trous) -> cosses du C&K 7101T sous la garde", F(1, [("SW_PROP_MARCHE", 26, 1.0, BLEU), ("SW_COM (GND)", 26, 1.0, NOIRF), ("SW_PROP_COUPE", 26, 1.0, BLANCF)]),
      libre([BR["facade"][0](*SWP[k], 0, "F") for k in ("1", "2", "3")], Z_, "facade.SW103"), libre([(gd.XS+u, gd.YS+w, 2.3) for u, w in ((4.7, -1.2), (0, 0), (-4.7, 1.2))], (0, 0, -1), "7101T"), [], lead=(.6, .3))
# --- 14. haut-parleur (derriere la facade) -> J2 de l'ecran rond, broches 7 et 8 : trou H109, rainure du socle, arbre
b = conn("rond", "J2", "GHH", pins=(7, 8)); b.boites = []
r116 = lambda r, d=0: v(22+r*math.cos(math.radians(116+d)), 2+r*math.sin(math.radians(116+d)), 0); u116 = r116(1)-r116(0)
a = libre([r116(11, -5)+v(0, 0, -6.05), r116(11, 5)+v(0, 0, -6.05)], u116, "haut-parleur")
S = [sec((13.7, 20.2, -4.6), (-.25, .35, .9), (1, .4, 0), 2, 1, .9), sec((13.75, 20.75, -1.6), (0, 0, 1), (1, .4, 0), 2, 1, .9), sec((14.2, 20.3, .9), (.5, -.6, .6), (1, .4, 0), 2, 1, .9), sec((15.8, 15.0, 2.0), (.05, -1, 0), (1, 0, 0), 2, 1, .9), sec((15.0*c30, 15.0*s30, 1.9), (-c30, -s30, 0), (s30, -c30, 0), 2, 1, .9), sec((4.6*c30, 4.6*s30, 2.05), (-c30, -s30, .2), (s30, -c30, 0), 2, 1, .74),
     toron(5.5, 30, [-52, 52]), toron(19.0, 30, [-52, 52]), sec((2.2*q45, 2.2*q45, 23.9), (q45, q45, .1), (q45, -q45, 0), 2, 1, .8), sec((6.0*q45, 6.0*q45, 25.0), (q45, q45, 0), (q45, -q45, 0), 2, 1, .8),
     sec((-3.6, -10.4, 25.3), (.75, -.66, 0), (-.66, -.75, 0), 2, 1, .8), sec((4.5, -12.6, 25.4), (1, .1, 0), (.1, -1, 0), 2, 1, .8), sec((10.4, -7.0, 25.4), (.3, .95, 0), (.95, -.3, 0), 2, 1, .8), sec((7.6, 1.5, 25.5), (-.1, 1, .2), (1, 0, 0), 2, 1, 1.15)]
cable("W14_Haut_parleur", "haut-parleur 8 ohm -> J2 ecran rond, broches 7 et 8", [(1, 7, "SPK_P", 30, .7, ORANGE), (2, 8, "SPK_N", 30, .7, GRIS)], a, b, S, lead=(.5, .3))
# --- 15, 16. cellules de secours : circuits PCM -> J22 (cellule haute) et J21 (cellule basse), PH 2
a = libre([(-6.1, 36.4, -57.2), (-6.1, 36.4, -58.7)], (-1, 0, 0), "cellule 1"); b = conn("controle", "J22", "PHS")
auto("W15_Cellule_haute_J22", "cellule 1 -> J22 controle", N_([(1, 1, "BAT_MID (-)", 24, 1.3, NOIRF), (2, 2, "BAT_TOP (+)", 24, 1.3, ROUGE)]), a, b, L0=4.2, L1=3, b1=(0, 0, 1), conv=4)
a = libre([(40.7, 36.4, -105.2), (40.7, 36.4, -103.7)], (1, 0, 0), "cellule 2"); b = conn("controle", "J21", "PHS")
auto("W16_Cellule_basse_J21", "cellule 2 -> J21 controle", N_([(1, 1, "BAT_N (-)", 24, 1.3, NOIRF), (2, 2, "BAT_MID (+)", 24, 1.3, ROUGE)]), a, b, L0=4.2, L1=3, conv=4)
# --- 17. antenne 2,4 GHz de la facade : W.FL de l'ESP32-S3-MINI-1U -> boucle de mou entre carte et plaque -> trou H109 -> antenne souple sur la nervure du capot
S_ = lambda x, y, z, tx, ty, tz=0: sec((x, y, z), (tx, ty, tz), (0, 0, 1) if abs(tz) < .5 else (0, 1, 0), 1)
cable("W17_Antenne_facade", "W.FL de l'ESP32-S3 facade -> antenne 2,4 GHz (devant la carte, par H109)", [(1, 1, "coax 1,13", 0, 1.13, (.15, .15, .16))], libre([(34.0, 16.95, -3.9)], (-1, 0, 0), "facade.WFL"), libre([(10.19, 23.43, 5.4)], (.917, -.399, 0), "antenne"),
      [S_(29.2, 19.3, -2.85, -1, .55), S_(24.2, 25.0, -2.65, 0, 1), S_(19.8, 30.6, -2.65, -1, 0), S_(10.5, 30.6, -2.65, -1, 0), S_(5.6, 25.8, -2.65, 0, -1), S_(5.6, 19.5, -2.65, 0, -1), S_(10.2, 15.2, -2.65, 1, 0), S_(16.2, 17.6, -2.55, -.25, .95, .15), S_(13.4, 19.9, -.85, -.62, .30, .75)], lead=(1.5, 1.2)); CABLES["W17_Antenne_facade"].update(rmin=2.6)
# --- 18. boucle fermee J27 (arret d'urgence exterieur non utilise)
a = conn("controle", "J27", "PHS"); m = a.P.mean(0)
cable("W18_Boucle_J27", "bouchon J27 : broches 1 et 2 reliees (sans bouton d'arret exterieur)", [(1, 2, "ESTOP_LOOP", 26, 1.0, GRIS)], a, a, [((lambda k, n: m+a.n*5.2), un(a.P[1]-a.P[0]))], lead=(.8, .8))
# --- 19, 20. bus DC -> carte de controle : fils AWG 16 silicone entre cosse M8 (goujon de l'embase SurLok) et cosse M4 (JB1, JB2)
BO = json.load(open("/home/claude/work/cad3/bouts_dc.json"))
for n_, k_, r_, c_, S_ in (("W19_Bus_plus_JB1", "Plus", "JB1", ROUGE, [sec((-10.8, 24.3, -189.2), (-.05, -.2, 1), (1, 0, 0), 1)]), ("W20_Bus_moins_JB2", "Moins", "JB2", NOIRF, [sec((46.1, 24.6, -183.5), (0, .25, 1), (1, 0, 0), 1), sec((39.9, 28.6, -166.9), (-1, 0, 0), (0, 0, 1), 1)])):
    cable(n_, f"embase DC ({'+' if k_ == 'Plus' else '-'}) -> {r_} controle, cosses M8 et M4", [(1, 1, "BUS + (12,5 A maxi)" if k_ == "Plus" else "BUS - (12,5 A maxi)", 16, 3.0, c_)], libre([BO[k_]["p8"]], Z_, f"cosse M8 {k_}"), libre([BO[k_]["p4"]], BO[k_]["d4"], f"cosse M4 {k_}"), S_, lead=(2.5, 1.5)); CABLES[n_].update(rmin=2.4, fixe=(1.5, 1.0))
