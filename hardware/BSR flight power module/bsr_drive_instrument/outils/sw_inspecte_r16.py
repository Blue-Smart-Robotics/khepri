"""r16 : inventaire de l'assemblage (composants de 1er niveau, boites) et des sous-composants utiles des cartes."""
import os, sys, win32com.client, pythoncom
from win32com.client import VARIANT
BASE = os.path.expandvars(r"%USERPROFILE%\Desktop\Smart Knob Facade")
TOP = BASE + r"\V4_Carte_facade\02_reconstruction\SmartKnob_KHEPRI_175_TDB.SLDASM"
sw = win32com.client.dynamic.Dispatch(win32com.client.GetActiveObject("SldWorks.Application")._oleobj_)
NUL = VARIANT(pythoncom.VT_DISPATCH, None)
def ref(): return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
def P(*a): print(*a, flush=True)
def box(c):
    try: return [round(v * 1000, 2) for v in c.GetBox(False, False)]
    except Exception: return None
top = None
for d in (sw.GetDocuments or []):
    if d.GetPathName.lower() == TOP.lower():
        e = ref(); sw.ActivateDoc3(d.GetTitle, False, 0, e); top = sw.ActiveDoc
if top is None: P("RESULT ECHEC assemblage non ouvert"); sys.exit(1)
P("config", top.ConfigurationManager.ActiveConfiguration.Name)
cs = list(top.GetComponents(True))
P("composants de 1er niveau", len(cs))
mots = sys.argv[1:] or ["Carte_facade", "carte_controle", "bsr_drive", "Plaque_Fond", "Capot_Facade", "Faisceau", "carte_pmp", "Ecran", "ecran", "NanoFit", "Tableau"]
for c in cs:
    n = c.Name2
    if any(m in n for m in mots):
        P("TOP", n, "supp" if c.IsSuppressed else "", box(c), [round(v, 4) for v in list(c.Transform2.ArrayData)[:12]], c.GetPathName)
# sous-composants des cartes : connecteurs USB / GH
for c in cs:
    n = c.Name2
    if n.startswith(("carte_controle", "bsr_drive", "Carte_facade")) and not c.IsSuppressed:
        for ch in (c.GetChildren or []):
            cn = ch.Name2
            if any(k in cn for k in ("GH_SM04B", "GH_BM04B", "GH_BM14B", "GH_BM12B", "GH_BM06B", "USB_C", "PH_B6B", "PH_B4B", "SSOP-16", "SOIC-16W")):
                P("   SUB", n, "/", cn, box(ch))
P("RESULT OK")
