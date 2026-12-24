#!/bin/bash
# controle.sh : controle final KiCad des 6 cartes (regles, liaisons, schema)
M="/home/claude/khepri/hardware/BSR flight power module"
for n in carte_facade carte_controle carte_pmp bsr_drive_instrument ecran_rond_1.75 carte_led_anneau; do
  f=$(ls "$M/$n"/*.kicad_pcb | head -1); s="${f%.kicad_pcb}.kicad_sch"; o=""; [ -f "$s" ] && o="--schematic-parity"
  kc kicad-cli pcb drc --severity-all $o --format json -o /home/claude/work/final/$n.json "$f" >/dev/null 2>&1
  [ -f "$s" ] && kc kicad-cli sch erc --severity-all --format json -o /home/claude/work/final/${n}_erc.json "$s" >/dev/null 2>&1
  python3 - "$n" <<'PY'
import json, sys, os, collections
n=sys.argv[1]; d=json.load(open(f"/home/claude/work/final/{n}.json")); c=collections.Counter(v["severity"] for v in d["violations"])
e=f"/home/claude/work/final/{n}_erc.json"; q="pas de schema"
if os.path.exists(e): x=[v["severity"] for sh in json.load(open(e))["sheets"] for v in sh["violations"]]; q=dict(collections.Counter(x)) or "ERC 0"
print(n, "| DRC", dict(c) or 0, "| non relies", len(d["unconnected_items"]), "| ecarts schema", len(d.get("schematic_parity",[])), "|", q)
PY
done
