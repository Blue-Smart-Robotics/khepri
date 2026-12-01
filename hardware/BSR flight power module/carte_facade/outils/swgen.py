"""Generates flat SolidWorks Basic (.swb) macros that build native parts in-process.
All sketch coordinates are precomputed (model mm -> sketch m) in Python."""
import math
BASE = r"C:\Users\amass\Documents\SmartKnob_import\02_reconstruction"

HEADER = r'''Dim swApp As Object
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

Function FeatByName(nm)
    Dim f As Object
    Set f = Part.FirstFeature
    Do While Not f Is Nothing
        If f.Name = nm Then
            Set FeatByName = f
            Exit Function
        End If
        Set f = f.GetNextFeature
    Loop
    Set FeatByName = Nothing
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

def f(v):
    s = repr(round(float(v), 9))
    return s

def tosk(plane, p):
    x, y, z = (c / 1000.0 for c in p)
    if plane == "front":
        return (x, y)
    if plane == "top":
        return (x, -z)
    if plane == "right":
        return (-z, y)
    raise ValueError(plane)

PLANES = {"front": 1, "top": 2, "right": 3}

class PartGen:
    def __init__(self, name, base=BASE):
        self.name = name
        self.base = base
        self.body = []
        self.nsk = 0
        self.nfeat = 0
    def e(self, s):
        self.body.append("    " + s)
    def seg(self, expr, kind):
        self.e(f"Set sg = {expr}")
        self.e(f'If sg Is Nothing Then NBad = NBad + 1')
    def sketch(self, plane, items, name=None, plane_feat=None):
        """plane: front/top/right. plane_feat: name of a ref plane feature parallel to `plane` (same mapping)."""
        self.nsk += 1
        nm = name or f"Esquisse{self.nsk}"
        if plane_feat:
            self.e(f'Set pf = FeatByName("{plane_feat}")')
        else:
            self.e(f"Set pf = PlaneFeat({PLANES[plane]})")
        self.e("Part.ClearSelection2 True")
        self.e("pf.Select2 False, 0")
        self.e("SM.InsertSketch True")
        self.e("SM.AddToDB = True")
        self.e("NBad = 0")
        self.e("Set ax = Nothing")
        T = lambda p: tosk(plane, p)
        for it in items:
            k = it[0]
            if k in ("L", "CL"):
                a, b = T(it[1]), T(it[2])
                if k == "L":
                    self.seg(f"SM.CreateLine({f(a[0])}, {f(a[1])}, 0, {f(b[0])}, {f(b[1])}, 0)", k)
                else:
                    self.e(f"Set ax = SM.CreateCenterLine({f(a[0])}, {f(a[1])}, 0, {f(b[0])}, {f(b[1])}, 0)")
            elif k == "C":
                c = T(it[1])
                self.seg(f"SM.CreateCircleByRadius({f(c[0])}, {f(c[1])}, 0, {f(it[2] / 1000)})", k)
            elif k == "A":  # start, mid, end
                a, m, b = T(it[1]), T(it[2]), T(it[3])
                self.seg(f"SM.Create3PointArc({f(a[0])}, {f(a[1])}, 0, {f(b[0])}, {f(b[1])}, 0, {f(m[0])}, {f(m[1])}, 0)", k)
            elif k == "POLY":
                c, v = T(it[1]), T(it[2])
                self.e(f"vv = SM.CreatePolygon({f(c[0])}, {f(c[1])}, 0, {f(v[0])}, {f(v[1])}, 0, {it[3]}, True)")
                self.e("If IsEmpty(vv) Then NBad = NBad + 1")
            elif k == "SPL":
                pts = [T(p) for p in it[1]]
                n = 3 * len(pts) - 1
                self.e(f"ReDim pts({n}) As Double")
                for i, p in enumerate(pts):
                    self.e(f"pts({3*i}) = {f(p[0])}: pts({3*i+1}) = {f(p[1])}: pts({3*i+2}) = 0")
                self.seg("SM.CreateSpline2((pts), False)", k)
            else:
                raise ValueError(k)
        self.e("SM.AddToDB = False")
        self.e("SM.InsertSketch True")
        self.e("Set skf = Part.FeatureByPositionReverse(0)")
        self.e('If skf.GetTypeName2 = "FlatPattern" Then Set skf = Part.FeatureByPositionReverse(1)')   # toles : le deplie reste en dernier
        self.e(f'skf.Name = "{nm}"')
        self.e(f'Lg "sk|{nm}|n={len(items)}|bad=" & NBad')
    def _sel(self):
        self.e("Part.ClearSelection2 True")
        self.e("skf.Select2 False, 0")
    def _ext(self, name, sd, flipdir, t1, t2, d1, d2, t0=0, off=0.0, flipoff=False, merge=True):
        self._sel()
        self.e(f"Set fe = FM.FeatureExtrusion3({sd}, False, {flipdir}, {t1}, {t2}, {f(d1/1000)}, {f(d2/1000)}, False, False, False, False, 0, 0, False, False, False, False, {merge}, True, True, {t0}, {f(off/1000)}, {flipoff})")
        self.e(f'Call Report(fe, "{name}")')
    def _cut(self, name, sd, flipdir, t1, t2, d1, d2, t0=0, off=0.0, flipoff=False, draft=None, outward=False):
        self._sel()
        dchk = "True" if draft else "False"
        dang = f(math.radians(draft)) if draft else "0"
        self.e(f"Set fe = FM.FeatureCut4({sd}, False, {flipdir}, {t1}, {t2}, {f(d1/1000)}, {f(d2/1000)}, {dchk}, False, {outward}, False, {dang}, 0, False, False, False, False, False, True, True, True, True, False, {t0}, {f(off/1000)}, {flipoff}, False)")
        self.e(f'Call Report(fe, "{name}")')
    # ---- front-plane (XY) z helpers: extrude goes +Z, cut goes -Z by default
    def extrude_z(self, name, z0, z1, merge=True):
        d = z1 - z0
        if abs(z0) < 1e-9:
            self._ext(name, True, False, 0, 0, d, 0, merge=merge)
        else:
            self._ext(name, True, False, 0, 0, d, 0, 3, abs(z0), z0 < 0, merge=merge)
    def cut_z(self, name, z0, z1):
        d = z1 - z0
        if abs(z1) < 1e-9:
            self._cut(name, True, False, 0, 0, d, 0)
        else:
            self._cut(name, True, False, 0, 0, d, 0, 3, abs(z1), z1 < 0)
    def extrude_mid(self, name, depth):
        self._ext(name, True, False, 6, 0, depth, 0)
    def cut_mid(self, name, depth):
        self._cut(name, True, False, 6, 0, depth, 0)
    def cut_through(self, name):
        self.cut_mid(name, 400)
    def extrude_dir(self, name, depth, flip=False):
        self._ext(name, True, flip, 0, 0, depth, 0)
    def cut_dir(self, name, depth, flip=False):
        self._cut(name, True, flip, 0, 0, depth, 0)
    def cut_off(self, name, start, depth):
        """blind cut starting at signed offset `start` along the sketch-plane normal, going toward -normal by depth"""
        self._cut(name, True, False, 0, 0, depth, 0, 3 if abs(start) > 1e-9 else 0, abs(start), start < 0)
    def cut_off_draft(self, name, start, depth, angle, outward=False, flipdir=False):
        self._cut(name, True, flipdir, 0, 0, depth, 0, 3 if abs(start) > 1e-9 else 0, abs(start), start < 0, draft=angle, outward=outward)
    def extrude_off(self, name, start, depth, merge=True):
        """boss starting at signed offset `start` along the normal, going +normal by depth"""
        self._ext(name, True, False, 0, 0, depth, 0, 3 if abs(start) > 1e-9 else 0, abs(start), start < 0, merge=merge)
    def revolve(self, name, cut=False):
        c = "True" if cut else "False"
        call = f"FM.FeatureRevolve2(True, True, False, {c}, False, False, 0, 0, 6.28318530717959, 0, False, False, 0, 0, 0, 0, 0, True, True, True)"
        self._sel()
        self.e(f"Set fe = {call}")
        for mk in (4, 16):
            self.e("If fe Is Nothing Then")
            self.e("    Part.ClearSelection2 True")
            self.e("    skf.Select2 False, 0")
            self.e("    Set sd = Part.SelectionManager.CreateSelectData")
            self.e(f"    sd.Mark = {mk}")
            self.e("    If Not ax Is Nothing Then ax.Select4 True, sd")
            self.e(f"    Set fe = {call}")
            self.e("End If")
        self.e(f'Call Report(fe, "{name}")')
    def plane_offset(self, name, base_plane, dist, flip=False):
        self.e("Part.ClearSelection2 True")
        self.e(f"PlaneFeat({PLANES[base_plane]}).Select2 False, 0")
        opt = 8 | (256 if flip else 0)
        self.e(f"Set fe = FM.InsertRefPlane({opt}, {f(dist/1000)}, 0, 0, 0, 0)")
        self.e(f'Call Report(fe, "{name}")')
    def raw(self, s):
        self.e(s)
    def macro(self):
        prt = f"{self.base}\\{self.name}.SLDPRT"
        stp = f"{self.base}\\step\\{self.name}.step"
        log = f"{self.base}\\logs\\{self.name}.log"
        main = [
            "Sub main()",
            "    Set swApp = Application.SldWorks",
            f'    LogF = "{log}"',
            "    Open LogF For Output As #3",
            f'    Print #3, "start|{self.name}"',
            "    Close #3",
            "    Dim SM As Object, FM As Object, pf As Object, sg As Object, ax As Object",
            "    Dim skf As Object, fe As Object, sd As Object",
            "    Dim vv As Variant",
            "    Dim NBad As Integer",
            "    Dim e1 As Long, w1 As Long, bb As Boolean",
            "    Set Part = swApp.NewDocument(swApp.GetUserPreferenceStringValue(8), 0, 0, 0)",
            "    If Part Is Nothing Then",
            '        Lg "FAIL|newdoc"',
            "        Exit Sub",
            "    End If",
            "    Set SM = Part.SketchManager",
            "    Set FM = Part.FeatureManager",
            "    NFail = 0",
            "    SM.DisplayWhenAdded = False",
            "    On Error Resume Next",
        ] + self.body + [
            "    SM.DisplayWhenAdded = True",
            "    Part.ClearSelection2 True",
            "    Part.ViewZoomtofit2",
            "    e1 = 0: w1 = 0",
            f'    bb = Part.Extension.SaveAs("{prt}", 0, 1, Nothing, e1, w1)',
            '    Lg "save_prt|" & bb & "|" & e1',
            "    e1 = 0: w1 = 0",
            f'    bb = Part.Extension.SaveAs("{stp}", 0, 1, Nothing, e1, w1)',
            '    Lg "save_step|" & bb & "|" & e1',
            '    Lg "final|vol=" & Format(Vol(), "0.000") & "|box=" & BoxStr() & "|fails=" & NFail',
            "    swApp.CloseDoc Part.GetTitle",
            '    Lg "end"',
            "End Sub",
        ]
        return (HEADER + "\n" + "\n".join(main) + "\n")
    def write(self, outdir):
        p = f"{outdir}/{self.name}.swb"
        with open(p, "w", encoding="cp1252", newline="") as fh:
            fh.write(self.macro())
        return p

def pol(r, deg, z=0.0):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a), z)
