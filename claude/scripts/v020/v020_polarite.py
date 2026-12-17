# stix v0.2.0, 2026-12-17 : même polarité partout au bout XT30 (+ en haut, masse en bas), comme le bus J402 et le XT30.
#  - J601/J602/J603 pivotés de 180° : pastille 1 (+12V, carrée) en haut (y = 105,4), GND en bas (y = 110,2) ;
#  - zone +12V du dos (12V_tronc_bas) prolongée jusqu'à la rangée du haut (x >= 245,6, y >= 103,75) ; le +12V passe entre
#    les pastilles GND du bas ; les GND sont reliées par le plan de masse du dessus ;
#  - 6 vias GND supprimés (dans la nouvelle zone +12V ou sous les GND du bas, isolés côté dessous) ;
#  - sérigraphie « +12V » en haut, « GND » en bas.
# Usage : <python KiCad> v020_polarite.py <carte>   (KiCad fermé)
import sys, pcbnew
B = sys.argv[1]
b = pcbnew.LoadBoard(B)
M, T = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(M(x), M(y))
dels = []

for r in ('J601', 'J602', 'J603'):
    f = b.FindFootprintByReference(r)
    x = T(f.GetPosition().x)
    f.SetOrientationDegrees(270); f.SetPosition(V(x, 105.4))
    print(r, [(p.GetNumber(), p.GetNetname(), round(T(p.GetPosition().x), 2), round(T(p.GetPosition().y), 2)) for p in f.Pads()])

z = [z for z in b.Zones() if z.GetZoneName() == '12V_tronc_bas'][0]
pts = [(153.5, 113.25), (196.2, 113.25), (196.2, 109.6), (203.0, 109.6), (203.0, 113.25), (245.6, 113.25),
       (245.6, 103.75), (257.6, 103.75), (257.6, 115.1), (196.2, 115.1), (153.5, 115.1)]
o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
for px, py in pts: o.Append(M(px), M(py))

for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND':
        p = (round(T(t.GetPosition().x), 2), round(T(t.GetPosition().y), 2))
        if p[0] in (248.2, 251.4) and p[1] in (103.65, 112.2, 113.8):
            dels.append(t); print('via supprimé', p)
assert len(dels) == 6

txt = {d.GetText(): d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() in ('GND', '12V')
       and T(d.GetPosition().x) > 245}
assert len(txt) == 2
pg, p12 = txt['GND'].GetPosition(), txt['12V'].GetPosition()
txt['12V'].SetText('+12V'); txt['12V'].SetPosition(pg); txt['GND'].SetPosition(p12)

for d in dels: b.Delete(d)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B, b)
