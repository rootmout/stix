#!/bin/zsh
# Usage: KIKIT_PATH=<kikit> [ROWS=6 TEXT='...' NAME=stix-panel] ./make_panel.sh ../stix/stix.kicad_pcb <dossier>
# ROWS : nombre de cartes empilées (2 = 1 barre, 6 = 3 barres) ; les rangées paires (B1, B3…) sont les cartes complètes.
# Cartes complètes et puissance seule en alternance, V-cut (KiKit 1.8.1), rails 5 mm, puis remplissage des zones avec les règles du projet.
set -e
ROWS=${ROWS:-2}; TEXT=${TEXT:-STIX v0.2.0 - ESP + POWER}; NAME=${NAME:-stix-panel}
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
SRC=$1; OUT=$2; mkdir -p $OUT
: ${KIKIT_PATH:?"Installer KiKit : $P -m pip install --target <dossier> kikit, puis export KIKIT_PATH=<dossier>"}
PYTHONPATH=$KIKIT_PATH $P -c "import sys; from kikit.ui import cli; sys.argv=['kikit']+sys.argv[1:]; cli()" panelize \
  --source 'tolerance: 6mm' \
  --layout "grid; rows: $ROWS; cols: 1; space: 0mm" \
  --tabs 'full' \
  --cuts 'vcuts; clearance: 0.3mm; layer: Cmts.User' \
  --framing 'railstb; width: 5mm; space: 0mm' \
  --tooling '4hole; hoffset: 4mm; voffset: 2.5mm; size: 1.152mm' \
  --fiducials '3fid; hoffset: 10mm; voffset: 2.5mm; coppersize: 1mm; opening: 2mm' \
  --text "simple; text: $TEXT; anchor: mt; voffset: 2.5mm; hjustify: center; vjustify: center; width: 1.2mm; height: 1.2mm; thickness: 0.2mm" \
  --post 'millradius: 1mm' \
  $SRC $OUT/$NAME.kicad_pcb 2>&1 | grep -v -E 'Debug|fontconfig' || true
$P - <<PY 2>&1 | grep -v -i -E 'fontconfig|assert|memory leak|Debug'
import pcbnew
b=pcbnew.LoadBoard('$OUT/$NAME.kicad_pcb')
# Cmts.User porte les lignes de V-cut pour JLC : on en retire les dessins des empreintes (cercles de tête de vis
# des trous M2.5, que JLC prenait pour des découpes « ko »), envoyés sur Dwgs.User qui n'est pas exporté.
n=0
for f in b.GetFootprints():
    for it in f.GraphicalItems():
        if it.GetLayer()==pcbnew.Cmts_User: it.SetLayer(pcbnew.Dwgs_User); n+=1
print('Cmts.User -> Dwgs.User :', n, 'dessins d empreintes')
# Encoches de fixation (v0.2.0) : les languettes « full » remplissent la matière jusqu'à la ligne de V-cut et
# rebouchent les encoches. On recopie chaque encoche de la carte source dans chaque copie, en contour fermé
# (encoche + trait de fermeture sur le bord de la carte, donc sur la ligne de V-cut).
src=pcbnew.LoadBoard('$SRC'); E=pcbnew.Edge_Cuts
sbb=src.GetBoardEdgesBoundingBox(); ytop,ybot=sbb.GetTop()+25000,sbb.GetBottom()-25000   # milieu du trait 0,05 mm
edges=[d for d in src.GetDrawings() if d.GetLayer()==E]
u1=src.FindFootprintByReference('U1').GetPosition()
offs=[f.GetPosition()-u1 for f in b.GetFootprints() if f.GetReference()=='U1']
on_edge=lambda p: abs(p.y-ytop)<2000 or abs(p.y-ybot)<2000
added=0
for a in [d for d in edges if d.GetShape()==pcbnew.SHAPE_T_ARC]:
    c=a.GetCenter(); R=a.GetRadius()
    parts=[a]+[d for d in edges if d.GetShape()==pcbnew.SHAPE_T_SEGMENT and not (on_edge(d.GetStart()) and on_edge(d.GetEnd()))
               and max(abs(d.GetStart().x-c.x),abs(d.GetEnd().x-c.x))<R+pcbnew.FromMM(1.5)]
    mouth=sorted({(p.x,p.y) for d in parts[1:] for p in (d.GetStart(),d.GetEnd()) if on_edge(p)})
    assert len(parts)==5 and len(mouth)==2, ('encoche inattendue', pcbnew.ToMM(c.x), len(parts), mouth)
    for o in offs:
        for d in parts:
            n2=d.Duplicate(); n2.Move(o); b.Add(n2)
        l=pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); l.SetLayer(E); l.SetWidth(parts[1].GetWidth())
        l.SetStart(pcbnew.VECTOR2I(*mouth[0])+o); l.SetEnd(pcbnew.VECTOR2I(*mouth[1])+o); b.Add(l)
        added+=1
print('encoches redécoupées :', added)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard('$OUT/$NAME.kicad_pcb',b); print('zones refilled')
PY
rm -f $OUT/~*.lck
$K pcb drc --format json --severity-all -o ${TMPDIR:-/tmp}/$NAME-drc.json $OUT/$NAME.kicad_pcb >/dev/null 2>&1
python3 -c "
import json,collections
d=json.load(open('${TMPDIR:-/tmp}/$NAME-drc.json'))
print(collections.Counter((v['type'],v['severity']) for v in d['violations']), 'unconnected',len(d.get('unconnected_items',[])))"
