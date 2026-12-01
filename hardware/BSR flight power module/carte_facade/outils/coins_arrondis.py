# Arrondit les 8 coins du contour octogonal (r = 1 mm, rayon interieur des pliages des toles de fermeture)
import pcbnew, math
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
P=PRJ+r"\carte_facade.kicad_pcb"
b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM
CX,CY,H=150.0,100.0,40.0; C=47.5*math.sqrt(2); R=1.0
V=[(H,C-H),(C-H,H),(-(C-H),H),(-H,C-H),(-H,-(C-H)),(-(C-H),-H),(C-H,-H),(H,-(C-H))]
for d in list(b.GetDrawings()):
    if d.GetLayer()==pcbnew.Edge_Cuts: b.Remove(d)
tg=R*math.tan(math.radians(22.5)); k=R/math.cos(math.radians(22.5))-R
A=[];B=[];M=[]
for i in range(8):
    p0,p1,p2=V[i-1],V[i],V[(i+1)%8]
    d0=(p1[0]-p0[0],p1[1]-p0[1]); l=math.hypot(*d0); d0=(d0[0]/l,d0[1]/l)
    d1=(p2[0]-p1[0],p2[1]-p1[1]); l=math.hypot(*d1); d1=(d1[0]/l,d1[1]/l)
    A.append((p1[0]-d0[0]*tg,p1[1]-d0[1]*tg)); B.append((p1[0]+d1[0]*tg,p1[1]+d1[1]*tg))
    bi=(d1[0]-d0[0],d1[1]-d0[1]); l=math.hypot(*bi); M.append((p1[0]+bi[0]/l*k,p1[1]+bi[1]/l*k))
def V2(p): return pcbnew.VECTOR2I(mm(CX+p[0]),mm(CY+p[1]))
for i in range(8):
    a=pcbnew.PCB_SHAPE(b); a.SetShape(pcbnew.SHAPE_T_ARC); a.SetLayer(pcbnew.Edge_Cuts); a.SetWidth(mm(0.1))
    a.SetArcGeometry(V2(A[i]),V2(M[i]),V2(B[i])); b.Add(a)
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetStart(V2(B[i])); s.SetEnd(V2(A[(i+1)%8])); b.Add(s)
b.Save(P); print('ok')
