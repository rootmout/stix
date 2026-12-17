# stix v0.2.0, retouches du 2026-12-17 (2e série, demande utilisateur) :
#  1. bout XT30 : en-têtes « 48V » (bus) et « 12V LED » (les 3 paires, ordre sans importance) avec une accolade
#     sous chacun, à la place de BUS / REAR / COVER / FRONT ;
#  2. J605 (DATA avant, dessous) contre le bord y = 115,6, sur la piste qui longe déjà ce bord ; libellé au-dessus ;
#  3. cadre « THERMAL PAD » (empreinte led-bar-v2:Marquage_Pad_Thermique_33x14) : le coin qui tombait dans
#     l'encoche x = 161,5 la contourne à 0,6 mm. Bibliothèque et carte modifiées de la même façon.
# Usage : <python KiCad> v020_silk3.py <carte> <dossier led-bar-v2.pretty>   (KiCad fermé)
import math, sys, pcbnew
B, LIB = sys.argv[1], sys.argv[2]
M, T = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(M(x), M(y))
b = pcbnew.LoadBoard(B)
dels = []

# ---------- 1. en-têtes du bout XT30
txt = {d.GetText(): d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.F_SilkS
       and T(d.GetPosition().x) > 240 and d.GetText() in ('BUS', 'REAR', 'COVER', 'FRONT')}
assert len(txt) == 4, txt
tmpl = txt['BUS']
dels += list(txt.values())
def text(s, x, y):
    t = tmpl.Duplicate(); t.SetText(s); t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(M(0.9), M(1.0))); t.SetTextThickness(M(0.18))
    b.Add(t); r = t.GetBoundingBox(); print(s, [round(T(v), 2) for v in (r.GetX(), r.GetY(), r.GetRight(), r.GetBottom())])
def line(x0, y0, x1, y1, w=0.15):
    l = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); l.SetLayer(pcbnew.F_SilkS); l.SetWidth(M(w))
    l.SetStart(V(x0, y0)); l.SetEnd(V(x1, y1)); b.Add(l)
def bracket(x0, x1, y=103.0, h=0.4):
    line(x0, y + h, x0, y); line(x0, y, x1, y); line(x1, y, x1, y + h)
text('48V', 243.9, 101.9);      bracket(242.55, 245.2)
text('12V LED', 251.2, 101.9);  bracket(245.55, 256.85)

# ---------- 2. J605 contre le bord
f = b.FindFootprintByReference('J605')
f.SetPosition(V(107.0, 114.0))
for t in b.GetTracks():
    if t.GetNetname() == 'DATA_AVANT' and t.GetLayer() == pcbnew.B_Cu and t.GetClass() == 'PCB_TRACK':
        ends = {(round(T(p.x), 2), round(T(p.y), 2)) for p in (t.GetStart(), t.GetEnd())}
        if (106.5, 113.91) in ends: dels.append(t)        # ancienne descente vers (106,5 ; 108,5)
lab = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() == 'DATA FRONT'][0]
lab.SetPosition(V(107.0, 108.75))
r = lab.GetBoundingBox(); print('DATA FRONT', [round(T(v), 2) for v in (r.GetX(), r.GetY(), r.GetRight(), r.GetBottom())])

# ---------- 3. cadre THERMAL PAD
# Contour en coordonnées carte (empreinte au dos, retournée haut/bas : lib = (x - 179,6 ; 107,8 - y)).
CX, CY, R = 161.5, 101.3, 2.6           # encoche : centre de l'arc, rayon 2 + 0,6
X0, X1, Y0, Y1 = 162.85, 196.35, 100.6, 115.0
ya = CY + math.sqrt(R * R - (X0 - CX) ** 2)            # côté gauche du cadre rencontre l'arc décalé
xc = 264.0 + 0.6 * math.sqrt(2) - Y0                     # chanfrein de l'encoche (x + y = 264) décalé de 0,6
yc = 264.0 + 0.6 * math.sqrt(2) - (CX + R)
a0, a1 = math.atan2(ya - CY, X0 - CX), 0.0
am = (a0 + a1) / 2
segs = [((xc, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, ya)),
        ((CX + R, CY), (CX + R, yc)), ((CX + R, yc), (xc, Y0))]
arc = ((X0, ya), (CX + R * math.cos(am), CY + R * math.sin(am)), (CX + R, CY))

def reshape(fp, conv, layer):
    rect = [g for g in fp.GraphicalItems() if isinstance(g, pcbnew.PCB_SHAPE) and g.GetShape() == pcbnew.SHAPE_T_RECT]
    assert len(rect) == 1
    w = rect[0].GetWidth()
    for a, c in segs:
        s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(w)
        s.SetStart(conv(*a)); s.SetEnd(conv(*c)); fp.Add(s)
    s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_ARC); s.SetLayer(layer); s.SetWidth(w)
    s.SetArcGeometry(conv(*arc[0]), conv(*arc[1]), conv(*arc[2])); fp.Add(s)
    return rect[0]

FPN = 'Marquage_Pad_Thermique_33x14'
lib_fp = pcbnew.FootprintLoad(LIB, FPN)
old = reshape(lib_fp, lambda x, y: V(x - 179.6, 107.8 - y), pcbnew.F_SilkS)
lib_fp.Delete(old)
pcbnew.FootprintSave(LIB, lib_fp); print('bibliothèque', FPN, 'enregistrée')

tp = [x for x in b.GetFootprints() if x.GetFPID().GetLibItemName().wx_str() == FPN][0]
assert (round(T(tp.GetPosition().x), 2), round(T(tp.GetPosition().y), 2)) == (179.6, 107.8) and tp.IsFlipped()
oldb = reshape(tp, V, pcbnew.B_SilkS)
tp.Delete(oldb)

for d in dels: b.Delete(d)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B, b)
