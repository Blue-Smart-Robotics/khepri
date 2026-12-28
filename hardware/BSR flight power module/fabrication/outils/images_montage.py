# -*- coding: utf-8 -*-
"""images_montage.py <dossier images> [numeros] : vues des etapes de montage (vtk hors ecran)"""
import sys, os, numpy as np; sys.path[:0] = ["/home/claude/work/scene"]
import scene2; from rendu import image; from PIL import Image
OUT = sys.argv[1]; sel = set(sys.argv[2:]); P = [p for p in scene2.parts() if len(p["T"])]; N = lambda p: p["nom"].split("/")[-1]
for p in P: p["b"] = p["T"].reshape(-1, 3).min(0), p["T"].reshape(-1, 3).max(0)
CART = ("carte_facade", "carte_controle", "carte_pmp", "bsr_drive", "ecran_rond", "carte_led_anneau")
def g(*m, src=None, cond=None): return [p for p in P if (src is None or p["src"] == src) and (not m or N(p).startswith(m) or any(k in p["nom"] for k in m if k.startswith("*") and False)) and (cond is None or cond(p))]
def bouge(L, d): return [dict(p, T=p["T"]+np.float32(d)) for p in L]
def gris(L): return [dict(p, c=(.80, .81, .83)) for p in L]
def rendre(k, nom, L, v, haut=(0, 1, 0), taille=None, centre=None, w=2500, h=1700):
    if sel and k not in sel: return
    L = [dict(p, c=(.30, .31, .33)) if p.get("c") and max(p["c"]) < .2 and not p.get("cable") else p for p in L]; f = f"{OUT}/_t.png"; image(L, f, v, haut, w, h, centre, taille); im = Image.open(f).convert("RGB"); a = np.asarray(im); m = (a < 250).any(2); y, x = np.where(m); q = 18; im = im.crop((max(0, x.min()-q), max(0, y.min()-q), min(w, x.max()+q), min(h, y.max()+q))); im.thumbnail((1500, 1500)); im.save(f"{OUT}/{nom}.jpg", quality=86); os.remove(f); print(nom, im.size, os.path.getsize(f"{OUT}/{nom}.jpg")//1024, "ko", flush=True)
Fa = g(src="carte_facade"); Co = g(src="carte_controle")+g(src="controle"); Pm = g(src="carte_pmp"); Dr = g(src="bsr_drive"); Ro = g(src="ecran_rond"); Le = g(src="carte_led_anneau")
inserts_capot = g("Insert_M2_L3")+g("Insert_M2_5_L4", cond=lambda p: p["b"][0][2] > 0); Capot = g("Capot_Facade_Octo")+inserts_capot
Ecran164 = g("MS-DO0164", "Nappe_Dalle_164"); Bouton = g("MountBase", "Stator")
F = lambda *n: [p for p in P if N(p).startswith(tuple("F_"+q for q in n))]
bas = g("Tole_Demi_Octo_Bas"); Embases = g("SLPHIRM"); VisEmb = g("Vis_M3x8_ISO7380"); Diss = g("Dissipateur_Instrument"); VF = g("Vis_F_M2_5x6")
flanc = [p for p in VF if -200 < p["b"][0][2] < -60 and p["b"][1][1] < 0]
Mod = g("Mousse_Thermique", "Pate_Thermique", "Rondelle_Isolante", "Vis_Drive_M3x8", "Entretoise_M3_MF"); Phase = g("Entretoise_Phase", "Barrette_Phase", "Ecrou_M6", "Vis_Phase", "Rondelle_M5")
Vent = g("Ventilateur", "Cadre_Ventilateur")+g("Insert_M2_5_L4", cond=lambda p: -40 < p["b"][0][2] < 0)
Avant = Capot+Ecran164+Bouton+g("Rotor", "Support_Ecran", "Entretoise_Ecran", "Dalle_AMOLED", "RotorSpacer", "Bague_Rot", "Bande_LED", "Plaque_Fond", "Vis_M2x8", "Cache_", "Vis_Cache", "Ecrou_Ca", "Vis_M2x4", "Haut_Parleur", "Antenne", "Guide_Lumiere", "Nappe_Dalle_175")+g("Marquage_Blanc_Capot")+Fa+Ro+Le
Fond = g("Fond_Arriere", "SLPIRB", "Barrette_DC", "Ecrou_M8", "Cosse_M8", "Traversee", "Ecrou_M4_Mince", "Joint_Traversee", "DTM", "Bride_DTM", "Insert_M3", "Vis_M3x10_h", "Vis_M3x10_b")+g("Vis_M4x8", cond=lambda p: p["b"][1][2] < -200)+g("Insert_M4")+g("Insert_M2_5_L4", cond=lambda p: p["b"][1][2] < -200)
Barres = g("Vis_BusDC", "Cosse_M4", "Rondelles_JB")+g("Vis_M4x6_ISO7380_Pile", cond=lambda p: p["b"][1][1] < 30)+F("W19", "W20"); VisPMP = g("Vis_M4x6_ISO7380_Pile", cond=lambda p: p["b"][1][1] > 30)
Cell = g("Berceau", "Cellule", "Circuit_PCM", "Vis_M3x6_PMP"); Haut = g("Tole_Demi_Octo_Haut")
iso, isoR = (-.75, .75, 1), (-.7, .8, -1)
# 1 : facade eclatee
rendre("1", "01_facade_eclatee", bouge(g("Plaque_Fond"), (0, 0, -62))+bouge(g("Haut_Parleur"), (0, 0, -84))+bouge(g("Vis_M2x8"), (0, 0, -84))+bouge(Fa, (0, 0, -30))+g("Antenne")+bouge(g("Guide_Lumiere"), (0, 0, 14))+Capot+bouge(Ecran164, (0, 0, 30))+bouge(Le, (0, 0, 20)), (-.9, .45, .75))
rendre("2", "02_bouton_eclate", gris(Fa)+bouge(g("MountBase"), (0, 0, 22))+bouge(g("Stator"), (0, 0, 46))+bouge(g("Rotor"), (0, 0, 62))+bouge(g("Support_Ecran"), (0, 0, 96))+bouge(Ro+g("Nappe_Dalle_175"), (0, 0, 116))+bouge(g("Vis_M2x4"), (0, 0, 130))+bouge(g("Entretoise_Ecran"), (0, 0, 138))+bouge(g("Dalle_AMOLED"), (0, 0, 150)), (-.9, .45, .75))
MODULE = Ro+g("Nappe_Dalle_175", "Support_Ecran", "Vis_M2x4", "Entretoise_Ecran", "Dalle_AMOLED"); CLIP = MODULE+g("Bague_Rot", "RotorSpacer", "Bande_LED"); GARDE = g("Cache_", "Vis_Cache", "Ecrou_Ca"); NUS = [p for p in Avant if not any(p is q for q in CLIP+GARDE)]
rendre("3", "03_facade_de_dos", [p for p in NUS if N(p) not in ("Plaque_Fond_Octo", "Haut_Parleur_K28WP")]+F("W12", "W14", "W17", "W04a", "W01", "W02")+g("NanoFit"), (.45, .45, -1))
rendre("4", "04_base_dissipateur", gris(bas)+Diss+flanc+bouge(Embases, (0, -34, 0))+bouge(VisEmb, (0, -62, 0)), (-.8, -.75, .55))
rendre("5", "05_drive_et_phases", gris(bas+Diss+Embases)+Mod+Dr+Phase+F("W05", "W06", "W10", "W11"), (-.6, 1.0, -.35))
rendre("6", "06_controle_et_ventilateur", gris(bas+Diss+Embases+Dr+Phase)+Co+Vent+g("Montant_Avant", "Vis_M3x10_Montant", "Guide_Nappe", "Vis_F_M3x8", "Cloche", "Entretoise_M3_FF", "Vis_M3x6_Controle", "Vis_M3x6_ISO7380")+F("W05", "W06", "W08", "W10", "W11", "W18"), (-.55, 1.0, .5))
rendre("7", "07_facade_branchee", gris(bas+Diss+Embases+Dr+Phase)+Co+Vent+g("Montant_Avant", "Guide_Nappe", "Cloche", "Collier")+NUS+F("W01", "W02", "W04a", "W08", "W06")+g("NanoFit"), (-.95, .75, -.35))
rendre("8", "08_ensemble_arriere", Fond+g("Vis_BusDC"), (-.65, .55, 1))
rendre("9", "09_arriere_en_place", gris(bas+Diss+Embases+Dr+Phase+Vent+Avant)+Co+Fond+Barres+g("Cloche", "Raccord_T")+F("T1", "T2", "T3", "W19", "W20", "W09", "W10", "W11"), (-.45, 1.0, -.55))
rendre("10", "10_pmp", gris(bas+Diss+Embases+Dr+Phase+Vent+Avant+Co+Fond)+Pm+VisPMP+F("W04b", "W04a", "W07")+g("NanoFit", "Montant_Avant"), (.6, 1.0, -.3))
rendre("11", "11_cellules", gris(bas+Diss+Embases+Dr+Vent+Avant+Co+Fond+Pm)+Cell+F("W15", "W16"), (.45, 1.0, .5))
rendre("12", "12_ferme", Avant+bas+Haut+Vent+Fond+VF+Embases, (-.8, .5, 1))
rendre("13", "13_ferme_arriere", Avant+bas+Haut+Vent+Fond+VF+Embases, (.75, .5, -1))
rendre("14", "14_cablage_seul", [dict(p, c=(.86, .87, .89)) for p in Fa+Co+Pm+Dr if "PCB" in p["nom"] or "pcb" in p["nom"]]+[p for p in P if p.get("cable")], (-.8, .7, .9))
sys.path.insert(0, "/home/claude/work/cad3"); import cache as ca
def tourne(L, a, c, axe):
    """rotation de a degres autour de y passant par c"""
    t = np.radians(a); R = np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]]); return [dict(p, T=np.float32((p["T"].reshape(-1, 3)-c)@R.T+c).reshape(-1, 3, 3)) for p in L]
Tab = [dict(p, c=(.55, .57, .60)) for p in g("Tableau")]; charn = np.array((0, ca.P0[1]+ca.HY, ca.P0[2]+ca.HZ)); sans = [p for p in Avant if not N(p).startswith("Cache_Couvercle")]
rendre("15", "15_tableau_de_bord", Tab+Avant+g("Visserie", src=None, cond=None) if False else Tab+Avant+g("Vis_M4x8", cond=lambda p: p["b"][1][2] > 5), (-.35, .30, 1))
rendre("17", "17_bouton_par_l_avant", Tab+NUS+g("Vis_M4x8", cond=lambda p: p["b"][1][2] > 5)+bouge(g("Bande_LED"), (0, 0, 22))+bouge(g("Bague_Rot", "RotorSpacer"), (0, 0, 44))+bouge(MODULE, (0, 0, 84)), (-.95, .5, .8))
def bascule(L, a, c):
    """rotation de a degres vers le haut autour de x passant par c"""
    t = np.radians(a); R = np.array([[1, 0, 0], [0, np.cos(t), np.sin(t)], [0, -np.sin(t), np.cos(t)]]); return [dict(p, T=np.float32((p["T"].reshape(-1, 3)-c)@R.T+c).reshape(-1, 3, 3)) for p in L]
rendre("19", "19_cache_ferme", Tab+Avant+g("Vis_M4x8", cond=lambda p: p["b"][1][2] > 5), (-.2, .25, 1), centre=(24, 5, 20), taille=100)
rendre("16", "16_cache_ouvert", Tab+sans+g("Vis_M4x8", cond=lambda p: p["b"][1][2] > 5)+bascule(g("Cache_Couvercle"), 92, charn), (-.45, .1, 1), centre=(27, 36, 22), taille=62)

rendre("18", "18_encoche_microsd", Tab+Avant+g("Vis_M4x8", cond=lambda p: p["b"][1][2] > 5), (-.25, 1.0, .75), haut=(0, 0, 1), centre=(0, 8, 28), taille=48)
