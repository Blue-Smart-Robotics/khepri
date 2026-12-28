# -*- coding: utf-8 -*-
"""Choix des references fabricant quand le schema n'en porte pas. Regle : une reference n'est ecrite que si elle est sure ;
   sinon la colonne "specification" suffit pour choisir. Le code LCSC n'est repris que des schemas (jamais devine)."""
import re
T = {"0402_1005": "0402", "0603_1608": "0603", "0805_2012": "0805", "1206_3216": "1206", "1210_3225": "1210", "2512_6332": "2512"}
def taille(fp):
    for k, v in T.items():
        if k in fp: return v
    return ""
def code_r(v):
    """10k -> 10K, 4.7k -> 4K7, 499R -> 499R, 22R -> 22R, 100 -> 100R, 330k -> 330K"""
    v = v.strip(); m = re.match(r"^([\d.]+)\s*([kKMRm]?)$", v)
    if not m: return None
    n, u = m[1], (m[2] or "R").upper()
    if "." in n: a, b = n.split("."); return a+u+b
    return n+u
def resistance(val, t):
    base = re.sub(r"\s*(1%|1206|\(.*\)|option)\s*", "", val).strip()
    if base in ("0R", "0"): return "0 Ω", f"RC{t}JR-070RL", "YAGEO"
    c = code_r(base)
    if not c: return None
    u = base[-1] if base[-1] in "kKM" else ""
    return f"{base.rstrip('RkKM').replace('.', ',')} {u}Ω 1 %", f"RC{t}FR-07{c}L", "YAGEO"
# condensateurs : (boitier, valeur normalisee, tension mini demandee) -> (specification, reference, fabricant)
C = {
 ("0402", "100n"): ("100 nF X7R 50 V", "GRM155R71H104KE14D", "Murata"), ("0402", "1u"): ("1 µF X5R 25 V", "GRM155R61E105KA12D", "Murata"),
 ("0402", "18p"): ("18 pF C0G 50 V 5 %", "GRM1555C1H180JA01D", "Murata"), ("0402", "22p"): ("22 pF C0G 50 V 5 %", "GRM1555C1H220JA01D", "Murata"),
 ("0402", "33p"): ("33 pF C0G 50 V 5 %", "GRM1555C1H330JA01D", "Murata"), ("0402", "330p"): ("330 pF C0G 50 V 5 %", "GRM1555C1H331JA01D", "Murata"),
 ("0402", "4.7n"): ("4,7 nF X7R 50 V", "GRM155R71H472KA01D", "Murata"), ("0402", "47n"): ("47 nF X7R 50 V", "GRM155R71H473KE14D", "Murata"),
 ("0603", "1n"): ("1 nF X7R 50 V", "CL10B102KB8NNNC", "Samsung"), ("0603", "47n"): ("47 nF X7R 50 V", "CL10B473KB8NNNC", "Samsung"),
 ("0603", "100n"): ("100 nF X7R 50 V", "CL10B104KB8NNNC", "Samsung"), ("0603", "100n100"): ("100 nF X7R 100 V", "GRM188R72A104KA35D", "Murata"),
 ("0603", "220n"): ("220 nF X7R 25 V", "GRM188R71E224KA88D", "Murata"), ("0603", "220n50"): ("220 nF X7R 50 V", "GRM188R71H224KAC4D", "Murata"),
 ("0603", "330n"): ("330 nF X7R 50 V", "C1608X7R1H334K080AC", "TDK"), ("0603", "470n"): ("470 nF X7R 16 V", "GRM188R71C474KA88D", "Murata"),
 ("0603", "1u"): ("1 µF X5R 50 V", "CL10A105KB8NNNC", "Samsung"), ("0603", "2.2u"): ("2,2 µF X5R 25 V", "GRM188R61E225KA12D", "Murata"),
 ("0603", "4.7u"): ("4,7 µF X5R 16 V", "GRM188R61C475KE11D", "Murata"), ("0603", "10u"): ("10 µF X5R 25 V", "GRM188R61E106MA73D", "Murata"),
 ("0805", "4.7u"): ("4,7 µF X5R 25 V", "GRM21BR61E475KA12L", "Murata"), ("0805", "10u"): ("10 µF X5R 25 V", "GRM21BR61E106KA73L", "Murata"),
 ("0805", "22u"): ("22 µF X5R 16 V", "GRM21BR61C226ME44L", "Murata"), ("0805", "1u100"): ("1 µF X7S 100 V", "C2012X7S2A105K125AB", "TDK"),
 ("1206", "10u"): ("10 µF X5R 50 V", "CL31A106KBHNNNE", "Samsung"), ("1210", "2.2u"): ("2,2 µF X7R 100 V", "GRM32ER72A225KA35L", "Murata"),
 ("1210", "22u"): ("22 µF X5R 35 V, 1210", "GRM32ER6YA226KE11L", "Murata"),
}
def condensateur(val, t):
    v = val.replace("µ", "u").replace("uF", "u").replace("nF", "n").replace("pF", "p"); m = re.match(r"([\d.]+)([unp])", v)
    if not m: return None
    k = m[1]+m[2]; w = re.search(r"(\d+)V", v.replace(" ", ""))
    w = int(re.search(r"(\d+) ?V", v)[1]) if re.search(r"(\d+) ?V", v) else 0
    for q in ((t, k+"100") if w >= 100 else (t, k+"50") if w >= 50 else (t, k), (t, k)):
        if q in C:
            s = C[q]; r = re.search(r"(\d+) V", s[0]); 
            if w and int(r[1]) < w: continue
            return s
    return None
# composants designes par leur valeur (motif) -> (specification, reference, fabricant, remarque)
V = [
 (r"^SMF5\.0A", "TVS 5 V unidirectionnelle SOD-123FL", "SMF5.0A", "Littelfuse", ""), (r"^SMF54A", "TVS 54 V SOD-123FL", "SMF54A", "Littelfuse", ""),
 (r"^vert$", "LED verte 0603", "LTST-C190KGKT", "LITEON", ""), (r"^rouge$", "LED rouge 0603", "LTST-C190KRKT", "LITEON", ""),
 (r"^600R@100MHz", "ferrite 600 Ω à 100 MHz, 0603, ≥ 500 mA", "BLM18PG601SN1D", "Murata", ""), (r"^BLM18PG601", "ferrite 600 Ω 0603", "BLM18PG601SN1D", "Murata", ""),
 (r"^2\.2uH 2\.6A", "2,2 µH 2,5 x 2,0 mm, ≥ 2 A", "CKCS252012-2.2uH/M", "Cenker", "équivalent 2520 blindé 2,2 µH accepté"),
 (r"^3\.3uH$", "3,3 µH 0805, ≥ 100 mA", "MLZ2012N3R3LT000", "TDK", "filtre analogique de la jauge"),
 (r"^MMBT4403", "PNP SOT-23", "MMBT4403LT1G", "onsemi", ""), (r"^330 \(jauge\)", "330 Ω 1 % 2512 (sert de jauge de flexion)", "RC2512FK-07330RL", "YAGEO", "résistance ordinaire collée au circuit : voir README, chapitre force"),
 (r"^0R \(ISOUSB111\)", "0 Ω avec ISOUSB111 (24 Ω 1 % avec ADuM3160)", "RC0402JR-070RL", "YAGEO", "valeur liée au choix de U201"),
 (r"^TLV62569DRLR", "abaisseur 2 A SOT-563", "TLV62569DRLR", "Texas Instruments", ""), (r"^ESP32-S3-MINI-1U-N4R2", "module ESP32-S3, antenne externe", "ESP32-S3-MINI-1U-N4R2", "Espressif", "antenne W.FL (faisceau W17)"),
 (r"^STM32G431CBU6", "microcontrôleur UFQFPN48", "STM32G431CBU6", "STMicroelectronics", ""), (r"^TMC6300", "pont triphasé 2 A QFN-20", "TMC6300-LA-T", "ADI / Trinamic", ""),
 (r"^MT6701", "codeur magnétique 14 bits SOIC-8", "MT6701CT-STD", "MagnTek", "au dos : aimant du rotor en face"), (r"^HX711", "CAN 24 bits SOP-16", "HX711", "AVIA", ""),
 (r"^SN74LV1T34", "translateur 3,3 V vers 5 V SOT-23-5", "SN74LV1T34DBVR", "Texas Instruments", ""), (r"^VEML7700", "capteur de lumière, vue de dessus", "VEML7700-TT", "Vishay", "version -TT (vue de dessus), pas -TR"),
 (r"^ISOUSB111", "isolateur USB pleine vitesse SOIC-16W", "ISOUSB111DWR", "Texas Instruments", "ADuM3160BRWZ possible : R201 à R204 en 24 Ω"), (r"^TPS7A1633", "régulateur 3,3 V, entrée 60 V", "TPS7A1633DGNR", "Texas Instruments", ""),
 (r"^CH334R", "concentrateur USB 2.0 4 ports QSOP-16", "CH334R", "WCH", ""), (r"^USBLC6-2P6", "protection USB SOT-666", "USBLC6-2P6", "STMicroelectronics", ""), (r"^USBLC6-2SC6", "protection USB SOT-23-6", "USBLC6-2SC6", "STMicroelectronics", ""),
 (r"^12MHz 3225", "quartz 12 MHz 3225, CL 12 pF, ±20 ppm", "", "", ""), (r"^32\.768kHz", "quartz 32,768 kHz 3215, CL 12,5 pF", "", "", ""),
 (r"C&K 7211 K12 AV2", "inverseur 3 positions stables, levier à verrou, série 7000", "7211 K12 AV2 (suffixe contact / étanchéité à choisir)", "C&K", "contacts dorés (petit signal) conseillés"), (r"C&K 7101SYC", "inverseur 2 positions maintenues, levier simple de 10,7 mm, canon 1/4-40, broches droites pour circuit imprimé", "7101SYCBE (contacts dorés) ou 7101SYCQE", "C&K", "PAS la version AV2, qui se monte couchée ; pas de levier K12 à verrou"),
 (r"^BAT54WT1G", "double Schottky SOT-323", "BAT54WT1G", "onsemi", ""), (r"^BAT54WS", "Schottky 30 V SOD-323", "BAT54WS-7-F", "Diodes Inc.", ""), (r"^BAT54C", "double Schottky cathode commune SOT-23", "BAT54C-7-F", "Diodes Inc.", ""), (r"^B5819W", "Schottky 40 V 1 A SOD-123", "B5819W", "", ""),
 (r"^PESD2CAN", "protection CAN SOT-23", "PESD2CAN,215", "Nexperia", ""), (r"^SMBJ28A", "TVS 28 V SMB", "SMBJ28A", "Littelfuse", ""), (r"^PTC 1\.5A 1812", "fusible réarmable 1,5 A 1812, ≥ 33 V", "1812L150/33", "Littelfuse", "tension ≥ 33 V obligatoire (branche 24 V)"),
 (r"^12\.5 A 125 Vdc", "fusible CMS 12,5 A, 125 V continu, 16 x 5,35 mm", "3403.0285.xx (UMT-H 12,5 A, code à confirmer)", "Schurter", "code de conditionnement .xx à choisir ; pouvoir de coupure 1 kA : le comparer au courant de court-circuit de la batterie"), (r"^10 A 125 Vdc", "fusible CMS 10 A, 125 V continu, 16 x 5,35 mm", "3403.0284.xx (UMT-H 10 A)", "Schurter", "code de conditionnement .xx à choisir ; ne pas remplacer par un fusible 63 V"),
 (r"^6\.8u SRN6045TA", "6,8 µH 6 x 6 mm blindée", "SRN6045TA-6R8Y", "Bourns", ""), (r"^1u SRN6045TA", "1 µH 6 x 6 mm blindée", "SRN6045TA-1R0Y", "Bourns", ""), (r"^10u XAL1510", "10 µH 15 x 15 x 10 mm", "XAL1510-103MEB", "Coilcraft", "hauteur 10 mm : 1,5 mm sous la PMP"),
 (r"^2N7002$", "NMOS 60 V SOT-23", "2N7002-7-F", "Diodes Inc.", ""), (r"^2N7002DW", "double NMOS 60 V SOT-363", "2N7002DW-7-F", "Diodes Inc.", ""), (r"^SI2318CDS", "NMOS 40 V SOT-23", "SI2318CDS-T1-GE3", "Vishay", ""), (r"^AO3401A", "PMOS 30 V SOT-23", "AO3401A", "AOS", ""), (r"^NTMFS6H836NL", "NMOS 80 V SO-8FL", "NTMFS6H836NLT1G", "onsemi", ""), (r"^MMDT3904", "double NPN SOT-363", "MMDT3904-7-F", "Diodes Inc.", ""),
 (r"^20m 1%", "shunt 20 mΩ 1 % 1206, ≥ 0,5 W", "ERJ-8BWFR020V", "Panasonic", ""), (r"^10m 1%", "shunt 10 mΩ 1 % 1206, ≥ 0,5 W", "ERJ-8BWFR010V", "Panasonic", ""),
 (r"^NTC 10k 3435K", "CTN 10 kΩ B 3435 à fils", "", "", "à fils isolés, collée sur sa cellule (pas une 0603 posée sur la carte)"),
 (r"^L78L05", "régulateur 5 V 100 mA SOT-89", "L78L05ACUTR", "STMicroelectronics", ""), (r"^LP5907MFX", "régulateur 3,3 V bas bruit SOT-23-5", "LP5907MFX-3.3/NOPB", "Texas Instruments", ""), (r"^MS5611", "capteur de pression absolue", "MS561101BA03-50", "TE Connectivity", "ne pas laver : prises de pression ouvertes"), (r"^HSCMRRN001PD2A3", "capteur différentiel ±1 psi, I²C 0x28", "HSCMRRN001PD2A3", "Honeywell", "à souder en dernier, ne pas laver"),
 (r"^AP63205", "abaisseur 5 V 2 A TSOT-26", "AP63205WU-7", "Diodes Inc.", ""), (r"^AP63203", "abaisseur 3,3 V 2 A TSOT-26", "AP63203WU-7", "Diodes Inc.", ""), (r"^TPD4E05U06", "protection 4 lignes USON-10", "TPD4E05U06DQAR", "Texas Instruments", ""), (r"^BQ25887", "chargeur 2S VQFN-24", "BQ25887RGER", "Texas Instruments", ""), (r"^LM74700Q", "diode idéale SOT-23-6", "LM74700QDBVRQ1", "Texas Instruments", ""), (r"^MAX17205G", "jauge de batterie TDFN-14", "MAX17205G+", "ADI", ""), (r"^TMP117AIDRVR", "capteur de température WSON-6", "TMP117AIDRVR", "Texas Instruments", ""), (r"^INA226", "mesure de courant VSSOP-10", "INA226AIDGSR", "Texas Instruments", ""), (r"^PCA9555PW", "extension 16 E/S TSSOP-24", "PCA9555PWR", "Texas Instruments", ""), (r"^LM5146", "contrôleur abaisseur 100 V VQFN-20", "LM5146RGYR", "Texas Instruments", ""), (r"^74LVC1G08", "porte ET SOT-23-5", "SN74LVC1G08DBVR", "Texas Instruments", ""),
 (r"^CR1220", "support de pile CR1220 CMS", "BAT-HLD-012-SMT", "Linx", "pile CR1220 à ajouter"), (r"^4\.7uH$", "4,7 µH 2,5 x 2,0 mm, saturation ≥ 1,5 A", "DFE252012F-4R7M=P2", "Murata", "tout modèle 2520 blindé équivalent accepté"), (r"^ESP32-S3-WROOM-1-N16R8", "module ESP32-S3, antenne intégrée", "ESP32-S3-WROOM-1-N16R8", "Espressif", ""), (r"^ES8311", "codec audio QFN-20", "ES8311", "Everest", ""), (r"^NS4150B", "ampli audio 3 W SOP-8", "NS4150B", "Nsiway", ""), (r"^TCA9554PWR", "extension 8 E/S TSSOP-16", "TCA9554PWR", "Texas Instruments", ""), (r"^PCF85063ATL", "horloge temps réel DFN-10", "PCF85063ATL/1,118", "NXP", ""),
 (r"^RESET$|^BOOT$", "poussoir CMS", "PTS810 SJM 250 SMTR LFS", "C&K", ""), (r"^SK6812SIDE", "LED RVB adressable, émission latérale", "SK6812SIDE-A", "Opsco / Normand", ""), (r"^LM74502", "protection inversion et surtension SOT-23-8", "LM74502DDFR", "Texas Instruments", ""),
]
E = [   # connecteurs et pieces reconnus a l'empreinte
 (r"JST_GH_BM(\d+)B-GHS-TBT", "embase JST GH {0} v verticale CMS", "BM{0}B-GHS-TBT(LF)(SN)", "JST", ""), (r"JST_GH_SM(\d+)B-GHS-TB", "embase JST GH {0} v couchée CMS", "SM{0}B-GHS-TB(LF)(SN)", "JST", ""),
 (r"JST_PH_B(\d)B-PH-K", "embase JST PH {0} v traversante", "B{0}B-PH-K-S(LF)(SN)", "JST", ""), (r"JST_PH_B(\d)B-PH-SM4", "embase JST PH {0} v verticale CMS", "B{0}B-PH-SM4-TB(LF)(SN)", "JST", ""), (r"JST_XH_B(\d)B-XH-A", "embase JST XH {0} v", "B{0}B-XH-A(LF)(SN)", "JST", ""), (r"JST_SH_SM(\d+)B-SRSS", "embase JST SH {0} v couchée", "SM{0}B-SRSS-TB(LF)(SN)", "JST", ""),
 (r"43045-0600", "embase Micro-Fit 2x3 couchée", "43045-0600", "Molex", "débord du bord de carte : voir README"), (r"AXE530127", "carte à carte 30 v 0,4 mm", "AXE530127D", "Panasonic", "écran 1,64 pouce"), (r"532610371", "embase PicoBlade 3 v couchée", "53261-0371", "Molex", "moteur du bouton"), (r"USB4725", "prise USB-C 24 v verticale étanche", "USB4725-03-C", "GCT", "référence kit USB4725-03-C-KIT (écrou et joint)"),
 (r"TYPE-C-31-M-12", "prise USB-C 16 v", "TYPE-C-31-M-12", "HRO", ""), (r"FH26-31S", "connecteur de nappe 31 v 0,3 mm", "FH26-31S-0.3SHW(05)", "Hirose", ""), (r"DM3AT", "support microSD", "DM3AT-SF-PEJM5", "Hirose", ""), (r"7466005R", "borne REDCUBE M5, 70 A", "7466005R", "Würth Elektronik", ""), (r"746600430", "borne REDCUBE M4", "746600430", "Würth Elektronik", ""), (r"PinHeader_1x02_P2\.54", "barrette 2 points + cavalier", "", "", "cavalier posé si la carte est en bout de bus CAN"),
]
SANS = re.compile(r"MountingHole|TestPoint|TP-R|FIDUCIAL|NetTie|SolderJumper|2waySolder|Tag-Connect|Pastilles_|Fils_Anneau|M3 Hole|M3 Spade|MountingHole_M1|BusDC_|^$")
