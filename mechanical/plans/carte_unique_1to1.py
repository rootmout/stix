#!/usr/bin/env python3
"""Planche A4 paysage à l'échelle 1:1 : étude « carte unique plaquée dans la gouttière arrière ».

- Coupe du profilé (cotes relevées sur le dessin fabricant 20 x 19,02, ~±0,1 mm) en 1:1 et agrandie x4,
  avec la carte plaquée sous la cloison, les pattes arrière à retirer, la vis tête côté avant.
- Vue de dessus de la carte unique 130 x 16 mm (4 couches, une face) + antenne MINI-1 en débord,
  2 trous M2,5 sur l'axe (au quart / trois quarts, sans éviter les zones chaudes), variante 140 mm (2 couches).

PDF écrit à la main (pas de dépendance) : l'unité du flux est le millimètre, origine en bas à gauche.
Usage : python3 carte_unique_1to1.py  ->  carte-unique-1to1.pdf à côté du script.
"""
import math
import os

MM = 72.0 / 25.4
PAGE_W, PAGE_H = 297.0, 210.0

ops = []          # flux de dessin (unités : mm)


def col(rgb, stroke=False):
    r, g, b = rgb
    ops.append(f"{r:.3f} {g:.3f} {b:.3f} {'RG' if stroke else 'rg'}")


def lw(w):
    ops.append(f"{w:.3f} w")


def dash(on=None, off=None):
    ops.append(f"[{on:.2f} {off:.2f}] 0 d" if on else "[] 0 d")


def path(pts, close=True):
    x, y = pts[0]
    s = [f"{x:.3f} {y:.3f} m"] + [f"{x:.3f} {y:.3f} l" for x, y in pts[1:]]
    if close:
        s.append("h")
    ops.append(" ".join(s))


def poly(pts, fill=None, stroke=None, w=0.15):
    if fill:
        col(fill)
    if stroke:
        col(stroke, True)
        lw(w)
    path(pts)
    ops.append("B" if fill and stroke else ("f" if fill else "S"))


def rect(x0, y0, x1, y1, **kw):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **kw)


def line(x0, y0, x1, y1, color=(0, 0, 0), w=0.15):
    col(color, True)
    lw(w)
    ops.append(f"{x0:.3f} {y0:.3f} m {x1:.3f} {y1:.3f} l S")


def circle(cx, cy, r, fill=None, stroke=None, w=0.15):
    k = 0.5523 * r
    if fill:
        col(fill)
    if stroke:
        col(stroke, True)
        lw(w)
    ops.append(
        f"{cx + r:.3f} {cy:.3f} m "
        f"{cx + r:.3f} {cy + k:.3f} {cx + k:.3f} {cy + r:.3f} {cx:.3f} {cy + r:.3f} c "
        f"{cx - k:.3f} {cy + r:.3f} {cx - r:.3f} {cy + k:.3f} {cx - r:.3f} {cy:.3f} c "
        f"{cx - r:.3f} {cy - k:.3f} {cx - k:.3f} {cy - r:.3f} {cx:.3f} {cy - r:.3f} c "
        f"{cx + k:.3f} {cy - r:.3f} {cx + r:.3f} {cy - k:.3f} {cx + r:.3f} {cy:.3f} c h "
        + ("B" if fill and stroke else ("f" if fill else "S")))


def text(x, y, s, size=3.0, color=(0, 0, 0), bold=False, anchor="l", rot=0):
    """Texte en Helvetica (WinAnsi). anchor l/c/r approximatif (largeur moyenne 0,5 em)."""
    w = 0.5 * size * len(s)
    dx = {"l": 0, "c": -w / 2, "r": -w}[anchor]
    for a, b in (("≈", "~"), ("≥", ">="), ("→", "->")):
        s = s.replace(a, b)
    raw = s.encode("cp1252")
    esc = raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")
    col(color)
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    tx = x + dx * c
    ty = y + dx * sn
    ops.append((f"BT /{'F2' if bold else 'F1'} {size:.2f} Tf {c:.4f} {sn:.4f} {-sn:.4f} {c:.4f} {tx:.3f} {ty:.3f} Tm (").encode("latin-1")
               + esc + b") Tj ET")


def hatch(x0, y0, x1, y1, step=0.6, color=(0.8, 0.1, 0.1), w=0.08):
    """Hachures à 45° dans un rectangle."""
    col(color, True)
    lw(w)
    ops.append(f"q {x0:.3f} {y0:.3f} {x1 - x0:.3f} {y1 - y0:.3f} re W n")
    t = -(y1 - y0)
    while t < (x1 - x0):
        ops.append(f"{x0 + t:.3f} {y0:.3f} m {x0 + t + (y1 - y0):.3f} {y1:.3f} l S")
        t += step
    ops.append("Q")


def dim_h(x0, x1, y, label, size=2.4, color=(0.2, 0.2, 0.2), w=0.12, ext_from=None):
    line(x0, y, x1, y, color, w)
    for x in (x0, x1):
        line(x, y - 1.0, x, y + 1.0, color, w)
        if ext_from is not None:
            line(x, ext_from, x, y, (0.6, 0.6, 0.6), 0.06)
    text((x0 + x1) / 2, y + 0.8, label, size, color, anchor="c")


def dim_v(x, y0, y1, label, size=2.4, color=(0.2, 0.2, 0.2), w=0.12, side="r"):
    line(x, y0, x, y1, color, w)
    for y in (y0, y1):
        line(x - 1.0, y, x + 1.0, y, color, w)
    if side == "r":
        text(x + 1.2, (y0 + y1) / 2 - size / 3, label, size, color)
    else:
        text(x - 1.2, (y0 + y1) / 2 - size / 3, label, size, color, anchor="r")


# ---------------------------------------------------------------- géométrie du profilé
# repère : x 0..20 (largeur), y 0 = dessous du diffuseur arrière, y 19,02 = sommet du dôme
ALU = (0.35, 0.35, 0.38)
DIFF_AR = (0.25, 0.35, 0.85)
DOME = (0.35, 0.75, 0.35)
PCB = (0.15, 0.55, 0.25)
PAD = (0.95, 0.75, 0.55)
RUBAN = (0.98, 0.65, 0.1)
VIS = (0.85, 0.15, 0.15)
Y_CL_BAS, Y_CL_HAUT = 5.0, 6.0          # cloison (≈ 1,0 mm)
E_PAD, E_PCB = 0.5, 1.6
LARG_PCB = 15.6                          # entre les jambes arrière (16,0 au dessin) moins 0,2 de jeu par côté


def mirror(pts):
    return [(20.0 - x, y) for x, y in pts]


def profile(ox, oy, s, labels=False):
    T = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    R = lambda x0, y0, x1, y1: T([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    w = 0.12 if s > 1 else 0.06
    # diffuseur arrière d'origine (remplacé par la pièce ABS au droit de la carte) : contour pointillé
    dash(0.8, 0.6) if s > 1 else dash(0.4, 0.3)
    poly(T([(0, 0), (20, 0), (20, 4.9), (19.23, 4.9), (19.23, 0.75), (0.77, 0.75), (0.77, 4.9), (0, 4.9)]),
         stroke=DIFF_AR, w=w)
    dash()
    # dôme
    cx, cy, R1, R0 = 10.0, 8.68, 10.34, 9.54
    a0 = math.degrees(math.asin((11.3 - cy) / R1))
    arc_o = [(cx + R1 * math.cos(math.radians(a)), cy + R1 * math.sin(math.radians(a)))
             for a in [a0 + (180 - 2 * a0) * i / 60 for i in range(61)]]
    arc_i = [(cx + R0 * math.cos(math.radians(a)), cy + R0 * math.sin(math.radians(a)))
             for a in [180 - a0 - (180 - 2 * a0) * i / 60 for i in range(61)]]
    poly(T(arc_o + arc_i), fill=DOME)
    for side in (lambda p: p, mirror):
        poly(T(side([(0.85, 8.8), (1.74, 8.8), (1.74, 11.4), (0.85, 11.4)])), fill=DOME)
    # alu
    for side in (lambda p: p, mirror):
        for x0, y0, x1, y1 in [(0, 6.0, 1.1, 8.1), (0, 8.1, 2.5, 8.6), (0, 8.6, 0.75, 10.7),
                               (0.75, 9.7, 1.06, 10.6), (1.1, 1.87, 2.0, 5.0), (0.85, 3.5, 1.1, 4.2)]:
            poly(T(side([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])), fill=ALU)
    rect(*T([(0, Y_CL_BAS)])[0], *T([(20, Y_CL_HAUT)])[0], fill=ALU)
    for xr in (5.5, 14.5):
        poly(T([(xr - 0.45, Y_CL_HAUT), (xr + 0.45, Y_CL_HAUT), (xr, Y_CL_HAUT + 0.35)]), fill=ALU)
    # pattes arrière à retirer (hachures rouges)
    for xa, xb in ((2.0, 3.79), (16.21, 18.0)):
        (X0, Y0), (X1, Y1) = T([(xa, 1.87)])[0], T([(xb, 2.64)])[0]
        rect(X0, Y0, X1, Y1, stroke=VIS, w=w)
        hatch(X0, Y0, X1, Y1, step=0.5 if s > 1 else 0.25, color=VIS, w=0.05)
    # pad + carte plaquée sous la cloison
    xp0, xp1 = 10 - LARG_PCB / 2, 10 + LARG_PCB / 2
    yp_pad = Y_CL_BAS - E_PAD
    yp_bas = yp_pad - E_PCB
    rect(*T([(xp0 + 0.8, yp_pad)])[0], *T([(xp1 - 0.8, Y_CL_BAS)])[0], fill=PAD)
    rect(*T([(xp0, yp_bas)])[0], *T([(xp1, yp_pad)])[0], fill=PCB)
    # ruban avant posé sur les nervures, vis tête côté avant
    rect(*T([(4.0, 6.35)])[0], *T([(16.0, 6.65)])[0], fill=RUBAN)
    poly(R(10 - 2.25, Y_CL_HAUT, 10 + 2.25, Y_CL_HAUT + 0.6), stroke=VIS, w=w)
    dash(0.6, 0.4) if s > 1 else dash(0.3, 0.2)
    poly(R(10 - 1.25, yp_bas - 3.5, 10 + 1.25, Y_CL_HAUT), stroke=VIS, w=w)
    dash()
    if labels:
        L = lambda x, y: T([(x, y)])[0]
        sz = 2.3
        # repères + légendes à droite
        items = [
            ((19.6, 15.5), "Dôme (diffuseur avant)", DOME),
            ((19.6, 10.2), "Flanc alu + clip du dôme", ALU),
            ((16.0, 6.5), "Ruban avant (12 mm) sur les nervures", RUBAN),
            ((12.25, 6.3), "Tête de vis côté avant (~0,6 mm sous le ruban)", VIS),
            ((19.5, 5.5), "Cloison alu ≈ 1,0 mm", ALU),
            ((17.0, 4.75), "Pad thermique 0,5 mm (hypothèse)", PAD),
            ((17.8, 3.7), "Carte 1,6 mm, 15,6 de large (16,0 entre jambes)", PCB),
            ((17.1, 2.25), "Pattes arrière à retirer", VIS),
            ((19.6, 0.4), "Diffuseur arrière d'origine (remplacé par l'ABS ici)", DIFF_AR),
        ]
        ys = [oy + v * s for v in (17.5, 13.8, 11.4, 9.5, 7.6, 5.7, 3.8, 1.9, 0.0)]
        xl = ox + 20 * s + 8
        for ((px, py), lab, c), yl in zip(items, ys):
            X, Y = L(px, py)
            line(X, Y, xl - 1, yl + 0.8, (0.45, 0.45, 0.45), 0.08)
            circle(X, Y, 0.35, fill=c)
            text(xl, yl, lab, sz)
        # cotes clés
        dim_h(*[L(x, 0)[0] for x in (2.0, 18.0)], oy - 4, "16,0 entre jambes arrière", 2.2, ext_from=oy + 1.87 * s)
        dim_v(ox - 4, L(0, yp_bas)[1], L(0, 0.75)[1], "≈ 2,1", 2.2, side="l")
        dim_v(ox - 4, L(0, 1.87)[1], L(0, Y_CL_BAS)[1], "3,1", 2.2, side="l")
        text(ox - 4, oy - 9.5, "~2,1 mm entre la carte et le fond du diffuseur d'origine : les composants",
             2.1, (0.3, 0.3, 0.3))
        text(ox - 4, oy - 12.3, "(MINI-1 2,4 / USB-C 3,2 / L101 3,8 / C401 10,2 / XT30 11) dépassent → la pièce ABS sort du profilé.",
             2.1, (0.3, 0.3, 0.3))


# ---------------------------------------------------------------- page
text(12, 199, "Barre LED — étude « carte unique plaquée dans la gouttière arrière »", 5.0, bold=True)
text(12, 193, "Échelle 1:1 sauf mention. Imprimer en « taille réelle / 100 % » (sans ajustement à la page) puis vérifier la barre de 50 mm.",
     2.8, (0.3, 0.3, 0.3))

# coupe 1:1
OX1, OY1 = 22.0, 150.0
text(OX1 - 4, OY1 + 26, "Coupe 1:1", 3.2, bold=True)
profile(OX1, OY1, 1.0)
dim_h(OX1, OX1 + 20, OY1 - 3, "20", 2.2)
dim_v(OX1 + 23, OY1, OY1 + 19.02, "19,02", 2.2)

# coupe x4
OX4, OY4 = 60.0, 104.0
text(OX4, OY4 + 81, "Même coupe agrandie x4 (PAS à l'échelle 1:1)", 3.2, bold=True)
profile(OX4, OY4, 4.0, labels=True)

# ---------------------------------------------------------------- vue de dessus de la carte 1:1
BX0, BY0, BL, BW = 40.0, 38.0, 130.0, 16.0
BY1 = BY0 + BW
YC = BY0 + BW / 2
text(12, BY1 + 14, "Carte unique — vue de dessus 1:1 : 130 x 16 mm (4 couches, composants sur une seule face)",
     3.2, bold=True)
# variante 2 couches (140 mm) en pointillé
dash(1.0, 0.8)
rect(BX0, BY0, BX0 + 140, BY1, stroke=(0.5, 0.5, 0.5), w=0.15)
dash()
text(BX0 + 140 + 1.5, YC - 1, "140 mm si 2 couches", 2.4, (0.45, 0.45, 0.45))
# carte
rect(BX0, BY0, BX0 + BL, BY1, fill=(0.86, 0.94, 0.86), stroke=PCB, w=0.3)
# zones indicatives
zones = [("MINI-1", 11.5), ("ESP, boutons", 7), ("USB-C", 10), ("Niveaux + LDO", 10), ("Buck 5 V", 13),
         ("J601 ruban AV", 8), ("Buck 12 V — zone chaude / pad", 30), ("Entrée 48 V", 10), ("C401", 11),
         ("XT30 + J402", 8), ("J602 AR", 5)]
k = BL / sum(z[1] for z in zones)
x = BX0
for i, (lab, l) in enumerate(zones):
    x1 = x + l * k
    if lab.startswith("Buck 12 V"):
        hatch(x, BY0, x1, BY1, step=1.2, color=(0.85, 0.3, 0.2), w=0.08)
    if i:
        dash(0.6, 0.6)
        line(x, BY0, x, BY1, (0.55, 0.6, 0.55), 0.1)
        dash()
    ty = BY1 + 2.0 + (4.0 if i % 2 else 0.0)
    line((x + x1) / 2, BY1, (x + x1) / 2, ty - 0.5, (0.6, 0.6, 0.6), 0.06)
    text((x + x1) / 2, ty, lab, 2.3, (0.25, 0.25, 0.25), anchor="c")
    x = x1
# module MINI-1 + antenne en débord
rect(BX0 - 5.4, YC - 6.6, BX0 + 11.2, YC + 6.6, stroke=(0.2, 0.2, 0.2), w=0.2)
rect(BX0 - 5.4, YC - 6.6, BX0, YC + 6.6, fill=(0.95, 0.82, 0.3), stroke=(0.6, 0.45, 0.0), w=0.15)
text(BX0 - 2.7, YC - 1.0, "ANT", 2.2, (0.4, 0.3, 0.0), anchor="c", rot=90)
# début de l'alu à ≥ 15 mm de l'antenne
xa = BX0 + 15.0
dash(1.2, 0.8)
line(xa, BY0 - 9, xa, BY1 + 1, (0.2, 0.2, 0.25), 0.2)
dash()
text(xa + 1.0, BY0 - 9.0, "début de l'alu (≥ 15 mm de l'antenne) →", 2.4, (0.2, 0.2, 0.25))
text(xa - 1.0, BY0 - 9.0, "<- dans l'embout ABS", 2.4, (0.2, 0.2, 0.25), anchor="r")
# trous M2,5 sur l'axe, au quart et aux trois quarts (sans éviter les zones chaudes)
for xh in (BX0 + BL / 4, BX0 + 3 * BL / 4):
    dash(0.5, 0.4)
    circle(xh, YC, 3.25, stroke=VIS, w=0.12)
    dash()
    circle(xh, YC, 1.35, fill=(1, 1, 1), stroke=VIS, w=0.2)
    line(xh - 2, YC, xh + 2, YC, VIS, 0.06)
    line(xh, YC - 2, xh, YC + 2, VIS, 0.06)
# cotes
dim_h(BX0, BX0 + BL, BY0 - 4.5, "130")
dim_h(BX0 - 5.4, BX0, BY0 - 4.5, "5,4")
dim_h(BX0, BX0 + BL / 4, BY0 - 13.5, f"{BL / 4:.1f}".replace(".", ","))
dim_h(BX0 + BL / 4, BX0 + 3 * BL / 4, BY0 - 13.5, f"{BL / 2:.1f}".replace(".", ","))
dim_v(BX0 + BL + 4, BY0, BY1, "16")
text(BX0 + BL / 4 + 4.2, YC + 3.6, "Ø 2,7 (M2,5) + Ø 6,5 libre", 2.2, VIS)

# barre de contrôle 50 mm
CX, CY = 205.0, 6.0
rect(CX, CY, CX + 50, CY + 1.2, fill=(0, 0, 0))
for i in range(6):
    line(CX + 10 * i, CY - 1.0, CX + 10 * i, CY + 2.2, (0, 0, 0), 0.15)
text(CX + 25, CY + 2.8, "50 mm — à vérifier à la règle", 2.6, anchor="c")
text(12, 6.0, "Profilé : cotes relevées sur le dessin fabricant (~±0,1 mm), à confirmer au pied à coulisse. "
     "Zones de la carte : estimation, pas un placement.", 2.3, (0.4, 0.4, 0.4))

# ---------------------------------------------------------------- écriture du PDF
content = b"q %.6f 0 0 %.6f 0 0 cm\n" % (MM, MM)
content += b"\n".join(o if isinstance(o, bytes) else o.encode("latin-1") for o in ops) + b"\nQ\n"
objs = [
    b"<< /Type /Catalog /Pages 2 0 R >>",
    b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.3f %.3f] /Contents 4 0 R "
    b"/Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>" % (PAGE_W * MM, PAGE_H * MM),
    b"<< /Length %d >>\nstream\n" % len(content) + content + b"endstream",
    b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
]
out = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
offs = []
for i, o in enumerate(objs, 1):
    offs.append(len(out))
    out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
xref = len(out)
out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
out += b"".join(b"%010d 00000 n \n" % o for o in offs)
out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "carte-unique-1to1.pdf")
open(dst, "wb").write(out)
print(dst)
