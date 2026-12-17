# ripbox.py <board> x0,x1 : supprime pistes/vias non GND de la boîte, sauf nets KEEP
import sys, os, pcbnew
B, box = sys.argv[1:3]; x0, x1 = map(float, box.split(','))
KEEP = set(os.environ.get('KEEP', '').split('|')) - {''}
b = pcbnew.LoadBoard(B); k = []
for t in b.GetTracks():
    x = pcbnew.ToMM(t.GetPosition().x) if t.GetClass() == 'PCB_VIA' else min(pcbnew.ToMM(t.GetStart().x), pcbnew.ToMM(t.GetEnd().x))
    if x0 <= x <= x1 and t.GetNetname() != 'GND' and t.GetNetname() not in KEEP: k.append(t)
for t in k: b.Delete(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B, b); print('ripbox', len(k))
