# Lecture d'un chemin SVG absolu (M, L, H, V, Q, C, Z) en contours de points ; les courbes sont découpées en segments.
import re
def contours(d, nseg=8):
    toks = re.findall(r'[MLHVQCZmlhvqcz]|-?\d*\.?\d+(?:e-?\d+)?', d)
    out, cur, i, cmd, x, y = [], [], 0, None, 0.0, 0.0
    num = lambda: float(toks[i])
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in 'Zz':
                if cur: out.append(cur); cur = []
            continue
        if cmd == 'M':
            if cur: out.append(cur)
            x, y = float(toks[i]), float(toks[i+1]); i += 2; cur = [(x, y)]; cmd = 'L'
        elif cmd == 'L': x, y = float(toks[i]), float(toks[i+1]); i += 2; cur.append((x, y))
        elif cmd == 'H': x = float(toks[i]); i += 1; cur.append((x, y))
        elif cmd == 'V': y = float(toks[i]); i += 1; cur.append((x, y))
        elif cmd == 'Q':
            cx, cy, ex, ey = map(float, toks[i:i+4]); i += 4
            for k in range(1, nseg + 1):
                u = k / nseg; cur.append(((1-u)**2*x + 2*(1-u)*u*cx + u*u*ex, (1-u)**2*y + 2*(1-u)*u*cy + u*u*ey))
            x, y = ex, ey
        elif cmd == 'C':
            c1x, c1y, c2x, c2y, ex, ey = map(float, toks[i:i+6]); i += 6
            for k in range(1, nseg + 1):
                u = k / nseg; v = 1 - u
                cur.append((v**3*x + 3*v*v*u*c1x + 3*v*u*u*c2x + u**3*ex, v**3*y + 3*v*v*u*c1y + 3*v*u*u*c2y + u**3*ey))
            x, y = ex, ey
        else: raise ValueError('commande SVG non gérée : %s' % cmd)
    if cur: out.append(cur)
    # points consécutifs identiques retirés
    return [[p for j, p in enumerate(c) if j == 0 or abs(p[0]-c[j-1][0]) + abs(p[1]-c[j-1][1]) > 1e-6] for c in out]
def area(c): return sum(c[i-1][0]*c[i][1] - c[i][0]*c[i-1][1] for i in range(len(c))) / 2
def inside(p, c):
    x, y = p; r = False
    for i in range(len(c)):
        (x1, y1), (x2, y2) = c[i-1], c[i]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): r = not r
    return r
