"""Bus DC r09 : UNE seule barrette par polarite (remplace la barrette r05 + la barrette en boucle r08 qui se
recouvraient). Cu 3 mm, rayon interieur de pliage 2, largeur pleine 20,5 mm (bornes de la Drive +- 4,5 mm), identique
pour + et -. Profil (vu de cote, repere de l'assemblage) :
  bornes CMS REDCUBE M4 de la Drive (dessous y 4,4) -> jambe verticale contre l'epaulement du goujon M8 de l'embase
  SurLok du fond (z -222,1 -> -219,1) -> partie haute sous la PMP (dessus y 32,0 : pastille JB3 / JB4 vissee dessus,
  taraudage M4) -> descente entre les deux cartes -> pied qui revient vers l'arriere sur la borne REDCUBE (h 3) de la
  carte de controle (dessous y 20,0).
Percages : 3 trous O4,5 (vis M4 de la Drive) ; au-dessus, dans la partie haute, 3 trous d'acces O4,5 pour la cle
males 2,5 (la vis est presentee par le cote, la partie haute est 21,6 mm au-dessus) ; trou O8,5 du goujon M8 ; trou
O4,5 du pied et, au-dessus, acces O8,2 (passage de la tete O7,6) ; taraudage M4 (O3,3) pour la PMP.
Barrette - : degagement 5,7 x 2,4 mm au coin avant exterieur de la partie basse pour l'entretoise six pans M3 de
HD4 (elle mordait de 1,75 mm dans la barrette r05).
+ visserie r09 : Vis_M3x8_ISO7380 (platines des embases de phase), Vis_M4x8_ISO7380 (platines des embases DC du fond),
Insert_M4_L5_D5_6 (insert a chaud dans le fond plastique, sous la platine DC)."""
import os, json
from swgen import PartGen
from geo import loop, circ
from bus_dc_r07 import plie
OUT = "/mnt/user-data/outputs/macros_busdc_r09"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
XI = CX["XI"]; BD = CX["bus_dc"]; G = BD["goujon_dc"]; E = BD["barrette"]
zY = lambda Y: -29.55 - Y
xX = lambda X: 161.33 - X
T, R = 3.0, 2.0
Y0 = E["y0"]                                  # 4,4 : dessus des bornes REDCUBE de la Drive = dessous de la barrette
Z_LEG = E["z_plaque0"]                        # -222,1 : face arriere de la jambe (epaulement du goujon M8)
Y_HAUT, Y_PIED = 32.0, 20.0
# (+ : descente avancee de 1 mm par rapport a r08 pour que la tete de la vis du pied ne touche pas le pli ; L16 a 0,3 mm ; pied + limite par le condensateur CP_Elec 10x10,5 de la carte de controle)
# bande X KiCad de la descente / du pied, Y de la face avant de la descente, Y du bout du pied, borne REDCUBE de la carte
# de controle (X, Y), pastille PMP (X, Y), decalage du goujon M8
B = {"Plus":  dict(net="DCBUS", Yd=137.5, Yp=150.5, rc=(158.0, 146.0), pmp=(157.5, 156.0), dxs=-16.5),
     "Moins": dict(net="PGND", Yd=151.0, Yp=166.0, rc=(127.5, 160.0), pmp=(137.0, 160.0), dxs=16.5)}
res = {}
for pol, d in B.items():
    bs = [v for v in BD["bornes"].values() if v["net"] == d["net"]]
    xs = [XI + v["dx"] for v in bs]
    x0, x1 = min(xs) - E["marge_bornes"], max(xs) + E["marge_bornes"]        # 20,5 mm
    z_in = max(v["z"] for v in bs) + E["marge_bornes"]                       # bout avant de la partie basse (-200)
    zd, zp = zY(d["Yd"]), zY(d["Yp"])
    pts = [(Y0, z_in), (Y0, Z_LEG), (Y_HAUT, Z_LEG), (Y_HAUT, zd), (Y_PIED, zd), (Y_PIED, zp)]
    prof = plie(pts, T, R)
    p = PartGen(f"Barrette_DC_{pol}_r09", base=BASE)
    p.sketch("right", loop(prof, "yz"), "Esquisse_Profil_Piece_Unique")
    p.extrude_off("Barrette_piece_unique", x0, x1 - x0)
    bornes = [(XI + v["dx"], v["z"]) for v in bs]
    p.sketch("top", [("C", (x, 0.0, z), 2.25) for x, z in bornes], "Esquisse_Trous_Vis_Drive")
    p.cut_off("Trous_vis_M4_Drive_O4_5", Y0 + 3.5, 4.0)                       # partie basse seulement
    p.sketch("top", [("C", (x, 0.0, z), 2.25) for x, z in bornes], "Esquisse_Acces_Cle_Vis_Drive")
    p.cut_off("Acces_cle_vis_Drive_O4_5", Y_HAUT + 0.5, 4.0)                  # partie haute seulement
    p.sketch("front", [circ(XI + d["dxs"], G["y"], 4.25)], "Esquisse_Trou_Goujon")
    p.cut_z("Trou_goujon_M8", Z_LEG - 1.0, Z_LEG + T + 1.0)
    rx, rz = xX(d["rc"][0]), zY(d["rc"][1]); px, pz = xX(d["pmp"][0]), zY(d["pmp"][1])
    p.sketch("top", [("C", (rx, 0.0, rz), 2.25)], "Esquisse_Trou_Pied"); p.cut_off("Trou_vis_pied_O4_5", Y_PIED + 3.5, 4.0)
    p.sketch("top", [("C", (rx, 0.0, rz), 4.1)], "Esquisse_Acces_Vis_Pied"); p.cut_off("Acces_vis_pied_O8_2", Y_HAUT + 0.5, 4.0)
    p.sketch("top", [("C", (px, 0.0, pz), 1.65)], "Esquisse_Taraudage_PMP"); p.cut_off("Taraudage_M4_PMP", Y_HAUT + 0.5, 4.0)
    if pol == "Moins":                                                       # entretoise six pans de HD4 (x 39,86 ; z -199)
        hx, hz = 39.86, -199.0
        q = [(hx - 3.68, z_in + 0.5), (x1 + 0.5, z_in + 0.5), (x1 + 0.5, hz - 3.25), (hx - 3.68, hz - 3.25)]
        p.sketch("top", loop([(a, b) for a, b in q], "xz"), "Esquisse_Degagement_HD4")
        p.cut_off("Degagement_entretoise_HD4", Y0 + 3.5, 4.0)
    p.write(OUT)
    res[pol] = dict(x=(round(x0, 2), round(x1, 2)), z_in=z_in, zd=zd, zp=zp, borne_ctrl=(round(rx, 2), rz), pmp=(round(px, 2), pz),
                    bornes=bornes, goujon=(XI + d["dxs"], G["y"]))
    print(pol, res[pol])
# ---- visserie
def vis(name, dt, ht, d, L):
    p = PartGen(name, base=BASE)
    p.sketch("front", [circ(0, 0, dt / 2)], "Esquisse_Tete"); p.extrude_z("Tete", 0.0, ht)
    p.sketch("front", [circ(0, 0, d / 2)], "Esquisse_Tige"); p.extrude_z("Tige", -L, 0.0); p.write(OUT)
vis("Vis_M3x8_ISO7380", 5.7, 1.65, 3.0, 8.0)
vis("Vis_M4x8_ISO7380", 7.6, 2.2, 4.0, 8.0)
vis("Vis_M4x6_ISO7380_Pile", 7.6, 2.2, 4.0, 6.0)          # pied des barrettes (borne REDCUBE) et PMP (taraudage de la barrette)
p = PartGen("Insert_M4_L5_D5_6", base=BASE)                                  # insert laiton a chaud, axe z, de z 0 a 5
p.sketch("front", [circ(0, 0, 2.8), circ(0, 0, 2.0)], "Esquisse_Insert"); p.extrude_z("Insert", 0.0, 5.0); p.write(OUT)
json.dump(res, open(OUT + "/barrettes_r09.json", "w"), indent=1)
print(sorted(os.listdir(OUT)))
