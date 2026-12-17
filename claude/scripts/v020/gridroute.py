# Petit routeur A* sur grille, 2 couches, pour quelques connexions que Freerouting n'arrive pas à finir.
# Respecte : dégagement 0,2 mm (+ marge), bord de carte 0,5 mm, zones interdites, zones de cuivre des autres nets,
# pas de piste côté composants sous le MINI-1. Les plans de masse (GND) sont ignorés (remplis ensuite).
# Usage : <python KiCad> gridroute.py <carte> <spec.json>
#   spec : [{"net": ..., "a": [x, y, "F"|"B"], "b": [x, y, "F"|"B"], "w": 0.2}, ...]
import sys, json, heapq, math, pcbnew

PCB, SPEC = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(PCB)
MM, T = pcbnew.FromMM, pcbnew.ToMM
G = 0.05                                    # pas de grille (mm)
X0, X1, Y0, Y1 = 100.0, 190.0, 100.0, 115.6
NX, NY = int(round((X1 - X0) / G)) + 1, int(round((Y1 - Y0) / G)) + 1
CL, EDGE, MARGIN = 0.2, 0.5, 0.03
VIA_D, VIA_DRILL, HOLE_CL = 0.6, 0.3, 0.25
LAYERS = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu}
VIA_COST = 3.0 / G                          # un via « coûte » 3 mm de piste

def cells_near(shape, bbox, dist):
    """Cellules de la grille à moins de dist (mm) de la forme."""
    x0 = max(0, int((T(bbox.GetLeft()) - dist - X0) / G) - 1)
    x1 = min(NX - 1, int((T(bbox.GetRight()) + dist - X0) / G) + 1)
    y0 = max(0, int((T(bbox.GetTop()) - dist - Y0) / G) - 1)
    y1 = min(NY - 1, int((T(bbox.GetBottom()) + dist - Y0) / G) + 1)
    d = MM(dist)
    for i in range(x0, x1 + 1):
        for j in range(y0, y1 + 1):
            if shape.Collide(pcbnew.VECTOR2I(MM(X0 + i * G), MM(Y0 + j * G)), d):
                yield i, j

def build(net, w, opens=()):
    """Cartes d'obstacles pour la piste (par couche) et pour les vias."""
    half = w / 2
    blk = {k: bytearray(NX * NY) for k in LAYERS}
    vblk = bytearray(NX * NY)
    def mark(arr, cells):
        for i, j in cells:
            arr[i * NY + j] = 1
    items = []
    for t in b.GetTracks():
        if t.GetNetname() != net:
            items.append(t)
    pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() != net or not p.GetNetname()]
    for k, L in LAYERS.items():
        for it in items + pads:
            if not it.IsOnLayer(L):
                continue
            sh = it.GetEffectiveShape(L); bb = it.GetBoundingBox()
            mark(blk[k], cells_near(sh, bb, CL + half + MARGIN))
            mark(vblk, cells_near(sh, bb, CL + VIA_D / 2 + MARGIN))
        # zones de cuivre des autres nets (sauf GND, refait au remplissage)
        for z in b.Zones():
            if z.GetIsRuleArea():
                if z.GetDoNotAllowTracks() and z.IsOnLayer(L):
                    o = z.Outline(); bb = z.GetBoundingBox()
                    cells = list(cells_near(o, bb, half + MARGIN))
                    mark(blk[k], cells)
                    mark(vblk, cells_near(o, bb, VIA_D / 2 + MARGIN))
                continue
            if z.GetNetname() in ('GND', net) or not z.IsOnLayer(L):
                continue
            fp_ = z.GetFilledPolysList(L)
            if fp_.OutlineCount() == 0:
                continue
            bb = z.GetBoundingBox()
            mark(blk[k], cells_near(fp_, bb, CL + half + MARGIN))
            mark(vblk, cells_near(fp_, bb, CL + VIA_D / 2 + MARGIN))
    # pas de via dans les pastilles CMS du net routé (via-in-pad)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() == net and not p.HasHole():
                L = pcbnew.B_Cu if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu) else pcbnew.F_Cu
                mark(vblk, cells_near(p.GetEffectiveShape(L), p.GetBoundingBox(), VIA_D / 2 + 0.05))
    # trous (vias de passage et pastilles traversantes) : écart trou à trou
    holes = [(it.GetPosition(), T(it.GetDrillValue())) for it in items if it.GetClass() == 'PCB_VIA']
    holes += [(p.GetPosition(), T(max(p.GetDrillSize().x, p.GetDrillSize().y))) for f in b.GetFootprints() for p in f.Pads() if p.HasHole()]
    for c, drill in holes:
        if True:
            r = drill / 2 + VIA_D / 2 + HOLE_CL + MARGIN          # cuivre du via -> bord du trou
            cx, cy = T(c.x), T(c.y)
            for i in range(max(0, int((cx - r - X0) / G) - 1), min(NX, int((cx + r - X0) / G) + 2)):
                for j in range(max(0, int((cy - r - Y0) / G) - 1), min(NY, int((cy + r - Y0) / G) + 2)):
                    dd = math.hypot(X0 + i * G - cx, Y0 + j * G - cy)
                    if dd < r:
                        vblk[i * NY + j] = 1
                    if dd < drill / 2 + half + HOLE_CL + MARGIN:      # piste -> bord du trou
                        blk['F'][i * NY + j] = blk['B'][i * NY + j] = 1
    # bord de carte : contour Edge.Cuts
    # l'intérieur des encoches est couvert par leurs zones interdites ; ici, la distance au contour
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            sh = d.GetEffectiveShape(); bb = d.GetBoundingBox()
            for arr, dist in ((blk['F'], EDGE + half + MARGIN), (blk['B'], EDGE + half + MARGIN), (vblk, EDGE + VIA_D / 2 + MARGIN)):
                mark(arr, cells_near(sh, bb, dist))
    # pas de piste côté composants sous le MINI-1
    for i in range(NX):
        if X0 + i * G < 110.15:
            for j in range(NY):
                if 101.5 < Y0 + j * G < 114.1:
                    x, y = X0 + i * G, Y0 + j * G
                    if not any(o[0] <= x <= o[2] and o[1] <= y <= o[3] for o in opens):
                        blk['F'][i * NY + j] = 1
    return blk, vblk

def free_around(blk, vblk, x, y, layer, r=0.6):
    """Libère les cellules autour d'une extrémité (sur le pad de départ / arrivée)."""
    ci, cj = int(round((x - X0) / G)), int(round((y - Y0) / G))
    n = int(r / G)
    for i in range(ci - n, ci + n + 1):
        for j in range(cj - n, cj + n + 1):
            if 0 <= i < NX and 0 <= j < NY and math.hypot(i - ci, j - cj) * G <= r:
                blk[layer][i * NY + j] = 0

def astar(blk, vblk, a, b_):
    sx, sy, sl = int(round((a[0] - X0) / G)), int(round((a[1] - Y0) / G)), a[2]
    tx, ty, tl = int(round((b_[0] - X0) / G)), int(round((b_[1] - Y0) / G)), b_[2]
    D8 = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    start = (sx, sy, sl, -1)
    h = lambda i, j: math.hypot(i - tx, j - ty)
    best = {start: 0.0}; prev = {}
    pq = [(h(sx, sy), 0.0, start)]
    while pq:
        _, g, s = heapq.heappop(pq)
        i, j, L, dprev = s
        if (i, j, L) == (tx, ty, tl):
            path = [s]
            while s in prev:
                s = prev[s]; path.append(s)
            return path[::-1]
        if g > best.get(s, 1e18):
            continue
        nb = []
        for k, (di, dj, c) in enumerate(D8):
            ni, nj = i + di, j + dj
            if 0 <= ni < NX and 0 <= nj < NY and not blk[L][ni * NY + nj]:
                nb.append(((ni, nj, L, k), c + (0.6 if dprev not in (-1, k) else 0)))
        if not vblk[i * NY + j]:
            nb.append(((i, j, 'B' if L == 'F' else 'F', -1), VIA_COST))
        for ns, c in nb:
            ng = g + c
            if ng < best.get(ns, 1e18):
                best[ns] = ng; prev[ns] = s
                heapq.heappush(pq, (ng + h(ns[0], ns[1]), ng, ns))
    return None

def emit(path, net, w):
    n = b.FindNet(net)
    pts = [(X0 + s[0] * G, Y0 + s[1] * G, s[2]) for s in path]
    segs, vias = [], []
    cur = [pts[0]]
    for p in pts[1:]:
        if p[2] != cur[-1][2]:
            vias.append((p[0], p[1])); segs.append(cur); cur = [p]
        else:
            cur.append(p)
    segs.append(cur)
    for run in segs:
        # simplification : garder les changements de direction
        keep = [run[0]]
        for k in range(1, len(run) - 1):
            a, c, d = keep[-1], run[k], run[k + 1]
            if abs((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) > 1e-9:
                keep.append(c)
        if len(run) > 1:
            keep.append(run[-1])
        for p, q in zip(keep, keep[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(MM(p[0]), MM(p[1]))); t.SetEnd(pcbnew.VECTOR2I(MM(q[0]), MM(q[1])))
            t.SetWidth(MM(w)); t.SetLayer(LAYERS[p[2]]); b.Add(t); t.SetNet(n)
    for x, y in vias:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y))); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DRILL))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); b.Add(v); v.SetNet(n)
    return len(vias)

for c in json.load(open(SPEC)):
    blk, vblk = build(c['net'], c.get('w', 0.2), c.get('open', []))
    free_around(blk, vblk, c['a'][0], c['a'][1], c['a'][2], c.get('ra', 0.5))
    free_around(blk, vblk, c['b'][0], c['b'][1], c['b'][2], c.get('rb', 0.5))
    # rectangles interdits à cette connexion (pour imposer l'ordre des pistes dans un passage)
    for x0, y0, x1, y1, L in c.get('block', []):
        for i in range(max(0, int((x0 - X0) / G)), min(NX, int((x1 - X0) / G) + 1)):
            for j in range(max(0, int((y0 - Y0) / G)), min(NY, int((y1 - Y0) / G) + 1)):
                blk[L][i * NY + j] = 1
    # vias interdits dans une bande de x (sauf près des extrémités : rayon 'via_keep')
    if 'novia_x' in c:
        xa, xb = c['novia_x']; kr = c.get('via_keep', 0)
        for i in range(max(0, int((xa - X0) / G)), min(NX, int((xb - X0) / G) + 1)):
            for j in range(NY):
                x, y = X0 + i * G, Y0 + j * G
                if any(math.hypot(x - e[0], y - e[1]) < kr for e in (c['a'], c['b'])):
                    continue
                vblk[i * NY + j] = 1
    p = astar(blk, vblk, c['a'], c['b'])
    if not p:
        print('ÉCHEC', c['net'], c['a'], c['b']); continue
    nv = emit(p, c['net'], c.get('w', 0.2))
    print('OK', c['net'], 'cellules', len(p), 'vias', nv)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
