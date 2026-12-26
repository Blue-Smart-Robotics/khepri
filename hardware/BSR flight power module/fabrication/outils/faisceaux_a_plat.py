# -*- coding: utf-8 -*-
"""faisceaux_a_plat.py <sortie> : planches a l'echelle 1 des faisceaux poses a plat (longueur de coupe, broche 1, reference des connecteurs, sens de pose).
Le sens de chaque fiche vient de la 3D : repere (rangee 1->n, sortie des fils, repere de face) transporte le long du trace reel."""
import sys, os, json, math, pickle, textwrap, numpy as np
sys.path[:0] = ["/home/claude/work/cad3", "/home/claude/work/fab/outils"]; OUT = sys.argv[1]; sys.argv = [sys.argv[0]]
exec(open("/home/claude/work/cad3/cables.py").read().split('if __name__ == "__main__":')[0])
import harnais, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Rectangle, Polygon as Poly, Circle
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
C = pickle.load(open("/tmp/cables.pkl", "rb")); R = json.load(open(OUT+"/resume_cables.json")); FA = {q["nom"].split("_")[0]: q for q in json.load(open("/home/claude/work/cad3/cables/faisceaux.json"))}
for a in AUTO: CABLES[a["nom"]] = dict(C0=a["C0"], C1=a["C1"], fils=a["fils"], desc=a["desc"])
def bouts(nm):
    k = CABLES[nm]; w = np.mean([reech(x, np.linalg.norm(np.diff(x, axis=0), axis=1).sum()/200) [:200] for x in C[nm]["W"]], 0); o = []
    for K in (k["C0"], k["C1"]):
        if len(K.P) < 2 or not K.boites: o.append(None); continue
        e1 = un(K.e1); d = un(K.d); t = K.boites[1] if len(K.boites) > 1 else None          # repere de face : cote ou le boitier depasse le plus de la rangee de contacts
        if t is not None: f = K.e2 if abs(np.dot(K.e2, d)) < .5 else K.n
        else:
            b = K.boites[0]; q = b[5] if abs(np.dot(K.e2, d)) < .5 else None; f = (K.e2 if q[1] > -q[0] else -K.e2) if q else K.n
        f = un(np.asarray(f, float)-np.dot(f, d)*d); o.append(dict(e1=e1, d=d, f=f, haut=float(np.dot(e1, np.cross(f, d))) < 0, face="le verrou" if t is not None else "le grand côté"))          # f vers l'oeil, fils vers la droite : broche 1 en haut ?
    if all(o):          # transport parallele de A a B
        t = np.diff(w, axis=0); t = t/np.linalg.norm(t, axis=1)[:, None]; u = o[0]["e1"]-np.dot(o[0]["e1"], t[0])*t[0]; u = un(u)
        for x in t[1:]: u = un(u-np.dot(u, x)*x)
        e = o[1]["e1"]-np.dot(o[1]["e1"], t[-1])*t[-1]; e = un(e); an = math.degrees(math.atan2(np.dot(np.cross(u, e), t[-1]), np.dot(u, e))); o.append(an)
    return o
def ref(K): return "" if K is None else K.ref
CARTE = {"facade": "carte façade", "controle": "carte de contrôle", "pmp": "carte PMP", "drive": "BSR Drive", "rond": "carte ronde", "anneau": "anneau de LED"}
def lieu(r):
    if "." in r: b, j = r.split("."); return f"{j}, {CARTE.get(b, b)}"
    return r
PAS = {"GH": 1.25, "PH": 2.0, "EH": 2.5, "XH": 2.5, "Molex 51021": 1.25, "Molex 43025": 3.0, "Deutsch": 2.6, "Molex": 2.5}
def genre(t):
    for k, p in (("GHR", 1.25), ("PHR", 2.0), ("EHR", 2.5), ("XHP", 2.5), ("PC 4 broches", 2.54), ("51021", 1.25), ("43025", 3.0), ("DTM04", 4.0), ("Molex", 2.5)):
        if k in t: return k, p
    return None, 1.6
def dessine(ax, x0, y0, L, fils, A, B, tA, tB, o, coax=False):
    """fils = [(b0, b1, signal, awg, d, couleur, L)] ; L = longueur de coupe ; renvoie la demi-hauteur"""
    n = len(fils); gA, pA = genre(tA); gB, pB = genre(tB); inv = bool(o and o[0] and not o[0]["haut"]); h = (n-1)/2
    oA = sorted(range(n), key=lambda i: fils[i][0]); oB = sorted(range(n), key=lambda i: fils[i][1]); posA = {i: k for k, i in enumerate(oA)}; posB = {i: k for k, i in enumerate(oB)}
    s = -1 if inv else 1; ya = lambda i: y0+s*(h-posA[i])*pA; yb = lambda i: y0+s*(h-posB[i])*pB; m = 1.3
    for i, f in enumerate(fils):
        ax.plot(*zip(*[(x0+L*t, ya(i)+(y0+s*(h-posA[i])*m-ya(i))*min(1, t/.18)*(t < .5)+0*(t >= .5) if t < .5 else (y0+s*(h-posA[i])*m)*(1-min(1, max(0, (t-.6)/.4)))+yb(i)*min(1, max(0, (t-.6)/.4))) for t in np.linspace(0, 1, 60)]), color=f[5], lw=max(1.0, f[4]*1.6), solid_capstyle="butt", zorder=3)
        if f[5][0] > .85 and f[5][1] > .85: ax.plot([x0+L*.18, x0+L*.6], [y0+s*(h-posA[i])*m-f[4]*.33]*2, color=".6", lw=.3, zorder=4)
    for x, g, p, y, sg, e, br, q in ((x0, gA, pA, ya, -1, 0, 0, o[0] if o else None), (x0+L, gB, pB, yb, 1, 1, 1, o[1] if o else None)):
        ys = [y(i) for i in range(n)]
        if g: ax.add_patch(Rectangle((x-(8 if sg < 0 else 0), min(ys)-p*.9), 8, max(ys)-min(ys)+1.8*p, fc="#f3f0e6", ec="k", lw=.7, zorder=5))
        for i in range(n):
            t = str(fils[i][br]); ax.text(x+sg*(2.0 if g else 1.0), y(i), t, fontsize=4.4 if p < 1.5 else 5.5, ha="center" if g else ("right" if sg < 0 else "left"), va="center", zorder=6, weight="bold" if fils[i][br] == 1 else "normal")
        if g:
            i1 = min(range(n), key=lambda i: fils[i][br]); yy = y(i1); ax.add_patch(Poly([(x+sg*8.4, yy), (x+sg*10.6, yy+1.1), (x+sg*10.6, yy-1.1)], fc="#c0392b", ec="none", zorder=6))
    return max(pA, pB)*(h+1)
def planche(pdf, items, page, total):
    fig = plt.figure(figsize=(297/25.4, 210/25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.axis("off")
    ax.text(12, 199, "Faisceaux à plat, échelle 1", fontsize=13, weight="bold", va="center"); ax.text(12, 193, "Imprimer sans mise à l'échelle et contrôler la règle de 100 mm. Triangle rouge : broche 1.", fontsize=7, color=".3", va="center"); ax.text(285, 199, f"{page} / {total}", fontsize=8, ha="right", va="center")
    ax.plot([185, 285], [192, 192], "k", lw=.8); [ax.plot([185+10*i]*2, [192, 194 if i % 5 else 195.2], "k", lw=.6) for i in range(11)]; ax.text(180, 192.5, "100 mm", fontsize=6.5, ha="right", va="center")
    ax.text(12, 5, "« Grand côté » : face du boîtier la plus éloignée de la rangée de contacts. Sens relevés sur le modèle 3D ; avant de sertir une série, essayer un premier faisceau sur les cartes.", fontsize=6.3, color=".3", va="center")
    for (y, it) in items: it(ax, y)
    pdf.savefig(fig); plt.close(fig)
def bloc(key):
    nm = next(k for k in R if k.startswith(key+"_")); Lc, tA, tB, rem = R[nm]; tube = key[0] == "T"
    if key == "N1": return None
    k = CABLES[nm]; fils = [(f[0], f[1], f[2], f[3], f[4], f[5]) for f in k["fils"]]; o = bouts(nm); hp = None
    if key == "W03": hp = CABLES["W14_Haut_parleur"]["fils"]
    n = len(fils)+(2 if hp else 0); pmax = max(genre(tA)[1], genre(tB)[1]); hd = pmax*(n+1)/2
    l1 = f"{harnais.NOMS.get(key, 'Tube '+key)}"; notes = []
    ou = lambda K, t: f"{lieu(K.ref)}. {t}." if "." in K.ref and K.ref.split(".")[0] in CARTE else f"{t}."; notes += ["A : "+ou(k["C0"], tA), "B : "+ou(k["C1"], tB)]
    if len(o) == 3 and key != "W18":
        c = "même côté" if True else ""; an = int(round(o[2]/15.0)*15)
        droit = [f[1] for f in sorted(fils, key=lambda f: f[0])]; croit = droit == sorted(droit); vA = "visible"; mB = o[1]["haut"]          # en B les fils sortent a gauche : haut = broche 1 en haut quand la face repere est visible et les fils a DROITE
        hautB_visible = not o[1]["haut"]; hautA = o[0]["haut"]; memes = (hautB_visible == hautA) if croit else (hautB_visible != hautA)
        notes.append(f"Sens : posé à plat, {o[0]['face']} du boîtier A est dessus, {o[1]['face']} du boîtier B est {'dessus aussi' if memes else 'dessous'}. En place, " + (f"B est tourné de {abs(an)}° par rapport à A." if an else "pas de torsion."))
    sig = "   ".join(f"{f[0]}→{f[1]} {f[2]}" for f in fils)+("   haut-parleur +→7   haut-parleur −→8" if hp else ""); notes.append(("Broches A→B : "+sig) if not tube and len(fils) > 1 else ("Fil : "+sig if not tube else "Tube silicone 1,6 × 3,2 mm"))
    if rem and not tube: notes.append(rem[0].upper()+rem[1:]+".")
    L_ = [z for t in notes for z in textwrap.wrap(t, 170)]; H = 9+2*hd+4+3.1*len(L_)+(9 if hp else 6)
    def tr(ax, y):
        yc = y-9-hd; x0 = 30; jauges = {}
        for f in fils: jauges.setdefault(f[3], []).append(f)
        ax.text(12, y-3, l1, fontsize=9.5, weight="bold", va="center"); ax.text(285, y-3, f"coupe {Lc} mm" + ("" if tube else "    "+", ".join(f"{len(v_)+(2 if hp and a == 30 else 0)} × AWG {a}" if a else "coaxial 1,13" for a, v_ in sorted(jauges.items()))), fontsize=8, ha="right", va="center")
        if tube: ax.add_patch(Rectangle((x0, yc-1.6), Lc, 3.2, fc="#dfe9ee", ec="k", lw=.7)); ax.plot([x0, x0+Lc], [yc, yc], color=".5", lw=.4, ls="--")
        else:
            F_ = list(fils)
            if hp:          # Y : 6 fils vers J102, 2 vers le haut-parleur
                h_ = dessine(ax, x0, yc, Lc, F_, None, None, "PHR", "GHR", o)
                for j, f in enumerate(hp):
                    s = -1 if not o[0]["haut"] else 1; yy = yc-s*(5.0*1.25/2+1.25*(j+1)); ax.plot([x0-6, x0+8, x0+.18*Lc, x0+.6*Lc, x0+Lc], [yc-s*(9+2*j)]*2+[yc-s*(3.25+1.3*(j+1))]*2+[yy], color=f[5], lw=1.2, zorder=3); ax.text(x0-7, yc-s*(9+2*j), "HP "+"+−"[j], fontsize=5.5, ha="right", va="center")
                ys = [yc-s*(5.0*1.25/2+1.25*(j+1)) for j in (0, 1)]; Y_ = [yc+(2.5-i)*1.25*s for i in range(8)]; ax.add_patch(Rectangle((x0+Lc, min(Y_)-1.1), 8, max(Y_)-min(Y_)+2.2, fc="#f3f0e6", ec="k", lw=.7, zorder=7)); [ax.text(x0+Lc+2, q, str(i+1), fontsize=4.4, ha="center", va="center", zorder=8, weight="bold" if not i else "normal") for i, q in enumerate(Y_)]
            else: dessine(ax, x0, yc, Lc, F_, None, None, tA, tB, o)
        yq = yc-hd-1.5-(3 if hp else 0); ax.annotate("", (x0, yq), (x0+Lc, yq), arrowprops=dict(arrowstyle="<->", lw=.6, shrinkA=0, shrinkB=0)); ax.text(x0+Lc/2, yq, f" {Lc} ", fontsize=6.5, ha="center", va="center", bbox=dict(fc="w", ec="none", pad=.4)); jj = lambda K: K.ref.split(".")[1] if K.ref.split(".")[0] in CARTE else ""; ax.text(16, yc+(1.2 if jj(k["C0"]) else 0), "A", fontsize=9, weight="bold", color=".35", va="center", ha="center"); ax.text(16, yc-2.4, jj(k["C0"]), fontsize=6.5, ha="center", va="center"); xb = x0+Lc+16; ax.text(xb, yc+(1.2 if jj(k["C1"]) else 0), "B", fontsize=9, weight="bold", color=".35", va="center", ha="center"); ax.text(xb, yc-2.4, jj(k["C1"]), fontsize=6.5, ha="center", va="center")
        for i, t in enumerate(L_): ax.text(12, yq-4.4-3.1*i, t, fontsize=6.6, va="center", color=".12")
        ax.plot([12, 285], [y-H+3.5]*2, color=".8", lw=.5)
    return H+(3 if hp else 0), tr
def nappe(H=34):
    def tr(ax, y):
        q = FA["N1"]; ax.text(12, y-3, "N1 Nappe de la dalle ronde, 31 voies au pas de 0,3 mm", fontsize=9.5, weight="bold", va="center"); ax.text(285, y-3, "fournie avec la dalle", fontsize=8, ha="right", va="center"); ax.add_patch(Rectangle((30, y-20), q["L"], 9.9, fc="#d9a441", ec="k", lw=.7)); ax.text(30+q["L"]+3, y-15, f"{q['L']:.0f} mm dans le modèle. Repliée une fois, contacts côté circuit, vers J3 de la carte ronde (Hirose FH26-31S).", fontsize=6.6, va="center"); ax.text(28, y-15, "dalle", fontsize=6.6, ha="right", va="center"); ax.plot([12, 285], [y-H+6]*2, color=".8", lw=.5)
    return H, tr
ORD = sorted(FA.values(), key=lambda q: (q["nom"][0] == "T", q["nom"][:2] == "N1", q["nom"]))
B = [bloc(q["nom"].split("_")[0]) if q["nom"][:2] != "N1" else nappe() for q in ORD]
P_, y, cur = [], 187, []
for H, tr in B:
    if y-H < 8: P_.append(cur); y, cur = 187, []
    cur.append((y, tr)); y -= H
P_.append(cur); f = OUT+"/cables/Faisceaux_a_plat_echelle_1.pdf"
with PdfPages(f) as pdf: [planche(pdf, it, i+1, len(P_)) for i, it in enumerate(P_)]
print(len(B), "faisceaux et tubes,", len(P_), "pages", os.path.getsize(f)//1000, "ko")
