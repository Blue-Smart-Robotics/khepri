"""Colonnes de liaison en cuivre entre les goujons des embases SurLok et la BSR Drive (a travers le dissipateur).
Axe +z, bas a z 0 sur l'epaulement arriere de l'embase, haut contre la face inferieure de la Drive.
Phase : Ø7, taraude M6 en bas (goujon de l'embase), M4 en haut (vis traversant la pastille de la Drive).
DC : Ø12, taraude M8 en bas, M5 en haut. Gaine isolante (PTFE / PA) dans les passages du dissipateur."""
import json, os
from swgen import PartGen
from geo import circ
OUT = "/mnt/user-data/outputs/macros_conn"
BASE = r"C:\Users\amass\Desktop\Smart Knob Facade\V4_Carte_facade\10_connecteurs\Colonnes"
CX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "connexions.json")))
for nom, c, (tb, db), (tt, dt) in (("Colonne_Phase_Cu", CX["col_phase"], (5.0, 13.0), (3.3, 8.0)),
                                   ("Colonne_DC_Cu", CX["col_dc"], (6.8, 14.0), (4.2, 10.0))):
    L = c["y1"] - c["y0"]
    p = PartGen(nom, base=BASE)
    p.sketch("front", [circ(0, 0, c["d"] / 2)], "Esquisse_Colonne")
    p.extrude_z("Colonne", 0.0, L)
    p.sketch("front", [circ(0, 0, tb / 2)], "Esquisse_Taraudage_Bas")
    p.cut_z("Taraudage_bas", -0.1, db)
    p.sketch("front", [circ(0, 0, tt / 2)], "Esquisse_Taraudage_Haut")
    p.cut_z("Taraudage_haut", L - dt, L + 0.1)
    p.write(OUT)
    print(nom, L)
