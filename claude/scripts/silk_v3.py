import pcbnew, re, sys, math
SRC,OUT,SVG=sys.argv[1],sys.argv[2],sys.argv[3]
exec(open('/Users/rootmout/Projects/stix/claude/scripts/silk_v2.py').read().split('# buttons')[0].replace("SRC=sys.argv[1]; OUT=sys.argv[2]",""))
# ---------- logo: parse the rectilinear SVG path, crop the frame around the letters ----------
d=re.search(r'<path[^>]* d="([^"]+)"',open(SVG).read()).group(1)
polys=[];cur=[];x=y=0.0
for cmd,num in re.findall(r'([MHVZ])\s*([-\d.\s,]*)',d):
    v=[float(t) for t in re.split(r'[\s,]+',num.strip()) if t]
    if cmd=='M':
        if cur: polys.append(cur)
        x,y=v[0],v[1]; cur=[(x,y)]
    elif cmd=='H': x=v[0]; cur.append((x,y))
    elif cmd=='V': y=v[0]; cur.append((x,y))
    elif cmd=='Z':
        polys.append(cur); cur=[]
letters=polys[1:]
lx0=min(p[0] for q in letters for p in q); lx1=max(p[0] for q in letters for p in q)
ly0=min(p[1] for q in letters for p in q); ly1=max(p[1] for q in letters for p in q)
fx0,fy0=min(p[0] for p in polys[0]),min(p[1] for p in polys[0]); fx1,fy1=max(p[0] for p in polys[0]),max(p[1] for p in polys[0])  # full banner, as designed
LOGO_W=float(sys.argv[4]) if len(sys.argv)>4 else 16.0
s=LOGO_W/(fx1-fx0)
CX,CY=float(sys.argv[5]) if len(sys.argv)>5 else 124.0, 107.8
def tr(px,py):   # board mm; y flipped so it reads like the other back-side texts (board turned over along its length)
    return (CX+(px-(fx0+fx1)/2)*s, CY+(py-(fy0+fy1)/2)*s)
ps=pcbnew.SHAPE_POLY_SET(); ps.NewOutline()
for px,py in ((fx0,fy0),(fx1,fy0),(fx1,fy1),(fx0,fy1)): bx,by=tr(px,py); ps.Append(I(bx),I(by))
let=pcbnew.SHAPE_POLY_SET()
for q in letters:
    let.NewOutline()
    for px,py in q: bx,by=tr(px,py); let.Append(I(bx),I(by))
print('letters',let.OutlineCount(),'pts',[let.Outline(i).PointCount() for i in range(let.OutlineCount())])
try: ps.BooleanSubtract(let)
except TypeError: ps.BooleanSubtract(let, pcbnew.SHAPE_POLY_SET.PM_FAST)
print('after subtract outlines',ps.OutlineCount(),'holes',[ps.HoleCount(i) for i in range(ps.OutlineCount())])
ps.Fracture()
print('fractured outlines',ps.OutlineCount(),'pts',ps.Outline(0).PointCount())
logo=pcbnew.PCB_SHAPE(b); logo.SetShape(pcbnew.SHAPE_T_POLY); logo.SetPolyShape(ps); logo.SetFilled(True); logo.SetWidth(0); logo.SetLayer(pcbnew.B_SilkS); b.Add(logo)
print('logo',round(LOGO_W,1),'x',round((fy1-fy0)*s,1),'mm at',CX,CY,'bbox',[round(v,2) for v in bbox(logo)])
# ---------- back: URL + version/date (two lines) replace the old version text ----------
for t in b.GetDrawings():
    if t.Type()==pcbnew.PCB_TEXT_T and t.GetText().startswith('LED BAR V4'): url=t
url.SetText('github.com/rootmout/stix')
ver=newtext('v0.1.0  2026-12-08',pcbnew.B_SilkS,0.8,0.8,0.15)
for t in (url,ver): t.SetTextSize(pcbnew.VECTOR2I(I(0.8),I(0.8))); t.SetTextThickness(I(0.15)); t.SetMirrored(True); t.SetTextAngle(pcbnew.EDA_ANGLE(180,pcbnew.DEGREES_T))
OB,bodiesB=obstacles('B')
VIAS=set(bbox(t) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T)
OB=[o for o in OB if tuple(o[0]) not in VIAS]  # vias are tented: silk over them is fine
for r in ('H1','H2','H3'):
    hx,hy=FPS[r].GetPosition().x/MM,FPS[r].GetPosition().y/MM; bodiesB.append((hx-3.6,hy-3.6,hx+3.6,hy+3.6))
OB=[o for o in OB if not any(abs(o[0][0]-bbox(t)[0])<0.01 and abs(o[0][2]-bbox(t)[2])<0.01 for t in (url,ver))]
best=None; why={}
for d,x,y in sorted([(abs(x10/10-152)+abs(y-107.0)*0.5,x10/10,y) for x10 in range(1100,2450,2) for y in (101.6,102.0,106.2,106.6,107.0,107.4,107.8,111.6,112.0,112.4)]):
    for t,yy in ((url,y),(ver,y+1.55)):
        t.SetPosition(pcbnew.VECTOR2I(I(x),I(yy)))
    r1=collides(url,OB,bodiesB); r2=collides(ver,OB,bodiesB)
    if r1 is None and r2 is None: best=(x,y); break
    why[str(r1 or r2)[:40]]=why.get(str(r1 or r2)[:40],0)+1
print('url+ver at',best)
if best is None: print(sorted(why.items(),key=lambda kv:-kv[1])[:6])
# ---------- front: small "stix" ----------
O,bodies=obstacles('F')
t=newtext('stix',pcbnew.F_SilkS,1.5,1.5,0.25)
HOLES=[(FPS[r].GetPosition().x/MM,FPS[r].GetPosition().y/MM) for r in ('H1','H2','H3')]
for hx,hy in HOLES: bodies.append((hx-3.6,hy-3.6,hx+3.6,hy+3.6))   # keep clear of standoffs / screw heads
c=sorted([(abs(x10/10-200)+abs(y-107.8)+(0.5 if a==90 else 0),x10/10,y,a) for x10 in range(1400,2500,2) for y in (101.2,101.4,104.0,107.8,111.6,114.2,114.4) for a in (0,90)])
print('stix front at',place(t,[q[1:] for q in c],O,bodies))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(OUT,b); print('saved')
