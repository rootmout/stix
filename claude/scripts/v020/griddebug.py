import sys, json
sys.argv = ['gridroute.py', sys.argv[1], sys.argv[2], sys.argv[3]]
src = open('gridroute.py').read().split("for c in json.load(open(SPEC)):")[0]
exec(src)
from collections import deque
c = json.load(open(SPEC))[int(sys.argv[3])]
blk, vblk = build(c['net'], c.get('w', 0.2), c.get('open', []))
free_around(blk, vblk, c['a'][0], c['a'][1], c['a'][2], c.get('ra', 0.5))
free_around(blk, vblk, c['b'][0], c['b'][1], c['b'][2], c.get('rb', 0.5))
if 'novia_x' in c:
    xa, xb = c['novia_x']; kr = c.get('via_keep', 0)
    for i in range(max(0, int((xa - X0) / G)), min(NX, int((xb - X0) / G) + 1)):
        for j in range(NY):
            x, y = X0 + i * G, Y0 + j * G
            if any(math.hypot(x - e[0], y - e[1]) < kr for e in (c['a'], c['b'])): continue
            vblk[i * NY + j] = 1
def reach(pt):
    si, sj = int(round((pt[0]-X0)/G)), int(round((pt[1]-Y0)/G))
    seen = {(si, sj, pt[2])}; q = deque(seen)
    while q:
        i, j, L = q.popleft()
        for di, dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            n = (i+di, j+dj, L)
            if 0 <= n[0] < NX and 0 <= n[1] < NY and not blk[L][n[0]*NY+n[1]] and n not in seen:
                seen.add(n); q.append(n)
        if not vblk[i*NY+j]:
            n = (i, j, 'B' if L == 'F' else 'F')
            if n not in seen: seen.add(n); q.append(n)
    return seen
ra, rb = reach(c['a']), reach(c['b'])
# image : 2 bandes (F en haut, B en bas), x 100-150
xmax = int((150 - X0) / G)
W, H = xmax, NY * 2 + 4
img = bytearray(W * H * 3)
for i in range(W):
    for jj, L in ((0, 'F'), (NY + 4, 'B')):
        for j in range(NY):
            k = ((jj + j) * W + i) * 3
            col = (40, 40, 40) if blk[L][i*NY+j] else (230, 230, 230)
            if (i, j, L) in ra: col = (220, 60, 60)
            if (i, j, L) in rb: col = (60, 60, 220)
            if not vblk[i*NY+j] and col == (230,230,230): col = (200, 230, 200)
            img[k:k+3] = bytes(col)
open(sys.argv[4] if len(sys.argv) > 4 else 'dbg.ppm', 'wb').write(b'P6 %d %d 255\n' % (W, H) + img)
print('reach a', len(ra), 'reach b', len(rb))
