# 땅 여섯 조각(land1~6)과 숲 여섯 조각(wood1~6)
import sys, time
from ground import *
from mesh import Mesh
from shapely import STRtree, prepared
R = regions(); XS = [SITE.bounds[0] - 1, -230, 190, SITE.bounds[2] + 1]; ZS = [SITE.bounds[1] - 1, -10, SITE.bounds[3] + 1]
TILE = [box(XS[i], ZS[j], XS[i + 1], ZS[j + 1]) for j in range(2) for i in range(3)]; tile = lambda x, z: (0 if z < ZS[1] else 3) + (0 if x < XS[1] else 1 if x < XS[2] else 2)
Y = lambda x, z: hgt(x, z) / S
from scipy.ndimage import gaussian_filter as gf
_r = np.random.RandomState(4); TN = gf(_r.randn(220, 300), 2.2); TN /= TN.std()
def tint(P, a): u = map_coordinates(TN, [(P[:, 2] + 420) / 5, (P[:, 0] + 660) / 5], order=1, mode='nearest'); return np.stack([1 + a * u * 1.1, 1 + a * u, 1 + a * u * .7], 1).clip(.6, 1.25) * .97
MS = [Mesh() for _ in range(6)]
CELL = 8.
def cells(g, s=CELL):
    x0, z0, x1, z1 = g.bounds; i0, i1, j0, j1 = int(x0 // s), int(x1 // s), int(z0 // s), int(z1 // s); ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1)); b = shapely.box(ii.ravel() * s, jj.ravel() * s, (ii.ravel() + 1) * s, (jj.ravel() + 1) * s); shapely.prepare(g); k = shapely.intersects(g, b); b = b[k]; full = shapely.contains_properly(g, b); q = shapely.intersection(g, b[~full]); return list(b[full]), [w for v in q for w in geoms(v, 1e-4)]
def ground_tris(g, yf, s=CELL):
    f, p = cells(g, s); out = []
    if f: c = np.array([b.exterior.coords[:4] for b in f]); out.append(c[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 2))
    from mesh import tris
    for q in p:
        v, t = tris(q)
        if len(t): out.append(v[t].reshape(-1, 2))
    v = np.vstack(out); P = np.stack([v[:, 0], yf(v[:, 0], v[:, 1]), v[:, 1]], 1).reshape(-1, 3, 3); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; P[n < 0] = P[n < 0][:, ::-1]; return P[np.abs(n) > 1e-7]
def put(m, P, tn=0):
    c = P.mean(1); k = np.array([tile(x, z) for x, z in c[:, [0, 2]]])
    for i in range(6):
        if (k == i).any():
            Q = P[k == i].reshape(-1, 3); e = 1.; h = [hgt(Q[:, 0] + a * e, Q[:, 2] + b * e) / S for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; N = np.stack([-(h[0] - h[1]) / (2 * e), np.ones(len(Q)), -(h[2] - h[3]) / (2 * e)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); MS[i].tri(m, Q, N=N, col=tint(Q, tn) if tn else None, uv=Q[:, [0, 2]] / __import__('mesh').MAT[m][1])
GREEN = {'lawn', 'forest', 'soil'}; t0 = time.time()
WG = unary_union([g for g, _ in WAT.values()])
for n, g in R:
    if n == 'water' or n == 'pool':                     # 못 바닥은 안 보이므로 물 면만. 높이는 못마다
        c = g.representative_point(); w = min(WAT.items(), key=lambda q: q[1][0].distance(c)); hw = w[1][1] if w[1][0].distance(c) < 3 else float(hgt(c.x, c.y)[0]) - .05
        P = ground_tris(g, lambda x, z: np.full(len(x), hw / S), 16); put(n, P)
        for q in geoms(g): [MS[tile(*q.centroid.coords[0])].wall('rubble' if n == 'water' else 'gran', list(r.coords), lambda x, z: hw / S - .2, lambda x, z: max(hh(x, z) / S, hw / S), True, ccw=(r is not q.exterior)) for r in [q.exterior]]
        continue
    put(n, ground_tris(g, Y), .07 if n in ('lawn', 'forest') else .035 if n in ('path', 'play', 'sand') else 0)
print('바닥', round(time.time() - t0, 1))
# 경계석: 포장과 풀밭 사이
GU = unary_union([g for n, g in R if n in GREEN]); PU = unary_union([g for n, g in R if n not in GREEN | {'water', 'lane', 'sand', 'turf', 'track'}]); ln = shapely.line_merge(GU.boundary.intersection(PU.buffer(.01))); nc = 0
for l in (ln.geoms if hasattr(ln, 'geoms') else [ln]):
    if l.geom_type != 'LineString' or l.length < 3: continue
    l = l.simplify(.25); n = max(1, int(l.length / 7)); p = np.array([l.interpolate(d).coords[0] for d in np.unique(np.concatenate([np.linspace(0, l.length, n + 1), [l.project(Point(c)) for c in l.coords]]))])
    for a, b in zip(p, p[1:]):
        d = b - a; L_ = np.hypot(*d)
        if L_ < .15: continue
        o = np.array((-d[1], d[0])) / L_; m = (a + b) / 2
        if not GU.contains(Point(*(m + o * .3))) if nc % 1 == 0 else False: o = -o
        ya, yb = Y(*a)[0], Y(*b)[0]; M = MS[tile(*m)]; h = .13; A_, B_ = a + o * .16, b + o * .16; V = lambda q, y: (q[0], y, q[1]); nc += 1
        Q = [V(a, ya - .05), V(b, yb - .05), V(b, yb + h), V(a, ya + h)]; T = [V(a, ya + h), V(b, yb + h), V(B_, yb + h), V(A_, ya + h)]
        if np.cross(np.array((*(b - a), 0)), np.array((*o, 0)))[2] > 0: Q = Q[::-1]; T = T[::-1]
        M.quad('curb', *Q); M.quad('curb', *T)
print('경계석', nc, round(time.time() - t0, 1))
# ── 선: 운동장·주차 칸·횡단 ──
def stripe(a, b, w=.12, m='mark', dy=.03):
    a, b = np.array(a, float), np.array(b, float); L_ = np.hypot(*(b - a)); n = max(1, int(L_ / 7)); o = np.array((-(b - a)[1], (b - a)[0])) / L_ * w / 2
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; V = lambda k: (k[0], Y(*k)[0] + dy, k[1]); MS[tile(*((p + q) / 2))].quad(m, V(p + o), V(q + o), V(q - o), V(p - o))
def pitch(c, lx, lz, deg, k=1.):                        # 축구장 선: 긴 쪽이 u
    a = radians(deg); u, v = np.array((cos(a), sin(a))), np.array((-sin(a), cos(a))); W_ = lambda p, q: np.array(c) + u * p + v * q; X_, Z_ = lx / 2, lz / 2; ln = lambda *q: [stripe(W_(*a), W_(*b), .14) for a, b in zip(q, q[1:])]
    ln((-X_, -Z_), (X_, -Z_), (X_, Z_), (-X_, Z_), (-X_, -Z_)); ln((0, -Z_), (0, Z_)); ln(*[(9.15 * k * cos(t), 9.15 * k * sin(t)) for t in np.linspace(0, 2 * pi, 25)])
    for s in (-1, 1): ln((s * X_, -20 * k), (s * (X_ - 16.5 * k), -20 * k), (s * (X_ - 16.5 * k), 20 * k), (s * X_, 20 * k)); ln((s * X_, -9 * k), (s * (X_ - 5.5 * k), -9 * k), (s * (X_ - 5.5 * k), 9 * k), (s * X_, 9 * k))
    return W_
fq = np.array([L(*p) for p in FLD]); fc = fq.mean(0); fdeg = degrees(atan2(*(fq[2] - fq[1])[::-1])); pitch(fc, np.hypot(*(fq[2] - fq[1])) - 5, np.hypot(*(fq[1] - fq[0])) - 5, fdeg)
sq = np.array([L(*p) for p in B((1090, 185), (1175, 158), (1230, 310), (1140, 342))]); pitch(sq.mean(0), np.hypot(*(sq[2] - sq[1])) - 5, np.hypot(*(sq[1] - sq[0])) - 5, degrees(atan2(*(sq[2] - sq[1])[::-1])), .8); pitch(L(*SC), 40, 26, -9, .5)
def lot(p0, p1, rows, gap, d=5., w=2.5):                # 주차 칸: p0→p1 줄을 gap 간격으로 rows줄
    p0, p1 = np.array(L(*p0)), np.array(L(*p1)); u = (p1 - p0) / np.hypot(*(p1 - p0)); v = np.array((-u[1], u[0])); n = int(np.hypot(*(p1 - p0)) / w)
    for r in range(rows):
        o = p0 + v * gap * r; stripe(o, o + u * n * w, .1)
        for i in range(n + 1): stripe(o + u * i * w - v * d, o + u * i * w + v * d * (r < rows), .1)
lot(Z1((206, 428))[0], Z1((312, 462))[0], 1, 16); lot(Z1((214, 398))[0], Z1((322, 432))[0], 1, 16); lot(Z1((196, 464))[0], Z1((296, 496))[0], 1, 16)
lot((2310, 798), (2452, 722), 1, 16); lot((2470, 712), (2590, 664), 1, 16); lot(Z4((722, 590))[0], Z4((762, 690))[0], 1, 16); lot(Z4((778, 600))[0], Z4((812, 680))[0], 1, 16)
lot(Z3((540, 420))[0], Z3((680, 490))[0], 1, 16); lot(Z3((720, 632))[0], Z3((800, 660))[0], 1, 16)
# ── 나무 ── 규칙: 다섯 종류, 잎은 20면체·5각뿔, 간격 9m 안팎
WD = [Mesh() for _ in range(6)]; rnd = random_ = np.random.RandomState(7); rr = __import__('random').Random(8)
GC = dict(round=['#5f8a3c', '#6c9644', '#557f38', '#7a9e4c', '#648f46'], ginkgo=['#8fae3e', '#a5b848'], pine=['#3f6a3e', '#46724a', '#3a6240'], deco=['#c0703a', '#b9523a', '#e6b3bd', '#eec4cc', '#cf8a42'], meta=['#6a8a48', '#7c8e4a'])
def tree(x, z, k, s=1., y=None):
    M = WD[tile(x, z)]; y = Y(x, z)[0] if y is None else y; sd = rr.randrange(1 << 30); c = rr.choice(GC[k])
    if k == 'pine': h = s * rr.uniform(7, 10); M.trunk((x, y, z), .2 * s, h * .5, '#7a5a42'); [M.cone5((x, y + h * a, z), r * s, h * b, c, sd + i) for i, (a, r, b) in enumerate(((.26, 2.5, .34), (.47, 1.95, .31), (.67, 1.3, .36)))]
    elif k == 'meta': h = s * rr.uniform(12, 16); M.trunk((x, y, z), .26 * s, h * .4, '#7c5a44'); M.cone5((x, y + h * .2, z), 2.5 * s, h * .52, c, sd); M.cone5((x, y + h * .5, z), 1.7 * s, h * .52, c, sd + 1)
    elif k == 'ginkgo': h = s * rr.uniform(9, 12); M.trunk((x, y, z), .2 * s, h * .42, '#8a7a66'); M.ico((x, y + h * .52, z), (2.3 * s, h * .28, 2.3 * s), c, sd); M.ico((x, y + h * .8, z), (1.5 * s, h * .22, 1.5 * s), c, sd + 1)
    else: h = s * (rr.uniform(8, 12) if k == 'round' else rr.uniform(5, 7)); r = h * .34; M.trunk((x, y, z), .22 * s, h * .5); M.ico((x, y + h * .6, z), r, c, sd); M.ico((x + rr.uniform(-.5, .5) * r, y + h * .82, z + rr.uniform(-.5, .5) * r), r * .72, c, sd + 1)
BU = unary_union([g.buffer(4.2) for g in BL.values()] + [PLAT.buffer(2), FANP.buffer(3), PM(Z2((395, 100), (660, 100), (660, 480), (365, 500), (365, 380))).buffer(2)] + [PM(Z2((690, 180), (920, 290), (720, 345))), PM(Z1((420, 185), (590, 185), (575, 300), (420, 280))), PM(C((1130, 230), (1290, 230), (1290, 370), (1130, 370))), PM(Z2((56, 740), (190, 740), (190, 880), (56, 900))), PM(Z4((300, 20), (500, 20), (480, 250), (300, 250)))])
VIEW = unary_union([Point(p).buffer(11) for p in EXIT_PTS] + [PM([(410, 1180), (505, 1172), (480, 1270), (372, 1270)])]); BU = BU.union(VIEW)   # 지하철 출구 둘레와 정문 앞은 나무를 비운다
FR = unary_union([g for n, g in R if n == 'forest' and g.area > 30]).buffer(-1.3).difference(BU).difference(WG.buffer(1.5)); shapely.prepare(FR); SP = 10.2; pts = []; grid = {}
x0, z0, x1, z1 = SITE.bounds; cand = np.stack([rnd.uniform(x0, x1, 90000), rnd.uniform(z0, z1, 90000)], 1); cand = cand[shapely.contains_xy(FR, cand[:, 0], cand[:, 1])]
def ok(x, z, d=SP):
    a, b = int(x // SP), int(z // SP)
    return all(hypot(x - u, z - v) >= d for i in (-1, 0, 1) for j in (-1, 0, 1) for u, v in grid.get((a + i, b + j), ()))
def addt(x, z): grid.setdefault((int(x // SP), int(z // SP)), []).append((x, z))
ROWS = []                                               # 줄지어 선 나무: (점들, 종류, 크기)
def row(a, b, step, k, s=1., jit=0.): a, b = np.array(L(*a)), np.array(L(*b)); n = int(np.hypot(*(b - a)) / step); ROWS.append(([a + (b - a) * (i + .5) / n for i in range(n)], k, s))
row(Z2((500, 536))[0], Z2((700, 470))[0], 9, 'round', .8); row(Z2((812, 418))[0], Z2((1000, 352))[0], 9, 'round', .8); row(Z2((492, 522))[0], Z2((700, 448))[0], 9, 'round', .8); row((2420, 776), (2860, 612), 10, 'ginkgo', .85); row((2424, 826), (2880, 686), 10, 'ginkgo', .85); row((2500, 772), (2850, 654), 12, 'round', .75)
row(Z1((100, 660))[0], Z1((150, 640))[0], 10, 'round', .8); row(Z1((90, 770))[0], Z1((150, 790))[0], 10, 'round', .8); row(Z1((400, 752))[0], Z1((480, 742))[0], 9, 'round', .75); row(Z1((580, 760))[0], Z1((670, 870))[0], 10, 'deco', 1.1); row(Z1((575, 660))[0], Z1((560, 620))[0], 9, 'meta'); row(Z1((460, 620))[0], Z1((440, 690))[0], 9, 'meta')
row(Z4((691, 569))[0], Z4((745, 707))[0], 6, 'pine', .42); row(Z4((709, 563))[0], Z4((763, 701))[0], 6, 'pine', .42); row(Z3((440, 400))[0], Z3((500, 420))[0], 9, 'round', .8)
for ps, k, s in ROWS:
    for p in ps:
        if SITE.buffer(-1).contains(Point(*p)) and not VIEW.contains(Point(*p)): tree(*p, k, s); addt(*p)
pond = WG.buffer(14); paths = unary_union([g for n, g in R if n in ('path', 'brick')]).buffer(5); shapely.prepare(paths); shapely.prepare(pond); cnt = {}
ZN = gf(_r.randn(90, 130), 5); ZN /= ZN.std()
for x, z in cand:
    if not ok(x, z): continue
    addt(x, z); u = rr.random(); near = shapely.contains_xy(paths, x, z); pd = shapely.contains_xy(pond, x, z); zn = map_coordinates(ZN, [[(z + 420) / 10], [(x + 660) / 10]], order=1, mode='nearest')[0]
    k = 'pine' if zn > .9 and u < .7 else 'meta' if zn < -1.4 and u < .6 else ('deco' if u < (.3 if near else .05) else 'round' if u < .88 else 'pine' if u < .96 else 'ginkgo'); tree(x, z, k, rr.uniform(.85, 1.12)); cnt[k] = cnt.get(k, 0) + 1
print('나무', sum(cnt.values()), cnt, '줄', sum(len(r[0]) for r in ROWS), round(time.time() - t0, 1))
# 관목: 길가 덤불
nb = 0; sh = unary_union([g for n, g in R if n in ('forest', 'lawn')]); eg = sh.buffer(-1.1).boundary.intersection(unary_union([g for n, g in R if n in ('brick', 'gran')]).buffer(2)); 
for l in (eg.geoms if hasattr(eg, 'geoms') else [eg]):
    if l.length < 8: continue
    for d in np.arange(1, l.length, 4.2):
        p = l.interpolate(d)
        if BU.contains(p) or not SITE.buffer(-2).contains(p): continue
        s = rr.uniform(.55, .85); WD[tile(p.x, p.y)].ico((p.x, Y(p.x, p.y)[0] + s * .45, p.y), (s * 1.25, s, s * 1.25), rr.choice(['#56803c', '#4c7638', '#648c44', '#b85a6a', '#6a9048']), rr.randrange(1 << 30)); nb += 1
print('관목', nb)
if __name__ == '__main__':
    O = sys.argv[1]
    for i in range(6): MS[i].write(f'{O}/land{i + 1}.glb'); WD[i].write(f'{O}/wood{i + 1}.glb')
