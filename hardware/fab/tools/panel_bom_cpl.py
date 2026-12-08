import csv, sys, collections, pcbnew
SCH_BOM, SINGLE_CPL, SINGLE_PCB, PANEL_PCB, OUTDIR = sys.argv[1:6]
MM=1e6
ESP_PREFIX=('3','5')            # blocs 3xx (buck 5 V) et 5xx (ESP) : seulement sur les cartes complètes
HAND=('J401',)                 # soudé à la main (XT30)
ESP_EXTRA=('U3',)               # U3 = TPS560200 du buck 5 V (référence à un chiffre)
def block(ref):
    if ref in ESP_EXTRA: return '3'
    d=''.join(c for c in ref if c.isdigit()); return d[0] if len(d)==3 else None
bom={r['Ref']:r for r in csv.DictReader(open(SCH_BOM))}
# Substitutions en attendant la mise à jour du schéma (C12494 à 0 en stock chez JLC le 2026-12-08)
LCSC_OVERRIDE={}  # plus nécessaire : schéma corrigé le 2026-12-08   # TI SN74AHCT1G125DBVR, SOT-23-5, même brochage
VALUE_OVERRIDE={}  # plus nécessaire : schéma corrigé le 2026-12-08  # C15850 = Samsung CL21A106KAYNNNE
for r,v in VALUE_OVERRIDE.items(): bom[r]['Value']=v
for r,l in LCSC_OVERRIDE.items():
    if bom[r]['LCSC']!=l: print('override',r,bom[r]['LCSC'],'->',l); bom[r]['LCSC']=l
cpl={r['Designator']:r for r in csv.DictReader(open(SINGLE_CPL))}
_sb=pcbnew.LoadBoard(SINGLE_PCB)
single={f.GetReference():f.GetPosition() for f in _sb.GetFootprints()}
fpname={f.GetReference():f.GetFPID().GetLibItemName().wx_str() for f in _sb.GetFootprints()}
# Corrections de rotation relevées dans l'aperçu JLC (2026-12-08), point rose = broche 1 JLC vs pastille 1 KiCad
ROT_DELTA_BY_FP={'SOT-23-5':180,'SOT-23-6':-90}
ROT_DELTA_BY_PREFIX={'SOIC-8-1EP':-90}
ROT_ABS={'J501':180}   # annule la correction Konnect 180->0 : JLC attend 180 pour ce montage
def fix_rot(ref,rot):
    if ref in ROT_ABS: return ROT_ABS[ref]
    fp=fpname[ref]; d=ROT_DELTA_BY_FP.get(fp,0)
    for k,v in ROT_DELTA_BY_PREFIX.items():
        if fp.startswith(k): d=v
    return (rot+d)%360
pan=pcbnew.LoadBoard(PANEL_PCB)
# offset of each panel copy, from U1
offs=sorted({(round((f.GetPosition().x-single['U1'].x)/MM,4),round((f.GetPosition().y-single['U1'].y)/MM,4)) for f in pan.GetFootprints() if f.GetReference()=='U1'},key=lambda o:o[1])
assert len(offs)%2==0, offs     # 2 cartes par barre
FULL={i for i in range(len(offs)) if i%2==0}   # B1, B3… (rangées paires, depuis le haut) = cartes complètes
def board_of(f):
    r=f.GetReference(); s=single[r]
    d=(round((f.GetPosition().x-s.x)/MM,4),round((f.GetPosition().y-s.y)/MM,4))
    return offs.index(d)
placed=[]; skipped=collections.Counter()
for f in pan.GetFootprints():
    r=f.GetReference()
    if r.startswith('KiKit') or r not in bom: continue
    n=board_of(f); b=bom[r]
    why=None
    if not b['LCSC']: why='no LCSC (pastilles/DNP)'
    elif r in HAND: why='soudé main'
    elif n not in FULL and block(r) in ESP_PREFIX: why='carte puissance seule'
    elif r not in cpl: why='absent du CPL'
    if why: skipped[why]+=1; continue
    placed.append((r,n,b))
placed.sort(key=lambda t:(t[0],t[1]))
des=lambda r,n:f"{r}_B{n+1}"
with open(f'{OUTDIR}/CPL-stix-panel.csv','w',newline='') as fo:
    w=csv.writer(fo); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for r,n,b in placed:
        c=cpl[r]; dx,dy=offs[n]
        w.writerow([des(r,n),f"{float(c['Mid X'])+dx:.4f}",f"{float(c['Mid Y'])-dy:.4f}",c['Layer'],f"{fix_rot(r,float(c['Rotation'])):.0f}"])
groups=collections.OrderedDict()
for r,n,b in placed:
    k=b['LCSC']; groups.setdefault(k,{'v':[], 'fp':b['Footprint'].split(':')[-1], 'd':[]})
    if b['Value'] not in groups[k]['v']: groups[k]['v'].append(b['Value'])
    groups[k]['d'].append(des(r,n))
with open(f'{OUTDIR}/BOM-stix-panel.csv','w',newline='') as fo:
    w=csv.writer(fo); w.writerow(['Comment','Designator','Footprint','LCSC Part #','Quantity'])
    for l,g in sorted(groups.items()): w.writerow([' / '.join(g['v']),','.join(g['d']),g['fp'],l,len(g['d'])])
per=collections.Counter(n for _,n,_ in placed)
print('offsets',offs); print('placed per board',dict(sorted(per.items()))); print('skipped',dict(skipped)); print('BOM lines',len(groups),'parts',len(placed))
