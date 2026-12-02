import os, time, win32com.client, pythoncom
from win32com.client import VARIANT
TOP = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM")
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
t = time.time(); e, w = ref(), ref(); d = sw.OpenDoc6(TOP, 2, 1, "", e, w)
print("ouvert", d is not None, e.value, w.value, round(time.time() - t, 1)); print("RESULT OK")
