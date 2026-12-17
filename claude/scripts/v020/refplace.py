# refplace.py <board> REF[,REF...] : place la référence de chaque composant à la première position libre
# (pas sur une pastille, pas sur une autre sérigraphie, à distance du bord) ; masque la référence J601-J603.
import sys, pcbnew
B = sys.argv[1]; REFS = sys.argv[2].split(',')
PM = float(__import__("os").environ.get("PM", "0.12")); SM = float(__import__("os").environ.get("SM", "0.1"))
HIDE = sys.argv[3].split(',') if len(sys.argv) > 3 else []
b = pcbnew.LoadBoard(B); T = pcbnew.ToMM; M = pcbnew.FromMM

def box(bb, m=0.0):
    return (T(bb.GetX()) - m, T(bb.GetY()) - m, T(bb.GetRight()) + m, T(bb.GetBottom()) + m)
def inter(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]

for r in HIDE:
    b.FindFootprintByReference(r).Reference().SetVisible(False)

def obstacles(skip_fp, layer):
    obs = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(pcbnew.F_Cu if layer == pcbnew.F_SilkS else pcbnew.B_Cu) or p.HasHole():
                obs.append(box(p.GetBoundingBox(), PM))
        for g in f.GraphicalItems():
            if g.GetLayer() == layer:
                if isinstance(g, pcbnew.PCB_TEXT) and not g.IsVisible(): continue
                obs.append(box(g.GetBoundingBox(), SM))
        for t in (f.Reference(), f.Value()):
            if f is not skip_fp and t.IsVisible() and t.GetLayer() == layer:
                obs.append(box(t.GetBoundingBox(), SM))
    for d in b.GetDrawings():
        if d.GetLayer() == layer:
            obs.append(box(d.GetBoundingBox(), SM))
    return obs

edges = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
keep = [z for z in b.Zones() if z.GetIsRuleArea()]
def edge_ok(bb):
    for d in edges:
        sh = d.GetEffectiveShape()
        r = pcbnew.BOX2I(pcbnew.VECTOR2I(M(bb[0] - 0.3), M(bb[1] - 0.3)), pcbnew.VECTOR2I(M(bb[2] - bb[0] + 0.6), M(bb[3] - bb[1] + 0.6)))
        if sh.Collide(pcbnew.SHAPE_RECT(r), 0): return False
    return 100.3 < bb[1] and bb[3] < 115.3

DMAX = float(__import__('os').environ.get('DMAX', '1.5'))
def items():
    for r in REFS:
        if ':' in r:                      # texte de carte « Texte:REF_ANCRE »
            txt, anc = r.split(':')
            t = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() == txt][0]
            yield txt, b.FindFootprintByReference(anc), t
        else:
            f = b.FindFootprintByReference(r); yield r, f, f.Reference()
for r, f, t in items():
    t.SetVisible(True)
    if T(t.GetTextSize().y) > 0.85 and t.GetParentFootprint():
        t.SetTextSize(pcbnew.VECTOR2I(M(0.8), M(0.8))); t.SetTextThickness(M(0.15))
    L = t.GetLayer(); obs = obstacles(f, L)
    if not t.GetParentFootprint():
        obs = [o for o in obs if not (abs(o[0] - box(t.GetBoundingBox(), 0.1)[0]) < 1e-6 and abs(o[1] - box(t.GetBoundingBox(), 0.1)[1]) < 1e-6)]
    fb = box(f.GetBoundingBox(False, False))
    cx, cy = T(f.GetPosition().x), T(f.GetPosition().y)
    best = None
    for ang in (0, 90):
        t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        for d in [i * 0.25 for i in range(0, int(DMAX / 0.25) + 1)]:
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                hw = (fb[2] - fb[0]) / 2; hh = (fb[3] - fb[1]) / 2
                x = cx + dx * (hw + d); y = cy + dy * (hh + d)
                t.SetPosition(pcbnew.VECTOR2I(M(x), M(y)))
                bb = box(t.GetBoundingBox())
                if any(inter(bb, o) for o in obs): continue
                if not edge_ok(bb): continue
                cost = abs(x - cx) + abs(y - cy) + (0.3 if ang else 0)
                if best is None or cost < best[0]: best = (cost, x, y, ang)
            if best and best[0] < d + 2: break
    if best:
        _, x, y, ang = best
        t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); t.SetPosition(pcbnew.VECTOR2I(M(x), M(y)))
        print(r, 'placé', round(x, 2), round(y, 2), ang)
    else:
        t.SetVisible(False); print(r, 'AUCUNE place : référence masquée')
pcbnew.SaveBoard(B, b)
