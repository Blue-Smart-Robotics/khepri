const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, AlignmentType, LevelFormat, HeadingLevel, WidthType,
  ShadingType, BorderStyle, TableLayoutType, Footer, PageNumber, PageOrientation } = require("docx");
const FONT = "Arial";
const border = { style: BorderStyle.SINGLE, size: 4, color: "B7B7B7" };
const borders = { top: border, bottom: border, left: border, right: border };
const P = (t, o = {}) => new Paragraph({ spacing: { after: 100 }, ...o, children: Array.isArray(t) ? t : [new TextRun(t)] });
const B = (t) => new TextRun({ text: t, bold: true });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const LI = (t) => new Paragraph({ numbering: { reference: "puces", level: 0 }, spacing: { after: 60 }, children: Array.isArray(t) ? t : [new TextRun(t)] });
function table(cols, rows, sz = 17, boldCol = -1) {
  const widths = cols.map(c => c[1]);
  const cell = (txt, w, head, i, j) => new TableCell({ borders, width: { size: w, type: WidthType.DXA }, margins: { top: 50, bottom: 50, left: 80, right: 80 },
    shading: head ? { fill: "1F4E79", type: ShadingType.CLEAR, color: "auto" } : (i % 2 ? { fill: "F3F6FA", type: ShadingType.CLEAR, color: "auto" } : undefined),
    children: [new Paragraph({ children: [new TextRun({ text: String(txt), bold: head || j === boldCol, color: head ? "FFFFFF" : undefined, size: sz, font: FONT })] })] });
  return new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ tableHeader: true, children: cols.map((c, j) => cell(c[0], c[1], true, 0, j)) }),
      ...rows.map((r, i) => new TableRow({ cantSplit: true, children: r.map((t, j) => cell(t, widths[j], false, i, j)) }))] });
}
const C = [["#", 350], ["Désignation", 3300], ["Norme / réf.", 1700], ["Matière", 1500], ["Qté modèle", 950], ["À commander", 1300], ["Où", 4800]];
const R = [
  ["1", "Vis M4 × 6 tête bombée hexagonale creuse", "ISO 7380-1", "Inox A2", "16", "20", "6 barrettes de phase sur les bornes REDCUBE ; 6 barrettes DC sur la languette ; 4 fixations instrument sur le tableau de bord (dans le capot, avant-trous Ø3,5)."],
  ["2", "Vis M3 × 8 tête bombée hexagonale creuse", "ISO 7380-1", "Inox A2", "10", "15", "Fixation de la BSR Drive sur les 10 bossages du dissipateur (H2 à H12), taraudés M3 sur 6 mm."],
  ["3", "Rondelle isolante M3, Ø ext. 7, ép. 1 mm", "—", "Polycarbonate ou nylon", "10", "20", "Une sous chaque vis M3 de la Drive, entre la carte et le bossage (transparente, comme prévu)."],
  ["4", "Vis M2,5 × 6 tête fraisée 90° (Ø tête 5)", "ISO 10642", "Inox A2", "36", "45", "Tôles de l'octogone et plaque de fond : 30 dans des inserts M2,5, 6 dans les taraudages M2,5 des flancs du dissipateur."],
  ["5", "Insert taraudé M2,5, Ø ext. 3,6, longueur 4", "—", "Laiton", "30", "35", "Bossages de la plaque de fond et des tôles (type selon la matière : thermo-insert si imprimé, à sertir si tôle)."],
  ["6", "Vis M2 × 8 tête bombée hexagonale creuse", "ISO 7380-1", "Inox A2", "4", "6", "Assemblage plaque – PCB façade – capot (trous H101 à H104), têtes dans les lamages de la plaque."],
  ["7", "Insert taraudé M2, Ø ext. 3,2, longueur 3", "—", "Laiton", "4", "6", "Bossages du capot (reçoivent les 4 vis M2 × 8)."],
  ["8", "Vis M2 × 4 tête bombée", "McMaster 92095A451 ou ISO 7380 M2×4", "Inox A2", "3", "6", "Module écran AMOLED 1,75\" sur son entretoise."],
  ["9", "Écrou hexagonal mince M6", "DIN 439 / ISO 4035", "Laiton", "6", "8", "Barrettes de phase sur les goujons M6 des embases SurLok."],
  ["10", "Écrou hexagonal M8 (13 sur plats, h 6,5)", "ISO 4032", "Laiton", "2", "4", "Barrettes DC sur les goujons M8 des embases SurLok 8 mm (posé plat en bas)."],
];
const NS = [
  ["Bornes CMS Würth REDCUBE WP-SMBU 746600430 (M4, h 3, Ø7, 50 A)", "12 (+2)", "6 phases + 6 bus DC, soudées côté pile de la Drive."],
  ["Entretoises cuivre Ø9 / Ø6,4 × 6,9", "6", "Pièces usinées : sous les barrettes de phase, sur les goujons M6."],
  ["Barrettes cuivre de phase, ép. 2, larg. 7", "6", "Découpe (droite pour la phase du milieu, en biais pour les deux autres)."],
  ["Barrettes cuivre DC cintrées, ép. 3 (r int. 3)", "2", "Tôlerie cuivre : pliage à 90°, Ø8,5 pour le goujon, 3 × Ø4,5 pour les vis."],
];
const children = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun("Instrument KHEPRI — achats de visserie")] }),
  P([new TextRun({ text: "Relevé dans l'assemblage SolidWorks SmartKnob_KHEPRI_175_TDB (3 décembre 2026). Les quantités « à commander » comptent une réserve d'environ 20 % (au moins 2).", color: "444444" })]),
  H1("1. Visserie du commerce"),
  table(C, R, 17, 5),
  P([new TextRun({ text: "Une seule référence M4 × 6 sert aux barrettes et au tableau. Les dimensions sont celles des modèles CAO ; vérifier la longueur des vis M2,5 selon l'épaisseur réelle des tôles.", italics: true, size: 18 })], { spacing: { before: 80, after: 160 } }),
  H1("2. Pièces non standard liées (à commander ou à faire usiner)"),
  table([["Pièce", 5400], ["Qté", 1200], ["Remarque", 7300]], NS, 17),
  H1("3. Usinages du dissipateur liés à la visserie"),
  LI("10 taraudages M3 dans les bossages : avant-trou Ø2,5 sur 8,5 mm, taraudage sur 6 mm (vis M3 × 8 : 5,1 mm en prise)."),
  LI("6 taraudages M2,5 sur les flancs (vis M2,5 × 6 à travers les tôles), déjà au modèle."),
  H1("4. Pas encore modélisé — à compléter avant de commander"),
  LI("Fixation des 8 embases SurLok sur la plaque de fond (6 phases, 2 DC) : vis de bride ou écrou de panneau selon le plan Amphenol, attendu en même temps que les vrais STEP."),
  LI("Fixation du ventilateur 80 × 25 et des connecteurs Deutsch."),
  LI([B("Option à valider : "), new TextRun("rondelles élastiques (Belleville) sous les 12 vis M4 et les 8 écrous des liaisons de puissance, pour garder le serrage malgré les cycles thermiques. Elles ajoutent environ 0,5 mm sous la tête : il resterait environ 0,4 mm entre les têtes DC et l'écrou M8, et 0,5 mm de filet en moins dans les bornes.")]),
];
const doc = new Document({ creator: "Claude pour Antoine Masson", title: "Achats visserie instrument KHEPRI",
  styles: { default: { document: { run: { font: FONT, size: 21 } } }, paragraphStyles: [
    { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 34, bold: true, color: "1F4E79" }, paragraph: { spacing: { before: 0, after: 140 }, keepNext: true } },
    { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 26, bold: true, color: "1F4E79" }, paragraph: { spacing: { before: 260, after: 120 }, keepNext: true, outlineLevel: 0 } }] },
  numbering: { config: [{ reference: "puces", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 260 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 1000, bottom: 1000, left: 1000, right: 1000 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Achats visserie instrument KHEPRI — page ", size: 16, color: "777777" }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: "777777" })] })] }) },
    children }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync("Achats_visserie_instrument_KHEPRI.docx", b); console.log("ok"); });
