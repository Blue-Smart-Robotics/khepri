"""Compte la visserie de l'assemblage (tous niveaux) : vis, ecrous, rondelles, inserts, entretoises, bornes."""
import win32com.client, pythoncom, json, re
from win32com.client import VARIANT
from collections import Counter, defaultdict
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
K = re.compile(r"^(Vis|Ecrou|Rondelle|Insert|Entretoise|REDCUBE|Goujon|Ressort|Clip|Ecrou)", re.I)
cnt = Counter(); where = defaultdict(set); paths = {}
for c in top.GetComponents(False):
    if c.IsSuppressed: continue
    base = c.Name2.split("/")[-1].rsplit("-", 1)[0]
    if K.match(base):
        cnt[base] += 1
        parent = c.Name2.split("/")[0].rsplit("-", 1)[0] if "/" in c.Name2 else "(racine)"
        where[base].add(parent)
        try: paths[base] = c.GetPathName
        except Exception: pass
out = {b: {"n": n, "dans": sorted(where[b]), "fichier": paths.get(b, "")} for b, n in sorted(cnt.items())}
json.dump(out, open(r"C:\Users\amass\Desktop\Smart Knob Facade\_tmp\visserie.json", "w"), indent=1, ensure_ascii=False)
for b, v in out.items(): print(f"{v['n']:4d}  {b:40s} {', '.join(v['dans'])[:80]}", flush=True)
print("RESULT OK")
