# Retourne le logo du dos (polygone plein sur B.SilkS) autour de son axe horizontal,
# pour qu'il se lise dans le même sens que les textes du dos (miroir + 180°).
# Usage : <python KiCad> logo_flip.py <carte.kicad_pcb>   (charge et réécrit la carte donnée, KiCad fermé)
import pcbnew, sys
PCB = sys.argv[1]
UUID = '134e8f3f-926e-48ac-a038-d1b6dfcb6b8a'
b = pcbnew.LoadBoard(PCB)
logo = [d for d in b.GetDrawings() if d.m_Uuid.AsString() == UUID]
assert len(logo) == 1 and logo[0].GetLayer() == pcbnew.B_SilkS, 'logo introuvable'
logo = logo[0]
ps = logo.GetPolyShape()
bb = ps.BBox()
cy2 = bb.GetTop() + bb.GetBottom()          # 2 × centre en Y
print('avant', bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())

def flipped(chain):
    pts = [chain.CPoint(i) for i in range(chain.PointCount())]
    return [(p.x, cy2 - p.y) for p in reversed(pts)]   # ordre inversé pour garder le sens de parcours

new = pcbnew.SHAPE_POLY_SET()
for o in range(ps.OutlineCount()):
    new.NewOutline()
    for x, y in flipped(ps.Outline(o)): new.Append(x, y)
    for h in range(ps.HoleCount(o)):
        new.NewHole(o)
        for x, y in flipped(ps.Hole(o, h)): new.Append(x, y, o, h)
logo.SetPolyShape(new)
nb = logo.GetPolyShape().BBox()
print('apres', nb.GetLeft(), nb.GetTop(), nb.GetRight(), nb.GetBottom())
assert (nb.GetLeft(), nb.GetTop(), nb.GetRight(), nb.GetBottom()) == (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved', PCB)
