# -*- coding: utf-8 -*-
"""impressions.py <sortie> : STL orientes pour l'impression + STEP dans le repere de l'assemblage + tableau"""
import sys, os, json; sys.path[:0] = ["/home/claude/work/fab/outils"]
from orientation import *; from metal_step import step
OUT = sys.argv[1]+"/impression_3d"; os.makedirs(OUT+"/STL", exist_ok=True); os.makedirs(OUT+"/STEP", exist_ok=True)
# nom, orientation, supports, matiere, note
L = [("MountBase", "+z", "oui, sous la couronne", "S", "socle du moteur ; 3 vis Moteur M1,6"), ("RotorSpacer_TDB", "-z", "non", "S", "fourche entre rotor et bague"), ("Support_Ecran_175", "+z", "oui, 1 mm sous le plateau", "S", "3 avant-trous Ø1,6 pour vis M2×4 autoformeuses"), ("Entretoise_Ecran_175", "+z", "non", "S", "à coller (adhésif double face 0,1 mm)"), ("Bague_Rotative_175_TDB", "+z", "non", "S", "bague tournante, face visible : couche ≤ 0,12 mm"), ("Bande_LED", "-z", "non", "T", "diffuseur : PETG ou résine translucide"), ("Capot_Rouge_Embase", "+z", "oui, sous la plaque (ergot)", "R", "serrée par l'écrou avant de l'inverseur ; ergot Ø2,2 dans le trou de détrompage du capot"), ("Capot_Rouge_Couvercle", "-z", "oui, sous la charnière", "R", "charnière à droite, axe acier Ø1,5 × 11 mm ; ne ferme que levier en haut (MARCHE)"),
     ("Capot_Facade_Octo", "-z", "oui, dans les poches", "S", "10 inserts M2,5 + 4 inserts M2 ; taraudage M4 des 4 vis de tableau à reprendre"), ("Plaque_Fond_Octo", "+z", "non", "S", "serrée par 4 vis M2×8"), ("Cadre_Ventilateur", "-z", "oui", "S", "10 inserts M2,5 ; grille d'aspiration venue de matière"), ("Fond_Arriere_Octo", "+z", "non (ponts courts)", "F", "10 inserts M2,5, 8 inserts M4, 3 passages M4 des traversées"),
     ("Montant_Avant", "-y", "oui", "S", "tient l'avant de la carte de contrôle"), ("Berceau_Cellules", "-x", "oui, légers", "F", "tiroir des 2 cellules"), ("Bride_DTM_haute", "+z", "non", "S", "4 inserts M3"), ("Bride_DTM_basse", "+z", "non", "S", "4 inserts M3"), ("Guide_Nappe_Gauche", "+z", "non", "S", "1 vis fraisée M3×8"), ("Joue_Encoche_Avant", "+z", "non", "S", "4 languettes serrées entre les ailettes : retoucher à la lime si besoin"), ("Joue_Encoche_Arriere", "-z", "non", "S", "1 insert M2,5"),
     ("Cloche_MS5611_TE", "+z", "au choix du fournisseur", "P", "étanche : résine (SLA) seulement, pas de FDM"), ("Cloche_MS5611_Statique", "+z", "au choix du fournisseur", "P", "étanche : résine (SLA) seulement, pas de FDM")]
MAT = {"S": "PA12 MJF noir (conseillé) ou ASA / PETG", "T": "PETG ou résine translucide", "R": "PA12 teinté ou ASA rouge", "P": "résine SLA rigide", "F": "PA12 ignifugé, UL 94 V-0 (SLS ou MJF)"}; T = []
import trimesh
def etanche(m):
    if m.is_watertight: return m
    import pymeshfix
    f = pymeshfix.MeshFix(m.vertices, m.faces); f.repair(); q = trimesh.Trimesh(f.points if hasattr(f, "points") else f.v, f.faces if hasattr(f, "faces") else f.f); assert q.is_watertight and abs(q.volume-m.volume) < .002*m.volume, (q.volume, m.volume); return q
for n, o, sup, mat, note in L:
    s, src = lire(n); m = etanche(tri(s, 0.015, 0.15)); M = np.eye(4); M[:3, :3] = O[o]; m.apply_transform(M); b = m.bounds; m.apply_translation(-np.array([(b[0][0]+b[1][0])/2, (b[0][1]+b[1][1])/2, b[0][2]])); m.export(f"{OUT}/STL/{n}.stl"); step(s, f"{OUT}/STEP/{n}.step")
    r = trimesh.load(f"{OUT}/STL/{n}.stl"); d = r.bounds[1]-r.bounds[0]; T.append(dict(nom=n, qte=1, dim=[round(float(v), 1) for v in d], vol=round(float(m.volume)/1000, 2), sup=sup, mat=MAT[mat], note=note, etanche=bool(r.is_watertight), corps=len(r.split(only_watertight=False)), tri=len(r.faces)))
    print(n, T[-1]["dim"], T[-1]["vol"], "etanche", T[-1]["etanche"], "corps", T[-1]["corps"], T[-1]["tri"])
json.dump(T, open(sys.argv[1]+"/resume_impressions.json", "w"), ensure_ascii=False, indent=1)
