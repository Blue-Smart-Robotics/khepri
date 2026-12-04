"""Diagnostic r11 : intersection des corps tole du bas / dissipateur (repere assemblage) -> boites des morceaux."""
import os, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def call(o, name, *a):
    f = getattr(o, name)
    try: return f(*a)
    except TypeError: return f
e, w = ref(), ref(); sw.OpenDoc6(TOP, 2, 1, "", e, w); e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
P("rebuild", top.ForceRebuild3(False))
cs = {c.Name2: c for c in top.GetComponents(True)}
def corps(n):
    c = cs[n]; b = c.GetBody
    k = call(b, "Copy")
    P(n, "apply", k.ApplyTransform(c.Transform2), [round(v * 1000, 2) for v in call(k, "GetBodyBox")]); return k
a, b = corps("Tole_Demi_Octo_Bas-1"), corps("Dissipateur_Instrument-1")
err = ref()
r = a.Operations2(15901, b, 0)
if isinstance(r, tuple): r, err = r[0], r[1]
else: err = None
P("err", err, "morceaux", len(r) if r else 0)
for k in (r or []):
    bb = call(k, "GetBodyBox")
    try: mp = k.GetMassProperties(1.0); v = round(mp[3] * 1e9, 1)
    except Exception as ex: v = str(ex)[:40]
    P(" ", [round(x * 1000, 2) for x in bb], "vol", v)
for k in (r or []):
    fs = call(k, "GetFaces") or []
    P("faces", len(fs))
    for fc in fs:
        try: n = [round(v, 2) for v in fc.Normal]
        except Exception: n = None
        bx = [round(v * 1000, 2) for v in fc.GetBox]
        if n and abs(n[0]) > 0.9: P("  face x", n, bx, round(fc.GetArea * 1e6, 1))
P("RESULT OK")
