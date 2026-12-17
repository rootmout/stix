#!/bin/zsh
S=/private/tmp/claude-501/s/232164559050/scratchpad/v020
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
W=$S/work/hardware/stix; B=$W/stix.kicad_pcb; N=$1; BOX=${2:-}; BASE=${BASE:-$S/stepB.kicad_pcb}
grep -i "incomplete connections" $S/fr/${N}p.freerouting.log | tail -1 | sed 's/.*INFO//' | cut -c1-200
cp $BASE $B
$P $S/merge_ses.py $B $S/fr/${N}p.ses $B $BOX 2>&1 | grep "ajout\|rempl"
$K pcb drc --schematic-parity --format json -o $S/drc_$N.json $B >/dev/null 2>&1; python3 - <<PY
import json,collections
d=json.load(open('$S/drc_$N.json'))
print(collections.Counter(v['type'] for v in d['violations'] if not v['type'].startswith('silk')))
print('unconnected', len(d['unconnected_items']), 'parity', len(d.get('schematic_parity',[])))
for v in d['violations']:
    if not v['type'].startswith('silk') and v['type']!='lib_footprint_mismatch':
        print(v['type'], [ (i['description'][:55], round(i['pos']['x'],1), round(i['pos']['y'],1)) for i in v['items']])
for u in d['unconnected_items']: print('UNC', [ (i['description'][:50], round(i['pos']['x'],1), round(i['pos']['y'],1)) for i in u['items']])
for v in d.get('schematic_parity',[]): print('PAR', v['description'][:90], [i['description'][:40] for i in v['items']])
PY
