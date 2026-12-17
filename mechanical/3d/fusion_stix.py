"""Barre stix v0.2.0 dans Fusion 360 (carte unique ; v0.1.0 le 2026-12-08, v0.2.0 le 2026-12-17).

Utilisation depuis le MCP Fusion (une étape par appel) :
    G = {}; exec(open('/Users/rootmout/Projects/stix/mechanical/3d/fusion_stix.py', encoding='utf-8').read(), G)
    G['step_document']()     # nouveau document, unités mm
    G['step_bar']()          # profilé, dôme, rubans
    G['step_end']('A', 'stix-B1-v020')   # bout A : embout, capot, carte complète
    G['step_end']('B', 'stix-B2-v020')   # bout B : idem tourné de 180°, carte puissance seule
    G['step_alu_holes']()    # trous des vis avant dans la cloison alu, aux deux bouts
Maquette « variante B » (capot 1 px · M4 · 2 px · M4 · XT30, carte rallongée de 26 mm, C401 et XT30
reculés de 46 mm ; cartes « stix-B1-maqB » / « stix-B2-maqB ») : appeler G['apply_variant_b']() juste
après le exec, avant chaque étape (chaque appel MCP refait le exec).

Les cartes sont des documents Fusion « stix-B1-v020 » / « stix-B2-v020 » (v0.1 : « stix-B1 » / « stix-B2 »)
du projet « Default Project »,
insérés comme composants référencés. NE PAS importer le STEP depuis un script MCP
(importManager.importToTarget) : ça a figé Fusion deux fois. Pour mettre une carte à jour :
envoyer le STEP avec upload_board() (asynchrone), puis mettre à jour la référence dans Fusion.

STEP des cartes (repère KiCad décalé de 100,100 mm) :
    kicad-cli pcb export step -f --no-dnp --user-origin 100x100mm --include-silkscreen \
      --include-soldermask [--component-filter "<refs B2>"] -o stix-B1.step hardware/stix/stix.kicad_pcb

Repère : Z le long de la barre (bout A en Z = 0), Y vers l'avant (dôme en haut, y = 0 au dos de l'ancien
diffuseur arrière, qui n'est pas monté : le dos de la barre est ouvert entre les capots), X en travers (0..20). Coupe du profilé reprise de
mechanical/plans/carte_unique_1to1.py (fonction profile). Unités internes Fusion : cm.
"""
import math
import adsk.core, adsk.fusion

S = 0.1                     # mm -> cm
SEG = 1000 / 28             # un pixel WS2814 (3 LED) = 35,714 mm
L_ALU = 41 * SEG - 34.8     # 1429,5 mm
L_EXT = 24.0                # alu coupé à chaque bout, remplacé par un embout ABS de même coupe
L_BAR = L_ALU + 2 * L_EXT   # 1477,5 mm
N_AV, N_AR = 41, 31         # segments des rubans (arrière : dans l'alu, entre les deux capots)
X_ALU_KICAD = 116.0         # abscisse KiCad de l'entrée dans l'alu (antenne à >= 15 mm)
Z_PCB0 = L_EXT - (X_ALU_KICAD - 100.0)   # Z du bord x = 100 de la carte (8 mm)
L_PCB = 157.6               # v0.2.0 (v0.1 : 154,6)
Z_CAPOT = 181.0             # fin du capot arrière ABS : la carte finit à 165,6, le capot continue (mince) pour un pixel entier
E = 1.2                     # épaisseur des parois ABS

ALU = [(0, 6.0, 1.1, 8.1), (0, 8.1, 2.5, 8.6), (0, 8.6, 0.75, 10.7), (0.75, 9.7, 1.06, 10.6),
       (1.1, 1.87, 2.0, 5.0), (0.85, 3.5, 1.1, 4.2), (2.0, 1.87, 3.79, 2.64)]   # dernier = patte arrière
CX, CY, R_EXT, R_INT, Y_DOME = 10.0, 8.68, 10.34, 9.54, 11.3


def mirror(r):
    x0, y0, x1, y1 = r
    return (20 - x1, y0, 20 - x0, y1)


# ---------------------------------------------------------------- utilitaires
def app_design():
    app = adsk.core.Application.get()
    return app, adsk.fusion.Design.cast(app.activeProduct)

def P(x, y):
    return adsk.core.Point3D.create(x * S, y * S, 0)

def R(v):
    return adsk.core.ValueInput.createByReal(v)

def new_comp(parent, name, m=None):
    occ = parent.occurrences.addNewComponent(m or adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ

def sketch(c, name):
    sk = c.sketches.add(c.xYConstructionPlane)
    sk.name = name
    sk.isComputeDeferred = True
    return sk

def poly(sk, pts):
    L = sk.sketchCurves.sketchLines
    first = prev = None
    for i in range(len(pts)):
        a = prev.endSketchPoint if prev else P(*pts[0])
        b = first.startSketchPoint if (i == len(pts) - 1 and first) else P(*pts[(i + 1) % len(pts)])
        prev = L.addByTwoPoints(a, b)
        first = first or prev

def rect(sk, r):
    x0, y0, x1, y1 = r
    poly(sk, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def alu_section(sk, hooks=True):
    for r in (ALU if hooks else ALU[:-1]):
        rect(sk, r)
        rect(sk, mirror(r))
    rect(sk, (0, 5.0, 20, 6.0))   # cloison
    for xr in (5.5, 14.5):        # nervures sous le ruban avant
        poly(sk, [(xr - 0.45, 6.0), (xr + 0.45, 6.0), (xr, 6.35)])

def end_wall(sk, yb):
    """Paroi de bout : toute la coupe sous l'intérieur du dôme."""
    xi = math.sqrt(R_INT ** 2 - (Y_DOME - CY) ** 2)
    a = sk.sketchCurves.sketchArcs.addByThreePoints(P(CX + xi, Y_DOME), P(CX, CY + R_INT), P(CX - xi, Y_DOME))
    pl, pr = sorted((a.startSketchPoint, a.endSketchPoint), key=lambda q: q.geometry.x)
    L = sk.sketchCurves.sketchLines
    prev = pl
    for x, y in ((0, Y_DOME), (0, yb), (20, yb), (20, Y_DOME)):
        prev = L.addByTwoPoints(prev, P(x, y)).endSketchPoint
    L.addByTwoPoints(prev, pr)

def extrude(c, sk, z0, length, op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
            bodies=None, name=None, profs=None):
    sk.isComputeDeferred = False
    coll = adsk.core.ObjectCollection.create()
    for p in (profs if profs is not None else [sk.profiles.item(i) for i in range(sk.profiles.count)]):
        coll.add(p)
    inp = c.features.extrudeFeatures.createInput(coll, op)
    inp.startExtent = adsk.fusion.OffsetStartDefinition.create(R(z0 * S))
    inp.setDistanceExtent(False, R(length * S))
    if bodies:
        inp.participantBodies = bodies
    f = c.features.extrudeFeatures.add(inp)
    if name:
        f.name = name
    return f

def cut_boxes(c, name, boxes, bodies):
    """boxes : (x0, y0, x1, y1, z0, z1) ; un croquis + un enlèvement par plage de Z."""
    by_z = {}
    for x0, y0, x1, y1, z0, z1 in boxes:
        by_z.setdefault((z0, z1), []).append((x0, y0, x1, y1))
    for (z0, z1), rs in by_z.items():
        sk = sketch(c, name)
        for r in rs:
            rect(sk, r)
        extrude(c, sk, z0, z1 - z0, adsk.fusion.FeatureOperations.CutFeatureOperation, bodies, name)

def look(body, name, opacity=None):
    app, design = app_design()
    a = design.appearances.itemByName(name)
    if not a:
        lib = app.materialLibraries.itemByName('Fusion Appearance Library')
        src = lib.appearances.itemByName(name)
        if not src:
            return
        a = design.appearances.addByCopy(src, name)
    body.appearance = a
    if opacity is not None:
        body.opacity = opacity

def bodies_of(feature):
    return [feature.bodies.item(i) for i in range(feature.bodies.count)]

def pattern_z(c, body, n, pitch):
    ents = adsk.core.ObjectCollection.create()
    ents.add(body)
    pf = c.features.rectangularPatternFeatures
    inp = pf.createInput(ents, c.zConstructionAxis, R(n), R(pitch * S),
                         adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
    inp.quantityTwo = R(1)   # sinon Fusion met 3 copies dans la 2e direction
    return pf.add(inp)


# ---------------------------------------------------------------- étapes
def step_document():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    _, design = app_design()
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    for n, v, c in [('L_alu', L_ALU, 'Profilé alu = 41 x 35,714 - 34,8'), ('L_ext', L_EXT, 'Embout ABS'),
                    ('L_barre', L_BAR, 'Barre complète')]:
        design.userParameters.add(n, adsk.core.ValueInput.createByString(f'{v:.2f} mm'), 'mm', c)

def step_bar():
    _, design = app_design()
    root = design.rootComponent

    # profilé alu
    c = new_comp(root, 'Profilé alu JC-2518-2').component
    sk = sketch(c, 'Coupe alu')
    alu_section(sk)
    f = extrude(c, sk, L_EXT, L_ALU, name='Profilé')
    alu = bodies_of(f)
    for b in alu:
        look(b, 'Paint - Metallic (Black)')   # alu anodisé noir
        b.name = 'Alu'
    hook, hook_m = (2.0, 1.87, 3.79, 2.64), mirror((2.0, 1.87, 3.79, 2.64))
    boxes = []
    for z0, z1 in ((L_EXT, Z_CAPOT), (L_BAR - Z_CAPOT, L_BAR - L_EXT)):
        boxes += [(*hook, z0, z1), (*hook_m, z0, z1)]
    # encoche USB-C dans la jambe gauche (J501 : x KiCad 120,95..131,65)
    zu0, zu1 = Z_PCB0 + 20.95 - 0.7, Z_PCB0 + 31.65 + 0.7
    boxes += [(0.8, 1.5, 2.05, 4.99, zu0, zu1)]
    cut_boxes(c, 'Pattes et encoche', boxes, alu)

    # dôme avant (PVC), sur toute la longueur de la barre
    c = new_comp(root, 'Diffuseur dôme').component
    sk = sketch(c, 'Coupe dôme')
    arcs = sk.sketchCurves.sketchArcs
    def x_at(r):
        return math.sqrt(r * r - (Y_DOME - CY) ** 2)
    xo, xi = x_at(R_EXT), x_at(R_INT)
    ao = arcs.addByThreePoints(P(CX - xo, Y_DOME), P(CX, CY + R_EXT), P(CX + xo, Y_DOME))
    ai = arcs.addByThreePoints(P(CX - xi, Y_DOME), P(CX, CY + R_INT), P(CX + xi, Y_DOME))
    L = sk.sketchCurves.sketchLines
    for po in (ao.startSketchPoint, ao.endSketchPoint):
        pi = min((ai.startSketchPoint, ai.endSketchPoint), key=lambda q: abs(q.geometry.x - po.geometry.x))
        L.addByTwoPoints(po, pi)
    for r in ((0.85, 8.8, 1.74, 11.4),):
        rect(sk, r)
        rect(sk, mirror(r))
    for b in bodies_of(extrude(c, sk, 0, L_BAR, name='Dôme')):
        look(b, 'Plastic - Translucent Matte (White)', 0.55)

    # rubans WS2814 : avant sur les nervures (LED vers l'avant), arrière sous la cloison (LED vers l'arrière)
    led = SEG / 3
    for name, n, y_fpc, y_led in (('Ruban avant (41 seg.)', N_AV, (6.35, 6.65), (6.65, 8.25)),
                                  (f'Ruban arrière ({N_AR} seg.)', N_AR, (4.7, 5.0), (3.1, 4.7))):
        c = new_comp(root, name).component
        z0 = (L_BAR - n * SEG) / 2
        sk = sketch(c, 'Circuit souple')
        rect(sk, (4.0, y_fpc[0], 16.0, y_fpc[1]))
        for b in bodies_of(extrude(c, sk, z0, n * SEG, name='Circuit souple')):
            look(b, 'Plastic - Matte (White)')
        sk = sketch(c, 'LED 5050')
        rect(sk, (7.5, y_led[0], 12.5, y_led[1]))
        b = bodies_of(extrude(c, sk, z0 + led / 2 - 2.5, 5.0, name='LED'))[0]
        look(b, 'LED - SMD 5050 - 20lm (White)')
        pattern_z(c, b, 3 * n, led)

def board_file(name, project='Default Project'):
    app = adsk.core.Application.get()
    proj = [app.data.dataProjects.item(i) for i in range(app.data.dataProjects.count)
            if app.data.dataProjects.item(i).name == project][0]
    f = proj.rootFolder
    return [f.dataFiles.item(i) for i in range(f.dataFiles.count) if f.dataFiles.item(i).name == name][0]

def upload_board(step_path, project='Default Project'):
    """Envoi asynchrone d'un STEP dans le projet (Fusion le convertit en document du même nom)."""
    app = adsk.core.Application.get()
    proj = [app.data.dataProjects.item(i) for i in range(app.data.dataProjects.count)
            if app.data.dataProjects.item(i).name == project][0]
    return proj.rootFolder.uploadFile(step_path)

# ---------------------------------------------------------------- bout de barre (repère du bout A)
# Colonnettes M2 F-F six pans 3,0 sur plats dans les encoches en U de la carte (axe à 1,3 mm du bord,
# plat contre la jambe alu) : (x KiCad, X). X = y KiCad - 97,8 ; Z = Z_PCB0 + x - 100.
NOTCHES = [(129.8, 16.5), (161.5, 3.5), (199.6, 16.5), (239.5, 3.5)]
COLS = [(Z_PCB0 + x - 100.0, X) for x, X in NOTCHES]
Y_CLOISON = 5.0               # dos de la cloison alu (vis avant : tête sur la face avant, y = 6,0)
HEX_AF = 3.0                  # colonnette : six pans sur plats
R_BOSS = 2.6                  # bossage du capot autour de la vis arrière
# Fond du canal du ruban arrière sur le capot (Z, Y). Les pentes (45°) tombent entre deux LED ;
# étage bas côté ESP (pas de ruban), niveau principal limité par L101, fond à ras du XT30, puis deux
# marches descendantes et un prolongement mince après la carte (au ras des jambes alu).
FOND = [(0, -1.0), (27.5, -1.0), (30.0, -3.5), (111.25, -3.5), (115.55, -7.8), (152.6, -7.8),
        (158.0, -2.4), (165.6, -2.4), (168.8, 0.8), (Z_CAPOT, 0.8)]
E_CANAL, E_FOND = 0.8, 1.0    # profondeur du canal du ruban, épaisseur sous le ruban
L_CANAL, REBORD = 12.4, 0.3   # largeur du canal (ruban 12 mm), avancée des petits rebords
E_FLANC = 1.05                # parois latérales (jambes alu à x = 1,1)
RUBANS_ABS = [(137.2 - 3 * SEG, 137.2), (143.4, 143.4 + SEG)]   # pixels entiers de part et d'autre du XT30
PAD_TH = (162.85 - 92.0, 196.35 - 92.0, 2.8, 17.2)   # pad thermique 33,5 x 14,4 (Z0, Z1, X0, X1), détouré à r 2,6 autour de l'encoche 161,5
XT30_TROU = [(4.7, 137.5), (15.3, 137.5), (15.3, 143.1), (4.7, 143.1)]   # (X, Z) boîtier 10,2 x 5,2 + 0,2 mm
USB = (34.3, 1.27, 9.1, 3.4)  # centre Z, centre Y, largeur, hauteur (embase 8,94 x 3,25)
POCHE_C401_Z = (124.7, 136.3) # poche au-dessus du bidon de C401
M4_Z = []                     # bossages des inserts M4 de fixation (variante B)
R_M4, Y_M4, M4_TROU = 5.5, -6.9, (2.8, 4.2)
CAPOT_STYLE = 'canal'         # 'canal' (canal du ruban + épaulements) ou 'chanfrein' (variante B2)
REAR_FLOOR, REAR_LEN = 0.0, None   # fond du lamage des vis arrière sous le dessus du capot, longueur imposée
CHANF = 3.8                   # style 'chanfrein' : dessus plat de 12,4 mm, chanfreins à 45°   # rayon du bossage, dessus (1,5 mm au-dessus des LED), trou (r, prof.)


def sketch_on(c, plane, name):
    sk = c.sketches.add(plane)
    sk.name = name
    sk.isComputeDeferred = True
    return sk

def M(sk, x, y, z):
    return sk.modelToSketchSpace(adsk.core.Point3D.create(x * S, y * S, z * S))

def poly_m(sk, pts):
    L = sk.sketchCurves.sketchLines
    first = prev = None
    for i in range(len(pts)):
        a = prev.endSketchPoint if prev else M(sk, *pts[0])
        b = first.startSketchPoint if (i == len(pts) - 1 and first) else M(sk, *pts[(i + 1) % len(pts)])
        prev = L.addByTwoPoints(a, b)
        first = first or prev

def circle_m(sk, x, y, z, r):
    sk.sketchCurves.sketchCircles.addByCenterRadius(M(sk, x, y, z), r * S)

def extrude_span(c, sk, a, b, axis, op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                 bodies=None, name=None):
    """Extrusion d'un croquis entre les coordonnées a et b (mm) de l'axe normal au croquis."""
    sk.isComputeDeferred = False
    n = sk.transform.getAsCoordinateSystem()[3]
    sign = 1 if {'x': n.x, 'y': n.y, 'z': n.z}[axis] > 0 else -1
    t0, t1 = sorted((sign * a, sign * b))
    coll = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        coll.add(sk.profiles.item(i))
    inp = c.features.extrudeFeatures.createInput(coll, op)
    inp.startExtent = adsk.fusion.OffsetStartDefinition.create(R(t0 * S))
    inp.setDistanceExtent(False, R((t1 - t0) * S))
    if bodies:
        inp.participantBodies = bodies
    f = c.features.extrudeFeatures.add(inp)
    if name:
        f.name = name
    return f

def join(c, target, tools):
    coll = adsk.core.ObjectCollection.create()
    for b in tools:
        coll.add(b)
    ci = c.features.combineFeatures.createInput(target, coll)
    ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
    return c.features.combineFeatures.add(ci).bodies.item(0)

CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

def f_at(pts, z):
    for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0) if z1 > z0 else y0
    return pts[0][1] if z < pts[0][0] else pts[-1][1]

def clip(pts, za, zb):
    return [(za, f_at(pts, za))] + [p for p in pts if za < p[0] < zb] + [(zb, f_at(pts, zb))]

def offset(pts, d):
    """Décalage perpendiculaire d'une polyligne (Z, Y) ; d > 0 vers +Y (côté carte)."""
    lines = []
    for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
        L = math.hypot(z1 - z0, y1 - y0)
        nz, ny = -(y1 - y0) / L, (z1 - z0) / L
        lines.append(((z0 + d * nz, y0 + d * ny), (z1 + d * nz, y1 + d * ny)))
    out = [lines[0][0]]
    for (p1, p2), (p3, p4) in zip(lines, lines[1:]):
        den = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0])
        if abs(den) < 1e-9:
            out.append(p2)
            continue
        t = ((p1[0] - p3[0]) * (p3[1] - p4[1]) - (p1[1] - p3[1]) * (p3[0] - p4[0])) / den
        out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
    out.append(lines[-1][1])
    return out

def side_cut(c, name, pts_zy, x0, x1, body, op=None):
    sk = sketch_on(c, c.yZConstructionPlane, name)
    poly_m(sk, [(0, y, z) for z, y in pts_zy])
    return extrude_span(c, sk, x0, x1, 'x', op or CUT, [body] if body else None, name)

def chamfer_outer(c, body, d):
    """Chanfrein des arêtes entre les flancs (x = 0 / 20) et les faces tournées vers l'arrière."""
    edges = adsk.core.ObjectCollection.create()
    for i in range(body.edges.count):
        e = body.edges.item(i)
        bb = e.boundingBox
        x0, x1 = bb.minPoint.x * 10, bb.maxPoint.x * 10
        if not ((abs(x0) < 0.01 and abs(x1) < 0.01) or (abs(x0 - 20) < 0.01 and abs(x1 - 20) < 0.01)):
            continue
        back = False
        for j in range(e.faces.count):
            f = e.faces.item(j)
            ok, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
            if ok and n.y < -0.3 and abs(n.x) < 0.1:
                back = True
        if back:
            edges.add(e)
    cf = c.features.chamferFeatures
    inp = cf.createInput2()
    inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, R(d * S), False)
    return cf.add(inp)

def build_capot(end, side):
    c = new_comp(end, f'Capot arrière ABS {side}').component
    YZ, XZ = c.yZConstructionPlane, c.xZConstructionPlane
    S_ = offset(FOND, -E_CANAL)                       # dessus des épaulements
    s0, s1 = S_[0][1], S_[-1][1]
    out = [(0, 4.9), (0, s0 + 1.2), (1.2, s0)] + [p for p in S_ if 1.2 < p[0] < Z_CAPOT - 1.8] + \
          [(Z_CAPOT - 1.8, s1), (Z_CAPOT, s1 + 1.8), (Z_CAPOT, 4.9)]
    body = bodies_of(side_cut(c, 'Profil capot', out, 0, 20, None,
                              adsk.fusion.FeatureOperations.NewBodyFeatureOperation))[0]
    chamfer_outer(c, body, 0.8)
    # creux intérieur
    inner = offset(clip(FOND, 1.2, Z_CAPOT - 1.2), E_FOND)
    side_cut(c, 'Creux', [(1.2, 5.0)] + inner + [(Z_CAPOT - 1.2, 5.0)], E_FLANC, 20 - E_FLANC, body)
    # canal du ruban, avec petits rebords (contre-dépouille de 0,4 mm au fond), qui suit les pentes
    fc = clip(FOND, -0.1, Z_CAPOT + 0.1)
    side_cut(c, 'Canal ruban', fc + offset(fc, -(E_CANAL + 0.3))[::-1], 10 - L_CANAL / 2, 10 + L_CANAL / 2, body)
    under = fc + offset(fc, -0.4)[::-1]
    side_cut(c, 'Rebords', under, 10 - L_CANAL / 2 - REBORD, 10 - L_CANAL / 2, body)
    side_cut(c, 'Rebords', under, 10 + L_CANAL / 2, 10 + L_CANAL / 2 + REBORD, body)
    # rainure sur chaque flanc, sous l'épaulement
    sc = clip(S_, 1.6, Z_CAPOT - 2.2)
    groove = offset(sc, 1.2) + offset(sc, 2.2)[::-1]
    side_cut(c, 'Rainure', groove, -0.1, 0.4, body)
    side_cut(c, 'Rainure', groove, 19.6, 20.1, body)
    # bossages des vis arrière : du fond jusqu'au bout de la colonnette (6 mm, 10 mm au-dessus du XT30)
    tools = []
    for z, X in COLS:
        sk = sketch_on(c, XZ, 'Bossage colonnette')
        circle_m(sk, X, 0, z, R_BOSS)
        tools += bodies_of(extrude_span(c, sk, f_at(FOND, z) + 0.2, Y_CLOISON - col_len(z), 'y',
                                        name='Bossage colonnette'))
    for z in M4_Z:   # bossages des inserts M4 : en travers du canal, le ruban s'arrête de part et d'autre
        sk = sketch_on(c, XZ, 'Bossage M4')
        circle_m(sk, 10, 0, z, R_M4)
        tools += bodies_of(extrude_span(c, sk, f_at(FOND, z) + 0.5, Y_M4, 'y', name='Bossage M4'))
    body = join(c, body, tools)
    for z in M4_Z:
        sk = sketch_on(c, XZ, 'Trou insert M4')
        circle_m(sk, 10, 0, z, M4_TROU[0])
        extrude_span(c, sk, Y_M4 - 0.1, Y_M4 + M4_TROU[1], 'y', CUT, [body], 'Trou insert M4')
    # passage des jambes alu (et des pattes côté profilé) dans les parois de bout
    cut_boxes(c, 'Passage jambes alu', [(E_FLANC, 1.8, 3.9, 5.0, Z_CAPOT - 1.3, Z_CAPOT + 0.1),
                                        (16.1, 1.8, 20 - E_FLANC, 5.0, Z_CAPOT - 1.3, Z_CAPOT + 0.1),
                                        (E_FLANC, 1.8, 2.05, 5.0, -0.1, 1.3), (17.95, 1.8, 20 - E_FLANC, 5.0, -0.1, 1.3)],
              [body])
    # logement de la petite nervure extérieure des jambes alu (x 0,85..1,1 ; y 3,5..4,2)
    cut_boxes(c, 'Logement nervure alu', [(0.8, 3.4, E_FLANC + 0.1, 4.3, -0.1, Z_CAPOT + 0.1),
                                          (20 - E_FLANC - 0.1, 3.4, 19.2, 4.3, -0.1, Z_CAPOT + 0.1)], [body])
    # poche au-dessus du bidon de C401 (le fond du canal est à ras du XT30)
    cut_boxes(c, 'Poche C401', [(3.6, -7.35, 15.0, -6.0, *POCHE_C401_Z)], [body])
    sk = sketch_on(c, XZ, 'Trou XT30')
    poly_m(sk, [(x, 0, z) for x, z in XT30_TROU])
    extrude_span(c, sk, -9.5, -6.0, 'y', CUT, [body], 'Trou XT30')
    wire_slots(c, body)
    # vis arrière M2 à tête extra-plate : lamage Ø4,4 dans l'épaulement jusqu'au fond du canal
    # (la tête dépasse de 0,5 mm sous le bord du ruban), trou de passage Ø2,2
    for z, X in COLS:
        sk2 = sketch_on(c, XZ, 'Lamage vis arrière')
        circle_m(sk2, X, 0, z, 2.2)
        extrude_span(c, sk2, f_at(FOND, z) - E_CANAL - 0.5, f_at(FOND, z), 'y', CUT, [body], 'Lamage vis arrière')
        sk2 = sketch_on(c, XZ, 'Trou vis arrière')
        circle_m(sk2, X, 0, z, 1.1)
        extrude_span(c, sk2, f_at(FOND, z) - 0.1, Y_CLOISON - col_len(z) + 0.1, 'y', CUT, [body], 'Trou vis arrière')
    if side == 'A':   # USB-C : trou oblong au contour de l'embase
        zc, yc, w, h = USB
        sk = sketch_on(c, YZ, 'Trou USB-C')
        r = h / 2
        poly_m(sk, [(0, yc - r, zc - w / 2 + r), (0, yc - r, zc + w / 2 - r), (0, yc + r, zc + w / 2 - r),
                    (0, yc + r, zc - w / 2 + r)])
        circle_m(sk, 0, yc, zc - w / 2 + r, r)
        circle_m(sk, 0, yc, zc + w / 2 - r, r)
        extrude_span(c, sk, -0.1, E_FLANC + 0.2, 'x', CUT, [body], 'Trou USB-C')
    look(body, 'Plastic - Matte (Black)')
    return body

# Passages des fils du ruban arrière à travers le capot, au bout de chaque bande (X0, Y0, X1, Y1, Z0, Z1) :
# début de la bande 1 (côté ESP, hors de l'USB-C), une fente le long du trou du XT30 (fin de la bande 1,
# début de la bande 2 ; côté bord bas, à 0,4 mm du trou), fin de la bande 2 (au-dessus du ruban de l'alu).
WIRE_SLOTS = [(8.0, -5.0, 14.0, 0.5, RUBANS_ABS[0][0] - 1.8, RUBANS_ABS[0][0] - 0.2),
              (15.7, -9.5, 17.6, -5.5, RUBANS_ABS[0][1] + 0.2, RUBANS_ABS[1][0] - 0.2),
              (6.0, -1.0, 14.0, 2.5, RUBANS_ABS[1][1] + 0.2, RUBANS_ABS[1][1] + 1.4)]

def apply_variant_b():
    """Maquette : capot 1 px · M4 · 2 px · M4 · bosse XT30 (sans pixel après le XT30)."""
    global L_PCB, Z_CAPOT, FOND, RUBANS_ABS, XT30_TROU, POCHE_C401_Z, M4_Z, WIRE_SLOTS, N_AR
    L_PCB = 183.6
    Z_CAPOT = 200.0
    FOND = [(0, -1.0), (27.5, -1.0), (30.0, -3.5), (166.5, -3.5), (170.8, -7.8), (190.0, -7.8),
            (198.6, 0.8), (Z_CAPOT, 0.8)]
    RUBANS_ABS = [(26.6, 26.6 + SEG), (82.0, 82.0 + 2 * SEG)]
    XT30_TROU = [(x, z + 46.0) for x, z in XT30_TROU]
    POCHE_C401_Z = (170.7, 182.3)
    M4_Z = [74.5, 161.4]
    WIRE_SLOTS = [(8.0, -2.5, 14.0, 0.5, 24.6, 26.4), (6.0, -5.0, 14.0, -2.0, 62.5, 64.3),
                  (6.0, -5.0, 14.0, -2.0, 80.3, 81.8), (6.0, -5.0, 14.0, -2.0, 153.6, 155.3)]
    N_AR = int((L_BAR - 2 * Z_CAPOT) // SEG)

def apply_variant_b2():
    """Maquette B2 : capot à chanfreins (croquis du 2026-12-17), même plan de Z = 0 à la bosse du XT30,
    1 px dès le bord du PCB (Z = 8) · bossage M4 Ø11 · 2 px · bossage M4 · bosse XT30 (sa pente touche le
    bossage). Carte maquette « maqB3 » : C401 et XT30 reculés de 25,8 mm, pastilles BUS/LEDs avancées de
    21 mm, carte 162,8 mm."""
    global L_PCB, Z_CAPOT, FOND, RUBANS_ABS, XT30_TROU, POCHE_C401_Z, M4_Z, R_M4, WIRE_SLOTS, N_AR
    global CAPOT_STYLE, REAR_FLOOR, REAR_LEN
    L_PCB, Z_CAPOT = 162.8, 173.8
    FOND = [(0, -3.5), (146.2, -3.5), (150.5, -7.8), (169.4, -7.8), (Z_CAPOT, -3.4)]
    R_M4 = 5.5                # bossage Ø11 (le disque Ø20 touchait C401 dans la bosse du XT30)
    RUBANS_ABS = [(8.0, 8.0 + SEG), (61.3, 61.3 + 2 * SEG)]
    M4_Z = [53.3, 140.7]      # bossage 2 entièrement sur le plat, à 9,4 mm de la vis de l'encoche 239,5
    XT30_TROU = [(x, z + 25.8) for x, z in XT30_TROU]
    POCHE_C401_Z = (124.7 + 25.8, 136.3 + 25.8)
    WIRE_SLOTS = [(6.0, -6.0, 14.0, -1.0, a, b) for za, zb in RUBANS_ABS
                  for a, b in ((za - 1.9, za - 0.2), (zb + 0.2, zb + 1.9))]
    N_AR = int((L_BAR - 2 * Z_CAPOT) // SEG)
    CAPOT_STYLE, REAR_FLOOR, REAR_LEN = 'chanfrein', 0.8, 4.0

def apply_variant_b4():
    """Maquette B4 = B2 avec la carte réordonnée : LEDs 12 V (J602, J603, J601) · BUS (J402) · encoche 239,5 ·
    XT30 · C401 · bout de carte (carte « maqB4 », 161,7 mm). Bus traversant J401 → J402 ≈ 12 mm comme en
    v0.2.0. Même capot que B2 ; le trou du XT30 commence 1 mm après la pente de la bosse."""
    global L_PCB, XT30_TROU, POCHE_C401_Z
    apply_variant_b2()
    L_PCB = 161.7
    XT30_TROU = [(x, z - 11.8) for x, z in XT30_TROU]   # J401 à x 246,3 (Z 154,3)
    POCHE_C401_Z = (163.1 - 5.8, 163.1 + 5.8)            # C401 à x 255,1

def build_capot_chanfrein(end, side):
    """Capot à dessus plat (ruban posé dessus) et chanfreins de CHANF à 45°, coque de E_FOND."""
    c = new_comp(end, f'Capot arrière ABS {side}').component
    YZ, XZ = c.yZConstructionPlane, c.xZConstructionPlane
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    body = bodies_of(side_cut(c, 'Profil capot', [(0, 4.9)] + clip(FOND, 0, Z_CAPOT) + [(Z_CAPOT, 4.9)],
                              0, 20, None, NEW))[0]
    chamfer_outer(c, body, CHANF)
    # bossages des colonnettes, limités à l'enveloppe extérieure (avant la coque)
    bosses = []
    for z, X in COLS:
        sk = sketch_on(c, XZ, 'Bossage colonnette')
        circle_m(sk, X, 0, z, R_BOSS)
        b = bodies_of(extrude_span(c, sk, f_at(FOND, z) - 0.1, Y_CLOISON - col_len(z), 'y',
                                   name='Bossage colonnette'))[0]
        coll = adsk.core.ObjectCollection.create()
        coll.add(body)
        ci = c.features.combineFeatures.createInput(b, coll)
        ci.operation = adsk.fusion.FeatureOperations.IntersectFeatureOperation
        ci.isKeepToolBodies = True
        bosses.append(c.features.combineFeatures.add(ci).bodies.item(0))
    # coque ouverte côté carte
    bottom = [f for f in body.faces
              if abs(f.pointOnFace.y * 10 - 4.9) < 0.01 and f.evaluator.getNormalAtPoint(f.pointOnFace)[1].y > 0.9]
    coll = adsk.core.ObjectCollection.create()
    coll.add(bottom[0])
    si = c.features.shellFeatures.createInput(coll, False)
    si.insideThickness = R(E_FOND * S)
    c.features.shellFeatures.add(si)
    body = join(c, body, bosses)
    # disques des inserts M4, sur toute la largeur, 1,5 mm au-dessus des LED
    tools = []
    for z in M4_Z:
        sk = sketch_on(c, XZ, 'Disque M4')
        circle_m(sk, 10, 0, z, R_M4)
        tools += bodies_of(extrude_span(c, sk, f_at(FOND, z) + 0.5, Y_M4, 'y', name='Disque M4'))
    body = join(c, body, tools)
    for z in M4_Z:
        sk = sketch_on(c, XZ, 'Trou insert M4')
        circle_m(sk, 10, 0, z, M4_TROU[0])
        extrude_span(c, sk, Y_M4 - 0.1, Y_M4 + M4_TROU[1], 'y', CUT, [body], 'Trou insert M4')
    cut_boxes(c, 'Passage jambes alu', [(0.9, 1.8, 3.9, 5.0, Z_CAPOT - 1.3, Z_CAPOT + 0.1),
                                        (16.1, 1.8, 19.1, 5.0, Z_CAPOT - 1.3, Z_CAPOT + 0.1),
                                        (0.9, 1.8, 2.05, 5.0, -0.1, 1.3), (17.95, 1.8, 19.1, 5.0, -0.1, 1.3)],
              [body])
    cut_boxes(c, 'Logement nervure alu', [(0.75, 3.4, 1.15, 4.3, -0.1, Z_CAPOT + 0.1),
                                          (18.85, 3.4, 19.25, 4.3, -0.1, Z_CAPOT + 0.1)], [body])
    cut_boxes(c, 'Poche C401', [(3.6, -7.35, 15.0, -6.0, *POCHE_C401_Z)], [body])
    sk = sketch_on(c, XZ, 'Trou XT30')
    poly_m(sk, [(x, 0, z) for x, z in XT30_TROU])
    extrude_span(c, sk, -9.5, -6.0, 'y', CUT, [body], 'Trou XT30')
    wire_slots(c, body)
    # dégagement du bout des colonnettes dans le chanfrein intérieur
    for z, X in COLS:
        sk = sketch_on(c, XZ, 'Dégagement colonnette')
        circle_m(sk, X, 0, z, 1.85)
        extrude_span(c, sk, Y_CLOISON - col_len(z), Y_CLOISON + 0.1, 'y', CUT, [body], 'Dégagement colonnette')
    # vis arrière : lamage Ø4,4 à 0,8 sous le dessus (tête de 0,5 sous le ruban), à travers un disque M4 si besoin
    for z, X in COLS:
        sk = sketch_on(c, XZ, 'Lamage vis arrière')
        circle_m(sk, X, 0, z, 2.2)
        extrude_span(c, sk, -15.0, f_at(FOND, z) + REAR_FLOOR, 'y', CUT, [body], 'Lamage vis arrière')
        sk = sketch_on(c, XZ, 'Trou vis arrière')
        circle_m(sk, X, 0, z, 1.1)
        extrude_span(c, sk, f_at(FOND, z) + REAR_FLOOR - 0.1, Y_CLOISON - col_len(z) + 0.1, 'y', CUT, [body],
                     'Trou vis arrière')
    if side == 'A':
        zc, yc, w, h = USB
        sk = sketch_on(c, YZ, 'Trou USB-C')
        r = h / 2
        poly_m(sk, [(0, yc - r, zc - w / 2 + r), (0, yc - r, zc + w / 2 - r), (0, yc + r, zc + w / 2 - r),
                    (0, yc + r, zc - w / 2 + r)])
        circle_m(sk, 0, yc, zc - w / 2 + r, r)
        circle_m(sk, 0, yc, zc + w / 2 - r, r)
        extrude_span(c, sk, -0.1, 1.3, 'x', CUT, [body], 'Trou USB-C')
    look(body, 'Plastic - Matte (Black)')
    return body

def wire_slots(c, body):
    cut_boxes(c, 'Passage fils ruban', WIRE_SLOTS, [body])

def col_len(z):
    """Colonnette : 6 mm (fond du canal à -3,5), 10 mm au-dessus du XT30 (fond à -7,8)."""
    return 6.0 if f_at(FOND, z) > -5.0 else 10.0

def rear_screw_len(z):
    if REAR_LEN:
        return REAR_LEN
    return 5.0 if col_len(z) == 6.0 else 6.0

def build_fixings(end, side):
    """Colonnettes M2 F-F 3,0 sur plats, vis M2 à tête extra-plate Ø4 x 0,5 (avant M2x4, arrière M2x5/M2x6)."""
    c = new_comp(end, f'Colonnettes et vis {side}').component
    XZ = c.xZConstructionPlane
    laiton, acier = [], []
    r = HEX_AF / math.sqrt(3)
    for z, X in COLS:
        sk = sketch_on(c, XZ, f'Colonnette {col_len(z):.0f} mm')
        poly_m(sk, [(X + r * math.cos(math.radians(a)), 0, z + r * math.sin(math.radians(a)))
                    for a in (30, 90, 150, 210, 270, 330)])
        circle_m(sk, X, 0, z, 0.8)
        sk.isComputeDeferred = False
        prof = max((sk.profiles.item(i) for i in range(sk.profiles.count)),
                   key=lambda p: p.areaProperties().area)
        coll = adsk.core.ObjectCollection.create()
        coll.add(prof)
        inp = c.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        n = sk.transform.getAsCoordinateSystem()[3]
        sign = 1 if n.y > 0 else -1
        t0, t1 = sorted((sign * (Y_CLOISON - col_len(z)), sign * Y_CLOISON))
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(R(t0 * S))
        inp.setDistanceExtent(False, R((t1 - t0) * S))
        f = c.features.extrudeFeatures.add(inp)
        f.name = f'Colonnette M2 {col_len(z):.0f} mm'
        laiton += bodies_of(f)
    for z, X in COLS:
        yf = f_at(FOND, z) + REAR_FLOOR
        for name, (h0, h1), (s0, s1) in ((f'Vis avant M2x4', (6.0, 6.5), (2.0, 6.0)),
                                         (f'Vis arrière M2x{rear_screw_len(z):.0f}', (yf - 0.5, yf),
                                          (yf, yf + rear_screw_len(z)))):
            sk = sketch_on(c, XZ, name)
            circle_m(sk, X, 0, z, 2.0)
            acier += bodies_of(extrude_span(c, sk, h0, h1, 'y', name=name))
            sk = sketch_on(c, XZ, name)
            circle_m(sk, X, 0, z, 1.0)
            acier += bodies_of(extrude_span(c, sk, s0, s1, 'y', name=name))
    for z in M4_Z:
        sk = sketch_on(c, XZ, 'Insert M4')
        circle_m(sk, 10, 0, z, 2.9)
        laiton += bodies_of(extrude_span(c, sk, Y_M4, Y_M4 + 4.0, 'y', name='Insert M4 x 4'))
    for b in laiton:
        look(b, 'Brass - Polished')
    for b in acier:
        look(b, 'Steel - Satin')

def led_centers(za, zb):
    n = round((zb - za) / (SEG / 3))
    return [za + SEG / 6 + k * SEG / 3 for k in range(n)]

def build_rear_strip_abs(end, side):
    """Ruban arrière posé dans le canal du capot : pixels entiers, LED toujours sur un plat."""
    c = new_comp(end, f'Ruban arrière sur ABS {side}').component
    for i, (za, zb) in enumerate(RUBANS_ABS):
        fc = clip(FOND, za, zb)
        sk = sketch_on(c, c.yZConstructionPlane, f'Circuit souple {i + 1}')
        poly_m(sk, [(0, y, z) for z, y in fc + offset(fc, -0.3)[::-1]])
        for b in bodies_of(extrude_span(c, sk, 4.0, 16.0, 'x', name='Circuit souple')):
            look(b, 'Plastic - Matte (White)')
        for zc in led_centers(za, zb):
            y0, y1 = f_at(FOND, zc - 2.5), f_at(FOND, zc + 2.5)
            assert abs(y0 - y1) < 1e-6 and not any(zc - 2.5 < p[0] < zc + 2.5 for p in FOND), \
                f'LED penchée à Z = {zc:.1f}'
            sk = sketch(c, 'LED 5050')
            rect(sk, (7.5, y0 - 1.9, 12.5, y0 - 0.3))
            for b in bodies_of(extrude(c, sk, zc - 2.5, 5.0, name='LED')):
                look(b, 'LED - SMD 5050 - 20lm (White)')

def step_alu_holes():
    """Trous Ø2,2 dans la cloison alu pour les vis avant des colonnettes, aux deux bouts (B : X -> 20 - X)."""
    _, design = app_design()
    root = design.rootComponent
    c = [root.occurrences.item(i).component for i in range(root.occurrences.count)
         if root.occurrences.item(i).component.name.startswith('Profilé alu')][0]
    sk = sketch_on(c, c.xZConstructionPlane, 'Trous vis colonnettes')
    for z, X in COLS:
        circle_m(sk, X, 0, z, 1.1)
        circle_m(sk, 20 - X, 0, L_BAR - z, 1.1)
    extrude_span(c, sk, 4.8, 6.2, 'y', CUT, [c.bRepBodies.item(0)], 'Trous vis colonnettes')

def step_end(side, board=None):
    """Bout A (Z = 0) ou B (tourné de 180° autour de Y) : embout, capot, carte, vis."""
    _, design = app_design()
    root = design.rootComponent
    m = adsk.core.Matrix3D.create()
    if side == 'B':
        m.setWithArray([-1, 0, 0, 20 * S, 0, 1, 0, 0, 0, 0, -1, L_BAR * S, 0, 0, 0, 1])
    end = new_comp(root, f'Bout {side}', m).component

    # embout : remplace l'alu sur L_EXT (même coupe, sans pattes arrière), fermé par une paroi de bout
    # sous le dôme ; le dôme PVC passe par-dessus jusqu'au bout de la barre
    c = new_comp(end, f'Embout ABS {side}').component
    sk = sketch(c, 'Coupe embout')
    alu_section(sk, hooks=False)
    parts = bodies_of(extrude(c, sk, 0, L_EXT, name='Embout'))
    sk = sketch(c, 'Paroi de bout')
    end_wall(sk, 4.9)
    parts += bodies_of(extrude(c, sk, 0, E, name='Paroi de bout'))
    body = join(c, parts[0], parts[1:])
    clip = (0.8, 8.75, 1.8, 11.45)   # logement des clips du dôme dans la paroi
    cut_boxes(c, 'Logement clips', [(*clip, 0, E), (*mirror(clip), 0, E)], [body])
    look(body, 'Plastic - Matte (Black)')

    (build_capot_chanfrein if CAPOT_STYLE == 'chanfrein' else build_capot)(end, side)
    build_rear_strip_abs(end, side)
    build_fixings(end, side)

    # carte : X = 2,2 - y_step, Y = 4,5 - z_step, Z = Z_PCB0 + x_step (dessous plaqué sur le pad)
    mb = adsk.core.Matrix3D.create()
    mb.setWithArray([0, -1, 0, 2.2 * S, 0, 0, -1, 4.5 * S, 1, 0, 0, Z_PCB0 * S, 0, 0, 0, 1])
    cb = new_comp(end, 'Carte B1 (complète)' if side == 'A' else 'Carte B2 (puissance)', mb).component
    # pad thermique sous le buck 12 V, détouré autour de la colonnette de l'encoche 161,5
    c = new_comp(end, f'Pad thermique {side}').component
    z0, z1, x0, x1 = PAD_TH
    sk = sketch_on(c, c.yZConstructionPlane, 'Pad')
    poly_m(sk, [(0, 4.5, z0), (0, 5.0, z0), (0, 5.0, z1), (0, 4.5, z1)])
    pad = bodies_of(extrude_span(c, sk, x0, x1, 'x', name='Pad'))[0]
    zc, xc = COLS[1]
    sk = sketch_on(c, c.xZConstructionPlane, 'Détourage colonnette')
    circle_m(sk, xc, 0, zc, 2.6)
    extrude_span(c, sk, 4.4, 5.1, 'y', CUT, [pad], 'Détourage colonnette')
    look(pad, 'Silicone (White)')
    if board:
        cb.occurrences.addByInsert(board_file(board), adsk.core.Matrix3D.create(), True)
    return cb

def view(eye, target, up=(0, 1, 0), fit=False):
    app = adsk.core.Application.get()
    vp = app.activeViewport
    cam = vp.camera
    cam.isSmoothTransition = False
    cam.eye = adsk.core.Point3D.create(*[v * S for v in eye])
    cam.target = adsk.core.Point3D.create(*[v * S for v in target])
    cam.upVector = adsk.core.Vector3D.create(*up)
    cam.isFitView = fit
    vp.camera = cam
    vp.refresh()
