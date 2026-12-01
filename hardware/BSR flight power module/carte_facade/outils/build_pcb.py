import pcbnew, xml.etree.ElementTree as ET, math, os, sys
PRJ=r"C:\Users\amass\Desktop\Smart Knob Facade\KiCad_carte_facade"
STD=r"C:\Users\amass\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints"
LIBS={'edolly':PRJ+r"\lib\edolly.pretty",'facade':PRJ+r"\lib\facade.pretty"}
def libpath(l): return LIBS.get(l, os.path.join(STD,l+'.pretty'))
mm=pcbnew.FromMM
b=pcbnew.CreateEmptyBoard() if hasattr(pcbnew,'CreateEmptyBoard') else pcbnew.BOARD()
b.SetCopperLayerCount(4)
t=ET.parse(PRJ+r"\netlist.xml")
netof={}
for n in t.iter('net'):
    for nd in n.iter('node'): netof[(nd.get('ref'),nd.get('pin'))]=n.get('name')
nets={}
def getnet(name):
    if name not in nets:
        ni=pcbnew.NETINFO_ITEM(b,name); b.Add(ni); nets[name]=ni
    return nets[name]
fps={}
for c in t.iter('comp'):
    ref=c.get('ref'); fpid=c.findtext('footprint'); lib,name=fpid.split(':',1)
    fp=pcbnew.FootprintLoad(libpath(lib),name)
    if fp is None: print('MISSING',ref,fpid); continue
    fp.SetReference(ref); fp.SetValue(c.findtext('value'))
    fp.SetFPIDAsString(fpid) if hasattr(fp,'SetFPIDAsString') else None
    # path for schematic link
    sp=c.find('sheetpath').get('tstamps'); ts=c.findtext('tstamps') or c.find('tstamps').text
    try: fp.SetPath(pcbnew.KIID_PATH(sp+ts.split()[0]))
    except Exception as e: pass
    b.Add(fp); fps[ref]=fp
    for pad in fp.Pads():
        nn=netof.get((ref,pad.GetNumber()))
        if nn: pad.SetNet(getnet(nn))
# contour octogonal : carre 80 x 80 centre sur (150,100), coins coupes a 45 deg, 95 mm entre pans coupes opposes
import math as _m
_C=47.5*_m.sqrt(2)
_V=[(40,_C-40),(_C-40,40),(-(_C-40),40),(-40,_C-40),(-40,-(_C-40)),(-(_C-40),-40),(_C-40,-40),(40,-(_C-40))]
for _i in range(8):
    _a=_V[_i]; _c=_V[(_i+1)%8]
    r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_SEGMENT); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1))
    r.SetStart(pcbnew.VECTOR2I(mm(150+_a[0]),mm(100+_a[1]))); r.SetEnd(pcbnew.VECTOR2I(mm(150+_c[0]),mm(100+_c[1]))); b.Add(r)
KX,KY=132.67,100.0
def put(ref,x,y,rot=0,side='F'):
    fp=fps[ref]
    if side=='B' and not fp.IsFlipped(): fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT if hasattr(pcbnew,'FLIP_DIRECTION_LEFT_RIGHT') else False)
    fp.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y))); fp.SetOrientationDegrees(rot); fp._placed=True
O=100.0
place={
 'U103':(KX,KY,180,'F'),
 'H105':(KX+5.13,KY+8.88,0,'F'),'H106':(KX-10.25,KY,0,'F'),'H107':(KX+5.13,KY-8.88,0,'F'),
 'H101':(KX,70.2,0,'F'),'H102':(KX,129.8,0,'F'),'H103':(185.0,82.0,0,'F'),'H104':(184.0,118.0,0,'F'),
 'J9':(171.35,97.73,0,'F'),'J102':(150.0,66.5,0,'F'),'U106':(120.39,70.05,0,'F'),
 'C133':(KX+2.0,KY+3.5,180,'F'),
 'R143':(KX,KY+23.5,90,'B'),'R144':(KX,KY+15.6,90,'B'),'R145':(KX,KY-15.6,90,'B'),'R146':(KX,KY-23.5,90,'B'),
 'J104':(KX+16.82,KY+18.58,45,'B'),'U102':(156.0,127.0,0,'B'),'U104':(118.5,118.0,90,'B'),'Q101':(123.5,109.0,0,'B'),
 'U101':(151.0,96.0,0,'B'),'J103':(125.35,128.9,0,'B'),'J101':(150.0,134.5,180,'B'),
 'U4':(171.35,79.5,0,'B'),'J3':(180.0,125.0,0,'B'),'U1':(163.0,109.0,0,'B'),'L1':(163.0,113.5,0,'B'),
 'U105':(113.5,104.0,0,'B'),'D103':(163.5,136.0,0,'B'),
}
LED=[(83.37,104.94,-67.5),(91.74,115.25,-22.5),(104.94,116.63,22.5),(115.25,108.26,67.5),(116.63,95.06,112.5),(108.26,84.75,157.5),(95.06,83.37,-157.5),(84.75,91.74,-112.5)]
LC=[(85.03,110.0,33.7),(90.0,114.97,56.2),(110.0,114.97,123.7),(114.97,110.0,146.2),(114.97,90.0,-146.3),(110.0,85.03,-123.8),(90.0,85.03,-56.3),(85.03,90.0,-33.8)]
for i in range(8):
    x,y,a=LED[i]; place[f'D{110+i}']=(KX+x-O,KY+y-O,a,'F')
    x,y,a=LC[i]; place[f'C{150+i}']=(KX+x-O,KY+y-O,a,'F')
for ref,(x,y,a,sd) in place.items(): put(ref,x,y,a,sd)
anchor_override={'C111':'U101','C112':'U101','C113':'U101','C114':'U101','C116':'U101','C117':'U101','C119':'U101','C123':'U101','R120':'U101','R121':'U101','R122':'U101','R124':'U101','D125':'U101','R126':'U101','R127':'U101','FB115':'U101',
 'C128':'U102','C129':'U102','C130':'U102','C131':'U102','C132':'U102','C147':'U104','C148':'U104','NT101':'U104','C158':'U106','C149':'U105',
 'C101':'J101','C102':'J101','C2':'U1','C3':'U1','C4':'U1','C5':'U1','R2':'U1','R5':'U1','R7':'U1','LED1':'U1','R3':'U1',
 'C11':'U4','C17':'U4','C18':'U4','C26':'U4','R10':'U4','R12':'U4','R16':'U4','C30':'J9','C31':'J9','R39':'U4','R40':'U4','R41':'U4'}
POW={'GND','3V3','VCC','GNDA'}
def bbox(fp):
    bb=fp.GetCourtyard(pcbnew.F_CrtYd if not fp.IsFlipped() else pcbnew.B_CrtYd).BBox() if hasattr(fp,'GetCourtyard') else None
    if bb is None or bb.GetWidth()==0: bb=fp.GetBoundingBox(False,False)
    return (pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetRight()),pcbnew.ToMM(bb.GetBottom()))
def is_tht(fp): return any(p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH or p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH for p in fp.Pads())
placed=[f for f in fps.values() if getattr(f,'_placed',False)]
def overlaps(fp,side):
    a=bbox(fp); m=0.25
    if a[0]<X0+0.8 or a[1]<Y0+0.8 or a[2]>X1-0.8 or a[3]>Y1-0.8: return True
    cx,cy=(a[0]+a[2])/2,(a[1]+a[3])/2
    if side=='F' and math.hypot(cx-KX,cy-KY)<24: return True
    for o in placed:
        if o is fp: continue
        os_='B' if o.IsFlipped() else 'F'
        if os_!=side and not is_tht(o) and not is_tht(fp): continue
        c=bbox(o)
        mm_=1.6 if (o.GetReference().startswith('U') or fp.GetReference().startswith('U')) else 0.7
        if a[0]<c[2]+mm_ and a[2]>c[0]-mm_ and a[1]<c[3]+mm_ and a[3]>c[1]-mm_: return True
    return False
order=sorted([r for r in fps if not getattr(fps[r],'_placed',False)])
for ref in order:
    fp=fps[ref]
    an=anchor_override.get(ref)
    if not an:
        mine={p.GetNetname() for p in fp.Pads()}-POW
        best=None;bs=0
        for o in placed:
            sc=len(mine & {p.GetNetname() for p in o.Pads()})
            if sc>bs: bs=sc;best=o
        an=best.GetReference() if best else 'U101'
    A=fps[an]; side='B' if A.IsFlipped() else 'F'
    if side=='F': side='B'   # passives go on the rear by default
    ax,ay=pcbnew.ToMM(A.GetPosition().x),pcbnew.ToMM(A.GetPosition().y)
    ok=False
    for rr in [x*0.5 for x in range(2,120)]:
        for k in range(int(6+rr*3)):
            th=2*math.pi*k/int(6+rr*3)
            for rot in (0,90):
                put(ref,ax+rr*math.cos(th),ay+rr*math.sin(th),rot,side)
                if not overlaps(fp,side): ok=True;break
            if ok:break
        if ok:break
    if not ok: print('NOPLACE',ref)
    placed.append(fp)
b.Save(PRJ+r"\carte_facade.kicad_pcb")
print('saved',len(fps))
