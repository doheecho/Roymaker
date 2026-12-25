# 바닥: 겹치는 구역을 나눠 맞물리게 만들고, 빈 땅은 매끈한 비탈로 잇는다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
ROADH = 3.0
reg = []                                               # (이름, 다각형, 높이함수, 재질) 앞의 것이 우선
for k, p in RAMPS.items(): reg.append(('ramp' + k, p.poly, p.h, 'rampg'))
bl = [(n, q, (lambda x, y, h=h: h), m) for n, q, h, m in FLAT if n[0] == 'p' and n[1:].isdigit()]
for k, p in STAIRS.items(): reg.append((k, p.poly, p.h, 'curb'))
reg += bl
order = ['mid', 'east', 'west', 'gate', 'loop', 's108', 'w109', 'n108', 'rear', 'r110', 'exit', 'north']
rd = {k: (k, R[k].poly, R[k].h, 'asphalt') for k in order}
fl = {n: (n, q, (lambda x, y, h=h: h), m) for n, q, h, m in FLAT if not (n[0] == 'p' and n[1:].isdigit())}
reg += [rd[k] for k in ('mid', 'east', 'west')] + [fl[k] for k in ('lotC', 'lotD', 'lotA')] + [rd[k] for k in ('gate', 'loop')] + [fl[k] for k in ('deck1', 'deck2', 'stripB')]
reg += [rd[k] for k in ('w109', 's108', 'n108', 'rear', 'r110', 'exit')] + [fl[k] for k in fl if k not in ('lotC', 'lotD', 'lotA', 'deck1', 'deck2', 'stripB')] + [rd['north']]
_sh = lambda x, y: (lambda t: nat(x, y) * (1 - t) - 45.7 * t)(min(1, max(0, (y - 526) / 10)))+ .4
reg.append(('shopN', Polygon([(596, 520), (890, 518), (890, 600), (596, 672)]), _sh, 'paver'))
_sn = lambda x, y: (lambda b, t: nat(x, y) * (1 - t) - 44.3 * t)(0, min(1, max(0, (y - (468 - (x - 1212) * .38) + 14) / 10))) + .4
reg.append(('shopE', Polygon([(1190, 440), (1420, 340), (1474, 318), (1476, 420), (1434, 450), (1226, 516), (1180, 500)]), _sn, 'paver'))
reg.append(('gateE', Polygon([(1500, 300), (1540, 300), (1548, 440), (1500, 440)]), lambda x, y: nat(x, y) + .4, 'paver'))
reg.append(('gateW', Polygon([(550, 910), (603, 902), (603, 1060), (550, 1060)]), lambda x, y: nat(x, y) + .4, 'paver'))
reg.append(('shopW', EM, lambda x, y: nat(x, y) + .4, 'paver'))
# 북쪽 옹벽 위 화단 둑
_nb = R['north']; bank = _nb.line.parallel_offset(17 + 5, 'left').buffer(5, cap_style=2)
reg.append(('bank', bank.intersection(Polygon([(596, 560), (1440, 420), (1440, 640), (596, 800)])), lambda x, y: min(_nb.h(x, y) + ROADH, A), 'grass'))
stairN = Polygon([at(1008, 632), at(1026, 632), at(1026, 690), at(1008, 690)])
used = None; REG = []
for n, q, f, m in reg:
    q = q.intersection(SITE).buffer(0); r = q if used is None else q.difference(used); r = r.buffer(-.02).buffer(.02)
    used = q if used is None else used.union(q)
    for g in (r.geoms if hasattr(r, 'geoms') else [r]):
        if g.geom_type == 'Polygon' and g.area > 6: REG.append((n, g.simplify(.15), f, m))
FREE = [g for g in (lambda r: r.geoms if hasattr(r, 'geoms') else [r])(SITE.difference(used).buffer(-.02).buffer(.02)) if g.area > 6]
# ── 빈 땅 높이 풀이(라플라스) ──
ST = 5; GX, GY = 550, 385; NX, NY = 280, 205
H = np.full((NY, NX), np.nan); prep = [(prepared.prep(g), f, g.bounds) for _, g, f, _ in REG]; ps = prepared.prep(SITE)
def fixed(x, y):
    p = Point(x, y)
    for g, f, b in prep:
        if b[0] <= x <= b[2] and b[1] <= y <= b[3] and g.covers(p): return f(x, y)
    return None
free = np.zeros((NY, NX), bool)
for j in range(NY):
    for i in range(NX):
        x, y = GX + i * ST, GY + j * ST
        if not ps.contains(Point(x, y)): H[j, i] = nat(x, y) + .4; continue
        h = fixed(x, y)
        if h is None: free[j, i] = True
        else: H[j, i] = h
ids = -np.ones((NY, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r, c, v = [], [], []; b = np.zeros(len(fj))
for k, (j, i) in enumerate(zip(fj, fi)):
    r.append(k); c.append(k); v.append(4.)
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r.append(k); c.append(ids[a, e]); v.append(-1.)
        else: b[k] += H[a, e]
H[fj, fi] = sla.spsolve(sp.csr_matrix((v, (r, c))), b)
def lap(x, y):
    u, w = min(max((x - GX) / ST, 0), NX - 1.001), min(max((y - GY) / ST, 0), NY - 1.001); i, j = int(u), int(w); p, q = u - i, w - j
    return (H[j, i] * (1 - p) + H[j, i + 1] * p) * (1 - q) + (H[j + 1, i] * (1 - p) + H[j + 1, i + 1] * p) * q
for g in FREE: REG.append(('free', g, lap, 'grass'))
prep = [(prepared.prep(g), f, g.bounds) for _, g, f, _ in REG]
def gh(x, y):                                          # 최종 땅 높이(raw)
    h = fixed(x, y)
    if h is not None: return h
    p = Point(x, y)
    if SITE.distance(p) > 1.5: return nat(x, y) + .4
    return min(REG, key=lambda r: r[1].distance(p))[2](x, y)
def matat(x, y):
    p = Point(x, y)
    for n, g, f, m in REG:
        if g.covers(p): return n, m
    return None, None
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(q.coords)[:-1] for q in poly.interiors]; V = np.array([p for q in rings for p in q], np.float64); e = np.cumsum([len(q) for q in rings]).astype(np.uint32)
    return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            b = box(i * s, j * s, i * s + s, j * s + s)
            if not P.intersects(b): continue
            q = b if P.contains(b) else poly.intersection(b)
            for g in (q.geoms if hasattr(q, 'geoms') else [q]):
                if g.geom_type == 'Polygon' and g.area > .02: yield g
if __name__ == '__main__':
    print('구역', len(REG), '빈 땅', len(FREE)); from PIL import Image
    im = np.zeros((NY * 2, NX * 2, 3), np.uint8)
    for j in range(NY * 2):
        for i in range(NX * 2):
            x, y = GX + i * 2.5, GY + j * 2.5; h = gh(x, y); n, m = matat(x, y); t = (h + 48) / 15; base = {'asphalt': (90, 90, 90), 'grass': (60, 120, 50), 'rampg': (40, 200, 160), 'rubber': (200, 80, 60), None: (30, 30, 60)}.get(m, (200, 190, 150)); im[j, i] = [min(255, int(q * (.45 + t))) for q in base]
    Image.fromarray(im).resize((NX * 6, NY * 6), 0).save('/home/claude/s/gmap.png')
