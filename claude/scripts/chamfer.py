import pcbnew, sys
SRC,OUT=sys.argv[1],sys.argv[2]; C=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
MM=1e6; V=lambda x,y:pcbnew.VECTOR2I(int(round(x*MM)),int(round(y*MM)))
b=pcbnew.LoadBoard(SRC)
X2,Y1,Y2=254.6,100.0,115.6
def near(p,x,y): return abs(p.x/MM-x)<1e-3 and abs(p.y/MM-y)<1e-3
n=0
for d in b.GetDrawings():
    if d.GetLayer()!=pcbnew.Edge_Cuts: continue
    for get,set_ in ((d.GetStart,d.SetStart),(d.GetEnd,d.SetEnd)):
        p=get(); other=d.GetEnd() if get==d.GetStart else d.GetStart()
        if near(p,X2,Y1):
            set_(V(X2-C,Y1) if abs(other.y/MM-Y1)<1e-3 else V(X2,Y1+C)); n+=1
        elif near(p,X2,Y2):
            set_(V(X2-C,Y2) if abs(other.y/MM-Y2)<1e-3 else V(X2,Y2-C)); n+=1
for a,c in (((X2-C,Y1),(X2,Y1+C)),((X2,Y2-C),(X2-C,Y2))):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(int(0.05*MM)); b.Add(s)
print('endpoints moved',n)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(OUT,b)
