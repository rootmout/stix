import re, math, sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geom
F='/Users/rootmout/Projects/stix/hardware/stix/stix.kicad_pcb'
def load_all():
    s=open(F).read()
    pads=geom.load(F)
    segs=[];vias=[]
    for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([-\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net (?:\d+ )?"([^"]*)"\)',s):
        x1,y1,x2,y2,w,l,n=m.groups(); segs.append(dict(x1=float(x1),y1=float(y1),x2=float(x2),y2=float(y2),w=float(w),layer=l,net=n))
    for m in re.finditer(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)\s+\(size ([-\d.]+)\)(?:.|\n)*?\(net (?:\d+ )?"([^"]*)"\)',s):
        x,y,d,n=m.groups(); vias.append(dict(x=float(x),y=float(y),r=float(d)/2,net=n))
    return pads,segs,vias
def pt_seg(px,py,s):
    ax,ay,bx,by=s['x1'],s['y1'],s['x2'],s['y2']; vx,vy=bx-ax,by-ay; L=vx*vx+vy*vy
    t=0 if L==0 else max(0,min(1,((px-ax)*vx+(py-ay)*vy)/L))
    return math.hypot(px-ax-t*vx,py-ay-t*vy)
def via_ok(x,y,net,r,pads,segs,vias,clr=0.2,layers=('F.Cu','B.Cu')):
    bad=[]
    for p in pads:
        if p['net']==net: continue
        if not set(p['cu'])&set(layers): continue
        dx=max(abs(x-p['x'])-p['hw'],0); dy=max(abs(y-p['y'])-p['hh'],0)
        d=math.hypot(dx,dy)-r
        lim = 2.0 if p['ref'] in ('H1','H2','H3') else clr
        if d<lim: bad.append(('pad',p['ref'],p['num'],round(d,3)))
    for s in segs:
        if s['net']==net or s['layer'] not in layers: continue
        d=pt_seg(x,y,s)-s['w']/2-r
        if d<clr: bad.append(('seg',s['net'],s['layer'],round(d,3)))
    for v in vias:
        if v['net']==net: continue
        d=math.hypot(x-v['x'],y-v['y'])-v['r']-r
        if d<clr: bad.append(('via',v['net'],round(d,3)))
    if y-r<100.5 or y+r>115.1 or x+r>254.1 or x-r<100.5: bad.append(('edge',))
    return bad
