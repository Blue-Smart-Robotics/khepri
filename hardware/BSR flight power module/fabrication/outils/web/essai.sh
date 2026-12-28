#!/bin/bash
# essai.sh <onglet> : genere et verifie un onglet, n'affiche que ce qui compte
cd ${MAQUETTE:-/mnt/user-data/outputs/artifacts/0aec29cf-5df3-451a-b291-a4f8395705ed} && ${CAD:?mettre dans CAD la commande de l’outil 3D Builds} project --tab $1 > /home/claude/work/web/tab.log 2>&1
awk "/^Tab $1/{f=1} f" /home/claude/work/web/tab.log > /home/claude/work/web/tab2.log
o=$(grep -o '/root/.cache/claude-cad/builds-open-[0-9]*.txt' /home/claude/work/web/tab.log | head -1); [ -n "$o" ] && cat $o >> /home/claude/work/web/tab2.log
grep -v 'If you changed the design\|If the person asked\|hasn.t had its safety\|STEP file came' /home/claude/work/web/tab2.log | cut -c1-${2:-600} | sort -u -k3 | head -${3:-80}
