#!/bin/bash
N=$1
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3; D=/Users/rootmout/Projects/stix/v4/carte-unique; T=/Users/rootmout/.claude/jobs/94002cc3/tmp/cand
grep -E 'incomplete' $D/freerouting/led-bar-v4-$N.freerouting.log | tail -1
cp $D/led-bar-v4.kicad_pro $T/c$N.kicad_pro; cp $D/led-bar-v4.kicad_dru $T/c$N.kicad_dru
cd /Users/rootmout/.claude/jobs/94002cc3/tmp && $P -c "
import pcbnew
b=pcbnew.LoadBoard('$D/led-bar-v4.kicad_pcb')
print('import',pcbnew.ImportSpecctraSES(b,'$D/freerouting/led-bar-v4-$N.ses'), len(b.GetTracks()))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard('$T/c$N.kicad_pcb', b)
" 2>&1 | grep -v -i -E 'fontconfig|assert'
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --format json --severity-error -o $T/drc_$N.json $T/c$N.kicad_pcb 2>&1 | grep -v -i fontconfig | tail -1
python3 -c "
import json; d=json.load(open('$T/drc_$N.json'))
from collections import Counter
v=d['violations']; print('violations',len(v), Counter(x['type'] for x in v)); print('unconnected',len(d['unconnected_items']))
for x in v:
  if x['type']!='track_width': print(x['type'], x['description'][:90], [ (i['description'][:60], i['pos']) for i in x['items']])
for x in d['unconnected_items']: print('UNC', [ (i['description'][:60], i['pos']) for i in x['items']])
"
