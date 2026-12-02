import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
top = sw.ActiveDoc
for c in top.GetComponents(False):
    if c.Name2.startswith("bsr_drive_instrument"):
        for s in (c.GetChildren or []):
            try: b = [round(v * 1000, 1) for v in s.GetBox(False, False)]
            except Exception: continue
            if b[5] > -60 or b[1] < -4.5 or b[0] < -8 or b[3] > 43:
                print(s.Name2, b)
print("RESULT OK")
