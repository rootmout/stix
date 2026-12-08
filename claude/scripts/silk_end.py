# Bout côté ESP32 (x = 100) : second logo au dos, tourné de 90° (antihoraire vu de dessous), réduit à la largeur de la carte
# et calé contre le bord ; version du dos tournée pareil, à côté. « stix » du dessus déplacé près de la vis H1.
# Usage : <python KiCad> silk_end.py <carte.kicad_pcb>   (charge et réécrit la carte donnée, KiCad fermé)
import pcbnew, sys
PCB = sys.argv[1]
exec(open('/Users/rootmout/Projects/stix/claude/scripts/silk_v2.py').read().split('# buttons')[0]
     .replace("SRC=sys.argv[1]; OUT=sys.argv[2]", "SRC=PCB"))
LOGO = '134e8f3f-926e-48ac-a038-d1b6dfcb6b8a'
EDGE_X, Y0, Y1 = 100.0, 100.0, 115.6          # bout de carte côté ESP32, bords longs
MARGIN = 0.5                                   # sérigraphie / bord de carte
logo = [d for d in b.GetDrawings() if d.m_Uuid.AsString() == LOGO][0]
lb = bbox(logo); lcx, lcy = (lb[0] + lb[2]) / 2, (lb[1] + lb[3]) / 2
L = (Y1 - Y0) - 2 * MARGIN                     # longueur du logo tourné = largeur utile de la carte
s = L / (lb[2] - lb[0])
W = (lb[3] - lb[1]) * s
CX, CY = EDGE_X + MARGIN + W / 2, (Y0 + Y1) / 2
def tr(x, y):
    dx, dy = (x / MM - lcx) * s, (y / MM - lcy) * s
    return I(CX - dy), I(CY + dx)              # rotation horaire vue de dessus = antihoraire vue de dessous
src = logo.GetPolyShape(); ps = pcbnew.SHAPE_POLY_SET()
for o in range(src.OutlineCount()):
    ps.NewOutline(); ch = src.Outline(o)
    for i in range(ch.PointCount()):
        p = ch.CPoint(i); x, y = tr(p.x, p.y); ps.Append(x, y)
    assert src.HoleCount(o) == 0
logo2 = pcbnew.PCB_SHAPE(b); logo2.SetShape(pcbnew.SHAPE_T_POLY); logo2.SetPolyShape(ps)
logo2.SetFilled(True); logo2.SetWidth(0); logo2.SetLayer(pcbnew.B_SilkS); b.Add(logo2)
print('logo2 %.2f x %.2f mm, pixel %.3f mm, bbox' % (W, L, 5 * (lb[2] - lb[0]) / 500 * s), [round(v, 2) for v in bbox(logo2)])
# ---- version : tournée comme le logo, juste à côté (côté intérieur)
ver = [d for d in b.GetDrawings() if d.Type() == pcbnew.PCB_TEXT_T and d.GetText() == 'v0.1.0  2026-12-08'][0]
ver.SetTextAngle(pcbnew.EDA_ANGLE(270, pcbnew.DEGREES_T))
OB, bodiesB = obstacles('B')
VIAS = set(bbox(t) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
OB = [o for o in OB if tuple(o[0]) not in VIAS and tuple(o[0]) != bbox(ver)]   # vias bouchés
x0 = bbox(logo2)[2] + 0.4
print('version at', place(ver, [(round(x0 + i * 0.05, 2), CY, 270) for i in range(60)], OB, bodiesB), [round(v, 2) for v in bbox(ver)])
# ---- « stix » du dessus près de H1
st = [d for d in b.GetDrawings() if d.Type() == pcbnew.PCB_TEXT_T and d.GetText() == 'stix' and d.GetLayer() == pcbnew.F_SilkS][0]
O, bodies = obstacles('F')
O = [o for o in O if tuple(o[0]) != bbox(st)]
hx, hy = FPS['H1'].GetPosition().x / MM, FPS['H1'].GetPosition().y / MM
bodies.append((hx - 3.0, hy - 3.0, hx + 3.0, hy + 3.0))     # tête de vis / rondelle
c = sorted([(abs(x10 / 10 - hx) + abs(y10 / 10 - hy) + (0.5 if a == 90 else 0), x10 / 10, y10 / 10, a)
            for x10 in range(int(hx * 10) - 80, int(hx * 10) + 81) for y10 in range(1010, 1150) for a in (0, 90)])
print('stix front at', place(st, [q[1:] for q in c], O, bodies), [round(v, 2) for v in bbox(st)])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved', PCB)
