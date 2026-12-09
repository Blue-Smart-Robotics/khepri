"""Géométrie commune de la carte anneau LED (r20), partagée par le schéma, le PCB et la vérification.

Repère « vue du pilote » : X à droite, Y en haut, angles en degrés dans le sens trigonométrique (comme l'assemblage SolidWorks).
KiCad : x = CX + X, y = CY - Y (composants sur la face F, qui est la face tournée vers le pilote : la vue de dessus KiCad
est la vue du pilote). Le centre est l'axe du bouton, le même que celui de la carte façade (132,67 ; 100).

Chaque LED k de la chaîne (k = 0 à 15, référence D(k+1)) est à l'angle ALPHA(k) = 281,25 + 22,5 k : la LED 0 est à droite du bas,
la LED k+1 est à 22,5° dans le sens TRIGONOMÉTRIQUE vu du pilote. C'est le sens naturel de l'empreinte SK6812-SIDE-A (DOUT du côté
trigonométrique de la LED) pour des LED tournées vers l'extérieur : la chaîne ne demande ni croisement ni via. Numérotation du
firmware et de la maquette 3D (LED i à 258,75 - 22,5 i, sens horaire) : i = 15 - k.
Repère local d'une LED (s, r) : r = distance à l'axe le long de la LED, s = décalage tangentiel, positif dans le sens
trigonométrique. L'empreinte SK6812-SIDE-A (broches 1 à 4 vers +x local, émission vers +y local) tournée de ALPHA + 90° a son x
local selon +s et son y local (émission) vers l'extérieur."""
import math
CX, CY = 132.67, 100.0
R_IN, R_OUT = 17.4, 21.4
N = 16
STEP = 22.5
def ALPHA(k): return 281.25 + STEP * k
R_ROW = 19.75            # rang des pastilles de la LED (origine de l'empreinte = pastille 1)
S_PAD = {1: -1.76, 2: -0.41, 3: 0.615, 4: 1.84}   # position tangentielle des centres de pastilles (DIN, VDD, DOUT, VSS)
# condensateur 100 nF 0402, tangentiel, sous la LED : pastille 1 (5 V) du côté horaire, pastille 2 (masse) du côté trigo
CAP_S, CAP_R = -0.41, 18.6
CAP_PAD_S = (CAP_S - 0.48, CAP_S + 0.48)
# conducteurs
R_VCC = 17.9             # anneau 5 V, face F, intérieur
W_VCC, W_TAP = 0.4, 0.3
R_CHAIN = 20.85          # arcs de chaîne (DOUT k -> DIN k+1), face F, extérieur
W_CHAIN = 0.2
R_D0 = 20.05             # piste LED_D0, face B
W_D0 = 0.25
VIA_D, VIA_H = 0.6, 0.3
GND_VIA_S, GND_VIA_R = 1.0, 18.6   # via de masse de chaque LED (VSS + condensateur)
R_GND = math.hypot(GND_VIA_S, GND_VIA_R)   # anneau de masse, face B, passe par les centres des vias
W_GND = 0.8
# trou et pastilles des fils (angle 67,5°, entre les LED 8 et 9)
ALPHA_H = 67.5
HOLE_R = 18.6
PADS_R = 20.05
S_WIRE = (-0.9, 0.1, 1.1)    # pastilles 5 V, LED_D0, GND par rapport à l'axe du trou (décalées de 0,1 mm vers le côté trigo : plus de jeu côté LED 6)
def P(alpha_deg, s, r):
    """Point KiCad (x, y) du repère local (s, r) d'un rayon d'angle alpha_deg."""
    a = math.radians(alpha_deg)
    X = r * math.cos(a) - s * math.sin(a)
    Y = r * math.sin(a) + s * math.cos(a)
    return (CX + X, CY - Y)
def polar(R, psi_deg):
    a = math.radians(psi_deg)
    return (CX + R * math.cos(a), CY - R * math.sin(a))
def psi_of(pt):
    return math.degrees(math.atan2(-(pt[1] - CY), pt[0] - CX))
def r_on_circle(R, s):
    """r local tel que le point (s, r) soit à la distance R de l'axe."""
    return math.sqrt(R * R - s * s)
