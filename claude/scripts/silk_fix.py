import pcbnew, math, sys
SRC='/Users/rootmout/Projects/stix/hardware/stix/stix.kicad_pcb'
OUT='/Users/rootmout/.claude/jobs/94002cc3/tmp/silk/led-bar-v4.kicad_pcb'
MM=1e6; I=lambda v:int(round(v*MM))
b=pcbnew.LoadBoard(SRC)
FPS={f.GetReference():f for f in b.GetFootprints()}
H=0.8; TH=0.15; CLR_SILK=I(0.15); CLR_PAD=I(0.1)
XMIN,XMAX,YMIN,YMAX=100.3,254.3,100.3,115.3

# 1. thermal pad marking: keep only the Reference field
tp=FPS['THERMAL PAD']
tp.SetPosition(pcbnew.VECTOR2I(I(179.6),I(107.8)))
[fl.SetVisible(False) for fl in tp.GetFields() if fl.GetName()=='Value']
for g in [g for g in tp.GraphicalItems() if g.Type()==pcbnew.PCB_TEXT_T]: g.SetVisible(False); g.SetLayer(pcbnew.B_Fab)
# 2. stray REF** on the MINI-1
for g in [g for g in FPS['U501'].GraphicalItems() if g.Type()==pcbnew.PCB_TEXT_T and g.GetLayer()==pcbnew.F_SilkS]: g.SetVisible(False); g.SetLayer(pcbnew.F_Fab)
# 3. hide hole names and wire-pad refs (replaced by function labels)
for r in ('H1','H2','H3','J401','J402','J601','J602'): FPS[r].Reference().SetVisible(False)
# 4. replace connector labels
old=[d for d in b.GetDrawings() if d.Type()==pcbnew.PCB_TEXT_T and d.GetLayer()==pcbnew.F_SilkS]
labels=[('48V',228.55,106.6,90),('BUS',237.0,100.85,0),('+',237.5,102.95,0),('-',237.5,112.55,0),
        ('REAR',241.4,100.85,0),('FRONT',245.3,100.85,0),
        ('GND',247.35,103.0,90),('DATA',247.35,107.8,90),('12V',247.35,112.6,90)]
newtexts=[]
for t,x,y,a in labels:
    if old: tx=pcbnew.Cast_to_PCB_TEXT(old.pop()) if hasattr(pcbnew,'Cast_to_PCB_TEXT') else old.pop()
    else: tx=pcbnew.PCB_TEXT(b); b.Add(tx)
    tx.SetText(t); tx.SetLayer(pcbnew.F_SilkS)
    tx.SetTextSize(pcbnew.VECTOR2I(I(H),I(H))); tx.SetTextThickness(I(TH))
    tx.SetPosition(pcbnew.VECTOR2I(I(x),I(y))); tx.SetTextAngle(pcbnew.EDA_ANGLE(a,pcbnew.DEGREES_T))
    newtexts.append(tx)

# obstacles
def bbox(item):
    bb=item.GetBoundingBox(); return (bb.GetX()/MM,bb.GetY()/MM,bb.GetRight()/MM,bb.GetBottom()/MM)
obst=[]  # (bbox, shape, clearance, owner)
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetLayer()==pcbnew.F_SilkS and (g.Type()!=pcbnew.PCB_TEXT_T or g.IsVisible()):
            obst.append((bbox(g),g.GetEffectiveShape(),CLR_SILK,fp.GetReference()))
    for p in fp.Pads():
        if p.IsOnLayer(pcbnew.F_Cu):
            obst.append((bbox(p),p.GetEffectiveShape(pcbnew.F_Cu),CLR_PAD,fp.GetReference()))
        if p.GetDrillSizeX()>0:
            obst.append((bbox(p),p.GetEffectiveHoleShape(),CLR_PAD,fp.GetReference()))
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T: obst.append((bbox(t),t.GetEffectiveShape(pcbnew.F_Cu),I(0.05),None))
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.F_SilkS and not any(d.m_Uuid.AsString()==t.m_Uuid.AsString() for t in newtexts): obst.append((bbox(d),d.GetEffectiveShape(),CLR_SILK,None))
edges=[d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
crt={}
for fp in b.GetFootprints():
    if fp.GetLayer()!=pcbnew.F_Cu: continue
    bbs=[bbox(g) for g in fp.GraphicalItems() if g.GetLayer()==pcbnew.F_Fab and g.Type()!=pcbnew.PCB_TEXT_T]
    if bbs: crt[fp.GetReference()]=(min(v[0] for v in bbs),min(v[1] for v in bbs),max(v[2] for v in bbs),max(v[3] for v in bbs))

def ov(a,b_,m=0): return a[0]<b_[2]+m and b_[0]<a[2]+m and a[1]<b_[3]+m and b_[1]<a[3]+m
def collides(item, own=None, strict=True):
    bb=bbox(item)
    sh=item.GetEffectiveShape(); sb=sh.BBox(); eb=(sb.GetX()/MM,sb.GetY()/MM,sb.GetRight()/MM,sb.GetBottom()/MM)
    cxy=((eb[0]+eb[2])/2,(eb[1]+eb[3])/2)
    if not (XMIN<cxy[0]<XMAX and YMIN<cxy[1]<YMAX): return ('edge',)
    for e in edges:
        if sh.Collide(e,I(0.2)): return ('edge',)
    if False and bb[0]<XMIN or bb[2]>XMAX or bb[1]<YMIN or bb[3]>YMAX: return ('edge',[round(v,2) for v in bb])
    sh=item.GetEffectiveShape()
    for obb,os_,c,owner in obst:
        if ov(bb,obb,0.3) and sh.Collide(os_,c): return ('obst',owner,[round(v,2) for v in obb])
    if strict:
        for r,cb in crt.items():
            if ov(bb,cb,-0.05): return ('crt',r)
    return None

# check labels
for tx in newtexts:
    c=collides(tx,strict=False)
    print('LABEL',tx.GetText(),c)
    obst.append((bbox(tx),tx.GetEffectiveShape(),CLR_SILK,None))

OVR={'R508':None,'R509':None,'C503':None,'R507':None,'C506':None,'R103':None,'C102':None,
 'C103':None,'R101':None,'R102':(191.7,114.3,0,.8),'D101':(181.2,112.0,0,.8),'C402':None,'L301':None,
 'R302':(150.3,110.4,90,.8),'C504':(150.2,102.4,90,.8),'C505':(150.2,106.6,90,.8)}
moved=[];hidden=[];kept=[]
refs=[fp for fp in b.GetFootprints() if fp.Reference().IsVisible() and fp.GetLayer()==pcbnew.F_Cu and fp.GetReference() not in OVR]
def setref(f,x,y,a):
    f.SetPosition(pcbnew.VECTOR2I(I(x),I(y))); f.SetTextAngle(pcbnew.EDA_ANGLE(a,pcbnew.DEGREES_T))
for fp in refs:
    f=fp.Reference(); f.SetTextSize(pcbnew.VECTOR2I(I(H),I(H))); f.SetTextThickness(I(TH))
    f.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); f.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
# pass A: keep refs already clean (strict w.r.t. other courtyards is too harsh -> non strict)
pending=[]
for fp in refs:
    f=fp.Reference()
    if collides(f,strict=False) is None:
        kept.append(fp.GetReference()); obst.append((bbox(f),f.GetEffectiveShape(),CLR_SILK,None))
    else: pending.append(fp)
def cands(fp):
    c=fp.GetPosition(); cx,cy=c.x/MM,c.y/MM
    out=[]
    for i in range(-45,46):
        for j in range(-45,46):
            dx,dy=i*0.1,j*0.1
            d=math.hypot(dx,dy)
            if d>4.5: continue
            for a in (0,90): out.append((d+(0.25 if a==90 else 0),cx+dx,cy+dy,a))
    out.sort(); return out
for strict in (True,):
    still=[]
    for fp in pending:
        f=fp.Reference(); ok=False
        for _,x,y,a in cands(fp):
            setref(f,x,y,a)
            # don't sit on the own component body
            ownb=crt.get(fp.GetReference())
            if strict and ownb and ov(bbox(f),ownb,-0.15): continue
            if collides(f,strict=False) is None and (not strict or all(not ov(bbox(f),cb,-0.15) for r,cb in crt.items() if r!=fp.GetReference())):
                ok=True; break
        if ok:
            moved.append((fp.GetReference(),round(x,1),round(y,1),a,'S' if strict else 'L'))
            obst.append((bbox(f),f.GetEffectiveShape(),CLR_SILK,None))
        else: still.append(fp)
    pending=still
for fp in pending: fp.Reference().SetVisible(False); hidden.append(fp.GetReference())
for r,v in OVR.items():
    f=FPS[r].Reference()
    if v is None: f.SetVisible(False); hidden.append(r); continue
    x,y,a,w=v; f.SetVisible(True); f.SetTextSize(pcbnew.VECTOR2I(I(w),I(H))); f.SetTextThickness(I(TH))
    f.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); f.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    setref(f,x,y,a); c=collides(f,strict=False)
    print('OVR',r,c)
    if c: f.SetVisible(False); hidden.append(r)
    else: obst.append((bbox(f),f.GetEffectiveShape(),CLR_SILK,None))
print('kept',len(kept),kept)
print('moved',len(moved),moved)
print('hidden',hidden)
pcbnew.SaveBoard(OUT,b)
