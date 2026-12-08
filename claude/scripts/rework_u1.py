import pcbnew, sys
SRC,OUT=sys.argv[1],sys.argv[2]
MM=1e6; I=lambda v:int(round(v*MM)); V=lambda x,y:pcbnew.VECTOR2I(I(x),I(y))
b=pcbnew.LoadBoard(SRC)
F={f.GetReference():f for f in b.GetFootprints()}
oldRON=[t for t in b.GetTracks() if t.GetNetname()=='Net-(U1-RON)']
NET=lambda n:b.FindNet(n)
# 2. move parts
def place(r,x,y,rot):
    f=F[r]; f.SetOrientationDegrees(rot); f.SetPosition(V(x,y))
place('C109',185.185,113.35,180)
place('R103',189.21,113.1,270)
place('R102',191.2,113.6,90)
place('R101',192.8,113.6,270)
place('C102',196.0,113.6,270)
for r in ('C109','R103','R102','R101','C102'):
    print(r,[(p.GetNumber(),p.GetNetname(),round(p.GetPosition().x/MM,3),round(p.GetPosition().y/MM,3)) for p in F[r].Pads()])
# 3. new tracks
def trk(net,layer,pts,w):
    for a,c in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(I(w)); t.SetLayer(layer); t.SetNet(NET(net)); b.Add(t)
def via(net,x,y,d=0.6,dr=0.3):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(I(d)); v.SetDrill(I(dr)); v.SetNet(NET(net)); v.SetViaType(pcbnew.VIATYPE_THROUGH); b.Add(v)
FC,BC=pcbnew.F_Cu,pcbnew.B_Cu
p=lambda r,n:[q.GetPosition() for q in F[r].Pads() if q.GetNumber()==n][0]
pp=lambda r,n:(p(r,n).x/MM,p(r,n).y/MM)
u1=lambda n:pp('U1',n)
# +48V : U1.2 -> C109.1 (VIN cap right under the pins)
trk('+48V',FC,[(u1('2')[0],u1('2')[1]),(pp('C109','1')[0],112.6)],0.6)
# GND : U1.1 -> via -> C109.2
via('GND',184.2,111.0)
trk('GND',FC,[(u1('1')[0],111.0),(184.2,111.0),(pp('C109','2')[0],112.3)],0.5)
# RON : U1.4 -> R103.1 ; R103.2 -> GND via
trk('Net-(U1-RON)',FC,[u1('4'),pp('R103','1')],0.3)
via('GND',190.75,112.05)
trk('GND',FC,[pp('R103','2'),(190.75,112.38),(190.75,112.05)],0.3)
trk('GND',FC,[pp('R102','2'),(190.75,112.05)],0.3)
# EN : U1.3 down the gap, along the edge to R102.1 / R101.2
trk('EN_BUCK',FC,[u1('3'),(u1('3')[0],114.75),(pp('R102','1')[0],114.75),pp('R102','1')],0.2)
trk('EN_BUCK',FC,[(pp('R102','1')[0],114.75),(pp('R101','2')[0],114.75),pp('R101','2')],0.2)
# +48V : R101.1 and C102.1 from the existing +48V via (194.892,112.67)
trk('+48V',FC,[pp('R101','1'),(194.892,112.67)],0.5)
trk('+48V',FC,[(194.892,112.67),pp('C102','1')],0.5)
# 4. thermal vias in the D101 tab + bottom island of the SW node under the thermal pad
for x in (181.0,182.0,183.0):
    for y in (105.0,106.7,108.4): via('Net-(D101-K)',x,y)
z=pcbnew.ZONE(b); z.SetLayer(BC); z.SetNet(NET('Net-(D101-K)')); z.SetZoneName('SW_D101_bas'); z.SetAssignedPriority(3)
ol=z.Outline(); ol.NewOutline()
for x,y in ((180.0,103.9),(184.0,103.9),(184.0,109.5),(180.0,109.5)): ol.Append(I(x),I(y))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetMinThickness(I(0.25)); z.SetLocalClearance(I(0.3)); b.Add(z)
# 5. more +12V vias between the top output zone and the bottom 12 V strip
for x in (168.6,172.8,174.2,175.6): via('+12V',x,114.5,0.8,0.4)
# 6. D401-K neck: left at 0.2 mm (D402-A via 0.62 mm away)
for r in ('C109','R102'): F[r].Reference().SetVisible(False)
F['L101'].SetValue('47uH'); F['D401'].SetValue('SMBJ51A')   # values synced from the schematic
# 1. delete old tracks / vias (by uuid prefix)
DEL=['011346c4','57a59b51','7b11fcda','84f5210a','e57c919f','de2d2f26','f0154079','f3f49344',  # RON
     '2f55a877','335be9e6','4a5fc60f','5a0bfbc7',                                               # EN
     '3034aa57','62c458cd','bd91c561','e5645794','f8b20bbf','51d51122','e8f5d4e7',              # +48V around old C102/C109
     '48d1e39e','adc378fa']                                                                     # RON vias
gone=[]; todel=[]
for t in list(b.GetTracks()):
    u=t.m_Uuid.AsString()[:8]
    if u in DEL: gone.append(u); todel.append(t)
print('deleted',len(gone),'of',len(DEL),sorted(set(DEL)-set(gone)))
for t in oldRON:
    if t not in todel: todel.append(t)
for t in todel: b.Delete(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(OUT,b); print('saved')
