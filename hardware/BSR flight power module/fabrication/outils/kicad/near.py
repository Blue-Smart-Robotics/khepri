"""near.py dump.json layer x y [r] : ce qui se trouve près d'un point"""
import json, sys, math
D=json.load(open(sys.argv[1])); L=sys.argv[2]; x,y=float(sys.argv[3]),float(sys.argv[4]); r=float(sys.argv[5]) if len(sys.argv)>5 else 0.5
def dseg(px,py,a,b,c,d):
    vx,vy=c-a,d-b; n=vx*vx+vy*vy; t=0 if n==0 else max(0,min(1,((px-a)*vx+(py-b)*vy)/n)); return math.hypot(px-a-t*vx,py-b-t*vy)
for t in D["tracks"]:
    if (L=="*" or t[6]==L) and dseg(x,y,*t[:4])<r+t[4]/2: print("piste",[round(v,3) for v in t[:5]],t[5],t[6])
for v in D["vias"]:
    if math.hypot(v[0]-x,v[1]-y)<r+v[2]/2: print("via",[round(q,3) for q in v[:4]],v[4])
for p in D["pads"]:
    if (L=="*" or L in p["layers"]) and math.hypot(p["x"]-x,p["y"]-y)<r+1: print("pad",p["ref"],p["n"],p["net"],round(p["x"],3),round(p["y"],3))
