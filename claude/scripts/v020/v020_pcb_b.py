# stix v0.2.0, étape B : nettoyage du cuivre en conflit après le placement.
# Usage : <python KiCad> v020_pcb_b.py <carte> <drc.json> [first]
#  - supprime les pistes / vias cités dans les violations de cuivre du DRC (encoches, courts-circuits, dégagements),
#  - au premier passage : supprime toutes les pistes des nets DATA_AVANT / DATA_ARRIERE (anciennes longues pistes)
#    et réduit le courtyard de J604,
#  - supprime les pistes et vias « en l'air » (track_dangling / via_dangling).
import sys, json, pcbnew

PCB, DRC = sys.argv[1], sys.argv[2]
first = len(sys.argv) > 3
b = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
d = json.load(open(DRC))

KILL_TYPES = {'items_not_allowed', 'copper_edge_clearance', 'shorting_items', 'clearance', 'hole_clearance',
              'hole_to_hole', 'solder_mask_bridge', 'track_dangling', 'via_dangling'}
uuids = set()
for v in d['violations']:
    if v['type'] in KILL_TYPES:
        for it in v['items']:
            if it['description'].startswith(('Track', 'Via', 'Arc')):
                uuids.add(it['uuid'])

kill = []
for t in b.GetTracks():
    if t.m_Uuid.AsString() in uuids:
        kill.append(t)
    elif first and t.GetNetname() in ('DATA_AVANT', 'DATA_ARRIERE'):
        kill.append(t)

if first:
    f = b.FindFootprintByReference('J604')
    for g in list(f.GraphicalItems()):
        if g.GetLayer() == pcbnew.F_CrtYd:
            kill.append(g)
    p = f.FindPadByNumber('1').GetPosition()
    h = MM(0.95)
    s = pcbnew.PCB_SHAPE(f, pcbnew.SHAPE_T_RECT)
    s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(MM(0.05))
    s.SetStart(pcbnew.VECTOR2I(p.x - h, p.y - h)); s.SetEnd(pcbnew.VECTOR2I(p.x + h, p.y + h))
    f.Add(s)

n = len(kill)
for it in kill:
    if it.GetParentFootprint():
        it.GetParentFootprint().Delete(it)
    else:
        b.Delete(it)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('B supprimés', n)
