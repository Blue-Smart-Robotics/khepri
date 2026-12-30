"""controle systematique : taille du boitier et tension codees dans la reference fabricant contre l'empreinte et le net"""
import json, re, sys
B=json.load(open("bom.json")); N=json.load(open("nets.json"))
MUR={"03":"0201","15":"0402","18":"0603","21":"0805","31":"1206","32":"1210"}; SAM={"03":"0201","05":"0402","10":"0603","21":"0805","31":"1206","32":"1210"}; TDK={"0603":"0201","1005":"0402","1608":"0603","2012":"0805","3216":"1206","3225":"1210"}; CGA={"1":"0201","2":"0402","3":"0603","4":"0805","5":"1206","6":"1210"}
VM={"0G":4,"0J":6.3,"1A":10,"1C":16,"1E":25,"YA":35,"1V":35,"1H":50,"1J":63,"1N":75,"2A":100}; VS=dict(R=4,Q=6.3,P=10,O=16,A=25,L=35,B=50,C=100); VK={"9":6.3,"8":10,"4":16,"3":25,"5":50,"1":100,"2":200}; VA={"6":6.3,"Z":10,"Y":16,"3":25,"D":35,"5":50,"1":100}; VT=dict(J=6.3,L=10,E=16,T=25,G=35,U=50,H=100)
def lire(m):
    m=m.upper()
    r=re.match(r"(?:GRM|GCM|GRJ|GCJ|GRT)(\d\d)\w?\w?\w?(?:R|C|X)?.*?(0J|1A|1C|1E|YA|1V|1H|1J|2A)",m)
    if re.match(r"GRM|GCM|GRJ|GCJ",m):
        s=MUR.get(m[3:5]); v=None
        for k in VM:
            if k in m[6:11]: v=VM[k]; break
        return s,v
    if re.match(r"CL(03|05|10|21|31|32)[ABC]\d{3}",m): return SAM[m[2:4]],VS.get(m[9])
    r=re.match(r"C(1005|1608|2012|3216|3225|0603)[A-Z]\w\w(0J|1A|1C|1E|1V|1H|1N|2A)",m)
    if r: return TDK[r[1]],VM[r[2]]
    r=re.match(r"CGA(\d)\w\d\w\w\w(0J|1A|1C|1E|1V|1H|1N|2A)",m)
    if r: return CGA[r[1]],VM[r[2]]
    r=re.match(r"C(0201|0402|0603|0805|1206|1210)C\d{3}[A-Z](\d)",m)
    if r: return r[1],VK.get(r[2])
    r=re.match(r"(0201|0402|0603|0805|1206|1210)([6ZY3D51])[ACDG]\d{3}",m)
    if r: return r[1],VA.get(r[2])
    r=re.match(r"([JLETGUH])MK(063|105|107|212|316|325)",m)
    if r: return {"063":"0201","105":"0402","107":"0603","212":"0805","316":"1206","325":"1210"}[r[2]],VT[r[1]]
    r=re.match(r"(?:RC|RT|CRCW|MC|WSL|CSS2H-|RL|RK)(0201|0402|0603|0805|1206|2512)",m)
    if r: return r[1],None
    r=re.match(r"ERJ-?(1G|2R|3E|3R|6E|8E|PB6|PA3|PB3)",m)
    if r: return {"1G":"0201","2R":"0402","3E":"0603","3R":"0603","6E":"0805","8E":"1206","PB6":"0805","PA3":"0603","PB3":"0603"}[r[1]],None
    if m.startswith("RG1608") or m.startswith("RC1608") or m.startswith("MCWR06"): return "0603",None
    if m.startswith("RC1005") or m.startswith("NCP15"): return "0402",None
    r=re.match(r"8850122(0\d)",m)
    if r: return {"05":"0402","06":"0603","07":"0805","08":"1206","09":"1210"}[r[1]],None
    return None,None
def emp(fp):
    f=fp.split(":")[-1]
    for a,c in (("0603_1608","0603"),("0402_1005","0402"),("0805_2012","0805"),("1206_3216","1206"),("1210_3225","1210"),("2512_6332","2512"),("1608","0603"),("1005","0402"),("2012","0805"),("3216","1206"),("3225","1210"),("6430","2512"),("GCM188","0603"),("GRJ31","1206"),("G-188","0603"),("0201","0201"),("0402","0402"),("0603","0603"),("0805","0805"),("1206","1206"),("1210","1210"),("2512","2512")):
        if a in f: return c
if __name__=="__main__":
    for bd in ("khepri_carte_controle","pmp_khepri","bsr_drive_instrument"):
        inconnu=[]
        for f in B[bd]:
            m=f["F"].get("MPN") or (f["val"] if bd=="pmp_khepri" else "")
            if not re.match(r"[RC]\d",f["ref"]) or not m: continue
            s,v=lire(m); e=emp(f["fp"])
            if s and e and s!=e: print(bd,"TAILLE",f["ref"],f["val"],m,s,"!=",e,f["fp"])
            if s is None: inconnu.append(f["ref"]+":"+m)
        print(bd,"non decodes",inconnu[:30])
