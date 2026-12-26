"""lecteur.py <built.json> <build_it.tab.txt> <sortie.html> : animation d'assemblage autonome (three.js inclus, aucun acces reseau)"""
import json,sys,base64,gzip,subprocess,os,numpy as np
b=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); W=os.path.dirname(os.path.abspath(__file__))
buf=bytearray(); F=[]; idx={}
def put(a):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return o
for k,s in b["shapes"].items():
    p=np.frombuffer(base64.b64decode(s["positions"]),"<f4").reshape(-1,3); n=np.frombuffer(base64.b64decode(s["normals"]),"<f4").reshape(-1,3); i=np.frombuffer(base64.b64decode(s["indices"]),"<u4")
    o=p.min(0); e=float(max((p.max(0)-o).max(),1e-3)/65535); g=len(p)>65535; idx[k]=len(F)
    F.append(dict(n=len(p),m=len(i),o=[float(v) for v in o],e=e,g=int(g),p=put(np.round((p-o)/e).astype("<u2")),q=put(np.round(np.clip(n,-1,1)*127).astype("i1")),i=put(i.astype("<u4" if g else "<u2"))))
ids=[x["id"][len("main.asm#"):] for x in b["bodies"]]
def m(l):
    l=[l] if isinstance(l,str) else l; r=[]
    for q in l: r+=[i for i,a in enumerate(ids) if a==q or a.startswith(q+".") or a.startswith(q+"[")]
    return r
AX={"x":0,"y":1,"z":2}
def di(f):
    if isinstance(f,str): v=[0,0,0]; v[AX[f[1]]]=1 if f[0]=="+" else -1; return v
    return f
mm=lambda v: float(str(v).replace("mm",""))
E=[dict(titre=s["title"],note=s["note"],mv=[dict(a=m(q["add"]),o=m(q["on"]),d=di(q["from"]),dist=60,g=[mm(v) for v in q["slide"]] if "slide" in q else None) for q in s.get("moves",[])]) for s in d["steps"]]
import atelier
def forme(V,Fc):
    V=np.asarray(V,"f4"); Fc=np.asarray(Fc); T=V[Fc]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); p=T.reshape(-1,3); n=np.repeat(n,3,0)
    q=np.c_[np.round(p,3),np.round(n,2)]; _,k,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); p,n=p[k],n[k]; i=inv.reshape(-1)
    o=p.min(0); e=float(max((p.max(0)-o).max(),1e-3)/65535); g=len(p)>65535
    F.append(dict(n=len(p),m=len(i),o=[float(v) for v in o],e=e,g=int(g),p=put(np.round((p-o)/e).astype("<u2")),q=put(np.round(np.clip(n,-1,1)*127).astype("i1")),i=put(i.astype("<u4" if g else "<u2")))); return len(F)-1
def corps(a):
    x=b["bodies"][ids.index(a)]; s=b["shapes"][x["shape"]]; p=np.frombuffer(base64.b64decode(s["positions"]),"<f4").reshape(-1,3); M=np.array(x["matrix"],float).reshape(4,4).T; return p@M[:3,:3].T+M[:3,3],np.frombuffer(base64.b64decode(s["indices"]),"<u4").reshape(-1,3),x["color"]
AT=atelier.scenes(forme,corps)
J=dict(ateliers=AT,formes=F,pieces=[dict(n=x["path"][-1] if len(x["path"])<3 or x["path"][1] in("pieces","cables","bouton","garde") else x["path"][1].replace("_"," ")+", "+x["path"][-1],f=idx[x["shape"]],m=x["matrix"],c=x["color"]) for x in b["bodies"]],etapes=E)
js=subprocess.run([W+"/npm/node_modules/.bin/esbuild",W+"/lecteur.js","--bundle","--minify","--format=iife","--legal-comments=inline"],capture_output=True,text=True,cwd=W+"/npm",env=dict(os.environ,NODE_PATH=W+"/npm/node_modules")); assert js.returncode==0,js.stderr
h=open(W+"/lecteur_gabarit.html").read().replace("%SCENE%",json.dumps(J,ensure_ascii=False).replace("</","<\\/")).replace("%GEO%",base64.b64encode(gzip.compress(bytes(buf),9)).decode()).replace("%JS%",js.stdout.replace("</script","<\\/script"))
open(sys.argv[3],"w").write(h); print(len(h)//1000,"ko",len(E),"etapes +",len(AT),"ateliers",len(ids),"pieces")
