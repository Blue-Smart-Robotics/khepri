# etat.py : B = tout ce qui est monte juste avant une ligne donnee de montage_complet.py (sans refaire les essais)
import sys
def etat(jusqu_a):
    s = open("/home/claude/work/montage/montage_complet.py").read(); i = s.index(jusqu_a); i = s.rindex("\n", 0, i); s = s[:i]
    s = s.replace("    R = {k: v for k, v in essai(mob, [e for e in env if e not in mob], pos, tait=True, seuil=.05)", "    env.extend([p for p in mob if p not in env]); return\n    R = {k: v for k, v in essai(mob, [e for e in env if e not in mob], pos, tait=True, seuil=.05)")
    s = "\n".join(l for l in s.split("\n") if not l.startswith(("for v in g(\"Vis_BusDC\")", "    b = boite(v[\"s\"]); x, z", "    RAP.append((\"9 Pose")))
    d = {"__name__": "etat"}; sys.argv = ["x"]; exec(compile(s, "etat", "exec"), d); return d
