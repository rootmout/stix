import pcbnew, sys
B=sys.argv[1]; w=float(sys.argv[2]); gx=float(sys.argv[3]); cx=float(sys.argv[4])
b=pcbnew.LoadBoard(B); T=pcbnew.ToMM; M=pcbnew.FromMM
net=b.FindNet('Net-(D401-K)')
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND' and abs(T(t.GetPosition().x)-207.61)<0.02 and abs(T(t.GetPosition().y)-110.28)<0.02:
        t.SetPosition(pcbnew.VECTOR2I(M(gx), M(110.28)))
    if t.GetNetname()=='Net-(D401-K)' and t.GetClass()!='PCB_VIA' and T(t.GetWidth())<0.25:
        b.Delete(t)
pts=[(208.47,110.15),(cx,110.15+(208.47-cx)),(cx,111.53-(208.47-cx)),(208.47,111.53)]
for a,c in zip(pts,pts[1:]):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(M(a[0]),M(a[1]))); t.SetEnd(pcbnew.VECTOR2I(M(c[0]),M(c[1])))
    t.SetWidth(M(w)); t.SetLayer(pcbnew.B_Cu); b.Add(t); t.SetNet(net)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B,b)
