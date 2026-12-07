"""r16 : PCB de la carte de contrôle remis en parité avec le schéma (après outils_pile/ctrl_sch_r16.py), pcbnew KiCad 9.

Équivalent ciblé de « Mettre à jour le PCB depuis le schéma », sans toucher au placement ni au routage :
- chemin (lien symbole) de chaque empreinte d'après la netlist du schéma ;
- nets des pastilles d'après la netlist : un net dont toutes les pastilles changent de nom est renommé (pistes, vias et
  zones suivent) ; sinon la pastille seule change de net ;
- HD2, HD4, HD7, HM1, HM2 hors nomenclature (comme leurs symboles) ; J29 : nom de bibliothèque Connector_JST ;
- J3C renommé J31.
Arguments : e_dolly.kicad_pcb  netlist.net (kicad-cli sch export netlist --format kicadsexpr)"""
import pcbnew, sys, re
PCB, NET = sys.argv[1], sys.argv[2]

def parse(s):
    st = [[]]; i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in " \t\r\n": i += 1
        elif c == "(": st.append([]); i += 1
        elif c == ")": x = st.pop(); st[-1].append(x); i += 1
        elif c == '"':
            j = i + 1; buf = []
            while s[j] != '"':
                if s[j] == "\\": buf.append(s[j + 1]); j += 2
                else: buf.append(s[j]); j += 1
            st[-1].append(buf and "".join(buf) or ""); i = j + 1
        else:
            j = i
            while j < n and s[j] not in ' \t\r\n()"': j += 1
            st[-1].append(s[i:j]); i = j
    return st[0][0]
def find(node, key): return [c for c in node if isinstance(c, list) and c and c[0] == key]
def one(node, key):
    r = find(node, key); return r[0] if r else None

t = parse(open(NET, encoding="utf-8").read())
comps = {}
for c in find(one(t, "components"), "comp"):
    ref = one(c, "ref")[1]
    sp = one(c, "sheetpath"); ts = one(c, "tstamps")
    comps[ref] = (one(sp, "tstamps")[1] + ts[1]).replace("//", "/")
pin2net = {}
for n in find(one(t, "nets"), "net"):
    name = one(n, "name")[1]
    for nd in find(n, "node"):
        pin2net[(one(nd, "ref")[1], one(nd, "pin")[1])] = name

b = pcbnew.LoadBoard(PCB)
FP = {f.GetReference(): f for f in b.GetFootprints()}
if "J3C" in FP and "J31" not in FP:          # J3C (r08) -> J31 : KiCad tient une référence finie par une lettre pour non annotée
    FP["J3C"].SetReference("J31"); FP = {f.GetReference(): f for f in b.GetFootprints()}; print("J3C renommé J31")
print("empreintes sans symbole :", sorted(r for r in FP if r not in comps and not r.startswith(("REF", "kibuzzard", "G***"))))
print("symboles sans empreinte :", sorted(r for r in comps if r not in FP and not r.startswith("#")))

npath = 0
for ref, path in comps.items():
    if ref in FP:
        FP[ref].SetPath(pcbnew.KIID_PATH(path)); npath += 1

def get_net(name):
    n = b.FindNet(name)
    if n is None or n.GetNetCode() <= 0:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); n = b.FindNet(name)
    return n

# changements voulus, pastille par pastille (clé = (référence, rang de la pastille) : les objets SWIG ne se comparent pas)
PADS = {}
for f in b.GetFootprints():
    for i, p in enumerate(f.Pads()): PADS[(f.GetReference(), i)] = p
want = {}      # clé -> (réf, numéro, ancien, nouveau)
by_old = {}    # ancien nom -> {nouveaux noms}
for (ref, i), p in PADS.items():
    if ref not in comps: continue
    k = (ref, p.GetNumber())
    if k not in pin2net: continue
    new, old = pin2net[k], p.GetNetname()
    if new != old:
        want[(ref, i)] = (ref, p.GetNumber(), old, new)
        by_old.setdefault(old, set()).add(new)

renamed, moved = [], []
for old, news in by_old.items():
    if old == "" or len(news) != 1: continue
    new = next(iter(news))
    keys_old = [k for k, p in PADS.items() if p.GetNetname() == old]
    if not all(k in want and want[k][3] == new for k in keys_old): continue
    if any(p.GetNetname() == new for p in PADS.values()): continue   # nom déjà porté par d'autres pastilles : pas un renommage
    nn = get_net(new)
    cnt = 0
    for k in keys_old: PADS[k].SetNet(nn); want.pop(k, None)
    for tr in b.GetTracks():
        if tr.GetNetname() == old: tr.SetNet(nn); cnt += 1
    for z in b.Zones():
        if z.GetNetname() == old: z.SetNet(nn); cnt += 1
    renamed.append(f"{old} -> {new} ({len(keys_old)} pastilles, {cnt} pistes / vias / zones)")
for k, (ref, num, old, new) in want.items():
    PADS[k].SetNet(get_net(new)); moved.append(f"{ref}.{num} : {old or '(aucun)'} -> {new}")
print("RENOMMES", len(renamed)); [print("  ", r) for r in renamed]
print("PASTILLES", len(moved)); [print("  ", m) for m in moved]

for ref in ("HD2", "HD4", "HD7", "HM1", "HM2"):
    if ref in FP: FP[ref].SetExcludedFromBOM(True)
if "J29" in FP:
    FP["J29"].SetFPID(pcbnew.LIB_ID("Connector_JST", "JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical"))
pcbnew.SaveBoard(PCB, b)
print("RESULT OK", npath, "chemins", len(renamed), "nets renommes", len(moved), "pastilles", flush=True)
