# r5 : « rootmout/stix » au dos au-dessus de la version (bout côté ESP32) ; « stix » du dessus plus dégagé autour de H1 ;
# mouton (light-sheep.svg) minuscule sur le dessus, à l'endroit le plus dégagé.
# Usage : <python KiCad> silk_r5.py <carte.kicad_pcb>   (charge et réécrit la carte donnée, KiCad fermé)
import pcbnew, sys, re
PCB = sys.argv[1]
ROOT = '/Users/rootmout/Projects/stix'
exec(open(ROOT + '/claude/scripts/silk_v2.py').read().split('# buttons')[0].replace("SRC=sys.argv[1]; OUT=sys.argv[2]", "SRC=PCB"))
sys.path.insert(0, ROOT + '/claude/scripts'); from svgpath import contours, inside
SIZES = (4.5, 4.0, 3.5)                        # largeur du mouton (mm) ; traits ≈ 26/512 de la largeur
LEVELS = (1.5, 1.2, 1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2)   # marges essayées, de la plus large à la plus serrée

def coll_m(t, O, bodies, m):
    """collides() avec une marge m en plus (pastilles, sérigraphie, corps, bord) ; vias à 0,15 mm fixe."""
    sh = t.GetEffectiveShape(); bb = bbox(t)
    if not (100 + 0.3 + m < bb[0] and bb[2] < 254.6 - 0.3 - m and 100 + 0.3 + m < bb[1] and bb[3] < 115.6 - 0.3 - m): return 'edge'
    for e in edges:
        if sh.Collide(e, I(0.3 + m)): return 'edge'
    for obb, os_, c, via in O:
        mm_ = 0.15 if via else m
        if ov(bb, obb, mm_ + 0.2) and sh.Collide(os_, c + I(mm_)): return 'obst'
    for bo in bodies:
        if ov(bb, bo, m - 0.15): return 'body'
    return None
def front_obstacles(skip):
    O, bodies = obstacles('F')
    vias = set(bbox(t) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    O = [(o[0], o[1], o[2], tuple(o[0]) in vias) for o in O if tuple(o[0]) not in skip]
    for r in ('H1', 'H2', 'H3'):                 # têtes de vis
        hx, hy = FPS[r].GetPosition().x / MM, FPS[r].GetPosition().y / MM; bodies.append((hx - 3.0, hy - 3.0, hx + 3.0, hy + 3.0))
    return O, bodies
def best(item, cands, O, bodies, setpos, m):
    for c in cands:
        setpos(item, c)
        if coll_m(item, O, bodies, m) is None: return c
    return None

# ---------- « stix » du dessus, autour de H1, le plus dégagé possible
st = [d for d in b.GetDrawings() if d.Type() == pcbnew.PCB_TEXT_T and d.GetText() == 'stix' and d.GetLayer() == pcbnew.F_SilkS][0]
O, bodies = front_obstacles({bbox(st)})
hx, hy = FPS['H1'].GetPosition().x / MM, FPS['H1'].GetPosition().y / MM
def set_txt(t, c): t.SetPosition(pcbnew.VECTOR2I(I(c[0]), I(c[1]))); t.SetTextAngle(pcbnew.EDA_ANGLE(c[2], pcbnew.DEGREES_T))
cands = sorted([(abs(x10 / 10 - hx) + abs(y10 / 10 - hy) + (0.5 if a == 90 else 0), x10 / 10, y10 / 10, a)
                for x10 in range(int(hx * 10) - 100, int(hx * 10) + 101, 2) for y10 in range(1010, 1150, 2) for a in (0, 90)])
dims = {}
for a in (0, 90):
    set_txt(st, (hx, hy, a)); q = bbox(st); dims[a] = (q[2] - q[0], q[3] - q[1])
bbsF = [o[0] for o in O if not o[3]] + bodies
for m in LEVELS:
    pre = [q[1:] for q in cands if not any(ov((q[1] - dims[q[3]][0] / 2, q[2] - dims[q[3]][1] / 2, q[1] + dims[q[3]][0] / 2, q[2] + dims[q[3]][1] / 2), o, m) for o in bbsF)]
    c = best(st, pre[:300], O, bodies, set_txt, m)
    if c: break
set_txt(st, c)
print('stix front: marge', m, 'at', c, [round(v, 2) for v in bbox(st)])

# ---------- mouton sur le dessus
d = re.search(r' d="([^"]+)"', open(ROOT + '/light-sheep.svg').read()).group(1)
cs = contours(d)
xs = [p[0] for q in cs for p in q]; ys = [p[1] for q in cs for p in q]
sx0, sx1, sy0, sy1 = min(xs), max(xs), min(ys), max(ys)
depth = [sum(inside(q[0], o) for o in cs if o is not q) for q in cs]
def sheep_poly(cx, cy):
    def ps_of(sel):
        ps = pcbnew.SHAPE_POLY_SET()
        for q, dp in zip(cs, depth):
            if dp in sel:
                ps.NewOutline()
                for x, y in q: ps.Append(I(cx + (x - (sx0 + sx1) / 2) * s), I(cy + (y - (sy0 + sy1) / 2) * s))
        return ps
    res = ps_of((0,)); res.BooleanSubtract(ps_of((1,))); res.BooleanAdd(ps_of((2,))); res.Fracture(); return res
O, bodies = front_obstacles(set())
O.append((bbox(st), st.GetEffectiveShape(), I(0.15), False))
bbs = [o[0] for o in O if not o[3]] + bodies
cands = sorted([(abs(y4 / 4 - 107.8), x4 / 4, y4 / 4) for x4 in range(400, 1016) for y4 in range(402, 462)])
sheep = None
for SHEEP_W in SIZES:                        # la plus grande taille qui trouve une place
    s = SHEEP_W / (sx1 - sx0); W, H = SHEEP_W, (sy1 - sy0) * s
    if sheep is not None: b.Delete(sheep)
    sheep = pcbnew.PCB_SHAPE(b); sheep.SetShape(pcbnew.SHAPE_T_POLY); sheep.SetFilled(True); sheep.SetWidth(0); sheep.SetLayer(pcbnew.F_SilkS)
    sheep.SetPolyShape(sheep_poly(0, 0)); b.Add(sheep)
    _pos = [0.0, 0.0]
    def set_sheep(t, c):   # Move() met à jour la boîte englobante (SetPolyShape la laisse en cache)
        t.Move(pcbnew.VECTOR2I(I(c[0]) - I(_pos[0]), I(c[1]) - I(_pos[1]))); _pos[0], _pos[1] = c[0], c[1]
    def free(x, y, m):
        bx = (x - W / 2, y - H / 2, x + W / 2, y + H / 2)
        if not (100.3 + m < bx[0] and bx[2] < 253.6 - 0.3 - m and 100.3 + m < bx[1] and bx[3] < 115.6 - 0.3 - m): return False
        return not any(ov(bx, o, m) for o in bbs)
    c = None
    for m in LEVELS:
        pre = [q[1:] for q in cands if free(q[1], q[2], m)]
        c = best(sheep, pre, O, bodies, set_sheep, m)
        if c: break
    if c: break
set_sheep(sheep, c)
print('mouton %.1f x %.1f mm (traits ~%.2f mm), marge' % (W, H, 26 * s), m, 'at', c, [round(v, 2) for v in bbox(sheep)])

# ---------- « rootmout/stix » au dos, au-dessus de la version
ver = [t for t in b.GetDrawings() if t.Type() == pcbnew.PCB_TEXT_T and t.GetText() == 'v0.1.0  2026-12-08'][0]
rs = newtext('rootmout/stix', pcbnew.B_SilkS, 0.8, 0.8, 0.15)
rs.SetTextAngle(ver.GetTextAngle())
OB, bodiesB = obstacles('B')
VIAS = set(bbox(t) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
OB = [o for o in OB if tuple(o[0]) not in VIAS and tuple(o[0]) != bbox(rs)]
vx, vy = ver.GetPosition().x / MM, ver.GetPosition().y / MM
print('rootmout/stix at', place(rs, [(round(vx + 1.55 + i * 0.05, 2), vy, ver.GetTextAngleDegrees()) for i in range(40)], OB, bodiesB),
      [round(v, 2) for v in bbox(rs)])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved', PCB)
