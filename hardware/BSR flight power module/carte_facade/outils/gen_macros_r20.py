"""Génère les macros VBA r20 (anneau LED autour du rotor + bande transparente fixe sous le bouton)."""
import json, math
from pathlib import Path
OUT = Path(__file__).parent / "macros_r20"; OUT.mkdir(exist_ok=True)
B = r"C:\Users\amass\Desktop\Smart Knob Facade"; V4 = B + r"\V4_Carte_facade"; NAT = V4 + r"\02_reconstruction"; AN = V4 + r"\15_anneau_led_r20"

HEAD = r'''Dim swApp As Object
Dim Part As Object
Dim LogF As String
Dim NFail As Integer

Sub Lg(s)
    Open LogF For Append As #3
    Print #3, s
    Close #3
End Sub

Function PlaneFeat(idx)
    Dim f As Object
    Dim n As Integer
    Set f = Part.FirstFeature
    n = 0
    Do While Not f Is Nothing
        If f.GetTypeName2 = "RefPlane" Then
            n = n + 1
            If n = idx Then
                Set PlaneFeat = f
                Exit Function
            End If
        End If
        Set f = f.GetNextFeature
    Loop
    Set PlaneFeat = Nothing
End Function

Function Vol()
    On Error Resume Next
    Dim mp As Object
    Vol = -1
    Set mp = Part.Extension.CreateMassProperty
    If Not mp Is Nothing Then Vol = mp.Volume * 1000000000#
End Function

Function BoxStr()
    On Error Resume Next
    Dim v As Variant
    v = Part.GetPartBox(True)
    BoxStr = Format(v(0) * 1000, "0.000") & ";" & Format(v(1) * 1000, "0.000") & ";" & Format(v(2) * 1000, "0.000") & ";" & Format(v(3) * 1000, "0.000") & ";" & Format(v(4) * 1000, "0.000") & ";" & Format(v(5) * 1000, "0.000")
End Function

Sub Report(f, nm)
    On Error Resume Next
    If f Is Nothing Then
        NFail = NFail + 1
        Lg "FAIL|" & nm
    Else
        f.Name = nm
        Lg "ok|" & nm & "|vol=" & Format(Vol(), "0.000") & "|box=" & BoxStr()
    End If
End Sub
'''
def v(x): return f"{x/1000:.9f}"                      # mm -> m
class M:
    def __init__(s, name, path, logdir, step=None, close=True):
        s.name, s.path, s.logdir, s.step, s.close, s.body = name, path, logdir, step, close, []
    def sketch(s, nm, ents):
        b = ["    Set pf = PlaneFeat(1)", "    Part.ClearSelection2 True", "    pf.Select2 False, 0", "    SM.InsertSketch True", "    SM.AddToDB = True", "    NBad = 0", "    Set ax = Nothing"]
        for e in ents:
            if e[0] == "line": b.append(f"    Set sg = SM.CreateLine({v(e[1])}, {v(e[2])}, 0, {v(e[3])}, {v(e[4])}, 0)")
            elif e[0] == "circle": b.append(f"    Set sg = SM.CreateCircleByRadius({v(e[1])}, {v(e[2])}, 0, {v(e[3])})")
            b.append("    If sg Is Nothing Then NBad = NBad + 1")
        b += ["    SM.AddToDB = False", "    SM.InsertSketch True", "    Set skf = Part.FeatureByPositionReverse(0)", '    If skf.GetTypeName2 = "FlatPattern" Then Set skf = Part.FeatureByPositionReverse(1)',
              f'    skf.Name = "{nm}"', f'    Lg "sk|{nm}|n={len(ents)}|bad=" & NBad', "    Part.ClearSelection2 True", "    skf.Select2 False, 0"]
        s.body += b
    def feat(s, nm, kind, z0, depth, merge=True):
        # extrusion : z0 = bas, va vers +Z ; coupe : z0 = HAUT (decalage de depart), va vers -Z sur "depth" (comportement par defaut de FeatureCut4, cf swgen.cut_z)
        if kind == "extrude":
            c = f"    Set fe = FM.FeatureExtrusion3(True, False, False, 0, 0, {v(depth)}, 0.0, False, False, False, False, 0, 0, False, False, False, False, {'True' if merge else 'False'}, True, True, 3, {v(z0)}, False)"
        else:
            c = f"    Set fe = FM.FeatureCut4(True, False, False, 0, 0, {v(depth)}, 0.0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 3, {v(z0)}, False, False)"
        s.body += [c, f'    Call Report(fe, "{nm}")']
    def delete(s, nm, typ):
        s.body += [f'    Part.ClearSelection2 True', f'    bb = Part.Extension.SelectByID2("{nm}", "{typ}", 0, 0, 0, False, 0, Nothing, 0)',
                   f'    If bb Then bb = Part.Extension.DeleteSelection2(0)', f'    Lg "del|{nm}|" & bb & "|vol=" & Format(Vol(), "0.000")']
    def write(s):
        L = [HEAD, "Sub main()", "    Set swApp = Application.SldWorks", f'    LogF = "{s.logdir}\\logs\\{s.name}.log"', "    Open LogF For Output As #3", f'    Print #3, "start|{s.name}"', "    Close #3",
             "    Dim SM As Object, FM As Object, pf As Object, sg As Object, ax As Object", "    Dim skf As Object, fe As Object, sd As Object", "    Dim vv As Variant", "    Dim NBad As Integer", "    Dim e1 As Long, w1 As Long, bb As Boolean",
             f'    Set Part = swApp.OpenDoc6("{s.path}", 1, 1, "", e1, w1)', "    If Part Is Nothing Then", '        Lg "FAIL|open"', "        Exit Sub", "    End If", "    swApp.ActivateDoc3 Part.GetTitle, False, 0, e1",
             '    Lg "init|vol=" & Format(Vol(), "0.000") & "|box=" & BoxStr()', "    Set SM = Part.SketchManager", "    Set FM = Part.FeatureManager", "    NFail = 0", "    SM.DisplayWhenAdded = False", "    On Error Resume Next"]
        L += s.body
        L += ["    SM.DisplayWhenAdded = True", "    Part.ClearSelection2 True", "    Part.ViewZoomtofit2", "    e1 = 0: w1 = 0", "    Part.ForceRebuild3 False", "    bb = Part.Save3(1, e1, w1)", '    Lg "save_prt|" & bb & "|" & e1']
        if s.step: L += ["    e1 = 0: w1 = 0", f'    bb = Part.Extension.SaveAs("{s.step}", 0, 1, Nothing, e1, w1)', '    Lg "save_step|" & bb & "|" & e1']
        L += ['    Lg "final|vol=" & Format(Vol(), "0.000") & "|box=" & BoxStr() & "|fails=" & NFail']
        if s.close: L += ["    swApp.CloseDoc Part.GetTitle"]
        L += ['    Lg "end"', "End Sub", ""]
        (OUT / f"{s.name}.swb").write_text("\r\n".join(L), encoding="latin-1")

Z_NEW = 14.5
# ---------------------------------------------------------------- bague et spacer : le bas passe de z 12,4 à z 14,5
for nm, fn in (("Bague_Rotative_175_TDB", "Bague_Rotative_175_TDB"), ("RotorSpacer_TDB", "RotorSpacer_TDB")):
    m = M(nm, f"{NAT}\\{fn}.SLDPRT", NAT, step=None, close=False)
    m.sketch("Esquisse_Remontee_bas_r20", [("circle", 0, 0, 32.0)])
    m.feat("Remontee_bas_r20", "cut", Z_NEW, 16.0)          # coupe de z 14,5 vers le bas (z -1,5 a 14,5) : enlève tout ce qui est sous z 14,5
    m.write()
# ---------------------------------------------------------------- capot : fente r18 rebouchée, gorge de la carte LED, trou des fils
m = M("Capot_Facade_Octo", f"{NAT}\\Capot_Facade_Octo.SLDPRT", NAT, step=NAT + r"\step\Capot_Facade_Octo.step", close=False)
m.delete("Logement_anneau_LED_r18", "BODYFEATURE"); m.delete("Esquisse_Logement_Anneau_C_r18", "SKETCH")
m.sketch("Esquisse_Gorge_carte_LED_r20", [("circle", 0, 0, 21.6), ("circle", 0, 0, 17.2)])
m.feat("Gorge_carte_LED_r20", "cut", 13.0, 2.0)            # z 11 à 13 : creuse 1 mm dans la plaque (dessus à z 12)
th = math.radians(67.5); hx, hy = 18.6 * math.cos(th), 18.6 * math.sin(th)
m.sketch("Esquisse_Trou_fils_LED_r20", [("circle", hx, hy, 1.0)])
m.feat("Trou_fils_LED_r20", "cut", 12.0, 4.0)               # Ø2, z 8 à 12 : traverse la plaque sous la gorge (z 9 à 11)
m.write()
# ---------------------------------------------------------------- Carte_LED_anneau : FR4 + 16 LED + 16 condensateurs (encombrement)
LED_TH = [11.25 + 22.5 * i for i in range(16)]
def rect(rc, hr, ht, thd):
    t = math.radians(thd); c, s = math.cos(t), math.sin(t)
    pts = [(rc - hr, -ht), (rc + hr, -ht), (rc + hr, ht), (rc - hr, ht)]
    P = [(x * c - y * s, x * s + y * c) for x, y in pts]
    return [("line", *P[i], *P[(i + 1) % 4]) for i in range(4)]
m = M("Carte_LED_anneau", f"{AN}\\Carte_LED_anneau.SLDPRT", AN, step=AN + r"\step\Carte_LED_anneau.step")
m.sketch("Esquisse_FR4", [("circle", 0, 0, 21.4), ("circle", 0, 0, 17.4), ])
m.feat("Circuit_FR4_1mm", "extrude", 11.0, 1.0)
m.sketch("Esquisse_Trou_fils_PCB", [("circle", hx, hy, 0.8)])
m.feat("Trou_fils_PCB", "cut", 12.1, 1.2)
ents = []
for t in LED_TH: ents += rect(20.4, 0.8, 2.0, t)
m.sketch("Esquisse_LED", ents); m.feat("LED_SK6812_x16", "extrude", 12.0, 2.0, merge=False)
ents = []
for t in LED_TH: ents += rect(18.6, 0.25, 0.5, t)
m.sketch("Esquisse_Condensateurs", ents); m.feat("Condensateurs_100nF_x16", "extrude", 12.0, 0.5, merge=False)
m.write()
# ---------------------------------------------------------------- Bande_LED : bande transparente fixe
m = M("Bande_LED", f"{AN}\\Bande_LED.SLDPRT", AN, step=AN + r"\step\Bande_LED.step")
m.sketch("Esquisse_Bande", [("circle", 0, 0, 27.5), ("circle", 0, 0, 21.6)]); m.feat("Bande_PMMA", "extrude", 12.2, 2.0)
m.sketch("Esquisse_Pied", [("circle", 0, 0, 22.2), ("circle", 0, 0, 21.6)]); m.feat("Pied_de_collage", "extrude", 12.0, 0.2)
m.write()
json.dump(["Bague_Rotative_175_TDB", "RotorSpacer_TDB", "Capot_Facade_Octo", "Carte_LED_anneau", "Bande_LED"], open(OUT / "liste.json", "w"))
print("macros écrites :", sorted(p.name for p in OUT.iterdir()))
