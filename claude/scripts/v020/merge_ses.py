# Ajoute à <carte> les pistes et vias d'un SES Freerouting, sans toucher aux pistes existantes.
# Usage : <python KiCad> merge_ses.py <carte du projet> <ses> <même carte>
# (charger et enregistrer la carte du projet elle-même, sinon SaveBoard réécrit le .kicad_pro par défaut)
import sys, pcbnew, shutil, os
KEEP = set(os.environ.get('KEEP', '').split('|')) - {''}
GNDX = float(os.environ.get('GNDX', '0'))  # >0 : pistes GND de la boîte remplacées, GND du SES gardé si x < GNDX
base, ses, out = sys.argv[1:4]
import os, tempfile
tmpd = tempfile.mkdtemp()
tmp = os.path.join(tmpd, 'x.kicad_pcb')
shutil.copy(base, tmp)
src = pcbnew.LoadBoard(tmp)
pcbnew.ImportSpecctraSES(src, ses)
b = pcbnew.LoadBoard(base)
# pistes laissées libres au routeur (déverrouillées à l'export) : remplacées par celles du SES
if len(sys.argv) > 4:
    x0, x1 = map(float, sys.argv[4].split(','))
    kill = []
    for t in b.GetTracks():
        x = pcbnew.ToMM(t.GetPosition().x) if t.GetClass() == 'PCB_VIA' else min(pcbnew.ToMM(t.GetStart().x), pcbnew.ToMM(t.GetEnd().x))
        if x0 <= x <= x1 and (t.GetNetname() != 'GND' or GNDX > 0) and t.GetNetname() not in KEEP:
            kill.append(t)
    for t in kill:
        b.Delete(t)
    print('remplacées', len(kill))
n = 0
for t in src.GetTracks():
    if GNDX > 0 and t.GetNetname() == 'GND':
        xx = pcbnew.ToMM(t.GetPosition().x) if t.GetClass() == 'PCB_VIA' else min(pcbnew.ToMM(t.GetStart().x), pcbnew.ToMM(t.GetEnd().x))
        if xx >= GNDX: continue
    if t.GetClass() == 'PCB_VIA':
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(pcbnew.F_Cu)); v.SetDrill(t.GetDrillValue())
        v.SetViaType(t.GetViaType()); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        n_ = v
    else:
        n_ = pcbnew.PCB_TRACK(b)
        n_.SetStart(t.GetStart()); n_.SetEnd(t.GetEnd()); n_.SetWidth(t.GetWidth()); n_.SetLayer(t.GetLayer())
    b.Add(n_)
    n_.SetNet(b.FindNet(t.GetNetname()))
    n += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(out, b)
print('ajoutés', n)
