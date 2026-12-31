# DDP 단지(광장·어울림광장·공원·전시장·기념관·소방서·주차장 입구) GLB: python3 build.py 출력폴더 → danji.glb
import sys
from ground import *; from mesh import Mesh
from matplotlib.path import Path as _P
M = Mesh(); V = lambda x, z, h: (X(x), h / S, Z(z)); rnd = np.random.RandomState(11); np2 = lambda *q: [np.array(p) for p in N(*q)]
SB = json.load(open(os.path.join(HERE, 'shell_base.json'))); BU, BD = Polygon(SB['up']).buffer(0), Polygon(SB['dn']).buffer(0); IU, ID = BU.buffer(-2.5), BD.buffer(-2.5)
vf = lambda f, p: f(p[:, 0], p[:, 1])
def flat(m, poly, f, s=6., col=None, up=True):          # 다각형 바닥을 칸으로 잘라 높이를 입힌다
    for c in cells(poly, s):
        v, t = tris(c); h = vf(f, v); P = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; b = n < 0 if up else n > 0; P[b] = P[b][:, ::-1]; M.tri(m, P.reshape(-1, 3), col=col)
def slices(poly, L, n):                                 # 계단: 축 L을 따라 n칸
    a, b = np.array(L.coords[0]), np.array(L.coords[-1]); u = (b - a) / L.length; w = np.array((-u[1], u[0])) * 60; o = []
    for i in range(n): s, e = a + u * L.length * i / n - (u * 40 if i == 0 else 0), a + u * L.length * (i + 1) / n + (u * 40 if i == n - 1 else 0); o += geoms(poly.intersection(Polygon([s - w, s + w, e + w, e - w])), .05)
    return o
PC = []                                                 # (이름, 다각형, 높이함수, 무늬)
for n, g, f, m in REG:
    if n in ('stair', 'lstair'):
        for q in slices(g, STX if n == 'stair' else LSX, 26 if n == 'stair' else 14): h = float(f(*q.representative_point().coords[0])[0]); PC.append((n, q, C(h), m))
    else: PC.append((n, g, f, m))
for n, g, f, m in PC:
    if n in ('mnd', 'yg', 'mem'): continue
    k = g.difference(ID if n in ('sunk', 'gard', 'stair') else IU)
    for q in geoms(k, .05): flat(m, q, f, 4 if n in ('ramp', 'garden', 'tstep', 'park') else 6)
def edge(g, s=3.):                                      # 바깥선을 잘게: (점, 다음 점, 바깥 법선)
    for r in [g.exterior] + list(g.interiors):
        c = np.array(r.coords); ccw = r.is_ccw if r is g.exterior else not r.is_ccw
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            if L < .02: continue
            u = (b - a) / L; o = np.array((u[1], -u[0])) * (1 if ccw else -1); k = max(1, ceil(L / s)); [None for _ in ()]
            for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k, o
shapely.prepare(BU); shapely.prepare(SITE); EG = []
for n, g, f, m in PC: EG += [(a, b, o, f, n) for a, b, o in edge(g)]
A_, B_, O_ = (np.array([e[i] for e in EG]) for i in range(3)); T_ = (B_ - A_); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); pa, pb = A_ + O_ * .14 + T_ * .05, B_ + O_ * .14 - T_ * .05; ga, gb = vf(gha, pa), vf(gha, pb); mid = (A_ + B_) / 2; inb = shapely.contains_xy(BU.buffer(-1.5), *mid.T); outs = ~shapely.contains_xy(SITE, *(mid + O_ * .14).T)
for i, (a, b, o, f, n) in enumerate(EG):
    if inb[i]: continue
    ha, hb = float(f(*a)[0]), float(f(*b)[0]); da, db = ha - ga[i], hb - gb[i]; brid = n == 'bridge' and max(da, db) > 2
    mt = 'gran' if max(abs(da), abs(db)) < .8 or n in ('stair', 'lstair') else 'conc'
    if brid: M.quad('conc', V(*a, ha), V(*b, hb), V(*b, hb - 1.7), V(*a, ha - 1.7)); continue
    if max(da, db) > .1: M.quad(mt, V(*a, ha), V(*b, hb), V(*b, min(hb, gb[i]) - .2), V(*a, min(ha, ga[i]) - .2))
    elif outs[i] and min(da, db) < -.1: M.quad(mt, V(*a, ga[i]), V(*b, gb[i]), V(*b, hb - .1), V(*a, ha - .1))
# ── 다리 밑: 두 마당이 이어진다 ──
UB = BRID.intersection(box(-2186, -2100, -2100, -2000)).difference(ID); flat('conc', UB, lambda x, z: base_h(x, z) - 1.7, 5, up=False); flat('pvw', UB, C(SK), 6)
p, q = np2((2186, 2049), (2186, 2030)); M.quad('conc', V(*p, -37.6), V(*q, -37.6), V(*q, SK - .2), V(*p, SK - .2))
def wall(L, h, w=1.0, f=base_h, m='conc', st=4., cap=None):          # 낮은 담
    l = LineString(L) if isinstance(L, list) else L; n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
    for a, b in zip(P, P[1:]):
        u = b - a; c = (a + b) / 2; y0, y1 = float(f(*a)[0]), float(f(*b)[0]); M.box(m, (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .02, w / 2 / S, (min(y0, y1) - .3) / S, (y0 + h) / S, y1b=(y1 + h) / S)
        if cap: M.bar('steel', V(*a, y0 + h), V(*b, y1 + h), .05)
wall(N((2066, 2238), (2083, 2206), (2098, 2176), (2116, 2159), (2133, 2145), (2148, 2130)), 1.7); wall(N((2196, 2049), (2160, 2049.5)), 1.7); wall(N((2190, 2029.5), (2160, 2029.5)), 1.7)
_r = lambda x, z: np.maximum(FL_R(x, z), SK + 1.6); wall(N((2059, 2224), (2076, 2189), (2092, 2153)), 1.6, f=_r)
wall(N((1935.5, 2409), (1942, 2404.5), (1937.4, 2380), (1927.4, 2343), (1918.4, 2309), (1902.4, 2277), (1885.4, 2245), (1872.4, 2216)), 1.7); wall(N((1935.5, 2409), (1924, 2408.4), (1905, 2394.4), (1880, 2380.4), (1871, 2372)), 1.7); wall(N((1829.2, 2282), (1829, 2250), (1829, 2231)), 1.7)
wall(N((2042, 2065), (1982, 2076.5), (1964, 2082), (1956, 2096), (1949, 2112)), 1.2)
def fence(poly, h=2.0):                                 # 유구 둘레 유리 난간
    for a, b, o in edge(poly.simplify(.6), 5.):
        ya, yb = float(base_h(*a)[0]), float(base_h(*b)[0]); M.quad('glassc', V(*a, ya + .2), V(*b, yb + .2), V(*b, yb + h), V(*a, ya + h)); M.bar('steel', V(*a, ya + h), V(*b, yb + h), .035, n=4); M.bar('steel', V(*a, ya), V(*a, ya + h), .035, n=4)
fence(EX1.buffer(.3).difference(MEM.buffer(.5))) if EX1.buffer(.3).difference(MEM.buffer(.5)).geom_type == 'Polygon' else [fence(g) for g in geoms(EX1.buffer(.3).difference(MEM.buffer(.5)), 50)]; fence(EX2.buffer(.3))
# ── 콘크리트 둔덕들 ──
def mound(poly, hf, hole=None, s=3., m='conc', hh=.8):
    g = poly.difference(hole) if hole is not None else poly; fn = lambda x, z: base_h(x, z) + hf(A1(x), A1(z), shapely.distance(poly.exterior, shapely.points(A1(x), A1(z))))
    for q in geoms(g, .1):
        flat(m, q, fn, s)
        for a, b, o in edge(q, 2.):
            inn = hole is not None and hole.exterior.distance(Point((a + b) / 2)) < .3; low = (lambda p: float(base_h(*p)[0]) + hh) if inn else (lambda p: gh(*(p + o * .2)) - .3); ya, yb = float(fn(*a)[0]), float(fn(*b)[0]); M.quad(m, V(*a, ya), V(*b, yb), V(*b, min(yb, low(b))), V(*a, min(ya, low(a))))
    if hole is not None: flat('grass', hole, lambda x, z: base_h(x, z) + hh, 6)
pos = lambda a, b: (lambda x, z, _a=np.array(N(a)[0]), _b=np.array(N(b)[0]): np.clip(((x - _a[0]) * (_b - _a)[0] + (z - _a[1]) * (_b - _a)[1]) / ((_b - _a) @ (_b - _a)), 0, 1))
t1, t2, t3 = pos((2203, 2045), (2149, 2128)), pos((2199, 2022), (2124, 1980)), pos((1869, 2380), (1803, 2324))
mound(MND1, lambda x, z, d: 1.4 + 7.4 * np.sin(np.pi * t1(x, z) ** .85) ** .9 + .5 * np.minimum(1, d / 2)); mound(MND2, lambda x, z, d: 1.4 + 5.8 * np.sin(np.pi * np.clip(t2(x, z) * 1.02, 0, 1) ** .8) + .4 * np.minimum(1, d / 2))
YH = lambda x, z, d: .5 + 8.4 * sm(t3(x, z) / .42) + .5 * np.minimum(1, d / 3); mound(YG, YH, YGH); mound(MEM, lambda x, z, d: 5.4 + 2.8 * (1 - (1 - np.minimum(1, d / 9)) ** 2), MEMH, 2.2)
mound(PG((2013, 2381), (2004, 2405), (1996, 2405), (2008, 2382)), lambda x, z, d: 1.2 + 6 * sm(pos((2010, 2380), (2000, 2406))(x, z)) + .3 * np.minimum(1, d))
def face(m, a, b, y0, y1, off=.18, uv=True, col=None, mid=None):     # a→b를 바깥에서 볼 때 왼→오른쪽. 네모 면(높이는 raw)
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); o = np.array((-u[1], u[0])) * off; a, b = a + o, b + o; M.quad(m, V(*a, y0), V(*b, y0), V(*b, y1), V(*a, y1), uv=((0, 1), (1, 1), (1, 0), (0, 0)) if uv else None, col=col)
def on(a, b, w, t=.5): a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); c = a + (b - a) * t; return c - u * w * S / 2, c + u * w * S / 2
g0 = lambda p: float(base_h(*p)[0])
a, b = np2((1808, 2337), (1820, 2346.5)); face('glass', a, b, g0(a) + .4, g0(a) + 6.2, uv=False); a, b = np2((1820, 2346.5), (1842, 2360)); c0, c1 = on(a, b, 14, .42); face('glass', c0, c1, g0(a) + .4, g0(a) + 6.2, uv=False); c0, c1 = on(*np2((1842, 2360), (1868, 2378)), 8.5, .28); face('s_yg', c0, c1, g0(c0) + 2.8, g0(c0) + 6.9, .22)
SKL = PG((1851, 2345), (1847, 2347), (1838, 2332), (1829, 2327), (1836, 2321), (1846, 2330)); flat('glass', SKL.difference(YGH.buffer(.5)), lambda x, z: base_h(x, z) + YH(x, z, shapely.distance(YG.exterior, shapely.points(x, z))) + .12, 4, col=None)
a, b = np2((1757, 2303), (1776, 2307)); c = (a + b) / 2; M.box('gran', (X(c[0]), Z(c[1])), b - a, 6.4, .35, g0(c) / S - .1, g0(c) / S + .35); d0, d1 = on(a, b, 11.5); [face('s_mem', *(e if s > 0 else e[::-1]), g0(c) + .5, g0(c) + 3.4, .1) for s, e in ((1, (d0, d1)), (-1, (d0, d1)))]
face('paint', *on(*np2((1797, 2280), (1799, 2288)), 4.5), g0(N((1798, 2284))[0]) + .3, g0(N((1798, 2284))[0]) + 4.4, .3, False, '#22282b')
# ── 서울성곽 터와 이간수문 ──
lw = lambda x, z: LOWF(x, z); wall(CWALL, 3.6, 6.4, lw, 'stone', 5.); cp = CWALL.buffer(2.6, cap_style=2); flat('dirt', cp, lambda x, z: LOWF(x, z) + 3.75, 5)
_c = np.array(CWALL.interpolate(24).coords[0]); _d = np.array(CWALL.interpolate(25).coords[0]) - _c; _n = np.array((-_d[1], _d[0]))
for k in (-3.6, 3.6):
    for s in (-1, 1):
        c = _c + _d * k + _n * s * 3.45; h = float(LOWF(*c)[0]); pts = [(-2, 0), (2, 0), (2, 1.6)] + [(2 * cos(t), 1.6 + 1.7 * sin(t)) for t in np.linspace(.3, pi - .3, 6)] + [(-2, 1.6)]
        for i in range(1, len(pts) - 1): M.tri('paint', [V(*(c + _d * q), h + y) for q, y in (pts[0], pts[i], pts[i + 1])], col='#191714')
# ── 주차장 입구(을지로45길) ──
pw = lambda t: hr0 + (hr1 - hr0) * np.clip((t - .06) / .74, 0, 1); E0, E1 = np2((1842, 2040), (1851, 2084)); F0, F1 = np2((1808, 2043), (1831, 2084))
def wing(a, b, top):                                    # 비탈 옆 콘크리트 날개벽
    for i in range(10):
        s, e = i / 10, (i + 1) / 10; p, q = a + (b - a) * s, a + (b - a) * e; y = lambda t: max(g0(a) + .9, g0(a) + (top - g0(a)) * sm((t - .15) / .6)); u = q - p; c = (p + q) / 2; M.box('conc', (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .02, .35, (hr1 - 1) / S, y(s) / S, y1b=y(e) / S)
TP = -31.6; wing(E0, E1, TP); wing(F0, F1, TP); a, b = E1, F1; face('paint', a, b, hr1 - .1, hr1 + 4.6, .3, False, '#26292b'); u = (b - a) / np.hypot(*(b - a)); c = (a + b) / 2; M.box('conc', (X(c[0]), Z(c[1])), u, np.hypot(*(b - a)) / 2 / S + .4, .5, (hr1 + 4.4) / S, TP / S); face('s_pk', *on(a, b, 5.6), hr1 + 4.7, hr1 + 7.4, 1.0)
c = N((1846, 2038))[0]; M.box('paint', (X(c[0]), Z(c[1])), (1, 0), .7, .18, g0(c) / S, g0(c) / S + 3.4, col='#8d9296')
# ── 을지로 119안전센터: 1층 차고(검은 돌) 위에 은색 상자가 떠 있다 ──
q = [np.array(p) for p in N((1668, 2134.5), (1660.5, 2127), (1694.5, 2087.5), (1701.5, 2099))]; h = -38.2; ca, cb = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; u = (cb - ca) / np.hypot(*(cb - ca)); vv = np.array((-u[1], u[0])); L_ = np.hypot(*(cb - ca)) / S; mid_ = (ca + cb) / 2
bx = lambda m, t, hx, hz, y0, y1, col=None, off=0., y1b=None: M.box(m, (X((mid_ + u * t * S + vv * off * S)[0]), Z((mid_ + u * t * S + vv * off * S)[1])), u, hx, hz, h / S + y0, h / S + y1, col=col, y1b=None if y1b is None else h / S + y1b)
bx('paint', -5, L_ / 2 - 5.5, 3.0, -.3, 4.6, '#3a3d40'); bx('metal', 0, L_ / 2, 3.9, 4.6, 9.4, None, 0, 10.4)
_out = 1 if (np.array(R_45.line.interpolate(R_45.line.project(Point(mid_))).coords[0]) - mid_) @ vv > 0 else -1
def fs(t0, t1, y0, y1, m='paint', col=None, d=3.9, uv=False):        # 길 쪽 벽에 붙이는 면
    p, r = mid_ + u * t0 * S + vv * _out * d * S, mid_ + u * t1 * S + vv * _out * d * S; e = (p, r) if ((r - p) / np.hypot(*(r - p)))[0] * vv[1] * _out - ((r - p) / np.hypot(*(r - p)))[1] * vv[0] * _out > 0 else (r, p); face(m, *e, h + y0 * S, h + y1 * S, .12, uv, col)
for i in range(13): t = -L_ / 2 + 1.5 + i * (L_ - 3) / 12; y = 5.6 + (i * 7 % 5) * .75; fs(t, t + .8, y, y + .55, col='#2c3338')
fs(1.5, 6.5, 1.2, 4.3, col='#c8443c', d=3.0); fs(1.9, 6.1, 1.55, 3.95, 'glassc', d=3.15); [fs(t, t + 3.6, .1, 3.7, col='#5d6a62', d=3.0) for t in (-15, -10.8)]; fs(-6.6, 1.0, 3.4, 4.4, 's_119', d=3.05, uv=True)
# ── 공원 이름 담·동대문 공영주차장 표지·마장로 섬 ──
wall(N((1756, 2073.5), (1770, 2076.5)), 1.5, 1.1); c0, c1 = np2((1756, 2073.5), (1770, 2076.5)); face('s_park2', *(on(c1, c0, 7.5)), g0(c0) + .4, g0(c0) + 1.45, .75); face('s_park2', *(on(c0, c1, 7.5)), g0(c0) + .4, g0(c0) + 1.45, .75)
if ISL is not None:
    fo = lambda x, z: OUT(x, z) + .05; flat('grass', ISL, fo, 6)
    for a, b, o in edge(ISL, 4): M.quad('gran', V(*a, float(fo(*a)[0])), V(*b, float(fo(*b)[0])), V(*b, float(fo(*b)[0]) - 1), V(*a, float(fo(*a)[0]) - 1))
    for p in [ISL.exterior.interpolate(t, normalized=True) for t in np.linspace(0, 1, 26)[:-1]]:
        p = shapely.ops.nearest_points(ISL.buffer(-1.8), p)[0]; M.blob(V(p.x, p.y, float(fo(p.x, p.y)[0]) + .6), .85, '#4f7a34', int(abs(p.x)), .7)
    x0 = ISL.bounds[0]; c = np.array((x0 + 9, ISL.intersection(LineString([(x0 + 9, -2500), (x0 + 9, -2200)])).centroid.y)); y = float(fo(*c)[0]); d = np.array(R_MS.line.interpolate(R_MS.line.project(Point(c)) + 1).coords[0]) - np.array(R_MS.line.interpolate(R_MS.line.project(Point(c))).coords[0]); n_ = np.array((-d[1], d[0])); a, b = c - n_ * 2.6, c + n_ * 2.6
    [M.bar('paint', V(*p, y), V(*p, y + 8.6), .16, '#e8b433') for p in (a, b)]; M.bar('paint', V(*a, y + 8.6), V(*b, y + 8.6), .16, '#e8b433'); b2 = lambda e: (e[0], e[1]); w0, w1 = c - n_ * 4.4, c + n_ * 4.4; face('s_park', w0, w1, y + 5.2, y + 8.2, .25); face('s_park', w1, w0, y + 5.2, y + 8.2, .25)
# ── 마장로가 갈라지는 자리: 게임이 비워 두는 세모꼴을 아래에서 받친다 ──
nr_ = Point(MS).buffer(62); cars_ = unary_union([R_M.car(), R_MS.car(), R_MN.car()]); wk_ = unary_union([R_M.buf(), R_MS.buf(), R_MN.buf()])
for g in geoms(cars_.intersection(nr_), .5): flat('asph', g, lambda x, z: outer(x, z) + .1, 6, col='#d6d6d8')
for g in geoms(wk_.difference(cars_.buffer(.1)).difference(ALL_ := unary_union([SITE] + ([ISL] if ISL is not None else []))).intersection(nr_), .5): flat('pvg', g, lambda x, z: OUT(x, z) - .04, 6)
# ── 나무·꽃밭 ── (도시가 주인공: 실제 자리에 적당한 수만)
def pine(x, z, k=1., s=0):
    y = gh(x, z); h = 11 * k * S; l = (rnd.rand(2) - .5) * 2.2; t = np.array((x + l[0], z + l[1])); M.bar('paint', V(x, z, y - .2), V(*t, y + h * .82), .2 * k, '#7a5138', 5)
    for i, (a, r) in enumerate(((.62, 1.9), (.74, 2.1), (.86, 1.7), (.95, 1.1))): p = t + (rnd.rand(2) - .5) * 3.6 * (1.2 - a); M.blob(V(*p, y + h * a), r * k, '#3f6137' if i % 2 else '#4b6d3c', s * 7 + i, .5, nu=6, nv=3)
def leaf(x, z, k=1., col='#6f9440', s=0):
    y = gh(x, z); h = 7.2 * k * S; M.bar('paint', V(x, z, y - .2), V(x, z, y + h * .55), .15 * k, '#5d4a3a', 5)
    for i, (dx, dz, a, r) in enumerate(((0, 0, .8, 2.1), (1.6, .8, .66, 1.5), (-1.4, 1.1, .68, 1.5), (.1, -1.7, .7, 1.4))): M.blob(V(x + dx * k, z + dz * k, y + h * a), r * k, col, s * 5 + i, .78, nu=6, nv=3)
IN = lambda L, m=1.5: [p for p in L if SITE.buffer(-m).contains(Point(p))]      # 게임 보도에 걸리는 것은 뺀다(보도 나무는 게임이 심는다)
def pads(L): [flat('asph', Point(p).buffer(1.7, 1).intersection(SITE), lambda x, z: gha(x, z) + .04, 9, col='#c9c4bb') for p in L]
WP = N((2020, 2382), (2025, 2374), (2030, 2356), (2045, 2341), (2036, 2338), (2042, 2320), (2053, 2313), (2055, 2287), (2065, 2276), (2051, 2276), (2073, 2259), (2061, 2261)); WP = IN(WP); pads(WP); [pine(*p, .95 + .1 * (i % 3), i) for i, p in enumerate(WP)]
SP = N((2140, 1982), (2124, 1974.5), (2110, 1967), (2080, 1953.5), (2036, 1953), (2011, 1968)); SP = IN(SP); pads(SP); [leaf(*p, .85, s=i) for i, p in enumerate(SP)]
for g, n in ((GRV1, 11), (GRV2, 9)):
    P = []; b = g.bounds; g_ = g.intersection(SITE).buffer(-2)
    for _ in range(900):
        p = (rnd.uniform(b[0], b[2]), rnd.uniform(b[1], b[3]))
        if len(P) < n and g_.contains(Point(p)) and all(dist(p, q) > 7 for q in P): P.append(p); pine(*p, .85 + .2 * rnd.rand(), len(P) + 40)
EP = N((1907, 2009), (1893, 2015), (1868, 2023), (1858, 2033), (1795, 2341), (1789, 2329), (1768, 2314), (1742, 2293), (1723, 2289.5), (1780, 2307), (1824, 2286), (1813, 2283), (1822, 2262), (1800, 2133), (1791, 2105), (1724, 2079), (1716, 2084), (1751, 2060), (1864, 2213), (1882, 2258), (1905, 2306)); EP = [p for p in EP if SITE.buffer(-1.5).contains(Point(p))]; pads(EP); [leaf(*p, .85 + .1 * (i % 3), s=i + 20) for i, p in enumerate(EP)]
TP2 = N((1912, 2370), (1870, 2336), (1866, 2329)); [leaf(*p, 1.15, '#7f9c4a', i + 60) for i, p in enumerate(TP2)]; [pine(*p, .7, 90 + i) for i, p in enumerate(N((1816, 2352), (1809, 2347), (1802, 2340))) if SITE.contains(Point(p))]
for g, n, sh_ in ((G_A, 6, 22), (G_B, 5, 20), (G_C, 4, 15), (G_D, 10, 48), (G_E, 2, 12), (G_F, 1, 5), (NP1, 1, 6), (NP2, 1, 6), (MEMH, 0, 5), (YGH, 0, 5)):
    P = []; b = g.bounds; q_ = g.intersection(SITE).difference(SKY.buffer(3)).difference(PARK.buffer(1.5)).buffer(-1.6)
    for _ in range(4000):
        p = (rnd.uniform(b[0], b[2]), rnd.uniform(b[1], b[3])); i = len(P)
        if i >= n + sh_: break
        if q_.contains(Point(p)) and all(dist(p, q) > (7.5 if i < n else 2.6) for q in P):
            P.append(p)
            if i < n: leaf(*p, .7 + .3 * rnd.rand(), ('#6f9440', '#7d9a45', '#5f8a3c', '#8d5a3a')[rnd.choice(4, p=(.4, .3, .22, .08))], i)
            else: y = gh(*p) if g is not MEMH and g is not YGH else g0(p) + .8; M.blob(V(*p, y + .5), .6 + .5 * rnd.rand(), ('#4f7a34', '#5c8238', '#7d8f45')[rnd.randint(3)], i, .7, nu=5, nv=3)
# ── 파라솔·돌의자·말뚝 ──
for i, p in enumerate(N((1924.5, 2212), (1924.5, 2205), (1925, 2197), (1925, 2190), (1925, 2183), (1880, 2204), (1898, 2168), (1891, 2174), (1884, 2181), (1877, 2187), (1867, 2194), (1903, 2158.5), (1885, 2163), (1872, 2167.5), (1859, 2166.5))):
    p = np.array(p) + ((-2.2, 0) if i < 5 else (0, 0)); y = gh(*p); M.bar('steel', V(*p, y), V(*p, y + 3.9), .04, n=4); c = ('#7cc4dc', '#f08a8a', '#f4f3ee')[i % 3]; T = np.array(V(*p, y + 4.4)); R = [T + (1.35 * cos(t), -.55, 1.35 * sin(t)) for t in np.linspace(0, 2 * pi, 9)]; [M.tri('paint', [T, R[k + 1], R[k]], col=c) for k in range(8)]; M.bar('paint', V(*p, y + 1.1), V(*p, y + 1.2), .45, '#e9e7e0', 8)
for p in N((1935, 2126), (1938, 2117), (1941, 2108), (1944, 2098), (1947, 2089), (1722, 2076), (1735, 2073)): y = gh(*p); M.box('gran', (X(p[0]), Z(p[1])), (.4, 1), 1.3, .45, y / S, y / S + .5)
def bol(a, b, n):
    for i in range(n): p = np.array(a) + (np.array(b) - a) * i / (n - 1); y = gh(*p); M.bar('steel', V(*p, y), V(*p, y + 1.6), .07, n=6)
bol(*N((1949, 2402), (1965, 2396)), 7); bol(*N((1853, 2075), (1868, 2063)), 6); bol(*N((1800, 2316), (1790, 2300)), 6)
if __name__ == '__main__': M.write(sys.argv[1] + '/danji.glb')
