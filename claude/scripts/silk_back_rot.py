# Sérigraphie du dos : textes et logo tournés de 180° (lisibles en vue de dessous, carte retournée de gauche à droite),
# URL placée sous le logo, version recentrée verticalement à sa place.
# Usage : <python KiCad> silk_back_rot.py <carte.kicad_pcb>   (charge et réécrit la carte donnée, KiCad fermé)
import pcbnew, sys
PCB = sys.argv[1]
exec(open('/Users/rootmout/Projects/stix/claude/scripts/silk_v2.py').read().split('# buttons')[0]
     .replace("SRC=sys.argv[1]; OUT=sys.argv[2]", "SRC=PCB"))
LOGO = '134e8f3f-926e-48ac-a038-d1b6dfcb6b8a'
rot = pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T)
# ---- logo : rotation de 180° autour de son centre (même emprise)
logo = [d for d in b.GetDrawings() if d.m_Uuid.AsString() == LOGO][0]
bb0 = bbox(logo)
logo.Rotate(logo.GetBoundingBox().GetCenter(), rot)
assert all(abs(u - v) < 1e-3 for u, v in zip(bbox(logo), bb0)), (bbox(logo), bb0)
# ---- textes : angle 180 -> 0
texts = {d.GetText(): d for d in b.GetDrawings() if d.Type() == pcbnew.PCB_TEXT_T and d.GetLayer() == pcbnew.B_SilkS}
url, ver = texts['github.com/rootmout/stix'], texts['v0.1.0  2026-12-08']
tp = FPS['THERMAL PAD'].Reference()
for t in (url, ver, tp):
    t.SetTextAngle(pcbnew.EDA_ANGLE((t.GetTextAngleDegrees() + 180) % 360, pcbnew.DEGREES_T))
    print(t.GetText(), 'angle', t.GetTextAngleDegrees(), 'miroir', t.IsMirrored())
# ---- version : seule à sa place, recentrée sur l'axe de la carte
ver.SetPosition(pcbnew.VECTOR2I(ver.GetPosition().x, I(107.8)))
# ---- URL sous le logo, centrée sur lui
OB, bodiesB = obstacles('B')
OB = [o for o in OB if tuple(o[0]) != bbox(url)]
VIAS = set(bbox(t) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
OB = [o for o in OB if tuple(o[0]) not in VIAS]          # vias bouchés : la sérigraphie peut passer dessus
lx = (bb0[0] + bb0[2]) / 2
cands = sorted([(abs(x10 / 10 - lx) + abs(y100 / 100 - 111.8) * 2, x10 / 10, y100 / 100, 0)
                for x10 in range(int(lx * 10) - 40, int(lx * 10) + 41) for y100 in range(11160, 11400, 5)])
print('url at', place(url, [c[1:] for c in cands], OB, bodiesB), 'bbox', bbox(url), 'logo', bbox(logo))
print('ver bbox', bbox(ver), 'collision', collides(ver, [o for o in OB if tuple(o[0]) != bbox(ver)], bodiesB))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved', PCB)
