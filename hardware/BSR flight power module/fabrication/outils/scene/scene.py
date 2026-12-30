# -*- coding: utf-8 -*-
"""Scene de l'instrument : assemblage r16 dont les cartes sont remplacees par les versions r18 / r21. parts() -> liste de dict(nom, groupe, couleur, tri (n,3,3), src)"""
import numpy as np, json, os, pickle
A = "/home/claude/work/asm/instr"; S = "/home/claude/work/step/"
CARTES = {  # nom : (fichier, matrice 3x4 depuis le repere du STEP KiCad (x, -y, z ; z = 0 sous la carte))
 "carte_facade": ("carte_facade", [[1, 0, 0, -132.67], [0, 1, 0, 100.0], [0, 0, 1, -1.6]]),
 "carte_controle": ("khepri_carte_controle", [[-1, 0, 0, 161.33], [0, 0, 1, 15.4], [0, 1, 0, -29.55]]),
 "carte_pmp": ("pmp_khepri", [[-1, 0, 0, 161.33], [0, 0, 1, 32.0], [0, 1, 0, -29.55]]),
 "bsr_drive": ("bsr_drive_instrument", [[0, 1, 0, 122.3586], [0, 0, -1, 1.4], [-1, 0, 0, 17.2511]]),
 "ecran_rond": ("ecran_rond_1.75", [[1, 0, 0, -100.0], [0, -1, 0, -100.0], [0, 0, -1, 28.95]]),
 "carte_led_anneau": ("carte_led_anneau", [[1, 0, 0, -132.67], [0, 1, 0, 100.0], [0, 0, 1, 11.0]]),
}
RETIRES = {"REDCUBE_746600430", "Vis_Phase_M4x6_ISO7380", "Ecrou_M6_Mince_Laiton", "Entretoise_Phase_Cu", "Capot_Rouge_SW103", "Carte_facade_octo_r19b", "carte_controle_r16", "carte_pmp_r10b", "bsr_drive_instrument_r16", "Faisceau_USB_C", "Cable_GH4_USB_Drive", "Carte_LED_anneau"}
def nm(p): return p[1] if isinstance(p, (list, tuple)) else p
def charge(pre):
    M = json.load(open(pre+".json")); D = np.load(pre+"_mesh.npz"); V, F, vo, fo = D["V"], D["F"], D["vo"], D["fo"]
    return [(m, V[vo[i]:vo[i+1]][F[fo[i]:fo[i+1]]]) for i, m in enumerate(M)]
def parts(remplace=None):
    """remplace : {nom de piece: tri ou None}"""
    remplace = remplace or {}; O = []; gid = {}
    for m, T in charge(A):
        top = nm(m["path"][1])
        if top in RETIRES or (len(m["path"]) > 2 and nm(m["path"][2]).startswith("PCB_ecran_rond")): continue
        n = top if len(m["path"]) == 2 else top+"/"+nm(m["path"][-1])
        O.append(dict(nom=n, g=-1, c=m["color"], T=T.astype(np.float32), src="r16"))
    for k, (f, X) in CARTES.items():
        X = np.array(X, float); g = len(gid); gid[k] = g
        for m, T in charge(S+f):
            O.append(dict(nom=k+"/"+nm(m["path"][-1]), ref=nm(m["path"][-1]) if not isinstance(m["path"][-1], (list, tuple)) else m["path"][-1][0], g=g, c=m["color"], T=(T.reshape(-1, 3)@X[:, :3].T+X[:, 3]).reshape(-1, 3, 3).astype(np.float32), src=k))
    out = []
    for p in O:
        b = p["nom"].split("/")[-1] if p["src"] == "r16" else None
        if b in remplace:
            if remplace[b] is None: continue
            p = dict(p, T=np.asarray(remplace[b], np.float32), src="repris")
        out.append(p)
    return out
def ecrit(P, path):
    with open(path, "wb") as f:
        f.write(np.int32(len(P)).tobytes())
        for p in P: f.write(np.int32([p["g"], len(p["T"])]).tobytes()); f.write(p["T"].astype("<f4").tobytes())
if __name__ == "__main__":
    P = parts(); print(len(P), sum(len(p["T"]) for p in P)); ecrit(P, "s0.bin"); pickle.dump([(p["nom"], p.get("ref"), p["g"]) for p in P], open("s0.pkl", "wb"))
    for k in CARTES:
        T = np.concatenate([p["T"] for p in P if p["src"] == k]).reshape(-1, 3); print(k, T.min(0).round(2), T.max(0).round(2))
