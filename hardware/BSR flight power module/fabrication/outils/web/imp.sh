#!/bin/bash
# imp.sh : reimporte khepri.step et cables.step dans le projet 3D, puis releve les noms des corps
ROOT=${MAQUETTE:-/mnt/user-data/outputs/artifacts/0aec29cf-5df3-451a-b291-a4f8395705ed}; cad=${CAD:?mettre dans CAD la commande de l’outil 3D Builds}; P=$ROOT/project
for f in khepri cables; do rm -f $P/$f.step.1.txt $P/$f.step.2.txt $P/$f.step.txt; done; rm -f $P/*.asm.txt $P/*.part.txt $P/*.stl.txt $P/manifest.txt $P/design.mesh.txt $P/preview.mesh.txt; mv $P/build_it.tab.txt $P/try_it.tab.txt /tmp/ 2>/dev/null
$cad $P --manifest new --import /home/claude/work/web/khepri.step 2>&1 | grep -i "imported\|error" | cut -c1-300
$cad $P --places 2>&1 | grep "main.asm#" | sed 's/: origin.*//' | cut -d'#' -f2 | sort | uniq > /home/claude/work/web/noms.txt; wc -l /home/claude/work/web/noms.txt
rm -f $P/main.asm.txt; $cad $P --import /home/claude/work/web/cables.step 2>&1 | grep -i "imported\|error" | cut -c1-300
mv /tmp/build_it.tab.txt /tmp/try_it.tab.txt $P/ 2>/dev/null; ls $P | wc -l
