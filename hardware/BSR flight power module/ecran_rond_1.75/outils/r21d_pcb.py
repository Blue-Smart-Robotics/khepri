"""C4 recule de 1,2 mm : la fiche GH 8 de J2 doit pouvoir sortir de son embase"""
import gc; gc.disable()
import pcbnew,sys,os
b=pcbnew.LoadBoard(sys.argv[1]); V=lambda x,y:pcbnew.VECTOR2I(int(x*1e6),int(y*1e6)); T={f.GetReference():f for f in b.GetFootprints()}
c=T["C4"]; p=c.GetPosition(); c.SetPosition(pcbnew.VECTOR2I(p.x+int(.4e6),p.y-int(1.2e6))); J=[]
for t in b.GetTracks():
    e=[(round(q.x/1e6,2),round(q.y/1e6,2)) for q in (t.GetStart(),t.GetEnd())]
    if t.GetNetname()=="PA_CTRL" or (t.GetNetname()=="GND" and (107.85,104.35) in e): J.append(t)
for j in J: b.Remove(j)
b.Save(sys.argv[2]); os._exit(0)
