"""Bus DC r10 : barrette d'une piece par polarite, FENDUE EN DEUX dans sa largeur a partir de la partie haute.
Partie commune (pleine largeur) : bornes REDCUBE M4 de la Drive (dessous y 4,4) -> jambe contre l'epaulement du goujon
M8 de l'embase SurLok (z -222,1 -> -219,1) -> partie haute (dessus y 32,0) jusqu'a la racine de la fente.
Puis deux demi-barrettes cote a cote (fente 0,5 mm, trou de decharge O1,6 au fond) :
 - demi-barrette PMP : reste en haut sous la PMP, pastille JB3 / JB4 vissee dessus (taraudage M4) ;
 - demi-barrette carte de controle : descend en L (descente puis pied vers l'AVANT) sur la borne REDCUBE JB1 / JB2.
Plus de U : au-dessus de la vis du pied il n'y a que la PMP -> montage carte de controle, barrette, vis du pied, puis PMP.
Cu 3 mm, rayon interieur de pliage 2. Percages repris de r09 (vis Drive O4,5 + acces cle O4,5 au-dessus, goujon O8,5,
degagement de l'entretoise HD4 sur la barrette -).
Repere KiCad des cartes : x = 161,33 - X, z = -29,55 - Y."""
import os, json
from swgen import PartGen
from geo import loop, circ
from bus_dc_r07 import plie
OUT = "/mnt/user-data/outputs/macros_busdc_r10"
BASE = "C:\\Users\\amass\\Desktop\\Smart Knob Facade\\V4_Carte_facade\\10_connecteurs\\Colonnes"
os.makedirs(OUT, exist_ok=True)
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
XI = CX["XI"]; BD = CX["bus_dc"]; G = BD["goujon_dc"]; E = BD["barrette"]
zY = lambda Y: -29.55 - Y
xX = lambda X: 161.33 - X
T, R, FENTE = 3.0, 2.0, 0.5
Y0, Z_LEG, Y_HAUT, Y_PIED = E["y0"], E["z_plaque0"], 32.0, 20.0
# x0 / x1 barrette, demi-barrettes (x), Y face avant de la descente, borne carte de controle (X, Y), pastille PMP (X, Y)
B = {"Plus":  dict(net="DCBUS", x=(-7.17, 13.33), P=(-7.17, 2.83), C=(3.33, 13.33), Yd=147.0, rc=(153.0, 141.0), pmp=(163.5, 152.0), dxs=-16.5),
     "Moins": dict(net="PGND", x=(19.83, 41.83), P=(19.83, 28.83), C=(29.33, 41.83), Yd=166.0, rc=(127.5, 160.0), pmp=(137.0, 160.0), dxs=16.5)}
res = {}
for pol, d in B.items():
    bs = [v for v in BD["bornes"].values() if v["net"] == d["net"]]
    x0, x1 = d["x"]
    z_in = max(v["z"] for v in bs) + E["marge_bornes"]
    zd = zY(d["Yd"]); zr = zd - T - R - 1.5
    rx, rz = xX(d["rc"][0]), zY(d["rc"][1]); px, pz = xX(d["pmp"][0]), zY(d["pmp"][1])
    zf, zpe = rz + 4.25, pz + 4.25
    assert d["C"][0] + 4.0 <= rx <= d["C"][1] - 4.0 and d["P"][0] + 3.5 <= px <= d["P"][1] - 3.5, (pol, rx, px)
    assert rz - 3.8 >= zd + 2.0 - 0.01, (pol, "tete de vis du pied sur le pli")
    p = PartGen(f"Barrette_DC_{pol}_r10", base=BASE)
    p.sketch("right", loop(plie([(Y0, z_in), (Y0, Z_LEG), (Y_HAUT, Z_LEG), (Y_HAUT, zr)], T, R), "yz"), "Esquisse_Partie_Commune")
    p.extrude_off("Partie_commune", x0, x1 - x0)
    p.sketch("right", loop(plie([(Y_HAUT, zr - 1.0), (Y_HAUT, zd), (Y_PIED + T, zd), (Y_PIED + T, zf)], T, R), "yz"), "Esquisse_Demi_Barrette_Carte_Controle")
    p.extrude_off("Demi_barrette_carte_controle", d["C"][0], d["C"][1] - d["C"][0])
    p.sketch("right", loop(plie([(Y_HAUT, zr - 1.0), (Y_HAUT, zpe)], T, R), "yz"), "Esquisse_Demi_Barrette_PMP")
    p.extrude_off("Demi_barrette_PMP", d["P"][0], d["P"][1] - d["P"][0])
    xs = (d["P"][1] + d["C"][0]) / 2
    p.sketch("top", [("C", (xs, 0.0, zr), 0.8)], "Esquisse_Decharge_Fente"); p.cut_off("Trou_decharge_fente_O1_6", Y_HAUT + 0.5, 4.0)
    bornes = [(XI + v["dx"], v["z"]) for v in bs]
    p.sketch("top", [("C", (x, 0.0, z), 2.25) for x, z in bornes], "Esquisse_Trous_Vis_Drive"); p.cut_off("Trous_vis_M4_Drive_O4_5", Y0 + 3.5, 4.0)
    p.sketch("top", [("C", (x, 0.0, z), 2.25) for x, z in bornes], "Esquisse_Acces_Cle_Vis_Drive"); p.cut_off("Acces_cle_vis_Drive_O4_5", Y_HAUT + 0.5, 4.0)
    p.sketch("front", [circ(XI + d["dxs"], G["y"], 4.25)], "Esquisse_Trou_Goujon"); p.cut_z("Trou_goujon_M8", Z_LEG - 1.0, Z_LEG + T + 1.0)
    p.sketch("top", [("C", (rx, 0.0, rz), 2.25)], "Esquisse_Trou_Pied"); p.cut_off("Trou_vis_pied_O4_5", Y_PIED + 3.5, 4.0)
    p.sketch("top", [("C", (px, 0.0, pz), 1.65)], "Esquisse_Taraudage_PMP"); p.cut_off("Taraudage_M4_PMP", Y_HAUT + 0.5, 4.0)
    if pol == "Moins":
        hx, hz = 39.86, -199.0
        q = [(hx - 3.68, z_in + 0.5), (x1 + 0.5, z_in + 0.5), (x1 + 0.5, hz - 3.25), (hx - 3.68, hz - 3.25)]
        p.sketch("top", loop(q, "xz"), "Esquisse_Degagement_HD4"); p.cut_off("Degagement_entretoise_HD4", Y0 + 3.5, 4.0)
    p.write(OUT)
    res[pol] = dict(x=d["x"], P=d["P"], C=d["C"], z_in=z_in, z_descente=zd, z_racine=zr, z_bout_pied=zf, z_bout_PMP=zpe,
                    vis_pied=(round(rx, 2), rz), vis_pmp=(round(px, 2), pz), bornes=bornes)
    print(pol, res[pol])
json.dump(res, open(OUT + "/barrettes_r10.json", "w"), indent=1)
print(sorted(os.listdir(OUT)))
