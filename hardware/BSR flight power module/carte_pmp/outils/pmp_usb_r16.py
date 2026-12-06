"""r16 : les D+/D- de la prise USB-C de façade ne vont plus à la PMP (ils partent vers l'isolateur USB de la façade).
R17 et R19 (0 ohm 0201 entre PD_D_P / PD_D_N et GPIO4 / GPIO5 du TPS26750) passent en non montés (DNP, hors BOM et
hors fichier de placement) ; les pastilles 5 et 6 de J10 restent mais ne reçoivent plus de fil (faisceau à 4 fils).
Arguments : pmp_khepri.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    if f.GetReference() in ("R17", "R19"):
        f.SetDNP(True); f.SetExcludedFromBOM(True); f.SetExcludedFromPosFiles(True)
        f.SetValue("DNP (r16 : D+/D- vers la façade)"); print(f.GetReference(), "DNP")
pcbnew.SaveBoard(sys.argv[1], b); print("RESULT OK", flush=True)
