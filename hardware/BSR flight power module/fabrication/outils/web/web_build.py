# -*- coding: utf-8 -*-
"""web_build.py : onglet « Build it » de la maquette 3D (fabrication et montage, tirés de la notice)"""
import os, json, re, sys
R = os.environ.get("MAQUETTE", "/mnt/user-data/outputs/artifacts/0aec29cf-5df3-451a-b291-a4f8395705ed")+"/project/"
NOMS = [m.group(1) for m in re.finditer(r"^main\.asm#(\S+) \(", open("/home/claude/work/web/places.txt").read(), re.M)]
VUS = set()
def P(*mots):
    """tous les corps dont le nom est un des mots (suffixes _12 et [3] compris)"""
    o = []
    for m in mots:
        k = [n for n in NOMS if re.match(r"(pieces\.|bouton\.|garde\.|cables\.)?"+m+r"(_\d+)?(\[\d+\])?$", n)]; assert k, m
        for n in k:
            b = re.sub(r"\[\d+\]$", "", n)
            if b not in o: o.append(b)
    return o
def C(c): return [c]
PL = {m.group(1): tuple(float(v) for v in m.group(2).split(",")) for m in re.finditer(r"^main\.asm#(\S+) \(.*?\): .*? z \[(.*?)\]", open("/home/claude/work/web/places.txt").read(), re.M)}
def vis(nom, on, outil=("screw", "hex_key"), dirs=None):
    """une entree par sens de vissage (axe +z de chaque vis = cote de la tete)"""
    k = [n for n in NOMS if re.match(r"pieces\."+nom+r"\[\d+\]$", n)]; assert k, nom; g = {}
    for n in k: g.setdefault(PL[n], []).append(n)
    ax = {(0, 1, 0): "+y", (0, -1, 0): "-y", (1, 0, 0): "+x", (-1, 0, 0): "-x", (0, 0, 1): "+z", (0, 0, -1): "-z"}; VUS.add("pieces."+nom); o = []
    for z, l in g.items():
        d = {"add": l if len(l) > 1 else l[0], "on": on, "from": ax.get(tuple(int(v) if v == int(v) else v for v in z), list(z)), "by": outil[0], "with": outil[1]}
        if len(l) == len(k): d["add"] = "pieces."+nom
        o.append(d)
    return o
def vis1(nom, on): return [mv(P(nom), on, "+z", "screw", "hex_key")]
def W(*f):
    o = []
    for x in f:
        k = sorted({re.sub(r"\[\d+\]$", "", n) for n in NOMS if re.match(rf"cables\.(faisceau|tube)_{x}(\[\d+\])?$", n)}); assert len(k) == 1, x; o += k
    return o
def mv(a, on, frm=None, by=None, outil=None, colle=False, glisse=None):
    a = a if isinstance(a, list) else [a]; VUS.update(a); d = {"add": a if len(a) > 1 else a[0], "on": on}
    if frm: d["from"] = frm
    if by: d["by"] = by
    if outil: d["with"] = outil
    if colle: d["glue"] = True
    if glisse: d["slide"] = [0 if not v else f"{v} mm" for v in glisse]
    return d
X = "pieces."; SOCLE, CAPOT, FOND, TB, TH, DIS = X+"socle_du_moteur", X+"capot_de_fa_ade", X+"fond_arri_re", X+"t_le_du_bas", X+"t_le_du_haut", X+"dissipateur"
FAC, CTL, PMP, DRV, RND, LED = "carte_facade", "carte_controle", "carte_pmp", "bsr_drive", "ecran_rond", "carte_led_anneau"
BUS = {"plus": [], "moins": []}
for m in re.finditer(r"^main\.asm#pieces\.vis_m4x6_du_bus\[(\d+)\] .*?origin \[([-\d.]+),", open("/home/claude/work/web/places.txt").read(), re.M): BUS["plus" if float(m.group(2)) < 17 else "moins"].append(int(m.group(1)))
E = []
def et(titre, note, *moves, **k): E.append({"title": titre, "note": note, **({"moves": list(moves)} if moves else {}), **k})
def comp(c): return [n for n in C(c) if not n.endswith("_pcb")]
V = ("screw", "screwdriver"); H = ("screw", "hex_key"); K = ("screw", "wrench")

# ---------------------------------------------------------------- 1. module façade
et("Passer W03 et visser le moteur", "Souder d'abord les 3 fils W13 sur J108.\nW03 est en Y. Enfiler ses 8 fils un par un dans l'arbre creux, par le dessous du socle, puis clipser le boîtier à 8 voies.\nBrancher J102. Passer les 2 fils du haut-parleur dans H109, vers l'arrière.\nStator sur le socle, socle sur la carte : 3 vis M1,6 × 10 par l'arrière. Fils du moteur dans H108, brancher J104.",
   mv(W("w13"), FAC, "+z"), mv(W("w03"), FAC, "+z"), mv(SOCLE, FAC, "+z"), mv(P("stator_du_moteur"), SOCLE, "+z"), mv(P("vis_m1_6x10_du_moteur"), SOCLE, "-z", *V), mv(W("w12"), FAC, "-z"))
VUS.add(FAC)
et("Poser le capot de façade", "Avant : coller l'antenne sur la nervure ronde, face vers le bouton.\nLeviers au milieu. Passer le câble de l'antenne dans H109 et W13 par la fente à 67,5°.\nEssayer les inverseurs et la prise USB-C à blanc dans le capot, puis les souder.",
   mv(P("antenne_2_4_ghz"), FAC, "+z"), mv(CAPOT, FAC, "+z"), mv(W("w17"), FAC, "-z"))
et("Peindre les lettres", "Lettres gravées de 0,4 mm sur le capot.\nPeinture blanche mate au pinceau fin, essuyer le surplus à plat.\nLaisser sécher avant de coller l'écran.", mv(P("lettres_du_capot"), CAPOT, "+z", colle=True))
et("Monter l'écran 1,64″", "Par la fenêtre du capot, brancher sa nappe sur J9.\nColler la dalle dans sa feuillure, par l'avant.\nColler le jonc acrylique de 8,6 mm au-dessus du bouton, à fleur : il éclaire le capteur de luminosité.", mv(["dalle_164", "nappe_dalle_164"], CAPOT, "+z", colle=True), mv(P("guide_de_lumi_re"), CAPOT, "+z", colle=True))
et("Souder W04a et fermer la façade", "W04a sur J106 : rouge en 1, noir en 2, jaune en 3, bleu en 4. Une gaine sur chaque soudure.\nRanger le mou du câble d'antenne à plat, sans composant dessous.\n4 vis M2 × 8, sans forcer.", mv(W("w04a"), FAC, "-z"), mv(P("plaque_de_fond"), FAC, "-z"), *vis("vis_m2x8_de_la_plaque_de_fond", X+"plaque_de_fond", V))
et("Poser le haut-parleur", "Un seul haut-parleur rond de Ø 28 mm, 8 Ω (Visaton K 28 WP).\nSouder les 2 fils sortis de la plaque : orange sur +, gris sur −.\nLe poser dans sa bague, membrane vers l'arrière, un filet de colle souple sur le bord.", mv(P("haut_parleur"), X+"plaque_de_fond", "-z", colle=True))
et("Poser l'anneau de LED et le rotor", "Souder W13 sur l'anneau, le retourner dans sa gorge.\nEnfiler le rotor : le bout fendu de l'arbre se resserre au passage.\nL'aimant doit être à 2 mm environ du capteur.\nLe reste du bouton se posera à la fin, par l'avant du tableau de bord.", mv(LED, CAPOT, "+z"), mv(P("rotor_du_moteur"), SOCLE, "+z"))
# ---------------------------------------------------------------- 2. base
et("Poser le dissipateur dans la tôle", "Tôle du bas.\n3 vis fraisées M2,5 × 6 dans le flanc droit, frein filet bleu.", mv(TB, DIS, "-y"), *vis("vis_m2_5x6_du_dissipateur", TB, V)); VUS.add(DIS)
et("Monter les 6 prises de phase", "Par-dessous, 12 vis M3 × 8 à 0,8 N·m.\nDepuis l'avant : rouge 1, noir 1, orange 1 (moteur gauche), puis rouge 2, noir 2, orange 2 (moteur droit).\nLe chiffre est la clé de détrompage : deux séries identiques laisseraient inverser les moteurs.\nÉtiqueter GAUCHE et DROIT.", mv(P("prise_de_phase_rouge", "prise_de_phase_noire", "prise_de_phase_orange"), DIS, "-y"), *vis("vis_m3x8_des_prises_de_phase", X+"prise_de_phase_rouge", H))
# ---------------------------------------------------------------- 3. Drive
et("Poser l'interface thermique", "Régler d'abord SW1 de la Drive : il n'est plus accessible une fois la carte vissée.\n2 petites mousses de 8 × 14 mm en face des DRV8301.\nEn face des transistors : environ 3 mL de pâte thermique à combler les jeux, isolante, 5 W/m·K au moins. Pas de mousse ici.\n10 rondelles isolantes sur les bossages : sans elles, la carte toucherait l'aluminium.", mv(P("mousse_thermique"), DIS, "+y"), mv(P("p_te_thermique"), DIS, "+y"), mv(P("rondelle_isolante"), DIS, "+y"))
et("Brancher la BSR Drive", "Ces 4 faisceaux ne sont plus accessibles une fois la carte posée.\nW10 sur J4, W11 sur J8, W05 sur J29, W06 sur J3 (broches 2 à 5).\nLa prise USB J1 et W05 peuvent rester branchés ensemble : J1 est prioritaire. Sur une carte r27, jamais les deux.", mv(W("w10", "w11", "w05", "w06"), DRV, "+y"))
VUS.add(DRV)
et("Visser la BSR Drive", "Composants chauds vers le bas.\n7 vis M3 × 8 et 3 entretoises de 14 mm en H2, H4 et H7.\nContrôler à l'ohmmètre : aucune continuité entre l'aluminium et les bornes.", mv(DRV, DIS, "+y"), *vis("vis_m3x8_de_la_bsr_drive", DRV, H), *vis("entretoise_m3x14", DRV, K))
et("Relier les phases", "Sur chaque goujon M6 : entretoise cuivre, gros bout en haut, puis la barrette de la couleur de la prise.\nCôté carte : vis M5 × 8 et rondelle Ø 9.\nTout poser à la main. Serrer l'écrou à collet à 2,5 N·m, puis la vis à 2 N·m.",
   mv(P("entretoise_de_phase"), X+"prise_de_phase_rouge", "+y"), mv(P("barrette_de_phase"), X+"entretoise_de_phase", "+y"), mv(P("crou_m6_collet"), X+"barrette_de_phase", "+y", *K), mv(P("rondelle_m5"), X+"barrette_de_phase", "+y"), mv(P("vis_m5x8_des_phases"), X+"rondelle_m5", "+y", *H))
# ---------------------------------------------------------------- 4. contrôle et ventilateur
et("Visser le montant et le guide", "Sur la face avant du dissipateur.\nMontant : 2 vis M3 × 10.\nGuide de nappe : 1 vis fraisée M3 × 8.", mv(P("montant_avant"), DIS, "+z"), mv(P("vis_m3x10_du_montant"), X+"montant_avant", "+z", *H), mv(P("guide_de_nappe"), DIS, "+z"), mv(P("vis_m3x8_du_guide"), X+"guide_de_nappe", "+z", *H))
et("Équiper la carte de contrôle", "L'essayer d'abord seule : 48 V limités à 0,1 A, broches 1 et 2 de J29 reliées.\nVisser les 2 entretoises de 15 mm, 2 vis M3 × 6 par-dessous.\nSouder les 2 sondes de température en TH1 et TH2, sans les cellules.\nColler les deux cloches sur les MS5611 au mastic polyuréthane, 24 h.\nBouchon W18 sur J27 : sans lui, le 24 V des chaussettes reste coupé.",
   *vis("entretoise_m3x15", CTL, K), *vis("vis_m3x6_des_entretoises", CTL, H), mv(P("cloche_statique", "cloche_te"), CTL, "+y", colle=True), mv(W("w18"), CTL, "+y"))
VUS.add(CTL)
et("Poser la carte de contrôle", "Brancher W05 sur J30 et W06 sur J31.\nPoser la carte 5 mm en arrière, puis l'avancer : son bord entre dans la rainure du montant.\n3 vis M3 × 6 en HD2, HD4 et HD7.", mv(CTL, X+"entretoise_m3x14[0]", "+y", glisse=[0, 0, -5]), mv(P("vis_m3x6_de_la_carte_de_contr_le"), CTL, "+y", *H))
et("Installer le ventilateur", "Le clipser dans son cadre par l'arrière : 4 crochets.\nL'air va de l'avant vers le dissipateur : suivre la flèche du boîtier.\nDescendre l'ensemble dans la tôle, brancher W08 sur J25 : 24 V, fil noir côté repère N.", mv("ventilateur", X+"cadre_du_ventilateur", "-z", "snap", "hand"), mv(P("cadre_du_ventilateur"), TB, "+y"), mv(W("w08"), CTL, "+y"))
# ---------------------------------------------------------------- 5. façade en place
et("Mettre la façade en place", "La glisser à l'avant de la tôle du bas.\nW01 et W02 descendent dans l'angle, puis remontent par le guide : 2 colliers de 2,5 mm.\nBrancher W01 sur J20 et W02 sur J29 maintenant : la carte de charge les couvrira.", mv(FAC, TB, "+z"), mv(W("w01", "w02"), CTL, "+y"), mv(P("collier_du_guide1", "collier_du_guide2"), X+"guide_de_nappe", "+z"))
# ---------------------------------------------------------------- 6. ensemble arrière
et("Fixer les 3 prises Deutsch", "Par l'extérieur : au milieu les chaussettes, à gauche le moteur gauche, à droite le moteur droit (vu de l'avant).\nPoser les 2 brides, 8 vis M3 × 10 depuis l'intérieur.\nAvant les prises du bus : ensuite la bride haute ne passe plus.", mv(["deutsch_6p", "deutsch_08pa", "deutsch_08pb"], FOND, "-z"), mv(P("bride_deutsch_basse"), FOND, "-y"), mv(P("bride_deutsch_haute"), FOND, "+y"), mv(P("vis_m3x10_des_brides"), FOND, "+z", *H))
VUS.add(FOND)
et("Fixer les prises de pression", "3 traversées avec leur joint, écrou M4 à l'intérieur.\nHaut du fond, vu de l'avant : Pt, TE, Ps en partant de la gauche.", mv(P("joint_de_travers_e"), FOND, "-z"), mv(P("travers_e_pneumatique"), FOND, "-z"), *vis("crou_m4", FOND, K))
et("Visser les prises du bus", "Rouge à gauche vu de l'avant.\n8 vis M4 × 8 dans les inserts du fond.", mv(P("prise_du_bus_plus", "prise_du_bus_moins"), FOND, "-z"), *vis("vis_m4x8_des_prises_du_bus", X+"prise_du_bus_plus", H))
et("Monter les barrettes du bus", "Barrettes déjà isolées à la gaine ou au Kapton.\nMettre d'abord 3 vis M4 × 6 dans la semelle basse de chacune : ensuite elles n'entrent plus.\nSur chaque goujon : barrette, cosse M8 de W19 (rouge) ou W20 (noir), écrou M8 à 5 N·m.\nDouille de 13 courte, maintenant : après, l'écrou n'est plus accessible.",
   mv([X+f"vis_m4x6_du_bus[{i}]" for i in BUS["plus"]], X+"barrette_dc_plus", "+z", glisse=[0, 7, 0]), mv([X+f"vis_m4x6_du_bus[{i}]" for i in BUS["moins"]], X+"barrette_dc_moins", "+z", glisse=[0, 7, 0]), mv(P("barrette_dc_plus"), X+"prise_du_bus_plus", "+z"), mv(P("barrette_dc_moins"), X+"prise_du_bus_moins", "+z"), mv(P("cosse", "f_t_de_cosse_plus", "f_t_de_cosse_moins")+W("w19", "w20"), X+"barrette_dc_plus", "+z"), mv(P("crou_m8"), X+"prise_du_bus_plus", "+z", *K))
et("Glisser l'ensemble arrière", "Brancher W09 sur J26.\nLe présenter 3 à 4 mm plus haut : les pointes des 6 vis passent au-dessus des bornes. Puis le descendre.\nÀ 3 cm de la fin, pousser les contacts de W09, W10 et W11 dans leurs boîtiers, poser les cales.\nVérifier qu'il reste 2 mm entre la barrette + et la barrette de phase orange arrière.", mv(W("w09"), CTL, "+y"), mv(FOND, TB, "-z", glisse=[0, 3.5, 0]))
et("Serrer le bus, brancher le contrôle", "6 vis M4 × 6 à 1 N·m, clé à boule par les trous de la semelle haute. Les deux près des goujons se prennent en biais.\nW19 (rouge) sur JB1, W20 (noir) sur JB2 : 2 rondelles plates et 1 rondelle ressort sous chaque vis M4 × 6.\nVérifier la polarité à l'ohmmètre avant toute mise sous tension.", mv(P("rondelles_m4"), CTL, "+y"), *vis("vis_m4x6_de_jb1_et_jb2", CTL, H))
et("Brancher les tubes de pression", "Tube silicone 1,6 × 3,2 mm.\nPt sur l'embout gauche du capteur HSC, TE sur la cloche TE.\nPs sur le té, puis cloche statique et embout droit du HSC.", mv(P("t_pneumatique")+W("t1", "t2", "t3a", "t3b", "t3c"), CTL, "+y"))
# ---------------------------------------------------------------- 7. charge et secours
et("Préparer la carte de charge", "Programmer d'abord l'EEPROM U3 avec l'outil TI du TPS26750.\nL'essayer seule : 3,3 V sur J8 broche 6, puis 5 V, 20 V et 48 V en USB-C. Sortie : 50,5 V.\nSans ce 3,3 V, elle doit rester à 0 V : la charge est interdite par défaut.\nBrancher W07 sur J8, dessous. Souder W04b sur J10.", mv(W("w07"), PMP, "-y"), mv(W("w04b")+P("connecteur_nano_fit"), PMP, "+z"))
VUS.add(PMP)
et("Poser la carte de charge", "Brancher W07 sur J24. Film Kapton entre la carte et la barrette +.\nPrésenter la carte en biais, l'arrière relevé de 12 mm, l'avant dans la rainure du montant, puis la rabattre.\n2 vis M4 × 6 dans les barrettes.\nAccoupler le connecteur Nano-Fit et le coller à la tôle avec une mousse.", mv(PMP, X+"entretoise_m3x15[0]", "+y"), *vis("vis_m4x6_de_la_pmp", PMP, H))
et("Installer les cellules de secours", "Tiroir : le clipser, puis 2 vis M3 × 6 à travers la carte de charge.\nColler les 2 cellules avec un adhésif fin, puis une sonde sur chacune : TH1 sur celle de l'arrière. Ne pas les percer, ne pas les souder.\nVérifier la polarité au multimètre, puis W16 (cellule basse) sur J21 et W15 (cellule haute) sur J22.",
   mv(P("tiroir_des_cellules"), PMP, "+y", "snap", "hand"), mv(P("vis_m3x6_du_tiroir"), X+"tiroir_des_cellules", "+y", *H), mv(P("cellule_lipo", "circuit_de_protection"), X+"tiroir_des_cellules", "+y", colle=True), mv(W("w15", "w16"), CTL, "+y"))
# ---------------------------------------------------------------- 8. contrôles et fermeture
et("Contrôler avant de fermer", "Tôle contre bus + et bus − : plus de 1 MΩ.\nAucun court-circuit entre + et −, ni entre deux phases.\nPrises de pression étanches à la poire, sans dépasser 5 kPa.\nPuis 48 V limités à 0,3 A, moteurs débranchés, inverseur sur SOL.\nCharge USB-C : elle doit s'arrêter dès qu'on passe sur ARRÊT.", show=[CTL, DRV])
et("Fermer l'instrument", "Coller d'abord un film isolant sous la tôle du haut, au-dessus des cellules.\n19 vis fraisées M2,5 × 6 en haut, 14 en bas.\n0,3 N·m au plus dans les inserts.", mv(TH, TB, "+y"), *vis("vis_m2_5x6_de_la_t_le_du_haut", TH, V), *vis("vis_m2_5x6_de_la_t_le_du_bas", TB, V))
et("Fixer au tableau de bord", "Un simple trou de Ø 80 et 4 trous de Ø 4,3 : aucune autre découpe.\nPrésenter l'instrument par l'arrière, sans son bouton, levier de coupure en haut : 4 vis M4 × 8.\nAppui arrière : 2 taraudages M4 dans le flanc droit, à 170 et 212 mm derrière le tableau. Ces 4 vis ne doivent pas porter seules 1,7 kg.\nBrider les gros câbles à la structure, à moins de 150 mm des prises.", mv(P("vis_m4x8_du_tableau_de_bord"), CAPOT, "+z", *H))
et("Assembler le module écran, sur table", "Mettre la pile CR1220, face + vers l'écran : on n'y accède plus ensuite. Essayer la microSD.\nCarte ronde sur son support : 3 vis M2 × 4 pour plastique.\nColler l'entretoise, plier la nappe une seule fois, la verrouiller dans J3, coller la dalle.", mv(P("support_de_l_cran_rond"), RND, "-z"), mv(P("vis_m2x4_de_l_cran_rond"), RND, "+z", *V), mv(P("entretoise_de_l_cran"), RND, "+z", colle=True), mv(P("nappe_de_la_dalle_ronde"), RND, "+z"), mv(P("dalle_ronde_1_75"), X+"entretoise_de_l_cran", "+z", colle=True))
et("Poser la bande lumineuse et la bague", "Par l'avant du tableau de bord.\nCentrer la bande sur l'anneau de LED, 2 points d'adhésif fin.\nPresser d'abord la fourche dans la bague, puis pousser l'ensemble sur le rotor.\nLa bague doit tourner sans toucher la bande.", mv(P("bande_diffusante"), CAPOT, "+z", colle=True), mv(P("bague_tournante"), "bouton.fourche_du_bouton", "+z", "press", "hand"), mv(P("fourche_du_bouton"), "bouton.rotor_du_moteur", "+z", "press", "hand"))
et("Clipser l'écran rond", "Passer la fiche à 8 voies par la fenêtre du support et la brancher sur J2, en l'inclinant un peu.\nGlisser les fils dans la fente du moyeu, ranger le mou en boucle sous la carte.\nAligner la nervure avec la fente de l'arbre, pousser jusqu'au clic. Aucune colle.\nPour l'enlever : une petite ventouse, tirer droit.", mv(RND, SOCLE, "+z", "snap", "hand"))
VUS.add(RND)
et("Monter le cache rouge", "Embase sur le canon de l'inverseur, ergot dans son trou, puis l'écrou du canon : clé à tube de 8.\nCouvercle ouvert vers le haut, vis M2 × 16 par la droite, écrou frein à gauche.\nSerrer jusqu'à ce que le couvercle tienne ouvert tout seul, sans forcer.\nIl bascule au-dessus du tableau et ne se ferme que levier en haut, sur MARCHE.", mv(P("cache_embase"), CAPOT, "+z"), mv(P("ecrou_de_coupure"), X+"cache_embase", "+z"), mv(P("cache_couvercle"), X+"cache_embase", "+z"), mv(P("vis_m2x16_du_cache"), X+"cache_embase", "+x", "screw", "hex_key"), mv(P("ecrou_du_cache"), X+"cache_embase", "-x"))
et("Avant de le brancher au planeur", "Côté batterie : fusible continu d'environ 200 A, 58 V au moins, puis contacteur avec précharge : 22 à 47 Ω, 0,3 s au moins, pour les 1 200 µF de la carte moteur.\nLe levier rouge ne coupe rien lui-même, il envoie un signal. Il faut une coupure câblée en dur, à portée du pilote.\nSur ARRÊT, la carte moteur reste alimentée : activer son chien de garde avant tout essai moteur.\nPremiers essais à 50 A efficaces par phase. Prises et bornes sont données pour 70 A : monter par paliers en mesurant l'échauffement.", show=[TB, TH])

oubli = sorted({re.sub(r"\[\d+\]$", "", n) for n in NOMS}-{re.sub(r"\[\d+\]$", "", n) for n in VUS}); oubli = [n for n in oubli if n.split(".")[0] not in VUS]; assert not oubli, oubli
# ---------------------------------------------------------------- fabrication
SLS = {"by": ["print"], "process": "SLS"}; SLA = {"by": ["print"], "process": "SLA"}; M0 = "main.asm#"
def cle(n): return M0+(n if n in NOMS else n+"[0]")
PA = ["socle_du_moteur", "support_de_l_cran_rond", "entretoise_de_l_cran", "capot_de_fa_ade", "plaque_de_fond", "fond_arri_re", "cadre_du_ventilateur", "montant_avant", "guide_de_nappe", "tiroir_des_cellules", "bride_deutsch_haute", "bride_deutsch_basse", "cache_embase"]
made = {X+n: SLS for n in PA}; made.update({"garde.cache_couvercle": SLS, "bouton.fourche_du_bouton": SLS, "bouton.bague_tournante": SLS, X+"cloche_statique": SLA, X+"cloche_te": SLA, X+"bande_diffusante": SLA})
made.update({n: {"by": ["laser", "bend"], "as": "Tôlerie aluminium"} for n in (TB, TH)}); made.update({n: {"by": ["laser", "bend"], "as": "Cuivre plié"} for n in (X+"barrette_dc_plus", X+"barrette_dc_moins")})
made.update({n: {"by": ["laser"], "as": "Cuivre plat"} for n in P("barrette_de_phase")}); made.update({n: "machine" for n in (DIS, X+"entretoise_de_phase", X+"travers_e_pneumatique")})
for n in NOMS:
    b = re.sub(r"\[\d+\]$", "", n)
    if b.split(".")[0] in ("pieces", "bouton", "garde") and b not in made: made[b] = "none"
made = {cle(n): v for n, v in made.items()}; made["cables"] = "none"
def pc(*n): return [cle(X+k) if not k.startswith("bouton") else cle(k) for k in n]
MK = [{"parts": pc("t_le_du_haut", "t_le_du_bas"), "mark": False, "steps": [{"title": "Commander les 2 tôles", "note": "Aluminium 5754 H111 de 1 mm, découpe laser puis pliage.\nCelle du bas est une seule feuille, encoche et joues comprises : plier d'abord les 2 joues.\nDéveloppés DXF et plan coté : fabrication/tolerie_et_cuivre.\nFraisurer les trous des vis M2,5 côté extérieur.", "do": [{"tool": "laser_cutter"}, {"tool": "press_brake"}]}]},
      {"parts": pc("barrette_dc_plus", "barrette_dc_moins"), "mark": False, "steps": [{"title": "Commander les barrettes du bus", "note": "Cuivre Cu-ETP de 3 mm, découpe puis 2 plis à 90°.\nTarauder M4 le trou de Ø 3,3.\nIsoler à la gaine ou au Kapton, sauf aux points de contact.", "do": [{"tool": "laser_cutter"}, {"tool": "press_brake"}]}]},
      {"parts": [cle(n) for n in P("barrette_de_phase")], "mark": False, "steps": [{"title": "Commander les 6 barrettes de phase", "note": "Cuivre Cu-ETP de 2 mm : trois formes, 2 de chaque, sans pli.\nÉbavurer les deux faces : elles doivent porter à plat.", "do": {"tool": "laser_cutter"}}]},
      {"parts": pc("dissipateur"), "mark": False, "steps": [{"title": "Usiner le dissipateur", "note": "Aluminium 6061, d'après le STEP et le plan de fabrication/usinage.\nLe plateau doit être plan : il refroidit les transistors.", "do": {"tool": "cnc_mill"}}]},
      {"parts": pc("entretoise_de_phase", "travers_e_pneumatique"), "mark": False, "steps": [{"title": "Tourner entretoises et traversées", "note": "6 entretoises en cuivre, 6 écrous à collet et 3 traversées à double embout en laiton.\nPlans dans fabrication/usinage et fabrication/tolerie_et_cuivre.", "do": {"tool": "cnc_lathe"}}]}]
AV = [{"title": "Commander les pièces", "note": "6 cartes : gerbers, placement et nomenclature dans fabrication/circuits.\n19 pièces imprimées en PA12, sauf les 2 cloches et la bande lumineuse, en résine.\nFond arrière et tiroir des cellules : PA12 ignifugé, UL 94 V-0.\nCommander d'abord une prise SurLok de chaque sorte et la mesurer avant de lancer le cuivre."},
      {"title": "Fabriquer les 20 faisceaux", "note": "Planches à plat à l'échelle 1 : fabrication/cables, à imprimer. Longueur, broche 1 et référence de chaque connecteur.\nSertir avec la pince du fabricant, puis tirer sur chaque fil.\nNe pas encore mettre les boîtiers Deutsch de W09, W10 et W11."},
      {"title": "Poser les inserts laiton", "note": "Fer à 240–260 °C pour le PA12, insert droit et à fleur.\nCapot : 10 M2,5 et 4 M2. Cadre : 10 M2,5. Fond : 10 M2,5 et 8 M4.\nBrides Deutsch : 4 M3 chacune.\nTarauder M4 les 4 trous de façade du capot."},
      {"title": "Débrancher la batterie", "note": "Le bus monte à 50,5 V et peut souder un outil.\nRetirer bagues et montre.\nAttendre moins de 5 V entre les deux barrettes avant de toucher."}]
# ---------------------------------------------------------------- achats : la nomenclature, sans ce que le modele liste deja
import csv; N = list(csv.reader(open("/home/claude/work/fab/sortie/NOMENCLATURE.csv", encoding="utf-8-sig"), delimiter=";"))[1:]; B = []
def aj(nom, note="", n=None):
    d = {"name": nom[:1].upper()+nom[1:]}
    if note: d["note"] = note
    if n: d["count"] = n
    B.append(d)
for fam, q, des, ref, ou, rem in N:
    k = fam[0]
    if k in "1234" or des.startswith(("ventilateur", "dalle AMOLED 1,64")) or ref.startswith("Deutsch DTM04"): continue
    if k == "8":
        if des == "boîtier ou cosse": aj(ref, ou, int(q))
        elif des == "contact à sertir": aj("Contact "+ref, f"{ou}. Prévoir 20 % de plus", int(q))
        else: aj(ref, ou, int(q))
        continue
    note = ". ".join(t[:1].upper()+t[1:] for t in ((ref if k in "67" else ""), ou, rem) if t); n = int(q) if q.isdigit() else None
    aj(des if n else f"{des}, {q}", note, n)
B += [{"name": "Gaine thermorétractable", "note": "Barrettes et soudures"}, {"name": "Frein filet bleu", "note": "Dans le métal seulement, jamais sur le plastique"}, {"name": "Appui arrière au tableau de bord", "note": "À prévoir sur la cellule : il n'est pas dessiné ici"}]
T = {"title": "Build it", "about": "Fabriquer les pièces et monter l'instrument", "show": "build", "format": "4.0", "inputs": [], "buy": B,
     "tools": ["Alimentation de laboratoire limitée en courant", "Multimètre", "Clé six pans 2,5 mm à boule", "Douille de 13 courte", "Tournevis dynamométrique 0,1 à 5 N·m", "Fer à souder 80 W et pose-inserts", "Pince Deutsch à matricer, contacts taille 20", "Pinces à sertir JST et Molex", "Bracelet antistatique"],
     "before": AV, "making": MK, "made": made, "steps": E, "flexible": sorted({re.sub(r"\[\d+\]$", "", n) for n in NOMS if n.startswith("cables.")})+["nappe_dalle_164"]+P("mousse_thermique", "p_te_thermique")+[PMP, CAPOT, X+"cache_embase", X+"ecrou_de_coupure", X+"lettres_du_capot"]+P("cosse", "f_t_de_cosse_plus", "f_t_de_cosse_moins")}
json.dump(T, open(R+"build_it.tab.txt", "w"), ensure_ascii=False, indent=1); print(len(E), "étapes", len(B), "achats", len(json.dumps(T, ensure_ascii=False))//1000, "ko")
# la page a ajouté depuis des champs que ce script ne connaît pas (« inputs » des étapes de fabrication, format) : repartir de l'onglet existant et n'y remplacer que ce qui change
if len(sys.argv) > 1:
    O = json.load(open(sys.argv[1])); O.update(buy=T["buy"], steps=T["steps"], flexible=T["flexible"], made={k: O["made"].get(k, v) for k, v in T["made"].items()}); json.dump(O, open(R+"build_it.tab.txt", "w"), ensure_ascii=False, indent=1); print("onglet existant mis à jour")
