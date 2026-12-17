import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); T=pcbnew.ToMM
par={}
def f(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
def u(a,c): par[f(a)]=f(c)
frags=[]
for z in b.Zones():
    if z.GetNetname()!='GND' or z.GetIsRuleArea(): continue
    for L in (pcbnew.F_Cu,pcbnew.B_Cu):
        if not z.IsOnLayer(L): continue
        fp=z.GetFilledPolysList(L)
        for i in range(fp.OutlineCount()):
            frags.append((z.GetZoneName(),L,i,fp)); f(('Z',z.GetZoneName(),L,i))
def hits(L,pt):
    r=[]
    for (n,LL,i,fp) in frags:
        if LL==L and fp.Contains(pt, i): r.append(('Z',n,L,i))
    return r
items=[]
for fo in b.GetFootprints():
    for p in fo.Pads():
        if p.GetNetname()!='GND': continue
        key=('P',fo.GetReference(),p.GetNumber(),p.GetPosition().x,p.GetPosition().y); f(key)
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(L):
                for h in hits(L,p.GetPosition()): u(key,h)
        # pads de même numéro dans un même composant (EP) : reliés par le composant ? non -> seulement par cuivre
for t in b.GetTracks():
    if t.GetNetname()!='GND': continue
    if t.GetClass()=='PCB_VIA':
        key=('V',t.GetPosition().x,t.GetPosition().y); f(key)
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            for h in hits(L,t.GetPosition()): u(key,h)
    else:
        key=('T',id(t)); f(key)
        for pt in (t.GetStart(),t.GetEnd()):
            for h in hits(t.GetLayer(),pt): u(key,h)
            for fo in b.GetFootprints():
                for p in fo.Pads():
                    if p.GetNetname()=='GND' and p.HitTest(pt) and p.IsOnLayer(t.GetLayer()): u(key,('P',fo.GetReference(),p.GetNumber(),p.GetPosition().x,p.GetPosition().y))
            for v in b.GetTracks():
                if v.GetClass()=='PCB_VIA' and v.GetNetname()=='GND' and (v.GetPosition()-pt).EuclideanNorm()<pcbnew.FromMM(0.31): u(key,('V',v.GetPosition().x,v.GetPosition().y))
from collections import defaultdict
g=defaultdict(list)
for k in list(par): g[f(k)].append(k)
comps=sorted(g.values(), key=len, reverse=True)
print('composantes', len(comps), [len(c) for c in comps[:6]])
for c in comps[1:]:
    desc=[]
    for k in c:
        if k[0]=='Z':
            fp=[x for x in frags if x[0]==k[1] and x[1]==k[2] and x[2]==k[3]][0][3]; bb=fp.Outline(k[3]).BBox()
            desc.append(f"{k[1]} frag{k[3]} [{T(bb.GetX()):.1f},{T(bb.GetY()):.1f},{T(bb.GetRight()):.1f},{T(bb.GetBottom()):.1f}]")
        elif k[0]=='P': desc.append(f"pad {k[1]}.{k[2]} ({T(k[3]):.2f},{T(k[4]):.2f})")
        elif k[0]=='V': desc.append(f"via ({T(k[1]):.2f},{T(k[2]):.2f})")
        else: desc.append('track')
    print(' ILOT:', desc)

main=comps[0]
print('MAIN x<145:', [ (k[0], round(T(k[-2]),2), round(T(k[-1]),2), k[1] if k[0]=='P' else '') for k in main if k[0] in 'PV' and T(k[-2])<145])
