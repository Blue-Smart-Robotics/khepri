import win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
for d in list(sw.GetDocuments or []):
    if d.GetSaveFlag if hasattr(d, "GetSaveFlag") else False:
        e, w = ref(), ref(); print("save", d.GetTitle, d.Save3(1, e, w), flush=True)
e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
if t is not None:
    e, w = ref(), ref(); print("save asm", t.Save3(1, e, w), e.value, flush=True)
print("fermeture", sw.CloseAllDocuments(True), flush=True)
print("docs restants", len(sw.GetDocuments or []), flush=True)
print("RESULT OK")
