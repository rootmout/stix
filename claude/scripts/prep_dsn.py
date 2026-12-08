import sys, subprocess
D='/Users/rootmout/Projects/stix/v4/carte-unique'
name=sys.argv[1]
P='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3'
out=f'{D}/freerouting/{name}.dsn'
subprocess.run([P,'-c',f"import pcbnew;b=pcbnew.LoadBoard('{D}/led-bar-v4.kicad_pcb');print(pcbnew.ExportSpecctraDSN(b,'{out}'))"],capture_output=True)
s=open(out).read()
i=s.index('(image MountingHole:MountingHole_2.7mm'); j=s.index('(image ',i+10)
s=s[:i]+s[i:j].replace('(circle F.Cu 3200)','(circle F.Cu 6700)').replace('(circle B.Cu 3200)','(circle B.Cu 6700)')+s[j:]
k=s.index('(image "led-bar-v2:ESP32-C3-MINI-1_NoCustomPad"'); e=s.index('\n',k)
s=s[:e+1]+'      (keepout "" (rect F.Cu -5300 -7000 5300 1500))\n'+s[e+1:]
k=s.index('    (plane ')
ko=''
for L in ('F.Cu','B.Cu'):
    for r in ((100000,-100560,254600,-100000),(100000,-115600,254600,-115040),(100000,-115600,100560,-100000),(254040,-115600,254600,-100000)):
        ko+=f'    (keepout "" (rect {L} {r[0]} {r[1]} {r[2]} {r[3]}))\n'
s=s[:k]+ko+s[k:]
a=s.index('(class Alim_48V'); b=s.index('(clearance 400)',a)
s=s[:b]+'(clearance 200)'+s[b+len('(clearance 400)'):]
a=s.index('(class Alim_12V'); b=s.index('(clearance 250)',a)
s=s[:b]+'(clearance 200)'+s[b+len('(clearance 250)'):]
for cls,w in (('Alim_48V',500),('Alim_12V',600),('Alim_basse',300)):
    a=s.index('(class '+cls); b=s.index('(width ',a); c=s.index(')',b)
    s=s[:b]+f'(width {w}'+s[c:]
open(out,'w').write(s)
print('ok',out)
