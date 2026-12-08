import re, math, json, sys
def blocks(s, start):
    i=0
    while True:
        j=s.find(start,i)
        if j<0: return
        d=0;k=j
        while True:
            c=s[k]
            if c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
            k+=1
        yield s[j:k+1]; i=k+1
def load(path):
    s=open(path).read()
    pads=[]
    for fp in blocks(s,'\n\t(footprint "'):
        ref=re.search(r'\(property "Reference" "([^"]+)"',fp).group(1)
        at=re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',fp)
        fx,fy,fr=float(at.group(1)),float(at.group(2)),float(at.group(3) or 0)
        lay=re.search(r'\n\t\t\(layer "([^"]+)"\)',fp).group(1)
        for pd in blocks(fp,'(pad "'):
            m=re.match(r'\(pad "([^"]*)" (\w+) (\w+)',pd); num,typ,shape=m.groups()
            a=re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',pd)
            lx,ly=float(a.group(1)),float(a.group(2)); pr=float(a.group(3) or 0)
            t=math.radians(fr)
            x=fx+lx*math.cos(t)+ly*math.sin(t); y=fy-lx*math.sin(t)+ly*math.cos(t)
            sz=re.search(r'\(size ([-\d.]+) ([-\d.]+)\)',pd); w,h=float(sz.group(1)),float(sz.group(2))
            # pad rotation in file is absolute (includes fp rot)
            ang=math.radians(pr)
            hw=abs(w/2*math.cos(ang))+abs(h/2*math.sin(ang)); hh=abs(w/2*math.sin(ang))+abs(h/2*math.cos(ang))
            n=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pd); net=n.group(1) if n else ''
            layers=re.search(r'\(layers ([^)]*)\)',pd).group(1)
            cu=[]
            if '*.Cu' in layers or typ in('thru_hole','np_thru_hole'): cu=['F.Cu','B.Cu']
            else:
                if '"F.Cu"' in layers: cu.append('F.Cu')
                if '"B.Cu"' in layers: cu.append('B.Cu')
            dr=re.search(r'\(drill ([-\d.]+)',pd)
            if typ=='np_thru_hole':
                d=float(dr.group(1)) if dr else w
                hw=hh=d/2
            pads.append(dict(ref=ref,num=num,x=x,y=y,hw=hw,hh=hh,net=net,cu=cu,typ=typ))
    return pads
def seg_rect_dist(x1,y1,x2,y2,cx,cy,hw,hh):
    # distance between segment and axis-aligned rect (sampled)
    best=1e9
    n=max(2,int(math.hypot(x2-x1,y2-y1)/0.02))
    for i in range(n+1):
        t=i/n; px=x1+(x2-x1)*t; py=y1+(y2-y1)*t
        dx=max(abs(px-cx)-hw,0); dy=max(abs(py-cy)-hh,0)
        best=min(best,math.hypot(dx,dy))
    return best
def seg_seg_dist(a,b):
    (x1,y1,x2,y2),(x3,y3,x4,y4)=a,b
    def pd(px,py,ax,ay,bx,by):
        vx,vy=bx-ax,by-ay; L=vx*vx+vy*vy
        t=0 if L==0 else max(0,min(1,((px-ax)*vx+(py-ay)*vy)/L))
        return math.hypot(px-ax-t*vx,py-ay-t*vy)
    # crude: check intersection via sampling
    best=min(pd(x1,y1,x3,y3,x4,y4),pd(x2,y2,x3,y3,x4,y4),pd(x3,y3,x1,y1,x2,y2),pd(x4,y4,x1,y1,x2,y2))
    n=max(2,int(math.hypot(x2-x1,y2-y1)/0.05))
    for i in range(n+1):
        t=i/n; best=min(best,pd(x1+(x2-x1)*t,y1+(y2-y1)*t,x3,y3,x4,y4))
    return best
