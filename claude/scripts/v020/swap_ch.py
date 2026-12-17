# swap_ch.py <board> : U502/R501/R503 -> voie arrière, U503/R502/R504 -> voie avant ; ripup des nets concernés
import sys, pcbnew
B = sys.argv[1]; T = pcbnew.ToMM
b = pcbnew.LoadBoard(B)
N = lambda n: b.FindNet(n)
sw = {('U502', '2'): '/ESP32/DATA_AR_3V3', ('R503', '1'): '/ESP32/DATA_AR_3V3', ('R501', '2'): 'DATA_ARRIERE',
      ('U503', '2'): '/ESP32/DATA_AV_3V3', ('R504', '1'): '/ESP32/DATA_AV_3V3', ('R502', '2'): 'DATA_AVANT'}
for (r, n), net in sw.items():
    for p in b.FindFootprintByReference(r).Pads():
        if p.GetNumber() == n: p.SetNet(N(net))
k = []
for t in b.GetTracks():
    n = t.GetNetname(); xs = [T(t.GetStart().x), T(t.GetEnd().x)]
    if n in ('/ESP32/DATA_AV_3V3', '/ESP32/DATA_AR_3V3', 'DATA_AVANT', 'DATA_ARRIERE'): k.append(t)
    elif n == '/ESP32/NTC' and max(xs) < 138.5: k.append(t)
    elif n == 'Net-(D501-K)' and min(xs) < 141.7: k.append(t)
for t in k: b.Delete(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B, b); print('swap ; ripup', len(k))
