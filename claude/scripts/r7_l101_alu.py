# r7 (2026-12-11) : pastilles de L101 rallongées vers l'extérieur (carte + bibliothèque led-bar-v2),
# piste +12V (mesure) remontée, ligne pointillée de sérigraphie au bout de l'alu (X = 116).
# Usage : <python KiCad> r7_l101_alu.py <copie>/hardware/stix/stix.kicad_pcb <copie>/led-bar-v2.pretty
# (KiCad fermé ; travailler sur une copie du projet qui garde son .kicad_pro, puis installer.)
import math, sys
import pcbnew

PCB, LIB = sys.argv[1], sys.argv[2]
FP_NAME = 'L_FANGCHENG_FCH1050'
MM = 1e6
I = lambda v: int(round(v * MM))
V = lambda x, y: pcbnew.VECTOR2I(I(x), I(y))

# Électrodes FCH1050 : 2,3 x 3,0 mm au bord du boîtier de 11,5 mm (3,45 à 5,75 mm du centre).
# Pastilles : 3,0 x 3,6 mm, de 3,15 à 6,15 mm du centre (12,3 mm hors tout), 0,4 mm de ménisque à l'extérieur.
PAD_IN, PAD_OUT, PAD_W = 3.15, 6.15, 3.6
SILK_X = 5.86                    # bouts du boîtier : retirés (sous les pastilles) ; les coins des grands côtés restent
CRT = (6.4, 5.4)
DESCR = ("FANGCHENG FCH1050 molded power inductor, 11.5x10.5x5.0 mm max. Pads 3.0 x 3.6 mm, 12.3 mm outer extent, "
         "covering the 2.3 x 3.0 mm electrodes at the body edge (the datasheet's 9.5 mm land pattern only covers ~1.3 mm of them).")

def reshape(f):
    """Applique la nouvelle géométrie (coordonnées locales) à une empreinte, posée ou non sur une carte."""
    cx, cy = f.GetPosition().x / MM, f.GetPosition().y / MM
    th = f.GetOrientation().AsRadians()
    to_g = lambda lx, ly: V(cx + lx * math.cos(th) + ly * math.sin(th), cy - lx * math.sin(th) + ly * math.cos(th))
    for p in f.Pads():
        s = math.copysign(1, p.GetFPRelativePosition().x)
        p.SetFPRelativePosition(V(s * (PAD_IN + PAD_OUT) / 2, 0))
        p.SetSize(pcbnew.F_Cu, V(PAD_OUT - PAD_IN, PAD_W))
    silk, drop = [], []
    for it in f.GraphicalItems():
        if it.GetLayer() == pcbnew.F_CrtYd:
            it.SetStart(to_g(-CRT[0], -CRT[1])); it.SetEnd(to_g(CRT[0], CRT[1]))
        elif it.GetLayer() == pcbnew.F_SilkS and it.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            silk.append(it)
    def loc(pt):
        dx, dy = pt.x / MM - cx, pt.y / MM - cy
        return (dx * math.cos(th) - dy * math.sin(th), dx * math.sin(th) + dy * math.cos(th))
    for it in silk:          # traits de bout du boîtier (x = ±5,86) : ils couperaient les nouvelles pastilles
        a, c = loc(it.GetStart()), loc(it.GetEnd())
        if abs(a[0] - c[0]) < 1e-3 and abs(abs(a[0]) - SILK_X) < 1e-3:
            drop.append(it)
    f.SetLibDescription(DESCR)
    return drop              # supprimés à la toute fin avec Delete (voir les pièges pcbnew)

# ---------- bibliothèque
lib_fp = pcbnew.FootprintLoad(LIB, FP_NAME)
for it in reshape(lib_fp):
    lib_fp.Delete(it)
pcbnew.FootprintSave(LIB, lib_fp)
print('bibliothèque', FP_NAME, [(p.GetNumber(), round(p.GetPosition().x / MM, 2), round(p.GetSizeX() / MM, 2), round(p.GetSizeY() / MM, 2)) for p in lib_fp.Pads()])

# ---------- carte
b = pcbnew.LoadBoard(PCB)
f = b.FindFootprintByReference('L101')
extra = reshape(f)
for p in f.Pads():
    q = p.GetBoundingBox()
    print('L101 pad', p.GetNumber(), p.GetNetname(), [round(v / MM, 3) for v in (q.GetX(), q.GetY(), q.GetRight(), q.GetBottom())])

# piste +12V de mesure (0,15 mm) le long du bord haut : remontée à y = 100,9
Y_NEW = 100.9
segs = {}
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetname() == '+12V' and t.GetLayer() == pcbnew.F_Cu and abs(t.GetWidth() / MM - 0.15) < 1e-3:
        e = sorted([(round(t.GetStart().x / MM, 3), round(t.GetStart().y / MM, 3)), (round(t.GetEnd().x / MM, 3), round(t.GetEnd().y / MM, 3))])
        segs[tuple(e)] = t
A = segs[((167.775, 102.0), (168.543, 101.232))]
B = segs[((168.543, 101.232), (178.15, 101.232))]
C = segs[((178.15, 101.232), (178.873, 101.955))]
xv, yv = 178.873, 101.955
A.SetStart(V(167.775, 102.0)); A.SetEnd(V(167.775, Y_NEW))           # dans la pastille 1 de C104
B.SetStart(V(167.775, Y_NEW)); B.SetEnd(V(xv - (yv - Y_NEW), Y_NEW))
C.SetStart(V(xv - (yv - Y_NEW), Y_NEW)); C.SetEnd(V(xv, yv))         # 45° jusqu'au via existant

# bout de l'alu : ligne pointillée à X = 116 dans les espaces entre pastilles
X_ALU, W, GAP = 116.0, 0.15, 0.18
bb = b.GetBoardEdgesBoundingBox()
y_top, y_bot = bb.GetY() / MM + 0.025, bb.GetBottom() / MM - 0.025
blocks = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        q = p.GetBoundingBox()
        if q.GetX() / MM < X_ALU + W / 2 + GAP and q.GetRight() / MM > X_ALU - W / 2 - GAP:
            blocks.append((q.GetY() / MM - GAP - W / 2, q.GetBottom() / MM + GAP + W / 2))
    for it in fp.GraphicalItems():
        if it.GetLayer() == pcbnew.F_SilkS:
            q = it.GetBoundingBox()
            if q.GetX() / MM < X_ALU + W / 2 + 0.1 and q.GetRight() / MM > X_ALU - W / 2 - 0.1:
                blocks.append((q.GetY() / MM - 0.1 - W / 2, q.GetBottom() / MM + 0.1 + W / 2))
blocks.append((y_top - 1, y_top + 0.5)); blocks.append((y_bot - 0.5, y_bot + 1))
blocks.sort()
free, y = [], y_top
for a, c in blocks:
    if a > y: free.append((y, a))
    y = max(y, c)
dashes = [(a, c) for a, c in free if c - a >= 0.2]
for a, c in dashes:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.F_SilkS); s.SetWidth(I(W))
    s.SetStart(V(X_ALU, a)); s.SetEnd(V(X_ALU, c)); b.Add(s)
print('tirets bout alu', [(round(a, 2), round(c, 2)) for a, c in dashes])

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for it in extra:
    f.Delete(it)
pcbnew.SaveBoard(PCB, b)
print('ok')
