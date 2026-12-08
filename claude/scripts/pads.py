import re, math, sys, json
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
s=open(sys.argv[1]).read()
nets={}
for fp in blocks(s,'\n\t(footprint "'):
    ref=re.search(r'\(property "Reference" "([^"]+)"',fp).group(1)
    at=re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',fp)
    fx,fy,fr=float(at.group(1)),float(at.group(2)),float(at.group(3) or 0)
    t=math.radians(fr)
    for pd in blocks(fp,'(pad "'):
        m=re.match(r'\(pad "([^"]*)" (\w+) (\w+)',pd)
        num,typ,shape=m.groups()
        a=re.search(r'\(at ([-\d.]+) ([-\d.]+)',pd)
        lx,ly=float(a.group(1)),float(a.group(2))
        x=fx+lx*math.cos(t)+ly*math.sin(t); y=fy-lx*math.sin(t)+ly*math.cos(t)
        sz=re.search(r'\(size ([-\d.]+) ([-\d.]+)\)',pd)
        n=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pd)
        if not n: continue
        nets.setdefault(n.group(1),[]).append((ref,num,round(x,3),round(y,3),typ,sz.group(1)+'x'+sz.group(2)))
json.dump(nets,open(sys.argv[2],'w'))
for k in sorted(nets, key=lambda k:(-len(nets[k]),k)):
    if k.startswith('unconnected'): continue
    print(k, len(nets[k]))
    if k!='GND': print('   ', [(r,n,x,y) for r,n,x,y,t,z in nets[k]])
