import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src).read()
# antenne / dessous du MINI-1 côté composants : pas de piste sous le module (comme en v0.1)
k = s.index('(image "led-bar-v2:ESP32-C3-MINI-1_NoCustomPad"'); e = s.index('\n', k)
s = s[:e+1] + '      (keepout "" (rect F.Cu -5300 -7000 5300 1500))\n' + s[e+1:]
# bandes de 0,55 mm le long des bords droits (règle de 0,5 mm au bord) ; les encoches ont déjà leurs zones interdites
k = s.index('    (plane ')
ko = ''
for L in ('F.Cu', 'B.Cu'):
    for r in ((100600, -100560, 257000, -100000), (100600, -115600, 257000, -115040),
              (257040, -115000, 257600, -100600)):
        ko += f'    (keepout "" (rect {L} {r[0]} {r[1]} {r[2]} {r[3]}))\n'
    # coins chanfreinés côté XT30
    ko += f'    (keepout "" (polygon {L} 0  256200 -100000  257600 -100000  257600 -101400))\n'
    ko += f'    (keepout "" (polygon {L} 0  256200 -115600  257600 -115600  257600 -114200))\n'
s = s[:k] + ko + s[k:]
open(out, 'w').write(s)
print('ok', out)
