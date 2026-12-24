"""show.py drc.json types,… [max] : détail des violations ; 'nc' = non connectés"""
import json, sys
d=json.load(open(sys.argv[1])); ty=sys.argv[2].split(","); mx=int(sys.argv[3]) if len(sys.argv)>3 else 30
L=[v for v in d["violations"] if v["type"] in ty] + (d["unconnected_items"] if "nc" in ty else [])+ (d.get("schematic_parity",[]) if "par" in ty else [])
for v in L[:mx]:
    print(v["type"], "|", v["description"][:110]); 
    for i in v["items"]: print("     ", i["description"][:90], "@", round(i["pos"]["x"],2), round(i["pos"]["y"],2))
print(len(L))
