# Sérigraphie v0.2.0 : extrémité XT30 (colonnes BUS / FRONT / COVER / REAR), plots DATA, version au dos.
# Usage : <python KiCad> v020_silk.py <carte du projet>
import sys, pcbnew
B = sys.argv[1]
b = pcbnew.LoadBoard(B)
MM = pcbnew.FromMM; T = pcbnew.ToMM

OLD_F = {'BUS', '+', '-', 'REAR', 'FRONT', 'GND', 'DATA', '12V'}
tmpl_f = tmpl_b = None
kill = []
for d in b.GetDrawings():
    if not isinstance(d, pcbnew.PCB_TEXT):
        continue
    x = T(d.GetPosition().x)
    if d.GetLayer() == pcbnew.F_SilkS and x > 235 and d.GetText() in OLD_F:
        tmpl_f = tmpl_f or d
        kill.append(d)
    if d.GetLayer() == pcbnew.B_SilkS and d.GetText().startswith('v0.1.0'):
        d.SetText('v0.2.0  2026-12-17'); tmpl_b = d
    if d.GetLayer() == pcbnew.B_SilkS and d.GetText() == 'rootmout/stix':
        kill.append(d)          # redondant avec github.com/rootmout/stix ; la place sert au repère DATA FRONT

def add(tmpl, text, x, y, angle=0.0, size=0.8, width=None):
    t = pcbnew.PCB_TEXT(b)
    t.SetLayer(tmpl.GetLayer()); t.SetMirrored(tmpl.IsMirrored())
    t.SetText(text)
    t.SetTextSize(pcbnew.VECTOR2I(MM(width or size), MM(size))); t.SetTextThickness(MM(0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    b.Add(t)

# extrémité XT30 : en-têtes de colonnes
for txt, x in (('BUS', 243.9), ('FRONT', 247.9), ('COVER', 251.7), ('REAR', 255.5)):
    add(tmpl_f, txt, x, 102.2, size=0.8, width=0.65)
# J402 (bus 48 V) : + en haut, - en bas ; J601-J603 : GND en haut, 12V en bas (même convention qu'en v0.1)
add(tmpl_f, '+', 241.7, 105.1)
add(tmpl_f, '-', 241.7, 110.5)
add(tmpl_f, 'GND', 245.9, 105.4, 90)
add(tmpl_f, '12V', 245.9, 110.2, 90)
# plots DATA
add(tmpl_f, 'DATA REAR', 140.0, 111.6, size=0.8)
add(tmpl_b, 'DATA FRONT', 105.57, 104.0, 270, size=0.8)

for d in kill:
    b.Delete(d)
pcbnew.SaveBoard(B, b)
print('silk OK, supprimés', len(kill))
