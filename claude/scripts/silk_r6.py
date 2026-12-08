# r6 : « stix » du dessus au-dessus de la vis H2 (horizontal) ; mouton à l'ancienne place de « stix » près de H1 (vias autorisés dessous).
# Le mouton est retracé depuis light-sheep.svg : un gr_poly KiCad n'enregistre que son premier contour (r5 avait perdu la tête et les yeux),
# donc un PCB_SHAPE par contour, réunis dans un groupe « mouton ».
# Usage : <python KiCad> silk_r6.py <carte.kicad_pcb>   (charge et réécrit la carte donnée, KiCad fermé)
import pcbnew, sys
PCB = sys.argv[1]
ROOT = '/Users/rootmout/Projects/stix'
exec(open(ROOT + '/claude/scripts/silk_v2.py').read().split('# buttons')[0].replace("SRC=sys.argv[1]; OUT=sys.argv[2]", "SRC=PCB"))
LEVELS = (1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2)

def coll_m(t, O, bodies, m, vias=True):
    sh = t.GetEffectiveShape(); sb = sh.BBox()            # forme réelle (la boîte d'un texte inclut l'interligne)
    bb = (sb.GetX() / MM, sb.GetY() / MM, sb.GetRight() / MM, sb.GetBottom() / MM)
    if not (100.3 + m < bb[0] and bb[2] < 253.6 - 0.3 - m and 100.3 + m < bb[1] and bb[3] < 115.6 - 0.3 - m): return 'edge'
    for e in edges:
        if sh.Collide(e, I(0.3 + m)): return 'edge'
    for obb, os_, c, via in O:
        if via and not vias: continue
        mm_ = 0.15 if via else m
        if ov(bb, obb, mm_ + 0.2) and sh.Collide(os_, c + I(mm_)): return 'obst'
    for bo in bodies:
        if ov(bb, bo, m - 0.15): return 'body'
    return None
def front_obstacles(skip):
    O, bodies = obstacles('F')
    vs = set(bbox(t) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    O = [(o[0], o[1], o[2], tuple(o[0]) in vs) for o in O if tuple(o[0]) not in skip]
    for r in ('H1', 'H2', 'H3'):
        hx, hy = FPS[r].GetPosition().x / MM, FPS[r].GetPosition().y / MM; bodies.append((hx - 3.0, hy - 3.0, hx + 3.0, hy + 3.0))
    return O, bodies
def search(item, cands, O, bodies, setpos, vias=True):
    for m in LEVELS:
        for c in cands:
            setpos(item, c)
            if coll_m(item, O, bodies, m, vias) is None: return m, c
    return None, None

st = [d for d in b.GetDrawings() if d.Type() == pcbnew.PCB_TEXT_T and d.GetText() == 'stix' and d.GetLayer() == pcbnew.F_SilkS][0]
sheep = [d for d in b.GetDrawings() if d.Type() == pcbnew.PCB_SHAPE_T and d.GetLayer() == pcbnew.F_SilkS and d.GetShape() == pcbnew.SHAPE_T_POLY]
assert len(sheep) == 1, len(sheep); sheep = sheep[0]
old_st = st.GetPosition(); ox, oy = old_st.x / MM, old_st.y / MM
skip = {bbox(st), bbox(sheep)}

# ---------- « stix » au-dessus de H2, horizontal
O, bodies = front_obstacles(skip)
hx, hy = FPS['H2'].GetPosition().x / MM, FPS['H2'].GetPosition().y / MM
def set_txt(t, c): t.SetPosition(pcbnew.VECTOR2I(I(c[0]), I(c[1]))); t.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
cands = sorted([(abs(x10 / 10 - hx) + abs(y10 / 10 - 102.0), x10 / 10, y10 / 10) for x10 in range(int(hx * 10) - 40, int(hx * 10) + 41) for y10 in range(1005, int((hy - 3.0) * 10))])
m, c = search(st, [q[1:] for q in cands], O, bodies, set_txt); set_txt(st, c)
print('stix: marge', m, 'at', c, [round(v, 2) for v in bbox(st)])

# ---------- mouton à l'ancienne place de « stix » (vias ignorés)
import re
sys.path.insert(0, ROOT + '/claude/scripts'); from svgpath import contours, inside
SHEEP_W = 4.5
cs = contours(re.search(r' d="([^"]+)"', open(ROOT + '/light-sheep.svg').read()).group(1))
xs = [p[0] for q in cs for p in q]; ys = [p[1] for q in cs for p in q]
sx0, sx1, sy0, sy1 = min(xs), max(xs), min(ys), max(ys); s = SHEEP_W / (sx1 - sx0)
depth = [sum(inside(q[0], o) for o in cs if o is not q) for q in cs]
def ps_of(sel):
    ps = pcbnew.SHAPE_POLY_SET()
    for q, dp in zip(cs, depth):
        if dp in sel:
            ps.NewOutline()
            for x, y in q: ps.Append(I((x - (sx0 + sx1) / 2) * s), I((y - (sy0 + sy1) / 2) * s))
    return ps
poly = ps_of((0,)); poly.BooleanSubtract(ps_of((1,))); poly.BooleanAdd(ps_of((2,))); poly.Fracture()
O, bodies = front_obstacles({bbox(sheep)})
sheep.SetPolyShape(poly); pos = [0.0, 0.0]          # en mémoire : tous les contours (pour la recherche)
def set_sheep(t, c):
    t.Move(pcbnew.VECTOR2I(I(c[0]) - I(pos[0]), I(c[1]) - I(pos[1]))); pos[0], pos[1] = c[0], c[1]
cands = sorted([(abs(x10 / 10 - ox) + abs(y10 / 10 - oy), x10 / 10, y10 / 10) for x10 in range(int(ox * 10) - 50, int(ox * 10) + 51, 2) for y10 in range(1010, 1150, 2)])
m, c = search(sheep, [q[1:] for q in cands], O, bodies, set_sheep, vias=False); set_sheep(sheep, c)
vs = [bbox(t) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and ov(bbox(sheep), bbox(t))]
print('mouton: marge', m, 'at', c, [round(v, 2) for v in bbox(sheep)], 'vias dessous', len(vs))
# un PCB_SHAPE par contour, dans un groupe
full = pcbnew.SHAPE_POLY_SET(sheep.GetPolyShape()); n = full.OutlineCount()
grp = pcbnew.PCB_GROUP(b); grp.SetName('mouton'); b.Add(grp)
for i in range(n):
    one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(full.Outline(i))
    if i == 0: shp = sheep
    else:
        shp = pcbnew.PCB_SHAPE(b); shp.SetShape(pcbnew.SHAPE_T_POLY); shp.SetFilled(True); shp.SetWidth(0); shp.SetLayer(pcbnew.F_SilkS); b.Add(shp)
    shp.SetPolyShape(one); grp.AddItem(shp)
print('mouton:', n, 'contours, groupe', grp.GetName())
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved', PCB)
