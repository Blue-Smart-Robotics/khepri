#!/bin/bash
# passe.sh A conf B [relances] [timeout] : route la carte A.kicad_pcb (remplie, A.json a jour) avec conf, ecrit B.kicad_pcb, B.json (rempli) et B.drc.json
A=$1; C=$2; B=$3; R=${4:-10}; T=${5:-900}
python3 ../router/prep.py $A.json $C.json $B.txt && RELANCES=$R timeout $T ../router/kroute $B.txt $B.out 300 > $B.log 2>&1; tail -1 $B.log
kpy ../router/apply.py $A.kicad_pcb $B.out $B.txt.nets.json $B.t.kicad_pcb 2>&1 | tail -1; kpy ../lib/refill.py $B.t.kicad_pcb $B.kicad_pcb >/dev/null 2>&1; rm -f $B.t.kicad_pcb
kpy ../lib/fulldump.py $B.kicad_pcb $B.json 2>&1 | tail -1; ../base/run_drc.sh $B.kicad_pcb $B.drc.json >/dev/null 2>&1; python3 ../base/resume.py $B.drc.json | grep -v warning
