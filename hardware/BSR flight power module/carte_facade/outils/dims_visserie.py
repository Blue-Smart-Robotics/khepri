import win32com.client, pythoncom, re
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); top = sw.ActiveDoc
seen = set()
for c in top.GetComponents(False):
    base = c.Name2.split("/")[-1].rsplit("-", 1)[0]
    if base in seen or not re.match(r"^(Vis|Ecrou|Rondelle|Insert|Entretoise)", base): continue
    seen.add(base)
    m = c.GetModelDoc2
    try: b = [round(v * 1000, 2) for v in m.GetPartBox(True)]
    except Exception: b = None
    print(base, b, m.GetPathName if m else "", flush=True)
print("RESULT OK")
