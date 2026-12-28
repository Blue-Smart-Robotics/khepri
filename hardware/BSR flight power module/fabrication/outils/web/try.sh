#!/bin/bash
# try.sh : genere et joue l'onglet Try it
cd /home/claude/work/web && python3 web_try.py | cut -c1-120 && cd ${MAQUETTE:-/mnt/user-data/outputs/artifacts/0aec29cf-5df3-451a-b291-a4f8395705ed} && timeout 580 ${CAD:?mettre dans CAD la commande de l’outil 3D Builds} project --try /home/claude/work/web/try.png > /home/claude/work/web/try.log 2>&1
grep -v "STEP file came\|Materials\|Strength\|Still open\|safety check\|grips up close\|picture has a row" /home/claude/work/web/try.log | cut -c1-420 | tail -${1:-50}
