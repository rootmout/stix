# Usage: exp_dsn.py <board> <out.dsn> x0,x1  -- déverrouille les pistes non GND de la boîte, sauf nets KEEP
import sys, pcbnew, os
B, out, box = sys.argv[1:4]
KEEP = set(os.environ.get('KEEP', '').split('|')) - {''}
x0, x1 = map(float, box.split(','))
b = pcbnew.LoadBoard(B); k = 0
for t in b.GetTracks():
    x = pcbnew.ToMM(t.GetPosition().x) if t.GetClass() == 'PCB_VIA' else min(pcbnew.ToMM(t.GetStart().x), pcbnew.ToMM(t.GetEnd().x))
    lock = not (x0 <= x <= x1 and t.GetNetname() != 'GND' and t.GetNetname() not in KEEP)
    t.SetLocked(lock); k += (not lock)
print('déverrouillées', k)
pcbnew.ExportSpecctraDSN(b, out)
