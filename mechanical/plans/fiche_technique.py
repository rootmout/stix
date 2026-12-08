"""Génère la fiche technique PDF de la barre LED (prototype V3.2) à partir des rendus Fusion.

Usage : ~/.venvs/cad/bin/python -I mechanical/plans/fiche_technique.py
Sortie : mechanical/plans/fiche-technique-barre-led-V3.2.pdf (A4, 200 dpi, 3 pages)
Cotes : modèle Fusion « bareled » au 2026-12-03 ; électrique : DESIGN.md + mesures vendeur BTF.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
R3D = HERE.parent / '3d'
OUT = HERE / 'fiche-technique-barre-led-V3.2.pdf'
W, H = 1654, 2339            # A4 à 200 dpi
M = 110                      # marge
BLUE = (11, 83, 148); GREY = (90, 90, 90); LIGHT = (232, 236, 242); DARK = (30, 30, 30); RED = (190, 40, 40)

def F(sz, bold=False):
    p = '/System/Library/Fonts/Supplemental/Arial Bold.ttf' if bold else '/System/Library/Fonts/Supplemental/Arial.ttf'
    try:
        return ImageFont.truetype(p, sz)
    except Exception:
        return ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', sz)

def crop_render(path, pad=30):
    im = Image.open(path).convert('RGB')
    bg = im.getpixel((5, 5))
    px = im.load(); w, h = im.size
    xs, ys = [], []
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            r, g, b = px[x, y]
            if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 30:
                xs.append(x); ys.append(y)
    box = (max(min(xs) - pad, 0), max(min(ys) - pad, 0), min(max(xs) + pad, w), min(max(ys) + pad, h))
    return im.crop(box)

def fit(im, maxw, maxh):
    im = im.copy(); im.thumbnail((maxw, maxh), Image.LANCZOS); return im

def header(d, page, total):
    d.rectangle((0, 0, W, 150), fill=BLUE)
    d.text((M, 38), 'Barre LED 48 V — RGBW Wi-Fi', fill='white', font=F(48, True))
    d.text((M, 100), 'Fiche technique — prototype V3.2 — décembre 2026 — valeurs provisoires', fill=(220, 230, 245), font=F(24))
    d.text((W - M - 120, 100), f'{page} / {total}', fill='white', font=F(24))

def footer(d):
    d.line((M, H - 90, W - M, H - 90), fill=(200, 200, 200), width=2)
    d.text((M, H - 78), 'Cotes issues du modèle 3D (profilé estimé d\'après le plan vendeur JC-2518-2, à confirmer au pied à coulisse).', fill=GREY, font=F(18))
    d.text((M, H - 52), 'Consommations : mesures vendeur BTF (échantillon supposé 1 m) — à vérifier sur un prototype.', fill=GREY, font=F(18))

def section(d, y, title):
    d.text((M, y), title, fill=BLUE, font=F(34, True))
    d.line((M, y + 46, W - M, y + 46), fill=BLUE, width=3)
    return y + 66

def table(d, y, rows, cw=(560,), sz=24, zebra=True):
    for i, (k, v) in enumerate(rows):
        if zebra and i % 2 == 0:
            d.rectangle((M, y - 6, W - M, y + sz + 14), fill=LIGHT)
        d.text((M + 14, y), k, fill=DARK, font=F(sz, True))
        d.text((M + 14 + cw[0], y), v, fill=DARK, font=F(sz))
        y += sz + 22
    return y + 10

def arrow(d, x0, y0, x1, y1, col=RED, w=3):
    d.line((x0, y0, x1, y1), fill=col, width=w)
    import math
    for (xa, ya, xb, yb) in ((x0, y0, x1, y1), (x1, y1, x0, y0)):
        ang = math.atan2(yb - ya, xb - xa)
        for s in (0.45, -0.45):
            d.line((xa, ya, xa + 18 * math.cos(ang + s), ya + 18 * math.sin(ang + s)), fill=col, width=w)

def dim_h(d, x0, x1, y, text, col=RED, above=True, ext=None):
    if ext is not None:
        for x in (x0, x1): d.line((x, ext, x, y + (10 if ext < y else -10)), fill=col, width=1)
    arrow(d, x0, y, x1, y, col)
    f = F(24, True); tw = d.textlength(text, font=f)
    d.text(((x0 + x1) / 2 - tw / 2, y - 36 if above else y + 8), text, fill=col, font=f)

def dim_v(d, x, y0, y1, text, col=RED, left=False, ext=None):
    if ext is not None:
        for y in (y0, y1): d.line((ext, y, x + (10 if ext < x else -10), y), fill=col, width=1)
    arrow(d, x, y0, x, y1, col)
    f = F(24, True); tw = d.textlength(text, font=f)
    d.text((x - tw - 14 if left else x + 14, (y0 + y1) / 2 - 14), text, fill=col, font=f)

# ------------------------------------------------------------------ géométrie (mm, modèle Fusion)
X_EMB, X_ALU0, X_END = 4.0, 28.0, 1504.0
BOX = [(14, -2), (19, 15.9), (129, 15.9), (131.5, 7), (141, 7), (149.5, -2)]   # profil latéral boîtier (côté A)
Y_ALU_TOP, Y_ALU_BOT, Y_DOME = -2.0, -10.9, -19.1

pages = []

# ================================================================== PAGE 1
p = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(p)
header(d, 1, 4)
hero = fit(crop_render(R3D / 'bareledv3.2-1.png', 60), W - 2 * M, 760)
p.paste(hero, ((W - hero.width) // 2, 190))
y = 190 + hero.height + 30
whole = fit(crop_render(R3D / 'bareledv3.2-2.png', 20), W - 2 * M, 300)
x0 = (W - whole.width) // 2
p.paste(whole, (x0, y))
dim_h(d, x0 + 6, x0 + whole.width - 6, y + whole.height + 40, '1 500 mm (diffuseur, embouts compris)', above=False)
y += whole.height + 120
y = section(d, y, 'En bref')
y = table(d, y, [
    ('Longueur', '1 500 mm — profilé alu ≈ 1 450 mm + 2 embouts ABS de 24 mm'),
    ('Section du tube', '20 × 19 mm (profilé alu + diffuseur bombé)'),
    ('Boîtiers arrière', '2 (un par bout) — 135,5 × 20 × 17,9 mm au-dessus du profilé'),
    ('LED', 'WS2814 RGBW 12 V — 75 pixels (41 avant + 34 arrière)'),
    ('Alimentation', 'Bus 48 V DC (36–50 V), XT30 — chaînage jusqu\'à 5 barres'),
    ('Consommation max', '≈ 65 W par barre au 48 V (RGBW plein) — ≈ 1,4 A'),
    ('Pilotage', 'Wi-Fi 2,4 GHz, ESP32-C3 + WLED (Art-Net, sACN, appli WLED)'),
    ('Usage', 'Intérieur, spectacle / scène (IP20)'),
], cw=(420,))
footer(d); pages.append(p)

# ================================================================== PAGE 2 — dimensions
p = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(p)
header(d, 2, 4)
y = section(d, 190, 'Dimensions — extrémité de la barre (vue de côté)')
S = 8.0                                            # px / mm
ox = M + 120 - X_EMB * S; oy = y + 330             # origine : Y = 0 (dessous de la carte puissance)
X = lambda x: ox + x * S
Y = lambda yy: oy - yy * S
d.rectangle((X(X_ALU0), Y(Y_ALU_TOP), X(152), Y(Y_ALU_BOT)), fill=(60, 60, 60))            # alu
d.rectangle((X(X_EMB), Y(Y_ALU_TOP), X(X_ALU0), Y(Y_ALU_BOT)), fill=(25, 25, 25))           # embout ABS
d.rectangle((X(X_EMB + 1.6), Y(Y_ALU_BOT), X(152), Y(Y_DOME)), fill=(235, 232, 226), outline=(180, 180, 180))  # diffuseur
d.rectangle((X(X_EMB), Y(Y_ALU_BOT), X(X_EMB + 1.6), Y(Y_DOME)), fill=(25, 25, 25))
d.polygon([(X(x), Y(yy)) for x, yy in BOX], fill=(40, 40, 40))
for xs in range(46, 115, 4):                         # fentes d'aération
    d.rectangle((X(xs), Y(10.5), X(xs + 1.5), Y(5.5)), fill=(140, 140, 140))
d.rectangle((X(132.4), Y(11), X(137.6), Y(7)), fill=(230, 170, 40))                       # XT30
d.text((X(118), Y(Y_DOME) + 14), 'la barre continue → (1 500 mm au total)', fill=GREY, font=F(20))
# cotes
dim_h(d, X(14), X(149.5), Y(15.9) - 70, 'Boîtier arrière : 135,5 mm', ext=Y(15.9))
dim_h(d, X(19), X(129), Y(15.9) - 20, 'Capot plein : 110 mm')
dim_h(d, X(X_EMB), X(X_ALU0), Y(Y_DOME) + 60, 'Embout ABS 24 mm', above=False, ext=Y(Y_DOME))
dim_v(d, X(X_EMB) - 40, Y(15.9), Y(Y_DOME), '35 mm', left=True, ext=X(14))
dim_v(d, X(152) + 30, Y(15.9), Y(Y_ALU_TOP), '17,9 mm', ext=X(129))
dim_v(d, X(152) + 30, Y(Y_ALU_TOP), Y(Y_DOME), '17,1 mm', ext=X(152))
d.text((X(132), Y(7) - 60), 'XT30 (48 V)', fill=(170, 110, 0), font=F(22, True))
d.text((X(44), Y(15.9) + 14), 'Aération 17 fentes / flanc + 10 sur le dessus', fill='white', font=F(20))
y = Y(Y_DOME) + 140

y = section(d, y, 'Section du tube (vue en bout, au niveau du boîtier)')
S2 = 14.0
cx = M + 260; cy = y + 290
XZ = lambda z: cx + (z - 8) * S2
YY = lambda yy: cy - yy * S2
d.rectangle((XZ(-2), YY(15.9), XZ(18), YY(-2)), fill=(40, 40, 40))                          # boîtier
d.rectangle((XZ(-2), YY(-2), XZ(18), YY(-10.9)), fill=(60, 60, 60))                           # alu
d.chord((XZ(-2), YY(-10.9) - 8.2 * S2, XZ(18), YY(-10.9) + 8.2 * S2), 0, 180, fill=(235, 232, 226), outline=(160, 160, 160))
d.rectangle((XZ(0), YY(1.6), XZ(16), YY(0)), fill=(60, 140, 80))                              # carte puissance
d.rectangle((XZ(0), YY(11.2), XZ(16), YY(9.6)), fill=(60, 140, 80))                           # carte contrôle
dim_h(d, XZ(-2), XZ(18), YY(-19.1) + 40, '20 mm', above=False)
dim_v(d, XZ(18) + 40, YY(15.9), YY(-2), '17,9', ext=XZ(18))
dim_v(d, XZ(18) + 40, YY(-2), YY(-10.9), '8,9', ext=XZ(18))
dim_v(d, XZ(18) + 40, YY(-10.9), YY(-19.1), '8,2', ext=XZ(18))
tx = cx + 340
legend = [((40, 40, 40), 'Boîtier arrière (ABS / ASA imprimé)'), ((60, 60, 60), 'Profilé aluminium JC-2518-2'),
          ((235, 232, 226), 'Diffuseur avant bombé (1 500 mm)'), ((60, 140, 80), 'Cartes puissance (bas) et contrôle (haut)')]
for i, (c, t) in enumerate(legend):
    d.rectangle((tx, y + 40 + i * 52, tx + 34, y + 70 + i * 52), fill=c, outline=(120, 120, 120))
    d.text((tx + 50, y + 40 + i * 52), t, fill=DARK, font=F(24))
d.text((tx, y + 270), 'Hauteur : 17,9 mm de boîtier + 17,1 mm de tube = 35 mm', fill=DARK, font=F(24, True))
d.text((tx, y + 310), 'Hors boîtiers, le tube fait 20 × 19 mm.', fill=GREY, font=F(22))
y = cy + 19.1 * S2 + 110
side = fit(crop_render(R3D / 'bareledv3.2-3.png', 20), W - 2 * M, H - y - 140)
p.paste(side, ((W - side.width) // 2, int(y)))
footer(d); pages.append(p)

# ================================================================== PAGE 3 — électrique
p = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(p)
header(d, 3, 4)
y = section(d, 190, 'Alimentation')
y = table(d, y, [
    ('Tension d\'entrée', '48 V DC nominal (bus 36–50 V, démarrage au-dessus de ~36 V)'),
    ('Connecteurs', 'XT30 femelle (vertical) + pastilles fil 1 mm² pour le bus traversant'),
    ('Chaînage', 'Jusqu\'à 5 barres par alimentation (≈ 7 A sur le bus de la 1re barre)'),
    ('Protections', 'Fusible 2 A temporisé, TVS 48 V, inversion de polarité, démarrage doux'),
    ('Conversion', '2 convertisseurs 48 V → 12 V (un par bout), ~85–90 % de rendement'),
    ('Alim. conseillée', '48 V, ≥ 80 W par barre — ≥ 400 W pour 5 barres'),
], cw=(420,))
y = section(d, y, 'Éclairage')
y = table(d, y, [
    ('Ruban', 'BTF-Lighting WS2814, 12 V, RGBW, 84 LED/m (3 LED par pixel)'),
    ('Pixels', '75 par barre : 41 à l\'avant (1 464 mm) + 34 à l\'arrière (1 214 mm)'),
    ('Pas des pixels', '35,7 mm'),
    ('Blanc', '≈ 6 300 K, IRC 93'),
    ('Flux (mesure vendeur)', 'Blanc seul ≈ 405 lm/m — RGB ≈ 497 lm/m'),
    ('Flux par barre (est.)', 'Blanc seul ≈ 1 080 lm (avant 590 + arrière 490)'),
    ('Résolution', '8 bits par canal (RGBW)'),
], cw=(420,))
y = section(d, y, 'Consommation (estimée, par barre)')
y = table(d, y, [
    ('RGBW à fond', '≈ 59 W LED → ≈ 65 W au 48 V (≈ 1,4 A)'),
    ('Blanc RGB (R+V+B)', '≈ 43 W LED → ≈ 48 W au 48 V'),
    ('Une seule couleur', '≈ 16 W LED → ≈ 20 W au 48 V'),
    ('Veille (LED éteintes)', '≈ 1,5–2 W (Wi-Fi actif)'),
    ('Par carte (12 V)', '≈ 2,5 A max (limite du convertisseur ≈ 3,1 A)'),
    ('5 barres en chaîne', '≈ 325 W max (≈ 6,8 A au 48 V)'),
], cw=(420,))
y = section(d, y, 'Pilotage et électronique')
y = table(d, y, [
    ('Contrôleur', 'ESP32-C3 (module MINI-1, antenne intégrée dans l\'embout ABS)'),
    ('Réseau', 'Wi-Fi 2,4 GHz — firmware WLED : Art-Net, sACN (E1.31), DDP, appli WLED'),
    ('Sorties data', '2 (ruban avant, ruban arrière), niveau 5 V'),
    ('Programmation', 'USB-C interne (boîtier ouvert), mises à jour OTA par Wi-Fi'),
    ('Refroidissement', 'Convertisseur plaqué sur l\'alu (pad thermique) + aérations'),
    ('Pertes', '≈ 2,5–3 W par carte à pleine puissance'),
], cw=(420,))
footer(d); pages.append(p)


# ================================================================== PAGE 4 — installation / fixation
p = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(p)
header(d, 4, 4)
BAR = (70, 70, 70); BOXC = (30, 30, 30); CABLE = (90, 120, 220); C48 = (235, 160, 20); STRIP = (120, 170, 120)

def bar_h(x0, x1, yb, boxes=True):
    """barre horizontale vue de face : tube + boîtiers arrière aux deux bouts (au-dessus)."""
    d.rectangle((x0, yb, x1, yb + 22), fill=BAR)
    d.rectangle((x0, yb + 22, x1, yb + 34), fill=(235, 232, 226), outline=(170, 170, 170))
    if boxes:
        for bx in (x0 + 8, x1 - 98):
            d.rectangle((bx, yb - 24, bx + 90, yb), fill=BOXC)

def screw(x, y):
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(200, 200, 200), outline=(60, 60, 60), width=2)

def eye(x, y):
    d.ellipse((x - 11, y - 30, x + 11, y - 8), outline=CABLE, width=4); d.line((x, y - 8, x, y), fill=(60, 60, 60), width=4)

y = section(d, 190, 'Points de fixation')
y = table(d, y, [
    ('Inserts', '2 inserts filetés sur chaque boîtier arrière, juste derrière la carte de contrôle'),
    ('Taille de vis', 'à définir (M3 envisagé)'),
    ('Orientation', 'Boîtiers vers le haut, diffuseur vers le bas / le public'),
    ('Antenne Wi-Fi', 'Dans l\'embout côté contrôleur : en vertical, ce bout en HAUT'),
], cw=(420,))

# --- 1 : suspension simple
y = section(d, y + 10, '1. Suspension au plafond — une vis par boîtier')
yc = y + 20
d.line((M, yc, W - M, yc), fill=(120, 120, 120), width=4)
for xs in range(M, W - M, 40): d.line((xs, yc, xs - 18, yc - 18), fill=(150, 150, 150), width=2)
yb = yc + 170
xa0, xa1, xb0, xb1 = M + 40, M + 690, M + 730, W - M - 40
bar_h(xa0, xa1, yb); bar_h(xb0, xb1, yb)
for bx in (xa0 + 53, xa1 - 53, xb0 + 53, xb1 - 53):
    eye(bx, yb - 24); d.line((bx, yc, bx, yb - 54), fill=CABLE, width=3)
d.arc((xa1 - 70, yb - 120, xb0 + 70, yb - 20), 180, 360, fill=C48, width=5)
d.text(((xa1 + xb0) / 2 + 60, yb - 150), 'câble XT30 48 V', fill=(170, 110, 0), font=F(22, True))
d.text((M, yb + 60), 'Une vis à œil dans un des deux inserts de chaque boîtier, élingue ou câble acier vers le plafond.', fill=DARK, font=F(24))
d.text((M, yb + 96), 'Les barres se chaînent par un câble XT30 mâle-mâle entre boîtiers voisins.', fill=DARK, font=F(24))
y = yb + 160

# --- 2 : languette d'alignement
y = section(d, y, '2. Alignement de deux barres — languette plastique + deux vis')
yb = y + 170
xa0, xa1, xb0, xb1 = M + 140, M + 690, M + 714, W - M - 140
bar_h(xa0, xa1, yb); bar_h(xb0, xb1, yb)
d.rectangle((xa1 - 98, yb - 40, xb0 + 98, yb - 24), fill=STRIP, outline=(70, 120, 70))
for bx in (xa1 - 75, xa1 - 30, xb0 + 30, xb0 + 75): screw(bx, yb - 32)
eye((xa1 + xb0) / 2, yb - 40); d.line(((xa1 + xb0) / 2, yb - 70, (xa1 + xb0) / 2, yb - 120), fill=CABLE, width=3)
d.text(((xa1 + xb0) / 2 + 24, yb - 115), 'languette plastique', fill=(60, 120, 60), font=F(22, True))
d.text((M, yb + 60), 'La languette relie les boîtiers de deux barres voisines : les deux vis de chaque boîtier', fill=DARK, font=F(24))
d.text((M, yb + 96), 'assurent l\'alignement bout à bout. Suspension possible depuis la languette.', fill=DARK, font=F(24))
y = yb + 160

# --- 3 : support au sol
y = section(d, y, '3. Pied au sol — barre verticale')
yt = y + 20; ybot = yt + 430
xv = M + 330
d.rectangle((xv, yt, xv + 22, ybot), fill=BAR)
d.rectangle((xv - 12, yt, xv, ybot), fill=(235, 232, 226), outline=(170, 170, 170))
d.rectangle((xv + 22, yt + 6, xv + 46, yt + 96), fill=BOXC)
d.rectangle((xv + 22, ybot - 96, xv + 46, ybot - 6), fill=BOXC)
d.rectangle((xv + 46, ybot - 110, xv + 62, ybot + 20), fill=STRIP, outline=(70, 120, 70))
for yy in (ybot - 80, ybot - 34): screw(xv + 54, yy)
d.polygon([(xv - 120, ybot + 50), (xv + 200, ybot + 50), (xv + 170, ybot + 20), (xv - 90, ybot + 20)], fill=(110, 110, 110))
d.line((M, ybot + 50, M + 700, ybot + 50), fill=(120, 120, 120), width=4)
d.text((xv + 70, yt + 20), '← embout avec antenne EN HAUT', fill=RED, font=F(22, True))
d.text((xv + 80, ybot - 120), 'languette verticale du pied', fill=(60, 120, 60), font=F(22, True))
d.text((xv + 80, ybot - 90), '(2 vis dans les inserts du boîtier du bas)', fill=DARK, font=F(22))
tx = M + 820
for i, line in enumerate(['Même principe : le pied porte une languette', 'verticale vissée sur les deux inserts', 'du boîtier du bas.', '',
                          'Monter la barre avec l\'embout contenant', 'la carte de contrôle (antenne Wi-Fi)', 'en haut, loin du sol.']):
    d.text((tx, yt + 60 + i * 38), line, fill=DARK, font=F(24))
footer(d); pages.append(p)

pages[0].save(OUT, save_all=True, append_images=pages[1:], resolution=200)
print('OK', OUT)
