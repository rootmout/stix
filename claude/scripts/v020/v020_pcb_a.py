# stix v0.2.0, étape A : contour à encoches, placement, nouveaux composants liés au schéma.
# Usage : <python KiCad> v020_pcb_a.py <copie>/hardware/stix/stix.kicad_pcb
# Pas de routage ici (étape B).
import sys, pcbnew

PCB = sys.argv[1]
b = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
T = pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))

Y0, Y1 = 100.0, 115.6
X0, X_END_OLD, EXT = 100.0, 254.6, 3.0
X_END = X_END_OLD + EXT
NOTCH_TOP = [161.5, 239.5]
NOTCH_BOT = [129.8, 199.6]
R_N, C_IN, CH, KEEP = 2.0, 1.3, 0.5, 0.5

def fp(ref):
    f = b.FindFootprintByReference(ref)
    assert f, ref
    return f

to_delete = []

# ------------------------------------------------------------ 1. trous centraux
for ref in ('H1', 'H2', 'H3'):
    to_delete.append(fp(ref))

# ------------------------------------------------------------ 2. contour avec encoches
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        to_delete.append(d)

def seg(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); b.Add(s)

def arc(x0, y0, xm, ym, x1, y1):
    a = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
    a.SetLayer(pcbnew.Edge_Cuts); a.SetWidth(MM(0.05))
    a.SetArcGeometry(V(x0, y0), V(xm, ym), V(x1, y1)); b.Add(a)

def edge_with_notches(y, inward, xa, xb, notches):
    cy = y + inward * C_IN
    x = xa
    for c in sorted(notches):
        seg(x, y, c - R_N - CH, y)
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

# zones pleine longueur (GND) : suivre la nouvelle longueur
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    o = z.Outline()
    for i in range(o.TotalVertices()):
        p = o.CVertex(i)
        if T(p.x) > 253.0:
            o.SetVertex(i, pcbnew.VECTOR2I(p.x + MM(EXT), p.y))

def zone_by_name(name):
    for z in b.Zones():
        if z.GetZoneName() == name:
            return z
    raise KeyError(name)

def set_outline(z, pts):
    o = z.Outline()
    o.RemoveAllContours()
    o.NewOutline()
    for x, y in pts:
        o.Append(MM(x), MM(y))

# bande +12 V du dessous : prolongée jusqu'aux pastilles des rubans (x 247,9 à 255,5, +12 V à y = 110,2),
# avec un contournement de l'encoche du bas de x = 199,6 (zone interdite y > 111,8 entre x 197,1 et 202,1)
set_outline(zone_by_name('12V_tronc_bas'), [
    (153.5, 113.25), (196.2, 113.25), (196.2, 109.6), (203.0, 109.6), (203.0, 113.25),
    (246.0, 113.25), (246.0, 108.7), (257.6, 108.7), (257.6, 115.1),
    (196.2, 115.1), (153.5, 115.1)])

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
    keepout(c - R_N - KEEP, Y0, c + R_N + KEEP, Y0 + d, f'Encoche {c:.1f} haut')
for c in NOTCH_BOT:
    keepout(c - R_N - KEEP, Y1 - d, c + R_N + KEEP, Y1, f'Encoche {c:.1f} bas')

# ------------------------------------------------------------ 3. déplacements
def place(ref, x, y, rot=None):
    f = fp(ref)
    if rot is not None:
        f.SetOrientationDegrees(rot)
    f.SetPosition(V(x, y))

def shift(ref, dx, dy):
    f = fp(ref); p = f.GetPosition()
    f.SetPosition(pcbnew.VECTOR2I(p.x + MM(dx), p.y + MM(dy)))

shift('D502', -1.2, 0)
place('R505', 126.0, T(fp('R505').GetPosition().y))
shift('J402', 6.4, 0)
shift('C304', 0, 2.9)
shift('C305', 0, 2.9)

# ------------------------------------------------------------ 4. valeurs modifiées
d401 = fp('D401')
d401.SetValue('SMBJ54A')
d401.SetField('LCSC', 'C151266')
d401.SetField('MPN', 'Littelfuse SMBJ54A')
for fld in d401.GetFields():
    if fld.GetName() not in ('Reference', 'Value'):
        fld.SetVisible(False)

# ------------------------------------------------------------ 5. nouveaux nets
def net(name):
    n = b.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(b, name)
        b.Add(n)
        n = b.FindNet(name)
    return n

# GPIO1 (broche 13, côté droit du module, face aux résistances) : était « unconnected-… », devient /ESP32/NTC
fp('U501').FindPadByNumber('13').SetNet(net('/ESP32/NTC'))

# ------------------------------------------------------------ 6. nouveaux composants, liés au schéma
LIBS = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
SHEETS = {
    'in': ('7b2344a9-3a5a-4037-872f-cd71d5864689', '/Entree 48V/', '01_entree_48v.kicad_sch'),
    'esp': ('477a039f-164d-4041-98a1-49cba7cf9515', '/ESP32/', '05_esp32.kicad_sch'),
    'out': ('966f61f2-dc3c-4917-b96f-fbbbf7eff140', '/Sorties rubans/', '06_sorties_rubans.kicad_sch'),
}

def new_fp(lib, name, ref, value, x, y, rot, nets, sheet, sym_uuid, fields=None, back=False, desc=''):
    f = pcbnew.FootprintLoad(LIBS + lib + '.pretty', name)
    assert f, name
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetParent(b)
    f.SetReference(ref); f.SetValue(value)
    su, sname, sfile = SHEETS[sheet]
    f.SetPath(pcbnew.KIID_PATH(f'/{su}/{sym_uuid}'))
    f.SetSheetname(sname); f.SetSheetfile(sfile)
    for k, v in (fields or {}).items():
        f.SetField(k, v)
    if desc:
        f.SetField('Description', desc)
    for fld in f.GetFields():
        if fld.GetName() not in ('Reference', 'Value'):
            fld.SetVisible(False)
    f.Value().SetVisible(False)
    f.SetExcludedFromBOM(False)   # comme le symbole
    b.Add(f)
    f.SetOrientationDegrees(rot); f.SetPosition(V(x, y))
    if back:
        f.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for p in f.Pads():
        n = nets.get(p.GetNumber())
        if n:
            p.SetNet(net(n))
    return f

R0603, C0603 = ('Resistor_SMD', 'R_0603_1608Metric'), ('Capacitor_SMD', 'C_0603_1608Metric')

# soft-start : C grille-drain + R série, dans la place libérée par H2
new_fp(*C0603, 'C403', '10nF 100V X7R', 200.9, 107.8, 90, {'1': '+48V', '2': 'Net-(C403-Pad2)'},
       'in', '6b26794c-ea80-448e-b3d5-0c5f30cd8efa', {'LCSC': 'C107059'}, desc='Unpolarized capacitor')
new_fp(*R0603, 'R403', '1k', 198.9, 107.8, 90, {'1': 'Net-(D402-A)', '2': 'Net-(C403-Pad2)'},
       'in', '768df3ec-6817-4721-9d08-039165edc931', {'LCSC': 'C21190'}, desc='Resistor')
# thermistance au pied de D101 / L101 ; diviseur et filtre près de l'ESP32 (place de H1)
new_fp(*R0603, 'TH501', 'NTC 10k B3380', 181.25, 113.4, 90, {'1': '/ESP32/NTC', '2': 'GND'},
       'esp', '61062ccb-189c-450a-bb51-5ee2c3180069', {'LCSC': 'C406719', 'MPN': 'TDK NTCG163JF103FT1S'},
       desc='Temperature dependent resistor, negative temperature coefficient')
new_fp(*R0603, 'R510', '10k 1%', 136.8, 105.6, 0, {'1': '+3V3', '2': '/ESP32/NTC'},
       'esp', '67fee88f-f8fd-45be-9213-34d87ab897de', {'LCSC': 'C25804'}, desc='Resistor')
new_fp(*C0603, 'C508', '100nF', 140.0, 106.6, 0, {'1': '/ESP32/NTC', '2': 'GND'},
       'esp', 'c282ac8f-a586-4253-87b1-dffc5ccc58e1', {'LCSC': 'C14663'}, desc='Unpolarized capacitor')

# pastilles d'alimentation des rubans, côté XT30 : 3 colonnes (+12 V en bas, GND en haut)
OLD = {r: fp(r).GetPath().AsString().split('/')[-1] for r in ('J601', 'J602')}
for r in ('J601', 'J602'):
    to_delete.append(fp(r))
W2 = ('Connector_Wire', 'SolderWire-0.75sqmm_1x02_P4.8mm_D1.25mm_OD2.3mm')
CONN2 = 'Generic connector, single row, 01x02, script generated (kicad-library-utils/schlib/autogen/connector/)'
new_fp(*W2, 'J602', 'Ruban AR 12V', 247.9, 110.2, 90, {'1': '+12V', '2': 'GND'}, 'out', OLD['J602'],
       desc='Ruban arrière (alu) : +12V, GND (DATA : fil direct depuis le ruban du capot)')
new_fp(*W2, 'J603', 'Ruban capot 12V', 251.7, 110.2, 90, {'1': '+12V', '2': 'GND'}, 'out',
       'fd7e9d38-e6f9-46ea-82ee-eb43ef92b49e', desc=CONN2)
new_fp(*W2, 'J601', 'Ruban AV 12V', 255.5, 110.2, 90, {'1': '+12V', '2': 'GND'}, 'out', OLD['J601'],
       desc='Ruban avant : +12V, GND (la DATA part de J605, côté ESP32)')

# pastilles DATA côté ESP32 (hors de l'alu) : arrière dessus, avant dessous
# J604 : côté composants (face au capot ABS, pas à l'alu), juste au-dessus de R502 : à x < 116 la pastille
#        bouchait le seul couloir de sortie des broches 12-24 du MINI-1
# J605 : dessous (face à la cloison alu, donc x < 116), sous le bord du MINI-1
CONN1 = 'Generic connector, single row, 01x01, script generated (kicad-library-utils/schlib/autogen/connector/)'
for ref, val, n, uuid, back, tp, x, y in (
        ('J604', 'DATA AR', 'DATA_ARRIERE', '05d6e7eb-6983-4093-a3d8-3c49f76090ab', False, 'TestPoint_Pad_2.0x2.0mm', 140.0, 109.8),
        ('J605', 'DATA AV', 'DATA_AVANT', 'c271fc9e-6df3-404f-acbf-76cbb0cf8221', True, 'TestPoint_Pad_2.0x2.0mm', 106.5, 108.5)):
    f = new_fp('TestPoint', tp, ref, val, x, y, 0, {'1': n}, 'out', uuid, back=back, desc=CONN1)
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)

# ------------------------------------------------------------ 7. suppressions, remplissage, sauvegarde
for item in to_delete:
    b.Delete(item)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('A OK, fin de carte', X_END)
