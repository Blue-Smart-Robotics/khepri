const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType, LevelFormat,
  HeadingLevel, WidthType, ShadingType, BorderStyle, PageBreak, Footer, PageNumber, TableLayoutType } = require("docx");
const D = JSON.parse(fs.readFileSync("data.json", "utf8"));
const FONT = "Arial";
const W = 9638; // A4 - 2 x 2 cm
const border = { style: BorderStyle.SINGLE, size: 4, color: "B7B7B7" };
const borders = { top: border, bottom: border, left: border, right: border };
const P = (t, o = {}) => new Paragraph({ spacing: { after: 100 }, ...o, children: Array.isArray(t) ? t : [new TextRun(t)] });
const B = (t) => new TextRun({ text: t, bold: true });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const LI = (t, lvl = 0) => new Paragraph({ numbering: { reference: "puces", level: lvl }, spacing: { after: 60 }, children: Array.isArray(t) ? t : [new TextRun(t)] });
const NUM = (t) => new Paragraph({ numbering: { reference: "etapes", level: 0 }, spacing: { after: 80 }, children: Array.isArray(t) ? t : [new TextRun(t)] });
const CHK = (t) => new Paragraph({ spacing: { after: 70 }, children: [new TextRun("☐  "), ...(Array.isArray(t) ? t : [new TextRun(t)])] });
function table(cols, rows, opts = {}) {
  const sz = opts.size || 17;
  const cell = (txt, w, head, fill) => new TableCell({
    borders, width: { size: w, type: WidthType.DXA }, margins: { top: 50, bottom: 50, left: 80, right: 80 },
    shading: head ? { fill: "1F4E79", type: ShadingType.CLEAR, color: "auto" } : (fill ? { fill, type: ShadingType.CLEAR, color: "auto" } : undefined),
    children: [new Paragraph({ children: [new TextRun({ text: String(txt), bold: !!head, color: head ? "FFFFFF" : undefined, size: sz, font: FONT })] })] });
  const widths = cols.map(c => c[1]);
  return new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ tableHeader: true, children: cols.map(c => cell(c[0], c[1], true)) }),
      ...rows.map((r, i) => new TableRow({ cantSplit: true, children: r.map((t, j) => cell(t, widths[j], false, opts.fill ? opts.fill(r) : (i % 2 ? "F3F6FA" : undefined))) }))]
  });
}
const img = (f, w, h, wcm) => { const wpx = Math.round(wcm / 2.54 * 96); return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 },
  children: [new ImageRun({ type: "png", data: fs.readFileSync(f), transformation: { width: wpx, height: Math.round(wpx * h / w) },
    altText: { title: f, description: f, name: f } })] }); };
const cap = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: t, italics: true, size: 18, color: "555555" })] });

const shortRefs = D.rows.filter(r => /COURT-CIRCUIT/.test(r.act) || r.ref === "J1");
const children = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun("BSR Drive instrument KHEPRI — reprise du routage r05")] }),
  P([new TextRun({ text: "À l'attention de Halil — ce qu'il reste à faire dans KiCad après les déplacements de composants et le nouveau bus DC. 2 décembre 2026.", color: "444444" })]),
  P([B("Fichier : "), new TextRun("dépôt bluesmart-robotics/khepri, hardware/BSR flight power module/bsr_drive_instrument/bsr_drive_instrument.kicad_pcb (révision r05, commit 09e8334). Ne pas partir de bsr-v3.7 : la carte de l'instrument est une copie modifiée.")]),

  H1("1. Ce qui a changé en r05"),
  LI([B("25 composants déplacés "), new TextRun("de 0,1 à 5,5 mm pour sortir des zones de vissage de la carte sur le dissipateur : rondelle isolante M3×7×1 côté F (exclusion r 4,0 mm autour de H2 à H12) et tête de vis M3 côté B (r 3,25 mm). Exceptions : C79, posé sur la languette, et J1 (USB-C), décalé de 2,5 mm le long du bord.")]),
  LI([B("Routage d'origine conservé : "), new TextRun("aucune piste ni via n'a été modifié. Le chevelu relie les anciennes pistes aux nouvelles pastilles. "), B("27 liaisons non connectées"), new TextRun(" et "), B("22 courts-circuits"), new TextRun(" sont créés exprès, tous listés plus bas.")]),
  LI([B("Bus DC : "), new TextRun("languette de 16 mm au bout opposé au XT90 ; par polarité, 3 bornes CMS Würth REDCUBE 746600430 (M4, h 3, 50 A) en triangle, sur la face B (JDC1 à JDC3 en PGND, JDC4 à JDC6 en DCBUS) ; zones PGND/DCBUS sur les 4 couches et 111 vias de couture.")]),
  LI([B("Remplissages : "), new TextRun("non recalculés. Seules les zones SH_C_2 et SH_C_3 (Top) et VCC (Layer Power) ont été dégagées localement autour des pastilles d'un autre net.")]),

  H1("2. Comment retrouver les déplacements dans KiCad"),
  NUM("Ouvrir bsr_drive_instrument.kicad_pcb et afficher la couche User.Comments (Cmts.User)."),
  NUM("Chaque composant déplacé y a : le contour de ses anciennes pastilles, une flèche de l'ancienne vers la nouvelle position et une étiquette (« C85 r05 : 2,0 mm »). Tout est dans le groupe « r05_deplacements »."),
  NUM("Activer le chevelu : il relie les extrémités des anciennes pistes aux nouvelles pastilles."),
  NUM("Lancer le DRC et filtrer « Éléments non connectés » et « Court-circuit » : ce sont les listes des sections 5 et 6."),
  NUM("Une fois tout routé, sélectionner le groupe r05_deplacements et le supprimer."),
  img("r05_deplacements.png", 2090, 1595, 12.5),
  cap("Vue d'ensemble : pointillés rouges = ancienne position, vert = nouvelle ; disques roses = exclusions ; en orange (face B) les 6 bornes du bus DC sur la languette."),

  new Paragraph({ children: [new PageBreak()] }),
  H1("3. Composants déplacés : à faire pour chacun"),
  P("Déplacement en mm dans le repère KiCad (X vers la droite, Y vers le bas). Face F = côté MOSFET et dissipateur ; face B = côté pile de cartes."),
  table([["Réf.", 650], ["Valeur", 1050], ["Face", 1050], ["Trou", 650], ["dx / dy", 1150], ["Nets", 1550], ["À faire", 3538]],
    D.rows.map(r => [r.ref, r.val, r.face, r.trou, r.dep, r.nets, r.act]),
    { size: 16, fill: (r) => /COURT-CIRCUIT|Refaire tout/.test(r[6]) ? "FDE9E7" : undefined }),
  P([new TextRun({ text: "Lignes en rouge : à traiter en premier (courts-circuits ou reprise complète).", italics: true, size: 18 })], { spacing: { before: 80, after: 160 } }),

  H1("4. Points particuliers"),
  H2("4.1 J1 — USB-C"),
  LI("Décalé de +2,5 mm en Y pour que le surmoulage de la fiche USB-C (environ 12,4 mm de large) ne vienne pas contre la tête de la vis H10."),
  LI("Toutes ses pistes sont à refaire : D+/D− (USB1_1_P/N) en paire, CC1/CC2 (NetJ1_A5/B5) vers les résistances 5,1 kΩ, GND des 4 pattes de blindage SH1 à SH4."),
  LI([B("Les pastilles A4/B9 (VBUS) et A8/B8 n'ont pas de net "), new TextRun("dans la version de la carte. À vérifier dans le schéma : VBUS doit sans doute aller à la protection ou au régulateur 5 V.")]),
  LI("Les 2 trous non métallisés et les 4 pattes de blindage tombent maintenant dans le plan VCC (Layer Power). Le remplissage a été dégagé localement ; refaire le remplissage de ce plan seulement si sa connectivité reste bonne (voir 4.4)."),
  H2("4.2 C79 sur la languette"),
  LI("La rangée de 10 µF C76 à C79, collée à H9, n'avait plus de place. C79 est posé sur la languette côté F, à cheval sur la séparation PGND (Y < 105,6) / DCBUS (Y > 106,6), à l'entrée du bus DC. Il est déjà relié par les zones."),
  LI("Supprimer ses anciennes pistes et vias, devenus inutiles près de H9. Si tu préfères un découplage local près des MOSFET, il faut libérer de la place dans la rangée en décalant C76 à C78 vers la gauche."),
  H2("4.3 Bus DC : bornes JDC1 à JDC6"),
  LI("Empreinte provisoire « BSR_Instrument:REDCUBE_WP-SMBU_M4_D7_SMT » : pastille CMS Ø8 sur B.Cu, trou métallisé Ø4,5 au centre (passage de la vis, liaison des couches). À caler sur le dessin de pastille Würth 746600430 (CMS, filetage traversant)."),
  LI("Positions (mm, KiCad) : JDC1 (229,75 ; 85,03), JDC2 (229,75 ; 96,53), JDC3 (221,75 ; 90,78) en PGND ; JDC4 (229,75 ; 113,53), JDC5 (229,75 ; 125,03), JDC6 (221,75 ; 119,28) en DCBUS. Ne pas les déplacer : elles sont alignées sur les barrettes et sur les écrous des embases SurLok."),
  LI("Vérifier le passage du courant entre le XT90 et la languette sur toute la longueur de la carte. Environ 143 A sont estimés ; les bornes tiennent 3 × 50 A = 150 A par polarité. Il faut que les plans et les pistes larges qui y mènent suivent aussi."),
  LI("Les zones de la languette (Languette_PGND, Languette_DCBUS et leurs versions internes) ont une isolation de 0,5 mm et une connexion pleine (pas de rayons thermiques)."),
  img("busdc.png", 1640, 777, 14),
  cap("Barrettes cuivre cintrées vissées sur les 3 bornes M4 de chaque polarité (modèle SolidWorks)."),
  H2("4.4 Remplissages et DRC"),
  LI([B("Ne pas faire « Remplir toutes les zones » "), new TextRun("sans vérifier : sur cette carte importée d'Altium, un remplissage complet casse la liaison des plans VCC et GND (13 non connectés constatés en r04). Remplir zone par zone, en commençant par SH_C_2, SH_C_3 et VCC, et contrôler le nombre de non connectés à chaque fois.")]),
  LI("Le DRC compte 1721 violations, toutes sévérités confondues (1671 en r04). L'essentiel vient d'Altium : isolation 0,2 mm des pistes contre des zones à 0,5 mm, pont de masque de soudure, empreintes absentes de la bibliothèque. Les nouvelles sont les courts-circuits et pistes en l'air ci-dessous."),
  LI("Les zones d'exclusion r 4,0 / r 3,25 ne sont pas signalées par le DRC : les empreintes importées n'ont pas de contour de courtyard. Pour en profiter, ajouter les courtyards ou garder la vue d'ensemble comme référence."),
  H2("4.5 Restes mécaniques à trancher"),
  LI("J2 (connecteur 6 broches, face F) et un condensateur 1210 touchent toujours le relief du dissipateur : ne pas les monter (DNP), ou creuser une poche dans le relief."),
  LI("Les trous H1 à H12 sont non métallisés (Ø3,4, sans net) : une vis métallique ne relie donc aucun net au dissipateur. Garder cette règle si tu touches aux trous. H1 n'a pas de bossage en face : pas de vis à cet endroit."),

  new Paragraph({ children: [new PageBreak()] }),
  H1("5. Courts-circuits créés exprès (à lever en premier)"),
  P("Pastilles déplacées posées sur une piste d'un autre net, faute d'emplacement libre. Ce sont 22 entrées du DRC (type « Court-circuit ») :"),
  ...D.sh.map(s => LI([new TextRun({ text: s, size: 18 })])),
  H1("6. Liaisons non connectées (27)"),
  P("Chaque ligne relie un bout d'ancienne piste (ou une autre pastille du même net) à la nouvelle position d'une pastille :"),
  ...D.unc.map(s => LI([new TextRun({ text: s, size: 18 })])),

  H1("7. Visserie (pour info : prévue dans la CAO)"),
  table([["Usage", 2700], ["Vis / pièce", 2600], ["Qté", 600], ["Remarque", 3738]], [
    ["Fixation de la Drive sur le dissipateur (H2 à H12)", "Vis M3×8 ISO 7380 (tête bombée basse Ø5,7)", "10", "Sur rondelle isolante M3×7×1 côté F. 5,1 mm en prise : bossages percés Ø2,5 sur 8,5 mm et taraudés M3 sur 6 mm."],
    ["Rondelles isolantes sous la Drive", "Rondelle M3×7×1 transparente", "10", "Une par vis, entre la carte et le bossage."],
    ["Barrettes de phase sur les bornes de la Drive", "Vis M4×6 ISO 7380 (Ø7,6)", "6", "Barrette de 2 mm + borne REDCUBE h3 : la pointe s'arrête dans le trou de la carte."],
    ["Barrettes DC sur les bornes de la languette", "Vis M4×6 ISO 7380 (Ø7,6)", "6", "Barrette de 3 mm : la pointe arrive au ras de la carte. Tête 0,9 mm sous l'écrou M8."],
    ["Barrettes de phase sur les goujons des embases", "Écrou M6 mince DIN 439, laiton", "6", "Goujon M6 de l'embase SurLok de phase."],
    ["Barrettes DC sur les goujons des embases", "Écrou M8 laiton", "2", "Posé plat en bas, contre la partie verticale de la barrette."],
    ["Bornes CMS", "Würth REDCUBE 746600430 (M4, h3, Ø7, 50 A)", "12", "6 phases + 6 bus DC."],
  ], { size: 16 }),

  H1("8. Liste de contrôle avant de renvoyer la carte"),
  CHK("Les 22 courts-circuits de la section 5 sont levés (pistes déviées)."),
  CHK("Les 27 liaisons de la section 6 sont routées ; plus aucun élément non connecté."),
  CHK("J1 : USB routé, VBUS et A8/B8 vérifiés dans le schéma."),
  CHK("Empreinte des bornes JDC calée sur le dessin Würth ; passage des 150 A vérifié du XT90 à la languette."),
  CHK("Remplissages refaits zone par zone, sans perte de connectivité des plans."),
  CHK("Aucun composant remis dans les cercles d'exclusion (vue d'ensemble, section 2)."),
  CHK("J2 et le condensateur 1210 contre le relief : décision prise (DNP ou poche)."),
  CHK("Groupe r05_deplacements supprimé, révision passée à r06, export STEP pour le contrôle dans SolidWorks."),
];

const doc = new Document({
  creator: "Claude pour Antoine Masson", title: "BSR Drive instrument — reprise du routage r05",
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 36, bold: true, color: "1F4E79" }, paragraph: { spacing: { before: 0, after: 160 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 28, bold: true, color: "1F4E79" }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 23, bold: true, color: "2E75B6" }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ] },
  numbering: { config: [
    { reference: "puces", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 260 } } } },
                                   { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1000, hanging: 260 } } } }] },
    { reference: "etapes", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 300 } } } }] } ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
      new TextRun({ text: "BSR Drive instrument — reprise du routage r05 — page ", size: 16, color: "777777" }),
      new TextRun({ children: [PageNumber.CURRENT], size: 16, color: "777777" })] })] }) },
    children }]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync("BSR_Drive_r05_reprise_routage_Halil.docx", b); console.log("ok"); });
