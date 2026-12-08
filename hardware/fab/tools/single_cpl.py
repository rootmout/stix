# Single-board CPL like Konnect's export: Mid = centre of the union of pad boxes, rotation = KiCad orientation, y negated.
import pcbnew, sys, csv
SRC,OUT=sys.argv[1],sys.argv[2]; MM=1e6
b=pcbnew.LoadBoard(SRC)
rows=[]
for f in b.GetFootprints():
    if f.IsExcludedFromPosFiles() or f.IsDNP(): continue
    pads=[p for p in f.Pads()]
    if not pads: continue
    bb=pads[0].GetBoundingBox()
    for p in pads[1:]: bb.Merge(p.GetBoundingBox())
    cx,cy=bb.GetCenter().x/MM,bb.GetCenter().y/MM
    rot=f.GetOrientationDegrees()%360
    rows.append((f.GetReference(),f"{cx:.6f}",f"{-cy:.6f}",'top' if f.GetLayer()==pcbnew.F_Cu else 'bottom',f"{rot:.6f}"))
rows.sort()
with open(OUT,'w',newline='') as fo:
    w=csv.writer(fo); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']); w.writerows(rows)
print(len(rows),'rows')
