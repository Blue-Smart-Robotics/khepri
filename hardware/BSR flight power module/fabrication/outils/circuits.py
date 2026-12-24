# -*- coding: utf-8 -*-
"""circuits.py <dossier du module> <cartes.json> <dossier de sortie> : gerbers + percages (zip), plans d'implantation (PDF).
   KICAD_CLI = commande kicad-cli (defaut : kicad-cli)"""
import json, os, sys, subprocess, shlex, zipfile, tempfile, shutil
M, CJ, OUT = sys.argv[1].rstrip("/")+"/", sys.argv[2], sys.argv[3]; CLI = shlex.split(os.environ.get("KICAD_CLI", "kicad-cli")); D = json.load(open(CJ, encoding="utf-8")); TMP = os.environ.get("TMPDIR_CARTES", tempfile.gettempdir())
def go(*a):
    r = subprocess.run([*CLI, *a], capture_output=True, text=True)
    if r.returncode: print(r.stdout[-400:], r.stderr[-400:]); raise SystemExit(1)
seul = sys.argv[4:]
for n, o in D.items():
    if seul and n not in seul: continue
    p = M+o["fichier"]; d = os.path.join(OUT, n); os.makedirs(d, exist_ok=True); g = os.path.join(TMP, "gerber_"+n); shutil.rmtree(g, ignore_errors=True); os.makedirs(g)
    cu = ["F.Cu"]+[f"In{i}.Cu" for i in range(1, o["couches"]-1)]+["B.Cu"]
    go("pcb", "export", "gerbers", "--layers", ",".join(cu+["F.Paste", "B.Paste", "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "Edge.Cuts"]), "--subtract-soldermask", "-o", g+"/", p)
    go("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", "-o", g+"/", p)
    F = sorted(os.listdir(g)); z = os.path.join(d, n+"_gerbers.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as h:
        for f in F:
            i = zipfile.ZipInfo(f, (2026, 12, 24, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; h.writestr(i, open(os.path.join(g, f), "rb").read())
    for c, l, m in (("dessus", "F.Fab,F.Silkscreen,F.Mask,Edge.Cuts", []), ("dessous", "B.Fab,B.Silkscreen,B.Mask,Edge.Cuts", ["--mirror"])):
        go("pcb", "export", "pdf", "--mode-single", "--black-and-white", "--cdnp", "--ev", "--layers", l, *m, "-o", os.path.join(d, f"{n}_implantation_{c}.pdf"), p)
    print(n, len(F), "fichiers", os.path.getsize(z)//1024, "ko")
