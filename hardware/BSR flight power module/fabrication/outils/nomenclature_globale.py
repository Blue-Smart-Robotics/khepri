# -*- coding: utf-8 -*-
"""nomenclature_globale.py <dossier fabrication> : NOMENCLATURE.csv, toutes les pieces hors composants soudes. Les quantites de visserie sont comptees dans la scene 3D."""
import sys, csv, re, json, collections
D = sys.argv[1].rstrip("/")+"/"; sys.path[:0] = ["/home/claude/work/scene"]
import scene2
C = collections.Counter(); 
for p in scene2.parts(cables=False):
    if not p.get("cable") and p["src"] not in ("carte_facade", "carte_controle", "carte_pmp", "bsr_drive", "ecran_rond", "carte_led_anneau") and len(p["T"]): C[p["nom"].split("/")[-1]] += 1
def n(*pre, sauf=()):
    k = sum(v for a, v in C.items() if a.startswith(pre) and not (sauf and a.startswith(tuple(sauf)))); assert k, pre; return k
L = []; A = lambda cat, q, des, ref="", ou="", rem="": L.append([cat, q, des, ref, ou, rem])
# 1. cartes
for c, d in (("carte_facade", "carte de façade"), ("carte_controle", "carte de contrôle"), ("carte_pmp", "carte de charge USB-C (PMP)"), ("bsr_drive_instrument", "carte variateur BSR Drive, version instrument"), ("ecran_rond_1.75", 'carte de l\'écran rond 1,75"'), ("carte_led_anneau", "carte anneau 16 LED")): A("1. Cartes assemblées", 1, d, c, f"circuits/{c}/", "")
# 2. tole, cuivre, usinage
A("2. Tôlerie et cuivre", 1, "tôle demi-octogone du haut, alu 5754 H111, 1 mm", "Tole_Demi_Octo_Haut", "tolerie_et_cuivre/", ""); A("2. Tôlerie et cuivre", 1, "tôle demi-octogone du bas, alu 5754 H111, 1 mm", "Tole_Demi_Octo_Bas", "tolerie_et_cuivre/", "")
A("2. Tôlerie et cuivre", 1, "barrette DC +, cuivre Cu-ETP 3 mm, 2 plis, 1 trou M4", "Barrette_DC_Plus_r21", "tolerie_et_cuivre/", "à isoler avant montage"); A("2. Tôlerie et cuivre", 1, "barrette DC −, cuivre Cu-ETP 3 mm, 2 plis, 1 trou M4", "Barrette_DC_Moins_r21", "tolerie_et_cuivre/", "à isoler avant montage")
[A("2. Tôlerie et cuivre", 2, f"barrette de phase, prises {c_}, cuivre Cu-ETP 2 mm", f"Barrette_Phase_{f_}", "tolerie_et_cuivre/", "") for c_, f_ in (("rouges", "rouge"), ("noires", "noire"), ("orange", "orange"))]; A("2. Tôlerie et cuivre", n("Entretoise_Phase_Cu"), "entretoise de phase à épaulement, cuivre, 8,9 mm", "Entretoise_Phase_Cu", "tolerie_et_cuivre/", "")
A("3. Usinage", 1, "dissipateur aluminium", "Dissipateur_Instrument", "usinage/", ""); A("3. Usinage", n("Traversee_Pneumatique"), "traversée de cloison double embout, laiton", "Traversee_Pneumatique", "usinage/", "")
# 3. impression
for x in json.load(open("/home/claude/work/fab/sortie/resume_impressions.json")): A("4. Impression 3D", x["qte"], x["nom"], x["mat"], "impression_3d/", x["note"])
# 4. visserie (comptee). Carte de controle r29 : la vis H5 de la Drive devient une entretoise de 12 mm ; la scene 3D (r28) a encore la vis, d'ou le -1 : l'enlever quand la scene sera a jour
V = "5. Visserie et inserts"; I = "inox A2 ou acier 10.9 zingué"
A(V, n("Vis_M1_6x10"), "vis M1,6 × 10 à tête cylindrique", "ISO 4762 ou ISO 7045", "moteur sous la carte de façade", "longueur à vérifier sur le moteur reçu")
A(V, n("Vis_M2x4"), "vis M2 × 4 autoformeuse pour plastique", "", "carte ronde sur son support", ""); A(V, n("Vis_M2x8"), "vis M2 × 8 à tête bombée", "ISO 7380", "plaque de fond de la façade", "")
A(V, n("Vis_F_M2_5x6"), "vis fraisée M2,5 × 6", "ISO 10642", "tôles", "30 dans les inserts, 6 dans le dissipateur")
A(V, n("Vis_M3x6"), "vis M3 × 6 à tête bombée", "ISO 7380", "carte de contrôle (3), entretoises F-F (2), PMP et tiroir (2)", ""); A(V, n("Vis_M3x8", "Vis_Drive_M3x8")-1, "vis M3 × 8 à tête bombée", "ISO 7380", "prises de phase (12), BSR Drive (6)", ""); A(V, n("Vis_M3x10"), "vis M3 × 10 à tête bombée", "ISO 7380", "brides Deutsch (8), montant avant (2)", ""); A(V, n("Vis_F_M3x8"), "vis fraisée M3 × 8", "ISO 10642", "guide de nappe", "")
A(V, n("Vis_M4x6", "Vis_BusDC_M4x6"), "vis M4 × 6 à tête bombée", "ISO 7380, acier 10.9", "bus DC (6), JB1 et JB2 (2), PMP (2)", ""); A(V, n("Vis_M4x8"), "vis M4 × 8 à tête bombée", "ISO 7380", "prises du bus (8), tableau de bord (4)", "tableau de 3 mm ; plus épais : allonger d'autant")
A(V, n("Insert_M2_5"), "insert laiton M2,5, longueur 4 mm, Ø ext. 3,6", "à chaud", "capot (10), cadre (10), fond (10)", ""); A(V, n("Insert_M2_L3"), "insert laiton M2, longueur 3 mm, Ø ext. 3,2", "à chaud", "capot", ""); A(V, n("Insert_M3"), "insert laiton M3, longueur 5 mm, Ø ext. 4,2", "à chaud", "brides Deutsch", ""); A(V, n("Insert_M4"), "insert laiton M4, longueur 5 mm, Ø ext. 5,6", "à chaud", "fond arrière", "")
A(V, n("Entretoise_M3_MF"), "entretoise M3 mâle-femelle, 14 mm, six pans 5,5", "Würth 971140321", "BSR Drive vers carte de contrôle", ""); A(V, 1, "entretoise M3 mâle-femelle, 12 mm, six pans 5,5", "Würth 971120321", "BSR Drive, trou H5", "appui du coin de J26 de la carte de contrôle r29"); A(V, n("Entretoise_M3_FF"), "entretoise M3 femelle-femelle, 15 mm, six pans 5,5", "Würth 970150321", "carte de contrôle vers PMP", "")
A(V, n("Rondelle_Isolante"), "rondelle isolante M3, 7 × 1 mm", "polyamide ou PEEK", "entre la BSR Drive et le dissipateur", ""); A(V, 4, "rondelle plate M4", "ISO 7089", "JB1 et JB2", ""); A(V, 2, "rondelle ressort M4", "DIN 127", "JB1 et JB2", "")
A(V, n("Vis_Phase_M5x8"), "vis M5 × 8 à tête basse", "DIN 7984, acier 8.8 zingué", "bornes de phase", "2 N·m, 2,2 au maximum"); A(V, n("Rondelle_M5"), "rondelle M5 étroite, Ø 9", "DIN 433", "bornes de phase", "pas de rondelle plus large"); A(V, n("Ecrou_M6"), "écrou M6 à collet, laiton, sur plan", "Ecrou_M6_collet (tolerie_et_cuivre/)", "goujons de phase", "pièce tournée"); A(V, n("Ecrou_M8"), "écrou M8 mince, laiton", "DIN 439", "goujons du bus", ""); A(V, n("Ecrou_M4"), "écrou M4 mince, laiton", "DIN 439", "traversées pneumatiques", ""); A(V, n("Joint_Traversee"), "joint plat Ø 4,2 × Ø 7,4 × 0,8 mm", "nitrile ou fibre", "traversées pneumatiques", "")
# 5. puissance et composants achetes
P = "6. Connecteurs de puissance (Amphenol SurLok)"; 
for k, deg, ou in (("1", "20°", "rangée avant : moteur GAUCHE"), ("2", "30°", "rangée arrière : moteur DROIT")):       # les deux moteurs ont des detrompages differents : on ne peut pas les intervertir
    for a, b in (("R", "rouge"), ("B", "noire"), ("O", "orange")): A(P, n("SLPHIRMTPS"+a+k), f"prise de phase {b}, 3,6 mm, clé {k} ({deg})", "SLPHIRMTPS"+a+k, ou, "le dernier chiffre est la clé : ne pas commander 6 prises identiques")
    A(P, 3, f"fiches de phase coudées, câble 10 mm², clé {k} ({deg})", f"SLPHPM10BSR{k} / BSB{k} / BSO{k}", "côté avion, "+ou.split(" : ")[1], "1 rouge, 1 noire, 1 orange")
A(P, 1, "prise de bus rouge (+), 8 mm", "SLPIRBTPSR0", "fond arrière", ""); A(P, 1, "prise de bus noire (−), 8 mm", "SLPIRBTPSB1", "fond arrière", "")
A(P, n("Fiche_SLPPB35"), "fiches de bus coudées, câble 35 mm²", "SLPPB35BSR0 / SLPPB35BSB1", "côté avion", "1 rouge, 1 noire")
A(P, 1, "fusible continu d'environ 200 A, 58 V au moins, avec son porte-fusible", "hors instrument", "côté planeur, au plus près de la batterie", "OBLIGATOIRE : l'instrument n'a pas de fusible principal"); A(P, 1, "contacteur de batterie avec précharge", "hors instrument", "côté planeur", "OBLIGATOIRE ; sa bobine doit pouvoir être coupée par un organe câblé en dur, à portée du pilote")
A(P, 2, "vis M4 × 10 et rondelles", "ISO 7380", "appui arrière, flanc droit du dissipateur", "la patte d'appui dépend du planeur : à dessiner")
B = "7. Composants achetés"
A(B, 1, "flacon de peinture blanche mate, pinceau fin", "", "lettres du capot", "")
A(V, 1, "vis à tête bombée M2 × 16", "ISO 7380 ou équivalent, inox", "charnière du cache rouge", "règle aussi le frottement : le cache doit tenir ouvert"); A(V, 1, "écrou frein M2", "ISO 10511 ou DIN 985", "charnière du cache rouge", "")
A(B, 1, "ventilateur 80 × 80 × 25 mm, 24 V, 4 fils PWM", "GDSTIME 8025, double roulement à billes, fiche XH2.54 4 broches", "cadre du ventilateur", "l'air va de l'avant vers le dissipateur"); A(B, 1, 'dalle AMOLED ronde 1,75", tactile', "CO5300 + CST9217", "écran du bouton", "nappe 31 voies, pas de 0,3 mm"); A(B, 1, 'dalle AMOLED 1,64"', "MS-DO0164FMST02", "façade", "sa nappe se branche sur J9 (AXE530127)")
A(B, 1, "moteur sans balais à arbre creux, avec aimant d'angle", "type SmartKnob", "bouton", "vérifier l'entraxe des 3 trous et la profondeur des taraudages"); A(B, 1, "haut-parleur rond Ø 28 × 5,5 mm, 8 Ω, 1 W", "Visaton K 28 WP - 8 OHM (n° 2909)", "bague de la plaque de fond, devant le ventilateur", "remplace la paire livrée avec l'écran"); A(B, 1, "antenne souple 2,4 GHz, 26 × 7 mm environ, câble de 80 à 100 mm", "fiche W.FL / MHF III", "nervure du capot", "pas de fiche U.FL ordinaire"); A(B, 1, "jonc PMMA transparent Ø 3 mm, 8,6 mm", "", "capot, au-dessus du bouton", "guide de lumière")
A(B, 2, "cellule LiPo 404050 avec circuit de protection", "4 × 40 × 50 mm", "tiroir au-dessus de la PMP", "circuit de protection obligatoire dans chacune ; polarité à vérifier au multimètre ; à garder hors du montage jusqu'à l'étape 11"); A(B, 2, "CTN 10 kΩ B 3435 à fils isolés", "", "TH1 et TH2 : à souder seules, à coller sur les cellules à l'étape 11", ""); A(B, 1, "pastille de mousse acrylique adhésive double face, 2 mm, Ø 5 à 6 mm", "", "sur l'entretoise de 12 mm", "garder le film du dessus jusqu'à la pose de la carte de contrôle"); A(B, 3, "ferrite à clip pour câble", "", "W09, W19, W20", "seulement si la radio de bord souffle"); A(B, n("Mousse_Thermique"), "mousse thermique 1,5 mm : 2 fois 8 × 14 mm", "conductivité ≥ 5 W/m·K", "entre les DRV8301 et le dissipateur", ""); A(B, 1, "pâte thermique à combler les jeux, 3 mL", "conductivité ≥ 5 W/m·K, isolante, qui ne durcit pas", "entre les transistors de la BSR Drive et le dissipateur", "remplace les deux grandes mousses (Drive r28)"); A(B, 1, "pile CR1220", "", "carte de l'écran rond", "horloge"); A(B, 1, "carte microSD", "", "carte de l'écran rond", "")
A(B, "0,6 m", "tube silicone 1,6 × 3,2 mm", "", "prises de pression", "5 morceaux, voir cables/"); A(B, n("Raccord_T"), "té cannelé 1/16\"", "", "prise statique", ""); A(B, 2, "collier 2,5 mm", "", "guide de nappe", ""); A(B, 1, "film Kapton ou Nomex adhésif", "", "sous la tôle du haut, sous la PMP, barrettes", ""); A(B, 1, "mastic polyuréthane", "", "cloches des MS5611", "pas de silicone acétique"); A(B, 1, "ruban adhésif double face 0,1 mm", "", "dalles et cellules", "")
# 6. connecteurs de faisceaux, calcules sur la table
K = collections.OrderedDict(); T = list(csv.reader(open(D+"cables/table_des_faisceaux.csv", encoding="utf-8-sig"), delimiter=";"))[1:]
for r in T:
    if not r[0].startswith("W") or r[0] == "W18": continue
    for bout in (r[4], r[5]):
        q = [x.strip() for x in bout.split(" + ")]
        if not re.match(r"(JST|Molex|Deutsch|cosse)", q[0]): continue
        for i, x in enumerate(q):
            x = re.sub(r" \(contact \d vide\)", "", x); k = K.setdefault((i, x), [0, []]); k[0] += int(r[2]) if i == 1 else 1; k[1].append(r[0])
K[(0, "JST PHR-2")][0] += 1; K[(0, "JST PHR-2")][1].append("W18"); K[(1, "SPH-002T-P0.5S")][0] += 2; K[(1, "SPH-002T-P0.5S")][1].append("W18")
K[(2, "bouchon de cavité vide Deutsch taille 20 (0413-204-2005, à vérifier au catalogue)")] = [4, ["W10", "W11"]]
for (i, x), (q, w) in sorted(K.items(), key=lambda t: (t[0][0], t[0][1])): A("8. Connecteurs des faisceaux", q, "boîtier ou cosse" if i == 0 else "contact à sertir" if i == 1 else "cale, verrou ou bouchon", x, ", ".join(dict.fromkeys(w)), "prévoir 20 % de plus" if i == 1 else "")
with open(D+"NOMENCLATURE.csv", "w", newline="", encoding="utf-8-sig") as f: w = csv.writer(f, delimiter=";"); w.writerow(["Famille", "Quantité", "Désignation", "Référence ou matière", "Où", "Remarque"]); w.writerows(L)
print(len(L), "lignes"); [print(";".join(map(str, l))[:170]) for l in L if l[0][0] in "58"]
