# stix v0.2.0, retouches du 2026-12-17 (demande utilisateur) :
#  1. logo stix (copie du grand logo du dos, remis à l'endroit et réduit) sur le dessus, sous les pastilles de puissance ;
#  2. version « v0.2.0 » verticale (90°, sens antihoraire) entre le XT30 et les pastilles du bus ;
#  3. suppression du texte « stix » simple du dessus ;
#  4. zones interdites des encoches arrondies (encoche + 0,5 mm) au lieu de rectangles : les plans suivent l'arrondi.
# Usage : <python KiCad> v020_silk2.py <carte>   (KiCad fermé, carte chargée depuis un dossier avec le .kicad_pro du projet)
import math, sys, pcbnew
B = sys.argv[1]
b = pcbnew.LoadBoard(B)
M, T = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(M(x), M(y))

# 1. logo : grand logo du dos (28 x 5,6 mm), miroir en x pour le lire du dessus, échelle S
src = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_SHAPE) and d.GetLayer() == pcbnew.B_SilkS
       and d.GetShape() == pcbnew.SHAPE_T_POLY and T(d.GetBoundingBox().GetWidth()) > 20]
assert len(src) == 1, src
src = src[0]
S, X0, Y0 = 0.48, 242.6, 112.35          # coin haut gauche du logo sur le dessus
sb = src.GetBoundingBox(); sx1, sy0 = sb.GetRight(), sb.GetTop()
ps = src.GetPolyShape(); new = pcbnew.SHAPE_POLY_SET()
for i in range(ps.OutlineCount()):
    ch = ps.Outline(i); new.NewOutline()
    for k in range(ch.PointCount()):
        p = ch.CPoint(k)
        new.Append(M(X0) + int((sx1 - p.x) * S), M(Y0) + int((p.y - sy0) * S))
    assert ps.HoleCount(i) == 0
logo = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_POLY)
logo.SetLayer(pcbnew.F_SilkS); logo.SetPolyShape(new); logo.SetFilled(True); logo.SetWidth(0)
b.Add(logo)
r = logo.GetBoundingBox(); print('logo', [round(T(v), 2) for v in (r.GetX(), r.GetY(), r.GetRight(), r.GetBottom())])

# 2. version verticale, même style que « 48V », 1,0 mm
tmpl = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() == '48V'][0]
t = tmpl.Duplicate(); t.SetText('v0.2.0')
t.SetTextSize(pcbnew.VECTOR2I(M(1.0), M(1.0))); t.SetTextThickness(M(0.15))
t.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T)); t.SetPosition(V(238.3, 109.6))
t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
b.Add(t)
r = t.GetBoundingBox(); print('version', [round(T(v), 2) for v in (r.GetX(), r.GetY(), r.GetRight(), r.GetBottom())])

# 4. zones interdites arrondies : demi-cercle R = 2 + 0,5 autour du centre de l'encoche, côtés droits jusqu'au bord (+0,1)
for z in b.Zones():
    n = z.GetZoneName()
    if not (z.GetIsRuleArea() and n.startswith('Encoche')): continue
    x = float(n.split()[1]); top = n.endswith('haut')
    cy, edge, R = (101.3, 99.9, 2.5) if top else (114.3, 115.7, 2.5)
    sgn = 1 if top else -1                     # le demi-cercle est du côté intérieur de la carte
    pts = [(x - R, edge)]
    for k in range(33):                        # de x-R à x+R en passant par le fond de l'encoche
        a = math.pi * k / 32
        pts.append((x - R * math.cos(a), cy + sgn * R * math.sin(a)))
    pts.append((x + R, edge))
    o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
    for px, py in pts: o.Append(M(px), M(py))
    print('zone interdite arrondie', n)

# 3. suppression (à la fin) du texte « stix » simple du dessus
dels = [d for d in b.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.F_SilkS and d.GetText() == 'stix']
assert len(dels) == 1
for d in dels: print('supprimé', repr(d.GetText()), round(T(d.GetPosition().x), 2)); b.Delete(d)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B, b)
