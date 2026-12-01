import re,sys
d=open(sys.argv[1],encoding='utf-8').read()
d=d.replace('(width 200)','(width 150)').replace('(clearance 200)','(clearance 125)')
P=['VCC','"/5. Abaisseur 3,3 V (repris du 1,64 po)/BUCK_SW"']; M=['MOT_U','MOT_V','MOT_W']
i=d.index('(class kicad_default'); j=d.index('(circuit',i)
seg=d[i:j]
for n in P+M: seg=re.sub(r'(?<=\s)'+re.escape(n)+r'(?=[\s)])','',seg)
d=d[:i]+seg+d[j:]
j=d.index('(circuit',i); end=d.index('\n    )',d.index('(rule',j))+6
cls=''.join(f'''
    (class {nm} {" ".join(ns)}
      (circuit (use_via "Via[0-3]_600:300_um"))
      (rule (width {w}) (clearance 150))
    )''' for nm,ns,w in [('Puissance',P,300),('Moteur',M,300)])
d=d[:end]+cls+d[end:]
open(sys.argv[2],'w',encoding='utf-8').write(d)
# via plus petit 0,45/0,2 mm
d=open(sys.argv[2],encoding='utf-8').read()
if '(padstack "Via[0-3]_600:300_um"' not in d: sys.exit(0)
old=d[d.index('    (padstack "Via[0-3]_600:300_um"'):]
old=old[:old.index('\n    )')+6]
new=old.replace('600:300','450:200').replace('600)','450)')
d=d.replace(old,old+'\n'+new).replace('(via "Via[0-3]_600:300_um")','(via "Via[0-3]_450:200_um")').replace('(use_via "Via[0-3]_600:300_um")','(use_via "Via[0-3]_450:200_um")')
open(sys.argv[2],'w',encoding='utf-8').write(d)
