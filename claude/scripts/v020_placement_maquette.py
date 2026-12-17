# Maquette de placement v0.2.0 (copie de travail, pas de routage).
# Usage : <python KiCad> placement_v020.py <copie>/hardware/stix/stix.kicad_pcb
import sys, math, pcbnew

PCB = sys.argv[1]
b = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))

Y0, Y1 = 100.0, 115.6
X0, X_END_OLD, EXT = 100.0, 254.6, 3.0
X_END = X_END_OLD + EXT              # carte rallongée de 3 mm
# encoches en quinconce (axe des colonnettes) : bas 129,8 (sous l'USB-C), haut 161,5, bas 199,6, haut 239,5 (juste après le XT30)
NOTCH_TOP = [161.5, 239.5]
NOTCH_BOT = [129.8, 199.6]
NOTCH_X = NOTCH_TOP + NOTCH_BOT
R_N, C_IN = 2.0, 1.3                 # rayon de l'encoche, axe à 1,3 mm du bord
CH = 0.5                             # chanfrein à 45° à l'entrée des encoches
KEEP = 0.5                           # cuivre retiré autour

def fp(ref):
    f = b.FindFootprintByReference(ref)
    assert f, ref
    return f

# ---------------------------------------------------------------- 1. trous centraux
for ref in ('H1', 'H2', 'H3'):
    b.Delete(fp(ref))

# ---------------------------------------------------------------- 2. contour avec encoches
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        b.Delete(d)

def seg(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); b.Add(s)

def arc(x0, y0, xm, ym, x1, y1):
    a = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
    a.SetLayer(pcbnew.Edge_Cuts); a.SetWidth(MM(0.05))
    a.SetArcGeometry(V(x0, y0), V(xm, ym), V(x1, y1)); b.Add(a)

def edge_with_notches(y, inward, xa, xb, notches):
    """Bord horizontal de xa à xb (xa < xb), encoches en U vers l'intérieur."""
    cy = y + inward * C_IN
    x = xa
    for c in sorted(notches):
        seg(x, y, c - R_N - CH, y)                                  # chanfrein à l'entrée de l'encoche
        seg(c - R_N - CH, y, c - R_N, y + inward * CH)
        seg(c - R_N, y + inward * CH, c - R_N, cy)
        arc(c - R_N, cy, c, cy + inward * R_N, c + R_N, cy)
        seg(c + R_N, cy, c + R_N, y + inward * CH)
        seg(c + R_N, y + inward * CH, c + R_N + CH, y)
        x = c + R_N + CH
    seg(x, y, xb, y)

edge_with_notches(Y0, +1, X0, X_END - 1.0, NOTCH_TOP)
edge_with_notches(Y1, -1, X0, X_END - 1.0, NOTCH_BOT)
seg(X0, Y0, X0, Y1)
seg(X_END - 1.0, Y0, X_END, Y0 + 1.0)
seg(X_END, Y0 + 1.0, X_END, Y1 - 1.0)
seg(X_END, Y1 - 1.0, X_END - 1.0, Y1)

# zones de cuivre plein : suivre la nouvelle longueur
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    o = z.Outline()
    for i in range(o.TotalVertices()):
        p = o.CVertex(i)
        if pcbnew.ToMM(p.x) > 253.0:
            o.SetVertex(i, pcbnew.VECTOR2I(p.x + MM(EXT), p.y))

# zones interdites au cuivre autour des encoches
def keepout(x0, y0, x1, y1, name):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(True)
    z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(MM(x), MM(y))
    b.Add(z)

d = C_IN + R_N + KEEP
for c in NOTCH_TOP:
    keepout(c - R_N - KEEP, Y0, c + R_N + KEEP, Y0 + d, f'Encoche {c:.0f} haut')
for c in NOTCH_BOT:
    keepout(c - R_N - KEEP, Y1 - d, c + R_N + KEEP, Y1, f'Encoche {c:.0f} bas')

# ---------------------------------------------------------------- 3. déplacements
def place(ref, x, y, rot=None):
    f = fp(ref)
    if rot is not None:
        f.SetOrientationDegrees(rot)
    f.SetPosition(V(x, y))

def shift(ref, dx, dy):
    f = fp(ref); p = f.GetPosition()
    f.SetPosition(pcbnew.VECTOR2I(p.x + MM(dx), p.y + MM(dy)))

# encoche du bas sous l'USB-C (x = 129,8)
shift('D502', -1.2, 0)
place('R505', 126.0, pcbnew.ToMM(fp('R505').GetPosition().y))
# pastilles du bus 48 V après l'encoche de x = 239,5
shift('J402', 6.4, 0)
# encoche du haut à x = 161,5 : sorties du buck 5 V descendues
shift('C304', 0, 2.9)
shift('C305', 0, 2.9)

# ---------------------------------------------------------------- 4. nouveaux composants (maquette)
LIBS = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
def new_fp(lib, name, ref, value, x, y, rot, nets):
    f = pcbnew.FootprintLoad(LIBS + lib + '.pretty', name)
    assert f, name
    f.SetParent(b)
    f.SetReference(ref); f.SetValue(value)
    b.Add(f)
    f.SetOrientationDegrees(rot); f.SetPosition(V(x, y))
    for p in f.Pads():
        if nets.get(p.GetNumber()):
            p.SetNet(b.FindNet(nets[p.GetNumber()]))
    return f

R0603, C0603 = ('Resistor_SMD', 'R_0603_1608Metric'), ('Capacitor_SMD', 'C_0603_1608Metric')
# soft-start : C grille-drain + R série, dans la place libérée par H2
new_fp(*C0603, 'C403', '22nF 100V', 200.9, 107.8, 90, {'1': '+48V'})
new_fp(*R0603, 'R403', '1k', 198.9, 107.8, 90, {'2': 'Net-(D402-A)'})
# thermistance au pied de D101 / L101, diviseur et filtre dans la place libérée par H1
new_fp(*R0603, 'TH501', 'NTC 10k', 181.25, 113.4, 90, {'2': 'GND'})
new_fp(*R0603, 'R510', '10k', 136.8, 105.6, 0, {'1': '+3V3'})
new_fp(*C0603, 'C508', '100nF', 140.0, 106.6, 0, {'2': 'GND'})

# pastilles d'alimentation des rubans, côté XT30 : 3 colonnes de 2 (+12 V en bas, GND en haut)
for ref in ('J601', 'J602'):
    b.Delete(fp(ref))
W2 = ('Connector_Wire', 'SolderWire-0.75sqmm_1x02_P4.8mm_D1.25mm_OD2.3mm')
for ref, val, x in (('J602', 'Ruban AR 12V', 247.9), ('J603', 'Ruban capot 12V', 251.7), ('J601', 'Ruban AV 12V', 255.5)):
    new_fp(*W2, ref, val, x, 110.2, 90, {'1': '+12V', '2': 'GND'})

# pastilles DATA côté ESP32 (partie hors de l'alu) : arrière dessus, avant dessous
def data_pad(ref, net, x, y, layer_front):
    f = pcbnew.FOOTPRINT(b)
    f.SetReference(ref); f.SetValue(net)
    f.SetPosition(V(x, y))
    b.Add(f)
    p = pcbnew.PAD(f)
    p.SetNumber('1'); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT); p.SetRoundRectRadiusRatio(0.25)
    p.SetSize(V(1.6, 3.0))
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Mask)
    p.SetLayerSet(ls)
    p.SetPosition(V(x, y))
    f.Add(p)
    p.SetNet(b.FindNet(net))
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
    if not layer_front:
        f.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    return f

data_pad('J604', 'DATA_ARRIERE', 112.5, 108.0, True)
data_pad('J605', 'DATA_AVANT', 112.5, 108.0, False)

# ---------------------------------------------------------------- 5. remplissage et sauvegarde
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('OK', [round(c, 2) for c in NOTCH_X], 'fin de carte', X_END)
