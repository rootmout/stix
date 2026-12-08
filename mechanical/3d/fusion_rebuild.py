"""Reconstruit l'assemblage Fusion de la barre LED (état « V3.1 estimée », 2026-12-02).

Utilisation (depuis un script Fusion / MCP) :
    exec(open('/Users/rootmout/Projects/stix/mechanical/3d/fusion_rebuild.py').read(), G := {})
    G['step_new_document']()   # puis step_params, step_boards, step_profile, step_support,
                               # step_lid, step_extension, step_estimates, step_side_b, step_appearance

Repère : X le long de la barre (x_embout = bout côté A), Y vertical (profilé en bas,
cartes au-dessus), Z largeur (carte puissance de Z=0 à 16). Unités internes Fusion : cm.
Toutes les cotes du profilé sont des estimations (plan vendeur JC-2518-2) — voir DESIGN.md.
"""
import adsk.core, adsk.fusion

VI = adsk.core.ValueInput.createByString
IDS = {'carte-puissance': 'urn:adsk.wipprod:dm.lineage:l0FinD2iQCq6yf-earTCqw',
       'carte-controle': 'urn:adsk.wipprod:dm.lineage:AlIC9MXTTSSJt1h03iB8hg'}

PARAMS = [  # ordre = ordre des dépendances
    ('W_profil', '20 mm', 'Largeur exterieure du profile (plan vendeur)'),
    ('H_total', '19.02 mm', 'Hauteur totale avec diffuseur dome (plan vendeur)'),
    ('e_paroi', '0.8 mm', 'Epaisseur des flancs du canal avant (estime)'),
    ('e_rebord', '0.8 mm', 'Epaisseur des crochets du U arriere (estime)'),
    ('L_rebord', '1.8 mm', 'Avancee des crochets depuis le flanc arriere (estime)'),
    ('e_cloison', '1.2 mm', 'Epaisseur de la cloison (estime)'),
    ('ecart_pcb', '2 mm', 'Dessous carte puissance -> face arriere du profile (= epaisseur barre du H)'),
    ('h_av', '4.7 mm', 'Profondeur canal avant (estime)'),
    ('h_arr', '3 mm', 'Profondeur partie arriere : crochets -> dessous cloison (estime)'),
    ('r_arr', '1.2 mm', 'Retrait des flancs arriere (estime)'),
    ('e_paroi_arr', '0.9 mm', 'Epaisseur des flancs arriere (estime)'),
    ('h_dome', '8.2 mm', 'Hauteur du diffuseur dome (estime)'),
    ('H_alu', 'h_arr + e_cloison + h_av', 'Hauteur du corps alu sans dome'),
    ('L_barre', '1500 mm', 'Longueur totale de la barre (diffuseur)'),
    ('L_ext', '24 mm', 'Extension ABS au-dela de chaque bout de l alu (24 mm pour le pan incline du boitier V3.2)'),
    ('decalage_cartes', '30 mm', 'Debut de la carte puissance (x)'),
    ('marge_support', '2 mm', 'Debord du support au-dela de la carte puissance'),
    ('x_debut_support', 'decalage_cartes - marge_support', 'Debut du support (x)'),
    ('x_debut_alu', 'x_debut_support', 'Debut du profile alu'),
    ('x_embout', 'x_debut_alu - L_ext', 'Bout de la barre cote A'),
    ('L_profil', 'L_barre - 2 * L_ext', 'Longueur du profile alu'),
    ('e_paroi_support', '1.6 mm', 'Epaisseur des parois du support en H'),
    ('jeu', '0.2 mm', 'Jeu de coulissement plastique / alu'),
    ('Y_haut_paroi', '15.9 mm', 'Haut des parois (au-dessus du dessous de la carte puissance)'),
    ('L_carte_puiss', '102.5 mm', 'Longueur carte puissance (estimation V3.1)'),
    ('L_support', 'L_carte_puiss + 2 * marge_support', 'Longueur du support'),
    ('x_pad_debut', 'decalage_cartes + 30 mm', 'Debut zone pad thermique (buck)'),
    ('L_pad', '35 mm', 'Longueur zone pad thermique'),
    ('d_vis', '1.7 mm', 'Avant-trou vis M2 autotaraudeuse'),
    ('prof_vis', '6 mm', 'Profondeur avant-trou vis M2'),
    ('prof_poches', '1.6 mm', 'Profondeur des poches sous les pastilles traversantes'),
    ('e_bouchon', '1.6 mm', 'Epaisseur des parois de l extension'),
    ('e_couvercle', '1.6 mm', 'Epaisseur du dessus de l extension'),
    ('x_fin_capot', '106 mm', 'Fin du capot (juste apres la carte controle)'),
    ('x_bas_paroi', '107.5 mm', 'Fin de la pente des parois (avant C401)'),
    ('Y_bas_paroi', '4 mm', 'Hauteur des parois basses autour du XT30'),
    ('e_lid', '1.6 mm', 'Epaisseur du couvercle'),
]
# positions estimées V3.1 (mm, repère assemblage côté A)
POCHES = {'J601': (30.35, 33.45, 2.35, 14.85), 'Liaison gauche': (38.8, 41.2, 4.3, 11.7),
          'Liaison droite': (98.8, 101.2, 4.3, 11.7), 'J402': (118.3, 121.7, 3.6, 12.4),
          'XT30': (123.2, 126.8, 3.7, 12.3), 'J602': (129.05, 131.95, 1.95, 14.45)}
VIS = {'H1': (48.0, 8.0), 'H2': (104.5, 6.0)}
BOSS = (107.5, 110.5, 14.2, 18.0)
VIS_COUV = (109.0, 15.4)


# ---------------------------------------------------------------- utilitaires
def app_design():
    app = adsk.core.Application.get()
    return app, adsk.fusion.Design.cast(app.activeProduct)

def P(design, n):
    return design.userParameters.itemByName(n).value * 10.0   # mm

def new_component(root, name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ

def sk_uv(comp, name, g):
    """Esquisse sur le plan YZ ; (u, v) = (largeur centrée sur la carte, profondeur sous la face arrière)."""
    sk = comp.sketches.add(comp.yZConstructionPlane); sk.name = name
    def mp(u, v):
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(0, -(g + v) / 10.0, (8.0 - u) / 10.0))
        return adsk.core.Point3D.create(p.x, p.y, 0)
    return sk, mp

def sk_yz(comp, name):
    sk = comp.sketches.add(comp.yZConstructionPlane); sk.name = name
    def mp(Y, Z):
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(0, Y / 10.0, Z / 10.0))
        return adsk.core.Point3D.create(p.x, p.y, 0)
    return sk, mp

def sk_xy(comp, name):
    sk = comp.sketches.add(comp.xYConstructionPlane); sk.name = name
    def mp(x, Y):
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(x / 10.0, Y / 10.0, 0))
        return adsk.core.Point3D.create(p.x, p.y, 0)
    return sk, mp

def poly(sk, pts, hv=True):
    lines = sk.sketchCurves.sketchLines
    segs = []; first = None; prev = None
    for i in range(len(pts)):
        p0 = prev.endSketchPoint if prev else pts[0]
        p1 = first.startSketchPoint if i == len(pts) - 1 else pts[i + 1]
        ln = lines.addByTwoPoints(p0, p1)
        if first is None: first = ln
        segs.append(ln); prev = ln
    if hv:
        gc = sk.geometricConstraints
        for ln in segs:
            d = ln.startSketchPoint.geometry.vectorTo(ln.endSketchPoint.geometry)
            (gc.addHorizontal if abs(d.x) > abs(d.y) else gc.addVertical)(ln)
    return segs

def dims(sk):
    o = sk.modelToSketchSpace(adsk.core.Point3D.create(0, 0, 0))
    vz = sk.modelToSketchSpace(adsk.core.Point3D.create(0, 0, 1))
    z_is_h = abs(vz.x - o.x) > abs(vz.y - o.y)
    H = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
    V = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
    OU, OV = (H, V) if z_is_h else (V, H)
    sd = sk.sketchDimensions
    def dim(p, q, orient, expr):
        mid = adsk.core.Point3D.create((p.geometry.x + q.geometry.x) / 2 + 0.3, (p.geometry.y + q.geometry.y) / 2 + 0.3, 0)
        sd.addDistanceDimension(p, q, orient, mid).parameter.expression = expr
    return dim, OU, OV

def extrude(comp, prof, op, start=None, dist=None, sym=None, name=None, bodies=None, neg=False):
    ext = comp.features.extrudeFeatures
    ei = ext.createInput(prof, op)
    if start: ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(start))
    if sym:
        ei.setSymmetricExtent(VI(sym), True)
    elif neg:
        ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI(dist)), adsk.fusion.ExtentDirections.NegativeExtentDirection)
    else:
        ei.setDistanceExtent(False, VI(dist))
    if bodies: ei.participantBodies = bodies
    f = ext.add(ei)
    if name: f.name = name
    return f

def all_profiles(sk):
    c = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count): c.add(sk.profiles.item(i))
    return c

def appearance(design, name, src):
    a = design.appearances.itemByName(name)
    if a: return a
    lib = adsk.core.Application.get().materialLibraries.itemByName('Fusion Appearance Library')
    s = lib.appearances.itemByName(src)
    return design.appearances.addByCopy(s, name) if s else None

def mirror_matrix(design):
    two_xc = 2 * design.userParameters.itemByName('x_embout').value + design.userParameters.itemByName('L_barre').value
    M = adsk.core.Matrix3D.create()
    M.setWithArray([-1, 0, 0, two_xc, 0, 1, 0, 0, 0, 0, -1, 1.6, 0, 0, 0, 1])   # demi-tour autour de Y au centre de la barre
    return M

def mat_mul(A, B):
    a = A.asArray(); b = B.asArray()
    r = [sum(a[4 * i + k] * b[4 * k + j] for k in range(4)) for i in range(4) for j in range(4)]
    m = adsk.core.Matrix3D.create(); m.setWithArray(r); return m


# ---------------------------------------------------------------- étapes
def step_new_document():
    app = adsk.core.Application.get()
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    print('document cree')

def step_params():
    app, design = app_design()
    up = design.userParameters
    for n, v, c in PARAMS:
        if up.itemByName(n) is None: up.add(n, VI(v), 'mm', c)
        else: up.itemByName(n).expression = v
    print('parametres', up.count)

def step_boards():
    """Cartes réelles (STEP KiCad v2) insérées depuis le cloud, masquées (remplacées par les blocs estimés)."""
    app, design = app_design()
    root = design.rootComponent
    dx = design.userParameters.itemByName('decalage_cartes').value
    T = {'carte-puissance': [1, 0, 0, dx, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1],
         'carte-controle': [1, 0, 0, dx, 0, 0, -1, 1.67, 0, 1, 0, 1.6, 0, 0, 0, 1]}
    M = mirror_matrix(design)
    for name, fid in IDS.items():
        m = adsk.core.Matrix3D.create(); m.setWithArray(T[name])
        df = app.data.findFileById(fid)
        o = root.occurrences.addByInsert(df, m, True)
        o.isGrounded = True; o.isLightBulbOn = False
        if name == 'carte-puissance':
            ob = root.occurrences.addByInsert(df, mat_mul(M, m), True)
            ob.isGrounded = True; ob.isLightBulbOn = False
    print('cartes reelles inserees (masquees)')

def step_profile():
    app, design = app_design()
    root = design.rootComponent
    g = P(design, 'ecart_pcb'); W = P(design, 'W_profil'); e = P(design, 'e_paroi'); er = P(design, 'e_rebord')
    L = P(design, 'L_rebord'); ec = P(design, 'e_cloison'); ha = P(design, 'h_arr'); r = P(design, 'r_arr')
    ea = P(design, 'e_paroi_arr'); hav = P(design, 'h_av'); hd = P(design, 'h_dome')
    a = W / 2; b = a - e; ro = a - r; ri = ro - ea; c = ri - L; H = ha + ec + hav
    comp = new_component(root, 'Profile_JC-2518-2').component
    sk, mp = sk_uv(comp, 'Section profile', g)
    uv = [(-ro, 0), (-c, 0), (-c, er), (-ri, er), (-ri, ha), (ri, ha), (ri, er), (c, er), (c, 0), (ro, 0),
          (ro, ha), (a, ha), (a, H), (b, H), (b, ha + ec), (-b, ha + ec), (-b, H), (-a, H), (-a, ha), (-ro, ha)]
    segs = poly(sk, [mp(u, v) for u, v in uv])
    dim, OU, OV = dims(sk); sp = [s.startSketchPoint for s in segs]
    dim(sk.originPoint, sp[0], OV, 'ecart_pcb'); dim(sk.originPoint, sp[0], OU, '8 mm + W_profil/2 - r_arr')
    dim(sp[0], sp[9], OU, 'W_profil - 2 * r_arr')
    dim(sp[1], sp[2], OV, 'e_rebord'); dim(sp[7], sp[8], OV, 'e_rebord')
    dim(sp[2], sp[3], OU, 'L_rebord'); dim(sp[6], sp[7], OU, 'L_rebord')
    dim(sp[3], sp[4], OV, 'h_arr - e_rebord'); dim(sp[5], sp[6], OV, 'h_arr - e_rebord')
    dim(sp[9], sp[10], OV, 'h_arr'); dim(sp[0], sp[19], OV, 'h_arr')
    dim(sp[19], sp[4], OU, 'e_paroi_arr'); dim(sp[5], sp[10], OU, 'e_paroi_arr')
    dim(sp[10], sp[11], OU, 'r_arr'); dim(sp[18], sp[19], OU, 'r_arr')
    dim(sp[11], sp[12], OV, 'e_cloison + h_av'); dim(sp[18], sp[17], OV, 'e_cloison + h_av')
    dim(sp[12], sp[13], OU, 'e_paroi'); dim(sp[16], sp[17], OU, 'e_paroi')
    dim(sp[4], sp[15], OV, 'e_cloison')
    f = extrude(comp, sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation, 'x_debut_alu', 'L_profil', name='Profile alu')
    f.bodies.item(0).name = 'Profile alu'
    sk2, mp2 = sk_uv(comp, 'Section diffuseur', g)
    arcs = sk2.sketchCurves.sketchArcs
    ao = arcs.addByThreePoints(mp2(-a, H), mp2(0, H + hd), mp2(a, H))
    ai = arcs.addByThreePoints(mp2(-b, H), mp2(0, H + hd - 1.0), mp2(b, H))
    sk2.sketchCurves.sketchLines.addByTwoPoints(ao.startSketchPoint, ai.startSketchPoint)
    sk2.sketchCurves.sketchLines.addByTwoPoints(ao.endSketchPoint, ai.endSketchPoint)
    f2 = extrude(comp, sk2.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation, 'x_embout + e_bouchon', 'L_barre - 2 * e_bouchon', name='Diffuseur')
    f2.bodies.item(0).name = 'Diffuseur dome'
    print('profile ok')

def step_support():
    app, design = app_design()
    root = design.rootComponent
    g = P(design, 'ecart_pcb'); W = P(design, 'W_profil'); er = P(design, 'e_rebord'); L = P(design, 'L_rebord')
    ha = P(design, 'h_arr'); r = P(design, 'r_arr'); ea = P(design, 'e_paroi_arr'); tw = P(design, 'e_paroi_support')
    j = P(design, 'jeu'); Yt = P(design, 'Y_haut_paroi'); elid = P(design, 'e_lid')
    xfin = P(design, 'x_fin_capot'); xbas = P(design, 'x_bas_paroi'); Ybas = P(design, 'Y_bas_paroi')
    a = W / 2; ro = a - r; ri = ro - ea; c = ri - L
    wi = a - tw; vt = -Yt - g; vb = ha - j; rj = ro + j; ct = c - j; ft = ri - j
    y1 = Yt - 0.6 - 0.1; y0 = y1 - elid; gy0 = Yt - 0.6 - elid - 0.2; gy1 = Yt - 0.6
    NB = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    comp = new_component(root, 'Support_H').component
    sk, mp = sk_uv(comp, 'Section support H', g)
    uv = [(-a, vt), (-wi, vt), (-wi, -g), (wi, -g), (wi, vt), (a, vt), (a, vb), (rj, vb), (rj, 0), (ct, 0),
          (ct, er + j), (ft, er + j), (ft, ha - j), (-ft, ha - j), (-ft, er + j), (-ct, er + j), (-ct, 0), (-rj, 0), (-rj, vb), (-a, vb)]
    segs = poly(sk, [mp(u, v) for u, v in uv])
    sk.geometricConstraints.addCollinear(segs[8], segs[16])
    dim, OU, OV = dims(sk); sp = [s.startSketchPoint for s in segs]
    dim(sk.originPoint, sp[8], OV, 'ecart_pcb'); dim(sk.originPoint, sp[8], OU, 'W_profil/2 - r_arr + jeu - 8 mm')
    dim(sp[8], sp[2], OV, 'ecart_pcb')                     # ancre le dessus de la barre (dessous carte puissance)
    dim(sp[17], sp[8], OU, 'W_profil - 2 * r_arr + 2 * jeu')
    dim(sp[18], sp[19], OU, 'r_arr - jeu'); dim(sp[7], sp[6], OU, 'r_arr - jeu')
    dim(sp[0], sp[1], OU, 'e_paroi_support'); dim(sp[4], sp[5], OU, 'e_paroi_support')
    dim(sp[8], sp[9], OU, 'e_paroi_arr + L_rebord + 2 * jeu'); dim(sp[8], sp[11], OU, 'e_paroi_arr + 2 * jeu')
    dim(sp[9], sp[16], OU, 'W_profil - 2 * r_arr - 2 * e_paroi_arr - 2 * L_rebord - 2 * jeu')
    dim(sp[11], sp[14], OU, 'W_profil - 2 * r_arr - 2 * e_paroi_arr - 2 * jeu')
    dim(sp[1], sp[2], OV, 'Y_haut_paroi'); dim(sp[5], sp[6], OV, 'Y_haut_paroi + ecart_pcb + h_arr - jeu')
    dim(sp[9], sp[10], OV, 'e_rebord + jeu'); dim(sp[16], sp[15], OV, 'e_rebord + jeu')
    dim(sp[11], sp[12], OV, 'h_arr - e_rebord - 2 * jeu'); dim(sp[17], sp[18], OV, 'h_arr - jeu')
    f = extrude(comp, sk.profiles.item(0), NB, 'x_debut_support', 'L_support', name='Support')
    sup = f.bodies.item(0); sup.name = 'Support H'
    sk, mp = sk_uv(comp, 'Decoupe zone pad', g)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(-wi, -g - 0.5), mp(wi, ha + 0.5))
    extrude(comp, sk.profiles.item(0), CUT, 'x_pad_debut', 'L_pad', name='Zone pad thermique', bodies=[sup])
    # poches + avant-trous sur le dessus de la barre
    top = None
    for fc in sup.faces:
        if fc.geometry.objectType == adsk.core.Plane.classType():
            ok, n = fc.evaluator.getNormalAtPoint(fc.pointOnFace)
            if n.y > 0.99 and abs(fc.centroid.y) < 1e-4 and fc.centroid.x < 6.0: top = fc
    sk = comp.sketches.add(top); sk.name = 'Poches et vis'
    def mpt(x, z):
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(x / 10.0, 0, z / 10.0)); return adsk.core.Point3D.create(p.x, p.y, 0)
    for nm, (x0, x1, z0, z1) in POCHES.items(): sk.sketchCurves.sketchLines.addTwoPointRectangle(mpt(x0, z0), mpt(x1, z1))
    for nm, (x, z) in VIS.items(): sk.sketchCurves.sketchCircles.addByCenterRadius(mpt(x, z), design.userParameters.itemByName('d_vis').value / 2)
    pock = adsk.core.ObjectCollection.create(); holes = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        pr = sk.profiles.item(i)
        if pr.profileLoops.count != 1: continue
        ent = pr.profileLoops.item(0).profileCurves.item(0).sketchEntity
        if ent.objectType == adsk.fusion.SketchCircle.classType(): holes.add(pr)
        elif pr.areaProperties().area * 100 < 60: pock.add(pr)
    extrude(comp, pock, CUT, dist='prof_poches', neg=True, name='Poches', bodies=[sup])
    extrude(comp, holes, CUT, dist='prof_vis', neg=True, name='Avant-trous M2', bodies=[sup])
    # parois basses apres la carte controle (autour de C401 / XT30)
    sk, mp = sk_xy(comp, 'Degagement XT30')
    poly(sk, [mp(xfin, 40), mp(xfin, Yt), mp(xbas, Ybas), mp(150, Ybas), mp(150, 40)], hv=False)
    extrude(comp, all_profiles(sk), CUT, sym='60 mm', name='Degagement XT30', bodies=[sup])
    # rainures du couvercle
    sk, mp = sk_yz(comp, 'Rainures couvercle')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(gy0, -1.2), mp(gy1, -0.4))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(gy0, 16.4), mp(gy1, 17.2))
    extrude(comp, all_profiles(sk), CUT, 'x_debut_support', 'x_bas_paroi - x_debut_support', name='Rainures couvercle', bodies=[sup])
    # aerations entre les cartes
    sk, mp = sk_xy(comp, 'Aerations')
    x = 36.0
    while x + 1.5 <= 100.5:
        sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(x, 3.5), mp(x + 1.5, 8.5)); x += 4.0
    extrude(comp, all_profiles(sk), CUT, sym='60 mm', name='Aerations', bodies=[sup])
    # plot de vissage du couvercle + avant-trou
    sk, mp = sk_xy(comp, 'Plot vis couvercle')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(BOSS[0], 1.7), mp(BOSS[1], y0))
    extrude(comp, sk.profiles.item(0), JOIN, '%.2f mm' % BOSS[2], '%.2f mm' % (BOSS[3] - BOSS[2]), name='Plot vis couvercle', bodies=[sup])
    sk = comp.sketches.add(comp.xZConstructionPlane); sk.name = 'Avant-trou vis couvercle'
    cpt = sk.modelToSketchSpace(adsk.core.Point3D.create(VIS_COUV[0] / 10, 0, VIS_COUV[1] / 10))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cpt.x, cpt.y, 0), design.userParameters.itemByName('d_vis').value / 2)
    extrude(comp, sk.profiles.item(0), CUT, '%.2f mm' % (y0 - 8.0), '8.5 mm', name='Avant-trou vis couvercle', bodies=[sup])
    print('support ok')

def step_lid():
    app, design = app_design()
    root = design.rootComponent
    Yt = P(design, 'Y_haut_paroi'); elid = P(design, 'e_lid')
    y1 = Yt - 0.6 - 0.1; y0 = y1 - elid
    NB = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    comp = new_component(root, 'Couvercle').component
    sk, mp = sk_yz(comp, 'Section couvercle')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(y0, -1.0), mp(y1, 17.0))
    f = extrude(comp, sk.profiles.item(0), NB, 'x_debut_support + 0.2 mm', 'x_fin_capot - x_debut_support - 0.2 mm', name='Plaque')
    lid = f.bodies.item(0); lid.name = 'Couvercle'
    sk, mp = sk_yz(comp, 'Section patte')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(y0, 13.4), mp(y1, 17.0))
    extrude(comp, sk.profiles.item(0), JOIN, 'x_fin_capot - 0.1 mm', '4.9 mm', name='Patte vis', bodies=[lid])
    sk, mp = sk_yz(comp, 'Section nervures')
    for zc in (4.5, 11.0): sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(11.2, zc - 0.5), mp(y0 + 0.01, zc + 0.5))
    extrude(comp, all_profiles(sk), JOIN, '43 mm', '54 mm', name='Nervures', bodies=[lid])
    sk = comp.sketches.add(comp.xZConstructionPlane); sk.name = 'Trou vis'
    cpt = sk.modelToSketchSpace(adsk.core.Point3D.create(VIS_COUV[0] / 10, 0, VIS_COUV[1] / 10))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cpt.x, cpt.y, 0), 0.12)
    extrude(comp, sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation, '%.2f mm' % (y0 - 1), '%.2f mm' % (elid + 2), name='Trou vis M2', bodies=[lid])
    print('couvercle ok')

def step_extension():
    app, design = app_design()
    root = design.rootComponent
    g = P(design, 'ecart_pcb'); W = P(design, 'W_profil'); e = P(design, 'e_paroi'); ec = P(design, 'e_cloison')
    ha = P(design, 'h_arr'); hav = P(design, 'h_av'); hd = P(design, 'h_dome'); tw = P(design, 'e_bouchon')
    ecov = P(design, 'e_couvercle'); Yt = P(design, 'Y_haut_paroi')
    a = W / 2; b = a - e; H = ha + ec + hav; vtop = -Yt - g
    comp = new_component(root, 'Extension_ABS').component
    sk, mp = sk_uv(comp, 'Section extension', g)
    pts = [mp(-a, vtop), mp(a, vtop), mp(a, H), mp(b, H), mp(b, ha + ec), mp(-b, ha + ec), mp(-b, H), mp(-a, H)]
    for i in range(len(pts)): sk.sketchCurves.sketchLines.addByTwoPoints(pts[i], pts[(i + 1) % len(pts)])
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(-(a - tw), vtop + ecov), mp(a - tw, ha))
    prof = [sk.profiles.item(i) for i in range(sk.profiles.count) if sk.profiles.item(i).profileLoops.count == 2][0]
    f = extrude(comp, prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation, 'x_embout', 'L_ext', name='Corps extension')
    body = f.bodies.item(0); body.name = 'Extension ABS'
    sk2, mp2 = sk_uv(comp, 'Plaque de bout', g)
    arc = sk2.sketchCurves.sketchArcs.addByThreePoints(mp2(a, H), mp2(0, H + hd), mp2(-a, H))
    s, en = arc.startSketchPoint, arc.endSketchPoint
    pa, pb = (s, en) if s.worldGeometry.z < en.worldGeometry.z else (en, s)
    Ls = sk2.sketchCurves.sketchLines
    l1 = Ls.addByTwoPoints(pa, mp2(a, vtop)); l2 = Ls.addByTwoPoints(l1.endSketchPoint, mp2(-a, vtop)); Ls.addByTwoPoints(l2.endSketchPoint, pb)
    extrude(comp, sk2.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation, 'x_embout', 'e_bouchon', name='Plaque de bout', bodies=[body])
    sk3, mp3 = sk_uv(comp, 'Passage fils', g)
    sk3.sketchCurves.sketchLines.addTwoPointRectangle(mp3(-4, ha - 0.5), mp3(4, ha + ec + 0.5))
    extrude(comp, sk3.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation, 'x_embout + e_bouchon + 3 mm', 'L_ext - e_bouchon - 5 mm', name='Passage fils', bodies=[body])
    print('extension ok')

def _box(comp, name, x0, x1, y0, y1, z0, z1, ap):
    sk, mp = sk_yz(comp, name)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(y0, z0), mp(y1, z1))
    f = extrude(comp, sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation, '%.3f mm' % x0, '%.3f mm' % (x1 - x0))
    bd = f.bodies.item(0); bd.name = name
    if ap: bd.appearance = ap
    return bd

def _cyl(comp, name, xc, zc, r, y0, y1, ap):
    sk = comp.sketches.add(comp.xZConstructionPlane); sk.name = name
    c = sk.modelToSketchSpace(adsk.core.Point3D.create(xc / 10.0, 0, zc / 10.0))
    sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(c.x, c.y, 0), r / 10.0)
    f = extrude(comp, sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation, '%.3f mm' % y0, '%.3f mm' % (y1 - y0))
    bd = f.bodies.item(0); bd.name = name
    if ap: bd.appearance = ap
    return bd

def step_estimates():
    """Cartes V3.1 en blocs aux tailles estimées (avant refonte KiCad)."""
    app, design = app_design()
    root = design.rootComponent
    A_pcb = appearance(design, 'PCB vert', 'Paint - Enamel Glossy (Green)')
    A_noir = appearance(design, 'Composant noir', 'Plastic - Matte (Black)')
    A_met = appearance(design, 'Metal composant', 'Steel - Satin')
    A_or = appearance(design, 'Or', 'Gold - Polished')
    A_alu = appearance(design, 'Alu condo', 'Aluminum - Satin')
    A_jaune = appearance(design, 'Jaune XT30', 'Plastic - Glossy (Yellow)')
    cp = new_component(root, 'Estim_puissance_V3.1').component
    _box(cp, 'PCB puissance 102.5 x 16', 30.0, 132.5, 0.0, 1.6, 0.0, 16.0, A_pcb)
    _cyl(cp, 'C401 47uF 100V (10x10.2)', 112.5, 8.0, 5.0, 1.6, 11.8, A_alu)
    _box(cp, 'L101 SRP1038 (10x10x3.8)', 80.0, 90.0, 1.6, 5.4, 3.0, 13.0, A_noir)
    _box(cp, 'U1 + D101 (zone buck)', 68.0, 78.0, 1.6, 3.2, 3.0, 13.0, A_noir)
    _box(cp, 'Q401 TO-252 + etage entree', 101.6, 107.3, 1.6, 3.9, 9.0, 15.5, A_noir)
    _box(cp, 'XT30UPB-F', 122.4, 127.6, 1.6, 11.0, 2.9, 13.1, A_jaune)
    _box(cp, 'Barrette male liaison gauche', 38.73, 41.27, 1.6, 4.1, 4.19, 11.81, A_noir)
    _box(cp, 'Barrette male liaison droite', 98.73, 101.27, 1.6, 4.1, 4.19, 11.81, A_noir)
    cc = new_component(root, 'Estim_controle_V3.1').component
    _box(cc, 'PCB controle 94.5 x 16', 10.5, 105.0, 9.6, 11.2, 0.0, 16.0, A_pcb)
    _box(cc, 'MINI-1 blindage (13.2 x 11.6 x 1.6)', 15.5, 27.1, 7.2, 8.8, 1.4, 14.6, A_met)
    _box(cc, 'MINI-1 PCB module (0.8)', 10.5, 27.1, 8.8, 9.6, 1.4, 14.6, A_pcb)
    _box(cc, 'Zone antenne MINI-1 (approx)', 10.5, 15.5, 8.75, 8.8, 1.4, 14.6, A_or)
    _box(cc, 'Femelle basse ~5.5 mm gauche', 38.73, 41.27, 4.1, 9.6, 4.19, 11.81, A_noir)
    _box(cc, 'Femelle basse ~5.5 mm droite', 98.73, 101.27, 4.1, 9.6, 4.19, 11.81, A_noir)
    _box(cc, 'L301 SRN6045 deplacee', 60.0, 66.0, 5.1, 9.6, 5.0, 11.0, A_noir)
    _box(cc, 'USB-C', 48.0, 57.0, 6.4, 9.6, 0.5, 7.8, A_met)
    _box(cc, 'Buck 5V + sorties data (zone)', 66.0, 95.0, 8.4, 9.6, 1.0, 15.0, A_noir)
    print('cartes estimees ok')

def step_side_b():
    """Côté B : mêmes pièces tournées de 180° (carte puissance seule, pas de carte contrôle)."""
    app, design = app_design()
    root = design.rootComponent
    M = mirror_matrix(design)
    for n in ('Support_H:1', 'Couvercle:1', 'Extension_ABS:1', 'Estim_puissance_V3.1:1'):
        o = root.occurrences.itemByName(n)
        ob = root.occurrences.addExistingComponent(o.component, M)
    for o in root.occurrences: o.isGrounded = True
    if design.snapshots.hasPendingSnapshot: design.snapshots.add()
    print('cote B ok')

def step_appearance(dark=True):
    """Alu + pièces imprimées en noir, diffuseur blanc translucide."""
    app, design = app_design()
    root = design.rootComponent
    noir_alu = appearance(design, 'Alu noir', 'Paint - Metallic (Black)')
    noir_pl = appearance(design, 'Plastique noir', 'Plastic - Matte (Black)')
    blanc = appearance(design, 'Diffuseur blanc', 'Plastic - Translucent Matte (White)')
    for o in root.occurrences:
        c = o.component.name
        for b in o.component.bRepBodies:
            if c.startswith('Profile'):
                b.appearance = blanc if b.name == 'Diffuseur dome' else noir_alu
            elif c in ('Support_H', 'Couvercle', 'Extension_ABS'):
                b.appearance = noir_pl
    print('apparences ok')


def step_housing():
    """Boîtier enveloppe V3.2 (proportions) + bout bas d'extension, aux deux bouts.
    Masque support en H, couvercle et ancienne extension. À lancer après step_side_b / step_appearance."""
    app, design = app_design()
    root = design.rootComponent
    xe = P(design, 'x_embout'); Yt = P(design, 'Y_haut_paroi'); g = P(design, 'ecart_pcb')
    W = P(design, 'W_profil'); ec = P(design, 'e_cloison'); ha = P(design, 'h_arr'); hav = P(design, 'h_av'); hd = P(design, 'h_dome')
    a = W / 2; H = ha + ec + hav
    noir = appearance(design, 'Plastique noir', 'Plastic - Matte (Black)')
    NB = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    # profil latéral : pan incliné côté embout, dessus plat, pente, marche XT30, pente finale
    S = [(xe, -g), (xe + 5.0, Yt), (119.0, Yt), (121.5, 7.0), (131.0, 7.0), (139.5, -g)]
    comp = new_component(root, 'Boitier_V3.2').component
    sk, mp = sk_xy(comp, 'Profil lateral boitier')
    poly(sk, [mp(x, Y) for x, Y in S], hv=False)
    f = extrude(comp, sk.profiles.item(0), NB, '-2 mm', '20 mm', name='Enveloppe')
    body = f.bodies.item(0); body.name = 'Boitier'
    bot = None
    for fc in body.faces:
        if fc.geometry.objectType == adsk.core.Plane.classType():
            ok, n = fc.evaluator.getNormalAtPoint(fc.pointOnFace)
            if n.y < -0.99: bot = fc
    coll = adsk.core.ObjectCollection.create(); coll.add(bot)
    si = comp.features.shellFeatures.createInput(coll, False); si.insideThickness = VI('1.6 mm')
    comp.features.shellFeatures.add(si).name = 'Coque 1,6 mm'
    sk = comp.sketches.add(comp.xZConstructionPlane); sk.name = 'Ouverture XT30'
    def mq(x, z):
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(x / 10.0, 0, z / 10.0)); return adsk.core.Point3D.create(p.x, p.y, 0)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mq(121.9, 2.4), mq(128.1, 13.6))
    extrude(comp, sk.profiles.item(0), CUT, '4 mm', '6 mm', name='Ouverture XT30', bodies=[body])
    # ventilation : flancs (entre les cartes) + dessus (au-dessus du buck)
    sk, mp = sk_xy(comp, 'Aerations boitier')
    x = 36.0
    while x + 1.5 <= 104.5:
        sk.sketchCurves.sketchLines.addTwoPointRectangle(mp(x, 3.5), mp(x + 1.5, 8.5)); x += 4.0
    extrude(comp, all_profiles(sk), CUT, sym='60 mm', name='Aerations flancs', bodies=[body])
    sk = comp.sketches.add(comp.xZConstructionPlane); sk.name = 'Aerations dessus'
    def mr(x, z):
        p = sk.modelToSketchSpace(adsk.core.Point3D.create(x / 10.0, 0, z / 10.0)); return adsk.core.Point3D.create(p.x, p.y, 0)
    x = 62.0
    while x + 1.5 <= 100.0:
        sk.sketchCurves.sketchLines.addTwoPointRectangle(mr(x, 3.0), mr(x + 1.5, 13.0)); x += 4.0
    extrude(comp, all_profiles(sk), CUT, '13 mm', '4 mm', name='Aerations dessus', bodies=[body])
    body.appearance = noir
    # bout bas de l'extension (réplique du profilé sous la face arrière) + plaque du dôme
    cb = new_component(root, 'Extension_bas_V3.2').component
    sk, mu = sk_uv(cb, 'Section bout bas', g)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(mu(-a, 0), mu(a, H))
    blk = extrude(cb, sk.profiles.item(0), NB, 'x_embout', 'L_ext', name='Bout bas').bodies.item(0); blk.name = 'Bout bas'
    sk, mv = sk_uv(cb, 'Plaque dome', g)
    arc = sk.sketchCurves.sketchArcs.addByThreePoints(mv(a, H), mv(0, H + hd), mv(-a, H))
    sk.sketchCurves.sketchLines.addByTwoPoints(arc.startSketchPoint, arc.endSketchPoint)
    extrude(cb, sk.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation, 'x_embout', 'e_bouchon', name='Plaque dome', bodies=[blk])
    blk.appearance = noir
    M = mirror_matrix(design)
    root.occurrences.addExistingComponent(comp, M)
    root.occurrences.addExistingComponent(cb, M)
    for o in root.occurrences:
        o.isGrounded = True
        if o.component.name in ('Support_H', 'Couvercle', 'Extension_ABS'): o.isLightBulbOn = False
    if design.snapshots.hasPendingSnapshot: design.snapshots.add()
    print('boitier V3.2 ok')
