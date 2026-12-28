# -*- coding: utf-8 -*-
"""web_projet.py : ecrit les fichiers .part et main.asm du projet 3D"""
import json, os, base64, sys, re
R = os.environ.get("MAQUETTE", "/mnt/user-data/outputs/artifacts/0aec29cf-5df3-451a-b291-a4f8395705ed")+"/project/"; W = "/home/claude/work/web/"
hexa = lambda c: "#%02x%02x%02x" % tuple(int(round(255*min(1, max(0, v)))) for v in c); q = lambda t: t.replace('"', "″")
MAT = {"FR4": '"FR4" (density: 1850 kg/m3)', "Electronics": '"Electronics" (density: 2300 kg/m3)', "PBT": '"PBT" (density: 1350 kg/m3)', "PTFE": '"Copper wire" (density: 3200 kg/m3)', "Silicone": '"Silicone" (density: 1150 kg/m3)', "Nylon PA12": '"PA12"'}
S = json.load(open(W+"stl/liste.json")); U = []
CARTES = {"carte_facade": "Carte de façade", "carte_controle": "Carte de contrôle", "carte_pmp": "Carte de charge USB-C (PMP)", "bsr_drive": "BSR Drive instrument", "ecran_rond": "Carte de l'écran rond", "carte_led_anneau": "Anneau 16 LED"}
DES = {"ventilateur": "Ventilateur 80 × 25 mm, 24 V, 4 fils (GDSTIME 8025)", "dalle_164": "Dalle AMOLED 1,64″ avec sa nappe (MS-DO0164FMST02)", "deutsch_08pa": "Deutsch DTM04-08PA-E005, 8 contacts taille 20, cale WM-8P", "deutsch_08pb": "Deutsch DTM04-08PB-E005, 8 contacts taille 20, cale WM-8P", "deutsch_6p": "Deutsch DTM04-6P-E005, 6 contacts taille 20, cale WM-6P"}
def carte(n): return next((c for c in CARTES if n.startswith(c+"_")), None)
for f in os.listdir(R):
    if f.endswith((".part.txt", ".stl.txt")) or f.endswith(".asm.txt"): os.remove(R+f)
REP = "  frame repere = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"
for m in S:
    b = base64.b64encode(open(W+f"stl/{m['nom']}.stl", "rb").read()).decode(); open(R+m["nom"]+".stl.txt", "w").write(b)
    com = "Tracé réel dans l'instrument." if m.get("cable") and "fiches" not in m["nom"] else "Maillage allégé, pour la vue seulement."
    c = carte(m["nom"]); des = DES.get(m["nom"], "") if not c else (f"{CARTES[c]}, assemblée (fabrication/circuits)" if m["nom"].endswith("_pcb") else "")
    open(R+m["nom"]+".part.txt", "w").write(f'partdown 3\npart "{q(m["titre"])}" {{\n  material {MAT[m["mat"]]}\n  color "{hexa(m["c"])}"\n  bought\n  designation "{des}"\n\n  // {com}\n  corps = import("{m["nom"]}.stl")\n{REP}}}\n'); U.append(m["nom"])
# materiaux des pieces du STEP
N = sorted({re.sub(r"\[\d+\]", "", l.split(" ")[0]).split(".")[1] for l in open(W+"noms.txt")})
PA, CU, LA = '"PA12"', '["Copper Cu-ETP", 8900 kg/m3]', '"360 brass"'
M = [(r"(ecrou_de_coupure|ecrou_du_cache|vis_m2x16_du_cache)", None), (r"lettres", '["White paint", 1300 kg/m3]'), (r"t_le_du", '["Aluminium 5754-H111", 2670 kg/m3]'), (r"dissipateur$", '"6061-T6"'), (r"(barrette|entretoise_de_phase)", CU), (r"(crou_|travers_e)", LA), (r"cosse", '["Tinned copper", 8900 kg/m3]'), (r"f_t_de_cosse", '["Tinned copper, sleeved", 6000 kg/m3]'), (r"(prise_de_phase|prise_du_bus)", '["PBT with copper contact", 2600 kg/m3]'), (r"cloche", '["Rigid resin", 1180 kg/m3]'), (r"bande_diff", '"PETG"'), (r"guide_de_lumi", '["PMMA", 1190 kg/m3]'), (r"stator", '["Copper windings", 6000 kg/m3]'), (r"rotor", '"1018 steel"'), (r"dalle", '["Glass", 2500 kg/m3]'),
     (r"cellule", '["LiPo cell", 2000 kg/m3]'), (r"circuit_de", '["FR4", 1850 kg/m3]'), (r"mousse", '["Thermal pad", 2800 kg/m3]'), (r"p_te_therm", '["Thermal putty", 2800 kg/m3]'), (r"haut_parleur", '["Speaker", 3000 kg/m3]'), (r"antenne", '["Polyimide", 1420 kg/m3]'), (r"(t_pneu|rondelle_iso)", '["PA66", 1140 kg/m3]'), (r"joint", '["Nitrile", 1200 kg/m3]'), (r"connecteur_nano", '["PBT", 1350 kg/m3]'), (r"(vis_|entretoise_m3|rondelles_m4)", None), (r"", PA)]
def mat(L):
    o = ['"304 stainless"']
    for n in L:
        for m, v in M:
            if re.match(m, n):
                if v: o.append(f"{n}: {v}")
                break
    return "["+", ".join(o)+"]"
B = [n for n in N if n in ("rotor_du_moteur", "fourche_du_bouton", "bague_tournante")]; assert len(B) == 3; G = ["cache_couvercle"]; assert G[0] in N
A = f'''partdown 3
assembly "Instrument de vol KHEPRI r28" {{
  // Pièces à fabriquer, visserie et achats simples, dans le repère de l'instrument (Y vers le haut, Z vers le pilote).
  use pieces = assembly("khepri.step", without: [{", ".join(B+G)}], material: {mat([n for n in N if n not in B+G])})
  joint j_pieces = fixed(world, pieces.world, same_way: true)

  // Le bouton : rotor, fourche et bague tournent autour de l'arbre creux.
  // Le vrai bouton tourne sans fin ; ses butées sont créées par le moteur. Course de 270° choisie pour la maquette.
  use bouton = assembly("khepri.step", only: [{", ".join(B)}], material: {mat(B)})
  frame axe = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  joint rotation = revolute(axe, bouton.world, same_way: true, limit: -270..0 deg, at: 0 deg)

  // Cache rouge de la coupure : il bascule vers le haut, au-dessus du tableau de bord. Il ne se ferme que levier sur MARCHE.
  use garde = assembly("khepri.step", only: [{G[0]}], material: "PA12")
  frame charniere = place(origin: [29.63 mm, 41.6 mm, 14.9 mm], z: [-1, 0, 0], x: [0, 1, 0])
  joint ouverture = revolute(charniere, garde.charniere, same_way: true, limit: 0..96 deg, at: 0 deg)

  // Faisceaux, tubes et fiches : le tracé réel, une seule pièce par faisceau.
  use cables = assembly("cables.step", material: ["Copper wire", 3200 kg/m3])
  joint j_cables = fixed(world, cables.world, same_way: true)

  // Cartes et composants achetés, en maillages allégés.
'''+"".join(f'  use {c} = assembly("{c}.asm")\n  joint j_{c} = fixed(world, {c}.world, same_way: true)\n' for c in CARTES)+"".join(f'  use {u} = part("{u}.part")\n  joint j_{u} = fixed(world, {u}.repere, same_way: true)\n' for u in U if not carte(u))+"}\n"
for c in CARTES:
    k = [u for u in U if carte(u) == c]
    open(R+c+".asm.txt", "w").write(f'partdown 3\nassembly "{CARTES[c]}" {{\n'+"".join(f'  use {u[len(c)+1:]} = part("{u}.part")\n  joint j_{u[len(c)+1:]} = fixed(world, {u[len(c)+1:]}.repere, same_way: true)\n' for u in k)+"}\n")
open(R+"main.asm.txt", "w").write(A)
json.dump({"views": [{"name": "Éclaté", "explode": 0.6}, {"name": "Coupe", "look": "right", "section": {"axis": "x", "at": 0.47}}, {"name": "Transparent", "ghost": True}]}, open(R+"saved-views.json", "w"), ensure_ascii=False)
print(len(S), "maillages")
