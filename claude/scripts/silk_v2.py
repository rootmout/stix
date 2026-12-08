import pcbnew, math, sys
SRC=sys.argv[1]; OUT=sys.argv[2]
MM=1e6; I=lambda v:int(round(v*MM))
b=pcbnew.LoadBoard(SRC)
FPS={f.GetReference():f for f in b.GetFootprints()}
def bbox(it):
    bb=it.GetBoundingBox(); return (bb.GetX()/MM,bb.GetY()/MM,bb.GetRight()/MM,bb.GetBottom()/MM)
def ov(a,c,m=0): return a[0]<c[2]+m and c[0]<a[2]+m and a[1]<c[3]+m and c[1]<a[3]+m
edges=[d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
def obstacles(side):
    silk=pcbnew.F_SilkS if side=='F' else pcbnew.B_SilkS; cu=pcbnew.F_Cu if side=='F' else pcbnew.B_Cu
    fab=pcbnew.F_Fab if side=='F' else pcbnew.B_Fab
    O=[];bodies=[]
    for fp in b.GetFootprints():
        items=list(fp.GraphicalItems())+[f for f in fp.GetFields() if f.IsVisible()]
        for g in items:
            if g.GetLayer()==silk and (g.Type()!=pcbnew.PCB_TEXT_T or g.IsVisible()):
                O.append((bbox(g),g.GetEffectiveShape(),I(0.15)))
        for p in fp.Pads():
            if p.IsOnLayer(cu): O.append((bbox(p),p.GetEffectiveShape(cu),I(0.1)))
            if p.GetDrillSizeX()>0: O.append((bbox(p),p.GetEffectiveHoleShape(),I(0.1)))
        if fp.GetLayer()==cu:
            bbs=[bbox(g) for g in fp.GraphicalItems() if g.GetLayer()==fab and g.Type()!=pcbnew.PCB_TEXT_T]
            if bbs: bodies.append((min(v[0] for v in bbs),min(v[1] for v in bbs),max(v[2] for v in bbs),max(v[3] for v in bbs)))
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T: O.append((bbox(t),t.GetEffectiveShape(cu),I(0.05)))
    for d in b.GetDrawings():
        if d.GetLayer()==silk: O.append((bbox(d),d.GetEffectiveShape(),I(0.15)))
    return O,bodies
def collides(t,O,bodies):
    sh=t.GetEffectiveShape(); sb=sh.BBox(); eb=(sb.GetX()/MM,sb.GetY()/MM,sb.GetRight()/MM,sb.GetBottom()/MM)
    if not (100.3<(eb[0]+eb[2])/2<254.3 and 100.3<(eb[1]+eb[3])/2<115.3): return 'edge'
    for e in edges:
        if sh.Collide(e,I(0.25)): return 'edge'
    bb=bbox(t)
    for obb,os_,c in O:
        if ov(bb,obb,0.3) and sh.Collide(os_,c): return ('obst',[round(v,2) for v in obb])
    for bo in bodies:
        if ov(bb,bo,-0.15): return ('body',bo)
    return None
def newtext(txt,layer,h,w,th):
    t=pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(I(w),I(h))); t.SetTextThickness(I(th))
    if layer==pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t); return t
def place(t,cands,O,bodies):
    for x,y,a in cands:
        t.SetPosition(pcbnew.VECTOR2I(I(x),I(y))); t.SetTextAngle(pcbnew.EDA_ANGLE(a,pcbnew.DEGREES_T))
        if collides(t,O,bodies) is None:
            O.append((bbox(t),t.GetEffectiveShape(),I(0.15))); return (x,y,a)
    return None
def around(cx,cy,r=4.5,step=0.1):
    out=[]
    for i in range(-int(r/step),int(r/step)+1):
        for j in range(-int(r/step),int(r/step)+1):
            d=math.hypot(i*step,j*step)
            if d<=r:
                for a in (0,90): out.append((d+(0.3 if a==90 else 0),round(cx+i*step,2),round(cy+j*step,2),a))
    out.sort(); return [c[1:] for c in out]

# buttons: functional labels replace the SW refs
for r in ('SW501','SW502','C507'): FPS[r].Reference().SetVisible(False)
O,bodies=obstacles('F')
res={}
for txt,ref in (('BOOT','SW501'),('RST','SW502')):
    p=FPS[ref].GetPosition(); t=newtext(txt,pcbnew.F_SilkS,0.8,0.8,0.15)
    yy=106.2 if txt=='BOOT' else 109.4
    cand=sorted([(abs(dx)/10+abs(dy)/20,round(118.9+dx/10,2),round(yy+dy/20,2),0) for dx in range(-6,10) for dy in range(-4,5)])
    res[txt]=place(t,[c[1:] for c in cand],O,bodies)
# board version on the back
OB,bodiesB=obstacles('B')
t=newtext('LED BAR V4  2026-12',pcbnew.B_SilkS,1.0,1.0,0.15)
c=[]
for x10 in range(2000,2520):
    for y in (107.8,107.3,108.3,106.8,108.8):
        c.append((abs(x10/10-225),x10/10,y,180))
c.sort(); res['VERSION']=place(t,[q[1:] for q in c],OB,bodiesB)
print(res)
pcbnew.SaveBoard(OUT,b)
