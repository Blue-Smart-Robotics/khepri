"""r13b : D118 decale a droite (reference de C132) puis courtyard de J106 en L (degage D103), en editant le texte
de la carte et de la bibliotheque (supprimer des formes d'empreinte via pcbnew fait planter le script). Arguments : carte lib"""
import sys, re, uuid, os, subprocess
CARTE, LIB = sys.argv[1], sys.argv[2]
if len(sys.argv) < 4:
    import pcbnew
    b = pcbnew.LoadBoard(CARTE); FM = pcbnew.FromMM
    d = b.FindFootprintByReference("D118"); d.SetPosition(pcbnew.VECTOR2I(FM(167.0), FM(120.5)))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(CARTE, b); print("D118 deplacee", flush=True)
    sys.exit(0)
CY = [(-3.6, 1.35), (6.4, 1.35), (6.4, -1.35), (3.6, -1.35), (3.6, -3.6), (-1.0, -3.6), (-1.0, -1.35), (-3.6, -1.35)]
def lignes(pts, layer, ind):
    s = ""
    for i in range(len(pts)):
        a, c = pts[i], pts[(i + 1) % len(pts)]
        s += (f'\n{ind}(fp_line\n{ind}\t(start {a[0]:.4f} {a[1]:.4f})\n{ind}\t(end {c[0]:.4f} {c[1]:.4f})\n{ind}\t(stroke\n{ind}\t\t(width 0.05)\n'
              f'{ind}\t\t(type default)\n{ind}\t)\n{ind}\t(layer "{layer}")\n{ind}\t(uuid "{uuid.uuid4()}")\n{ind})')
    return s
def purge(t, layer, ind):
    pat = r'\n' + ind + r'\(fp_line\n(?:' + ind + r'\t.*\n)*?' + ind + r'\t\(layer "' + re.escape(layer) + r'"\)\n(?:' + ind + r'\t.*\n)*?' + ind + r'\)'
    bl = re.findall(pat, t)
    for x in bl: t = t.replace(x, "")
    return t, len(bl)
# bibliotheque
fn = os.path.join(LIB, "Pastilles_Faisceau_USB_C_6.kicad_mod"); t = open(fn, encoding="utf-8").read()
t, n = purge(t, "F.CrtYd", "\t")
t = t.replace("\n\t(attr through_hole)", "\n\t(attr through_hole)" + lignes(CY, "F.CrtYd", "\t"), 1)
open(fn, "w", encoding="utf-8").write(t); print("lib J106 : courtyard", n, "->", len(CY))
# carte : bloc de l'empreinte J106 (face arriere : y du bloc = -y bibliotheque)
t = open(CARTE, encoding="utf-8").read()
k = t.find('(property "Reference" "J106"'); a = t.rfind("\n\t(footprint ", 0, k)
d = 0; j = a + 1
while True:
    c = t[j]
    if c == "(": d += 1
    elif c == ")":
        d -= 1
        if d == 0: break
    j += 1
blk = t[a:j + 1]
at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)', blk); x0, y0 = float(at.group(1)), float(at.group(2))
nb, n = purge(blk, "B.CrtYd", "\t\t")
# dans la carte, les coordonnees des formes d'empreinte sont relatives a l'empreinte (non tournee ; face arriere : y miroir de la bibliotheque)
nb = nb.replace("\n\t\t(attr through_hole)", "\n\t\t(attr through_hole)" + lignes([(x, -y) for x, y in CY], "B.CrtYd", "\t\t"), 1)
t = t[:a] + nb + t[j + 1:]
open(CARTE, "w", encoding="utf-8").write(t); print("carte J106 : courtyard", n, "->", len(CY), "origine", x0, y0, flush=True)
