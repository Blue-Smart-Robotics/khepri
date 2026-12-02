import win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
e = ref(); sw.ActivateDoc3("SmartKnob_KHEPRI_175_TDB.SLDASM", False, 0, e); t = sw.ActiveDoc
for c in list(t.GetComponents(True)):
    if c.Name2.startswith("Drive_Languette_Bus_DC_r05"):
        n = c.Name2; c.Select4(False, NUL, False); t.EditDelete(); t.ClearSelection2(True); print("retire", n, flush=True)
t.EditRebuild3; e, w = ref(), ref(); print("save", t.Save3(1, e, w), flush=True); print("RESULT OK")
