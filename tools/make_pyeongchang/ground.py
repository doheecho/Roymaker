# 땅 높이와 바닥 구역. 좌표·높이 모두 로컬 m(layout.py 참고). REG = [(이름, 다각형, 높이함수, 무늬)] 앞에 있는 것이 이긴다
# 구역끼리 높이가 다르면 그 경계에 옹벽이 선다. python3 ground.py → ground.json·hgrid.bin(build.mjs가 읽는다)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['s']).reshape(_n['nz'], _n['nx'])      # 만들기 전 게임 지형
def nat(x, z): return (map_coordinates(_G, [(A1(z) * S + OZ - _n['z0']) / _n['c'], (A1(x) * S + OX - _n['x0']) / _n['c']], order=1, mode='nearest') - OY) / S
loc = lambda p, L: shapely.line_locate_point(L, shapely.points(A1(p[0]), A1(p[1])))
def along(L, pts):                                       # [(지도 px 점 또는 거리, 높이)…] → 높이함수
    d = np.array([L.project(Point(c2(p))) if isinstance(p, tuple) else p for p, h in pts], float); o = np.argsort(d); f = PchipInterpolator(d[o], np.array([h for p, h in pts], float)[o])
    return lambda x, z: f(np.clip(loc((x, z), L), d.min(), d.max()))
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
# ── 평창문화로: 실제 길 모양으로 다시 놓는다. 마디(로컬 m)·높이 ──
_raw = lambda x, z: ((x - OX) / S, (z - OZ) / S)
RN = [_raw(-7699.9, -8954.3), c2((700, 2112)), c2((940, 2020)), c2((1085, 1963)), c2((1255, 1865)), c2((1464, 1728)), c2((1660, 1472)), c2((2338, 432)), c2((2468, 262)), c2((2600, 158)), c2((2791, 49)), (110., -148.), _raw(-6316.1, -9829.6)]
R1 = lambda p: (round(p[0] * S + OX, 1), round(p[1] * S + OZ, 1)); mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
RSEG = [(RN[0], RN[1], None), (RN[1], mid(RN[2], RN[3]), RN[2]), (mid(RN[2], RN[3]), mid(RN[4], RN[5]), RN[4]), (mid(RN[4], RN[5]), RN[6], RN[5]), (RN[6], RN[7], None), (RN[7], mid(RN[8], RN[9]), RN[8]), (mid(RN[8], RN[9]), RN[10], RN[9]), (RN[10], RN[11], None), (RN[11], RN[12], None)]
def bz(a, b, k, n=14):
    a, b = np.array(a), np.array(b); k = (a + b) / 2 if k is None else np.array(k); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b
ROAD = LineString(np.vstack([bz(*q)[(0 if i == 0 else 1):] for i, q in enumerate(RSEG)])); HW, SW = 13 / S, 5 / S
_e = lambda X: ROAD.project(Point(eel(X, 24.2)))
_rh = [(ROAD.project(Point(c2(p))), h) for p, h in (((700, 2112), -8.5), ((940, 2020), -7.3), ((1085, 1963), -6.5), ((1255, 1865), -5.5), ((1464, 1728), -4.2), ((1617, 1540), -3.0))] + [(_e(36), -1.75), (_e(21), -.55), (_e(12), -.4), (_e(-30), -.4), (ROAD.project(Point(c2((2338, 432)))), .1), (ROAD.project(Point(c2((2468, 262)))), -.1), (ROAD.project(Point(c2((2791, 49)))), -2.2), (ROAD.project(Point(110, -148)), float(nat(110, -148)[0]))]
_rh.sort(); _rd = np.array([a for a, b in _rh]); _rf = PchipInterpolator(_rd, [b for a, b in _rh])
def roadh(x, z): return _rf(np.clip(loc((x, z), ROAD), _rd[0], _rd[-1]))
RBAND = substring(ROAD, _rd[0], _rd[-1]).buffer(HW + SW, cap_style=2)
# ── 부지 ──
_site = PG((2700, 130), (2860, 170), (3040, 300), (3100, 395), (3160, 395), (3215, 470), (3330, 620), (3410, 740), (3370, 800), (3290, 850), (3240, 905), (3430, 1040), (3455, 1180), (3370, 1330), (3260, 1480), (3080, 1700), (2950, 1740), (2760, 1790), (2580, 1880), (2380, 1970), (2160, 2080), (2000, 2130), (1860, 2240), (1730, 2370), (1590, 2400), (1420, 2400), (1230, 2450), (960, 2450), (900, 2330), (868, 2190), (880, 2110), (1100, 1950), (1500, 1650), (1700, 1400), (2400, 330), (2560, 160))
SITE = max(geoms(_site.difference(RBAND.buffer(.02))), key=lambda g: g.area); SITE = Polygon(SITE.exterior.simplify(.1)).buffer(-.3).buffer(.3)
EDGE = [((2700, 130), -1.3), ((2860, 170), -.5), ((3040, 300), 2.6), ((3130, 395), 3.6), ((3215, 470), 3.4), ((3330, 620), 3.0), ((3410, 740), 3.2), ((3290, 850), 4.6), ((3240, 905), 5.0), ((3430, 1040), 5.4), ((3455, 1180), 6.2), ((3370, 1330), 7.2), ((3260, 1480), 7.0), ((3100, 1660), 4.5), ((3000, 1725), 1.0), ((2955, 1738), -1.4), ((2900, 1755), 1.0), ((2760, 1790), 4.2), ((2580, 1880), 3.8), ((2380, 1970), 2.2), ((2160, 2080), -1.0), ((2000, 2130), -4.0), ((1860, 2240), -6.6), ((1730, 2370), -9.0), ((1640, 2392), -9.4), ((1560, 2400), -11.0), ((1420, 2400), -12.6), ((1230, 2450), -13.4), ((980, 2450), -14.2), ((925, 2390), -13.6), ((895, 2310), -11.2), ((868, 2200), -8.6)]
EP_ = np.array([c2(p) for p, h in EDGE]); EH_ = np.array([h for p, h in EDGE])
def edgeh(x, z):                                         # 부지 가장자리(길 말고) 높이: 가장자리를 따라 잇는다
    ring = LineString(SITE.exterior.coords); d = np.array([ring.project(Point(p)) for p in EP_]); o = np.argsort(d); return np.interp(loc((x, z), ring), np.r_[d[o][-1] - ring.length, d[o], d[o][0] + ring.length], np.r_[EH_[o][-1], EH_[o], EH_[o][0]])
# 바깥 땅: 길·부지 가장자리에서 시작해 FD m 밖의 원래 지형으로 매끈하게 이어지는 막
def solve(fix, H, ins, NA, lam):                         # ins 안에서 fix가 아닌 칸을 매끈한 막으로
    free = ins & ~fix; NZ, NX = H.shape; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); n0 = len(fj); ids[fj, fi] = range(n0); Ar, Ac, Av = [], [], []; b = lam * NA[fj, fi]; dg = np.full(n0, float(lam))
    for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
    H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b); return H
FD, oc = 58., 2. / S; _u = SITE.union(RBAND); _b = _u.buffer(FD + 6).bounds; ONX, ONZ = int((_b[2] - _b[0]) / oc) + 2, int((_b[3] - _b[1]) / oc) + 2; OGX, OGZ = _b[0], _b[1]
_ox, _oz = np.meshgrid(OGX + oc * np.arange(ONX), OGZ + oc * np.arange(ONZ)); _pt = shapely.points(_ox, _oz); ON = nat(_ox.ravel(), _oz.ravel()).reshape(ONZ, ONX); OH = ON.copy(); _in = shapely.contains(_u.buffer(FD), _pt); _in[[0, -1]] = _in[:, [0, -1]] = False
_rb = shapely.contains(RBAND.buffer(.9), _pt); _se = shapely.contains(SITE.buffer(.5), _pt) & ~_rb; OH[_rb] = roadh(_ox[_rb], _oz[_rb]); OH[_se] = edgeh(_ox[_se], _oz[_se]); _near = _se & ~shapely.contains(SITE.buffer(-4), _pt); OH[_se & ~_near] = 0
# 부지 안쪽 깊은 곳은 아무 값이나(안 쓰인다)
OH = solve(_rb | _se, OH, _in, ON, .0012); _ends = np.clip(1 - np.hypot(_ox - ROAD.interpolate(_rd[0]).x, _oz - ROAD.interpolate(_rd[0]).y) / 14, 0, 1)
def outer(x, z): return map_coordinates(OH, [(A1(z) - OGZ) / oc, (A1(x) - OGX) / oc], order=1, mode='nearest')
def OUT(x, z):                                           # 부지 밖에서 걷는 바닥(보도 윗면은 길보다 조금 높다)
    d = shapely.distance(RBAND, shapely.points(A1(x), A1(z))); return outer(x, z) + .04 + .24 * sm(1 - d / 2.5)
# ── 단지 안 높이 ──
fLOOP = along(LOOP, [(.0, .8), ((2640, 640), 1.0), ((2760, 583), 1.3), ((2870, 660), 2.3), ((2960, 685), 3.2), ((3110, 785), 4.8), ((3163, 878), 5.2), ((3055, 967), 4.9), ((2875, 998), 3.9), ((2805, 1070), 3.2), ((2738, 1220), 2.2), ((2655, 1235), 1.95), ((2530, 1190), 1.6), ((2512, 1075), 1.45), ((2555, 900), 1.1), (LOOP.length, .8)])
fGATE = along(GATE, [(.0, .1), (HW + SW, .36), ((2450, 538), .6), (GATE.length, .8)])
fALLEY = along(ALLEY, [(.0, -3.0), (HW + SW, -2.72), ((1883, 1688), -2.7), ((2047, 1752), -2.5), ((2094, 1737), -2.3), ((2176, 1585), -1.1), ((2241, 1507), -.35), (ALLEY.length, .25)])
fSOUTH = along(SOUTH, [(.0, -2.7), ((1803, 2011), -4.6), ((1721, 2200), -6.8), (SOUTH.length, -8.6)])
fBACK = along(BACK, [(.0, -4.25), ((1498, 1744), -4.3), ((1519, 1838), -4.8), ((1557, 2003), -5.7), ((1256, 2124), -6.5), ((1083, 2106), -6.75), (BACK.length, -6.9)])
fSTUB = along(STUB, [(.0, -6.6), (STUB.length, -8.4)])
fBED = along(BROOK, [(.0, -1.9), ((2860, 1525), -3.2), ((2706, 1502), -4.2), ((2664, 1340), -4.9), ((2550, 1258), -5.3), ((2400, 1330), -5.7), ((2240, 1348), -6.1), ((1975, 1318), -6.5), ((1862, 1540), -6.6), ((1775, 1730), -7.0), ((1725, 2000), -8.6), ((1560, 2210), -10.6), ((1240, 2350), -12.6), (BROOK.length, -14.0)])
PADH = dict(b101=1.3, b102=3.2, b103=2.4, cras=7.6, guard=.9, summit=-2.5, hyung=.3, chung=-.4, guibin=-2.1, blue=-2.9, dong=-2.2, house=-4.4, sema=-4.15, corner=-4.95, sense=-5.55, yuk=-5.9, row=-6.3, yj=-7.0, v1=-6.9, v2=-6.7, v3=-6.5, v4=-6.2, n1=-7.0, n2=-7.6)
LANE = unary_union([GATE.buffer(2.9, cap_style=2), LOOP.buffer(2.75)]); IN_ = Polygon(LOOP.coords).buffer(-2.95)
WET = unary_union([BROOK.buffer(1.9), POND.buffer(.8), substring(BROOK, BROOK.project(Point(c2((1775, 1730)))), BROOK.length).buffer(2.6), substring(BROOK, BROOK.project(Point(c2((1700, 2040)))), BROOK.length).buffer(3.6)]).buffer(.8).buffer(-.8).difference(EEL.buffer(.1))
CULV = PG((1990, 1260), (2120, 1310), (2105, 1350), (1975, 1330))
ALL_A = unary_union([ALLEY.buffer(2.7, cap_style=2), SOUTH.buffer(2.35, cap_style=2), Point(c2((2060, 1755))).buffer(4.2), PG((2290, 1450), (2390, 1430), (2425, 1478), (2400, 1520), (2300, 1500), (2270, 1515))])
fALL = lambda x, z: np.where(loc((x, z), SOUTH) > 5, fSOUTH(x, z), fALLEY(x, z)); fALL2 = lambda x, z: np.where(shapely.distance(SOUTH, shapely.points(A1(x), A1(z))) < shapely.distance(ALLEY, shapely.points(A1(x), A1(z))) - .01, fALL(x, z), fALLEY(x, z))
HPLZ = PG((2290, 1440), (2405, 1418), (2440, 1462), (2412, 1490), (2456, 1564), (2435, 1580), (2380, 1510), (2300, 1500))
BK_ = unary_union([BACK.buffer(2.35, cap_style=2), STUB.buffer(1.7)])
fBK = lambda x, z: np.where(shapely.distance(STUB, shapely.points(A1(x), A1(z))) < shapely.distance(BACK, shapely.points(A1(x), A1(z))), fSTUB(x, z), fBACK(x, z))
DECK = substring(ALLEY, HW + SW - .3, ALLEY.project(Point(c2((1872, 1684))))).buffer(3.1, cap_style=2)          # 평창7교 상판(모델이 만든다)
CTER = PG((2940, 560), (3020, 500), (3132, 440), (3215, 530), (3390, 705), (3350, 790), (3250, 850), (3195, 888), (3175, 800), (3080, 700), (3000, 660), (2890, 620)).difference(LOOP.buffer(3.0))       # 크래스빌 단
T102 = IN_.difference(PLAY.buffer(.6)); WT = PG((2540, 1180), (2490, 1140), (2590, 760), (2720, 690), (2860, 720), (2700, 960), (2600, 1180)).intersection(IN_)
f102 = lambda x, z: np.full(np.shape(A1(x)), 3.0)
SUMY = PG((2030, 1370), (2200, 1455), (2150, 1560), (2080, 1690), (2050, 1712), (1910, 1660), (1885, 1615), (1940, 1540), (1985, 1420)).difference(ALL_A.buffer(.2)).difference(WET.buffer(.6)).difference(EEL.buffer(.1))
SHOPF = PG((1560, 1640), (1735, 1560), (1720, 1700), (1670, 1950), (1600, 1940), (1560, 1850), (1530, 1800)).difference(WET.buffer(.5))
SHOPG = PG((1060, 2090), (1510, 1780), (1560, 1990), (1440, 2040), (1150, 2120)); YJY = PG((890, 2130), (1100, 2085), (1200, 2140), (1260, 2330), (900, 2330)); VIL = PG((1215, 2140), (1570, 2040), (1610, 2130), (1500, 2210), (1350, 2280), (1265, 2310))
SHD = along(ROAD, [(ROAD.project(Point(c2(p))), h + .22) for p, h in (((700, 2112), -8.5), ((940, 2020), -7.3), ((1085, 1963), -6.5), ((1255, 1865), -5.5), ((1464, 1728), -4.2), ((1617, 1540), -3.1))])
PADS = [(B[k].buffer(1.2 if k not in ('b102', 'b103', 'cras', 'summit') else .4), C(h)) for k, h in PADH.items()]
PADS += [(LANE, lambda x, z: np.where(shapely.distance(GATE, shapely.points(A1(x), A1(z))) < shapely.distance(LOOP, shapely.points(A1(x), A1(z))) - .01, fGATE(x, z), fLOOP(x, z))), (ALL_A, fALL2), (BK_, fBK), (HPLZ, C(.3)), (SHOPF, SHD), (SHOPG, SHD), (EEL.buffer(.6), C(-.05))]
# 바탕 막
ST = .8; b0 = SITE.bounds; GX, GZ = b0[0] - 3, b0[1] - 3; NX, NZ = int((b0[2] - GX) / ST) + 5, int((b0[3] - GZ) / ST) + 5; gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); ins = shapely.contains(SITE, PT)
H = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins & ~fix; H[k] = h(gx[k], gz[k]); fix |= k
# 개울가 둑 윗면: 물에서 1.6m 떨어진 띠를 단지·골목 높이로 당긴다
for g, h in ((PG((2350, 1300), (2500, 1235), (2560, 1225), (2640, 1250), (2690, 1330), (2710, 1440), (2740, 1470), (2900, 1500), (2960, 1580), (2990, 1560), (2900, 1440), (2760, 1420), (2700, 1300), (2640, 1210), (2480, 1210), (2230, 1290), (2230, 1320)).difference(WET.buffer(.3)), lambda x, z: np.interp(A1(x), [10, 40, 60, 75, 95], [.7, 1.2, 1.6, 2.2, 3.6])),):
    k = shapely.contains(g, PT) & ins & ~fix; H[k] = h(gx[k], gz[k]); fix |= k
H = solve(fix, H, ins, nat(gx.ravel(), gz.ravel()).reshape(NZ, NX), .0002)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
up = lambda d: (lambda x, z: base_h(x, z) + d)
REG0 = []; add = lambda n, g, f, m, w='conc': REG0.append((n, g, f, m, w))
add('bed', WET, fBED, 'bed', 'rubble')
for k, h in PADH.items(): add('pad', B[k], C(h), 'conc', 'conc')
add('lane', LANE, PADS[len(PADH)][1], 'asph', 'asph'); add('lane', ALL_A, fALL2, 'asph', 'rubble'); add('lane', HPLZ, C(.3), 'redf', 'rubble'); add('lane', BK_, fBK, 'asph', 'conc')
add('curb', LANE.buffer(.28).difference(DECK), lambda x, z: np.where(shapely.distance(GATE, shapely.points(A1(x), A1(z))) < shapely.distance(LOOP, shapely.points(A1(x), A1(z))) - .01, fGATE(x, z), fLOOP(x, z)) + .13, 'curb', 'curb')
# 계단: (이름, 아래 점 px, 위쪽을 향한 점 px, 시작 거리, 끝 거리, 반폭, 아래 높이, 위 높이)
STAIR = {}
for n_, a_, b_, d0, d1, hw_, h0, h1 in (('st1', (2537, 985), (2640, 985), 3.0, 6.6, 1.5, 1.3, 3.0), ('st2', (3163, 872), (3240, 846), 3.0, 7.9, 1.4, 5.2, 7.5), ('st3', (3130, 398), (3108, 500), 0.0, 8.4, 2.0, 3.75, 7.5)):
    a_, b_ = np.array(c2(a_)), np.array(c2(b_)); u_ = (b_ - a_) / np.hypot(*(b_ - a_)); p0, p1 = a_ + u_ * d0, a_ + u_ * d1; STAIR[n_] = (p0, p1, hw_, h0, h1)
    add('stair', LineString([p0, p1]).buffer(hw_, cap_style=2), (lambda p0=p0, u_=u_, L_=d1 - d0, h0=h0, h1=h1: (lambda x, z: h0 + (h1 - h0) * np.clip(((A1(x) - p0[0]) * u_[0] + (A1(z) - p0[1]) * u_[1]) / L_, 0, 1)))(), 'none', 'ashlar')
add('walk', unary_union([ALLEY.buffer(3.0, cap_style=2), SOUTH.buffer(2.6, cap_style=2)]), lambda x, z: fALL2(x, z) + .1, 'curb', 'rubble')
add('play', PLAY, C(2.2), 'rub', 'brick'); add('ter', CTER, C(7.5), 'lawn', 'cwall'); add('t102', T102, f102, 'lawn', 'bwall')
add('sumy', SUMY, C(-2.45), 'pave', 'rubble'); add('shop', SHOPF, lambda x, z: np.maximum(SHD(x, z), -4.6), 'bpav', 'rubble'); add('shop', SHOPG, SHD, 'bpav', 'conc')
add('shop', YJY, base_h, 'bpav', 'conc'); add('shop', VIL, base_h, 'pave', 'rubble')
add('grd', unary_union([B[k].buffer(9) for k in ('b101', 'b103')]), base_h, 'lawn', 'rubble'); add('floor', SITE, base_h, 'soil', 'rubble')
REG = []; used = EEL.buffer(.02)
for n, p, f, m, w in REG0:
    p = p.intersection(SITE).buffer(0); r = p.difference(used).buffer(-.03).buffer(.03); used = used.union(p)
    for g in geoms(r, .15): REG.append((n, g.simplify(.03), f, m, w))
[shapely.prepare(r[1]) for r in REG]; shapely.prepare(EEL); shapely.prepare(SITE)
def gha(x, z):                                           # 걷는 바닥 높이(다리 상판은 빼고)
    x, z = A1(x), A1(z); o = OUT(x, z); d = np.zeros(o.shape, bool); k = shapely.intersects_xy(EEL, x, z); o[k] = 0; d |= k
    for n, g, f, m, w in REG:
        b = g.bounds; k = ~d & (x >= b[0]) & (x <= b[2]) & (z >= b[1]) & (z <= b[3])
        if k.any(): k[k] = shapely.intersects_xy(g, x[k], z[k])
        if k.any(): o[k] = f(x[k], z[k]); d |= k
    r = ~d & shapely.contains_xy(SITE, x, z)
    if r.any(): o[r] = base_h(x[r], z[r])
    return o
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; Q = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if Q.intersects(k): yield from geoms(k if Q.contains(k) else poly.intersection(k), .002)
def export():
    out = {}; flat_ = {'pad', 'ter', 't102', 'sumy', 'play'}
    for n, g, f, m, w in REG:
        if n in ('pad', 'stair'): continue
        q = out.setdefault(m, [[], []]); V_, T_, F_ = [], [], 0
        for c in cells(g, 6. if n in flat_ else 1.6 if n in ('lane', 'curb', 'bed', 'walk') else 2.4):
            v, t = tris(c); V_.append(v); T_.append(t + F_); F_ += len(v)
        if not V_: continue
        v = np.vstack(V_); t = np.vstack(T_); u, inv = np.unique(v.round(3), axis=0, return_inverse=True); inv = inv.ravel(); h = f(u[:, 0], u[:, 1]); t = inv[t]; a, b, c = u[t[:, 0]], u[t[:, 1]], u[t[:, 2]]; cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); t[cr > 0] = t[cr > 0][:, ::-1]; t = t[np.abs(cr) > 1e-6]
        o = len(q[0]) // 3; q[0] += np.c_[u[:, 0], h, u[:, 1]].round(3).ravel().tolist(); q[1] += (t + o).ravel().tolist()
    walls = []
    for n, g, f, m, w in REG:
        for ri, ring in enumerate([g.exterior, *g.interiors]):
            L = LineString(ring.coords) if ring.is_ccw == (ri == 0) else LineString(list(ring.coords)[::-1]); L = shapely.segmentize(L, 1.2); p = np.array(L.coords); a, b = p[:-1], p[1:]; d = b - a; l = np.hypot(*d.T); ok = l > .01; a, b, d, l = a[ok], b[ok], d[ok], l[ok]; nx, nz = d[:, 1] / l, -d[:, 0] / l     # 바깥쪽
            e = .05; ha, hb = f(a[:, 0], a[:, 1]), f(b[:, 0], b[:, 1]); mx, mz = (a + b).T / 2; oa = gha(a[:, 0] + nx * e + d[:, 0] * .02, a[:, 1] + nz * e + d[:, 1] * .02); ob = gha(b[:, 0] + nx * e - d[:, 0] * .02, b[:, 1] + nz * e - d[:, 1] * .02); s = 0
            for i in range(len(a)):
                if max(ha[i] - oa[i], hb[i] - ob[i]) > .05: walls.append([w if n != 'pad' else 'conc', *np.round([a[i, 0], a[i, 1], b[i, 0], b[i, 1], min(oa[i], ha[i]) - .08, min(ob[i], hb[i]) - .08, ha[i], hb[i]], 3).tolist(), round(s, 2)])
                s += l[i]
    for L in [LineString(EEL.exterior.coords)]:           # 섬진강 모델 둘레: 우리 땅이 더 높은 곳은 위 반복에서 생긴다. 낮은 곳은 그 모델의 치마(1.6m)보다 깊은 만큼 벽을 댄다
        L = shapely.segmentize(L, 1.2); p = np.array(L.coords)
        if not EEL.exterior.is_ccw: p = p[::-1]
        s = 0
        for a, b in zip(p[:-1], p[1:]):
            d = b - a; l = np.hypot(*d); n_ = (d[1] / l, -d[0] / l); q = gha([a[0] + n_[0] * .06, b[0] + n_[0] * .06], [a[1] + n_[1] * .06, b[1] + n_[1] * .06])
            if min(q) < -1.2: walls.append(['rubble', *np.round([a[0] + n_[0] * .03, a[1] + n_[1] * .03, b[0] + n_[0] * .03, b[1] + n_[1] * .03, q[0] - .1, q[1] - .1, -.02, -.02], 3).tolist(), round(s, 2)])
            s += l
    G = .5; x0, z0 = floor(b0[0]) - 30, floor(b0[1]) - 30; nx_, nz_ = int((b0[2] + 30 - x0) / G), int((b0[3] + 30 - z0) / G); xx, zz = np.meshgrid(x0 + G * np.arange(nx_), z0 + G * np.arange(nz_)); hh = gha(xx.ravel(), zz.ravel()).astype('<f4'); hh.tofile('/tmp/pc_hgrid.bin')
    cs = lambda g: [round(float(v), 3) for p in g.coords for v in p[:2]]; bd = lambda L, f: [round(float(v), 3) for v in f(np.array(L.coords)[:, 0], np.array(L.coords)[:, 1])]; dn = lambda L: shapely.segmentize(L, 1.0)
    LL = dict(gate=(GATE, fGATE), loop=(LOOP, fLOOP), alley=(ALLEY, fALLEY), south=(SOUTH, fSOUTH), back=(BACK, fBACK), stub=(STUB, fSTUB), brook=(BROOK, fBED)); json.dump(dict(mesh=out, walls=walls, grid=[x0, z0, G, nx_, nz_], B={k: [list(map(lambda v: round(v, 3), p)) for p in list(Polygon(g.exterior).exterior.coords)[:-1]] for k, g in B.items()}, PAD=PADH, lines={k: dict(p=cs(dn(L)), h=bd(dn(L), f)) for k, (L, f) in LL.items()}, water=[dict(p=cs(g.exterior)) for g in geoms(WET)], road=dict(p=cs(dn(substring(ROAD, _rd[0], _rd[-1]))), h=bd(dn(substring(ROAD, _rd[0], _rd[-1])), roadh)), cter=[cs(g.exterior) for g in geoms(CTER)], t102=[cs(g.exterior) for g in geoms(T102, 5)], site=cs(SITE.exterior), stair={k: [*map(float, a), *map(float, b), w, h, t] for k, (a, b, w, h, t) in STAIR.items()}, ramp=cs(RAMP.exterior), eel=cs(EEL.exterior), play=cs(PLAY.exterior)), open('/tmp/pc_ground.json', 'w'), separators=(',', ':')); print('구역', len(REG), '벽', len(walls), '삼각형', sum(len(q[1]) // 3 for q in out.values()), os.path.getsize('/tmp/pc_ground.json') >> 10, 'KB')
if __name__ == '__main__':
    export()
