# 바닥: 단·길·계단·공원을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(풍림아이원 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
ho = lambda px, py: float(OUT(*D(px, py))[0])
def curvy(q, n=6):                                      # (px, py, 높이 또는 없음) 마디 → 둥글린 선과 높이 함수
    p = [np.array(D(*t[:2]), float) for t in q]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): m0, m1 = (a + b) / 2, (b + c) / 2; r = min(9, dist(a, b) / 2, dist(b, c) / 2); u = b + (a - b) / dist(a, b) * r; v = b + (c - b) / dist(b, c) * r; o += list(bez(u, v, b, n))
    L = LineString([tuple(t) for t in o + [p[-1]]]); H = [(L.project(Point(p[i])), t[2]) for i, t in enumerate(q) if len(t) > 2]; f = PchipInterpolator([h[0] for h in H], [h[1] for h in H]); return L, (lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), H[0][0], H[-1][0])))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m)); STAIRS = []
def stairs(a, b, w, h0, h1, m='conc', rise=.27, rail=True):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    STAIRS.append((a, b, w, h0, h1, rail)); a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add('stair', Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
W_ = 6.5 * S / 2                                        # 길 반폭
EXT = LineString(SITE.exterior.coords)
def edgeh(x, z): p = shapely.line_interpolate_point(EXT, shapely.line_locate_point(EXT, shapely.points(x, z))); return OUT(shapely.get_x(p), shapely.get_y(p))
def along_h(L, H): f = PchipInterpolator([L.project(Point(D(*p))) for p, _ in H], [h for _, h in H]); lo, hi = L.project(Point(D(*H[0][0]))), L.project(Point(D(*H[-1][0]))); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), lo, hi))
# ── 단지 안 길 ──
HG = ho(1186, 822); RC = np.array(D(1384, 748)); RO, RI_ = 18.5, 9.4       # 회차로 반지름(raw)
GATEL = curvy([(1176, 823, HG), (1205, 822, HG + .1), (1245, 820, P1 - .5), (1280, 803, P1 - .2), (1314, 781, P1), (1352, 760, P1)])
NL = curvy([(1395, 722, P1), (1401, 690, P1 - .1), (1403, 640, 3.8), (1406, 600, 2.9), (1412, 562, PN1), (1414, 540, PN1)])
RED = curvy([(1388, 774, P1), (1404, 793, 4.9), (1420, 818, 4.3), (1440, 848, 3.4), (1470, 878, 2.2), (1500, 904, 1.0), (1524, 928, .1), (1524, 950, -.6), (1502, 972, -1.8), (1474, 990, -3.1), (1452, 1006, P0)], 8)
RAMP = curvy([(1452, 1006, P0), (1432, 1026, P0 - .2), (1398, 1040, P0 - .6)])
LANES = dict(GATEL=GATEL, NL=NL, RED=RED, RAMP=RAMP)
# ── 건물·상가 밑 ──
for k in PL: add('base', foot(k).buffer(.2), PADH[k] - .14 if k != '101' else PN1, 'conc')
CHG = Polygon(D_((1195, 980), (1233, 978), (1236, 1036), (1198, 1039))); CHA = Polygon(D_((1233, 978), (1240, 978), (1271, 1024), (1268, 1032), (1236, 1036)))
add('base', CHG, CH['y'] - .1, 'conc'); add('base', CHA, CH['y'] - .1, 'conc')
# ── 101동 밑 상가: 지붕 마당(TD)과 앞마당(TS_) ──
SHOPV = [(1293, 551), (1301, 505), (1318, 480), (1366, 449), (1447, 498)]      # 상가 앞줄(px): 101동 날개 → 모서리 → 북동 끝
DECK = G_(*SHOPV, (1441, 520), (1431, 533), (1418, 500), (1392, 505), (1370, 526), (1352, 548), (1335, 568), (1319, 563))
FRONT = G_((1270, 556), (1293, 551), (1301, 505), (1318, 480), (1366, 449), (1360, 438), (1338, 448), (1306, 466), (1290, 492), (1278, 530))
HNW = ho(1318, 447); ST1 = ((1322, 456), (1331, 470)); 
# ── 지하주차장 입구(굴): 위에 지붕을 덮는다 ──
UND = {}
def under(k, px0, px1, w, h, top, m='asphalt'):          # px0(입구 가운데) → px1(안쪽), 폭 m
    a, b = np.array(D(*px0)), np.array(D(*px1)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])) * w * S / 2; g = Polygon([a - v, a + v, b + v, b - v]); UND[k] = (a, b, u, v, h, top); add('under', g, h, m)
under('north', (1414, 543), (1418, 523), 7.4, PN1, TD); under('street', (1583, 1093), (1572, 1077), 8.4, GF_ + .1, P0)
# ── 계단 ──
stairs((1395, 1171), (1389, 1149), 11, -5.4, P0, 'rbrickp'); HM = ho(1580, 916); stairs((1577, 921), (1566, 944), 5, HM + .1, P0)
if TS_ > HNW + .4: stairs(ST1[0], ST1[1], 16, HNW, TS_, 'conc')
stairs((1288, 936), (1277, 925), 5, P0, T103) if 0 else None
# ── 길 ──
HM7 = ho(1423, 655); add('lot', G_((1170, 803), (1212, 801), (1246, 801), (1262, 795), (1282, 818), (1255, 836), (1212, 842), (1170, 844)).intersection(SITE), GATEL[1], 'asphalt')
RND = Point(RC).buffer(RO); add('isl', Point(RC).buffer(RI_), P1 + .4, 'grass'); add('lot', RND, P1, 'asphalt')
add('lot', G_((1302, 775), (1330, 752), (1352, 745), (1356, 770), (1318, 800)), GATEL[1], 'asphalt')
for n, (L, f) in LANES.items(): add('drive', L.buffer(W_ if n != 'RAMP' else 3.2 * S, cap_style=2, join_style=1), f, 'red' if n == 'RED' else 'asphalt')
GPED = curvy([(1405, 652, 4.0), (1424, 654, HM7), (1436, 655, HM7)]); add('path', GPED[0].buffer(4.6, cap_style=2).intersection(SITE), GPED[1], 'paver')      # 무학봉7길로 나가는 쪽문
# ── 놀이터·운동장 ──
EL = lambda px, py, a, b, r: affinity.rotate(affinity.scale(Point(D(px, py)).buffer(1), a, b), r)
PLAY = {'mid': (unary_union([EL(1332, 948, 17, 13, 30), EL(1318, 972, 12, 10, 0), EL(1350, 935, 11, 8, 40)]), P0, 'rubberb'), '107': (EL(1523, 1002, 13, 9, 45), P0, 'rubberg'), '102': (EL(1272, 662, 15, 11, -50), 3.3, 'rubbert')}
add('path', G_((1255, 636), (1300, 632), (1306, 660), (1290, 690), (1250, 690)).buffer(1), 3.3, 'paver') if 0 else None
for k, (g, h, m) in PLAY.items(): add('play', g, h + .02, m)
CRT = Polygon([D(1390, 992), D(1407, 973), D(1428, 994), D(1411, 1014)]); add('court', CRT, P0 + .02, 'courtg')
GYM = G_((1330, 812), (1364, 800), (1384, 822), (1352, 846)); add('play', GYM, 4.7, 'courtg')       # 103동 북쪽 운동기구 마당
# ── 바닥 포장: 아래 마당 산책로·광장, 101동 앞마당, 103동 앞, 정문 옆 ──
RINGP = curvy([(1452, 985), (1415, 945), (1372, 900), (1340, 895), (1302, 920), (1283, 958, P0), (1300, 1002, P0), (1330, 1030), (1360, 1062), (1386, 1108), (1412, 1138), (1452, 1156), (1498, 1128), (1540, 1092), (1562, 1056)] and [(1452, 985, P0), (1415, 945), (1372, 900), (1340, 895), (1302, 920), (1283, 958), (1300, 1002), (1330, 1030), (1360, 1062), (1386, 1108), (1412, 1138), (1452, 1156), (1498, 1128), (1540, 1092), (1562, 1056, P0)], 8)[0]
add('walk', Point(D(1561, 1056)).buffer(10.5), P0, 'rbrickp'); add('walk', RINGP.buffer(5.4, cap_style=1, join_style=1), P0, 'vpave')
add('walk', G_((1440, 985), (1470, 1000), (1530, 1030), (1575, 1040), (1660, 1033), (1674, 1040), (1652, 1058), (1600, 1060), (1560, 1072), (1530, 1050), (1470, 1022), (1448, 1012)), P0, 'vpave')
NPZ = G_((1262, 600), (1282, 596), (1306, 604), (1330, 616), (1352, 600), (1376, 578), (1400, 552), (1398, 600), (1396, 645), (1350, 645), (1310, 632), (1270, 622)); add('walk', NPZ, PN1, 'vpave')
add('walk', G_((1262, 745), (1300, 770), (1262, 795), (1222, 797), (1195, 790), (1200, 772)), lambda x, z: np.minimum(P1 - .3, edgeh(x, z) + .5) * 0 + HG + .2, 'paver') if 0 else None
CPX = [(1184, 905), (1184, 1050)]; add('walk', G_((1170, 975), (1195, 975), (1198, 1042), (1170, 1044)).intersection(SITE), lambda x, z: edgeh(x, z), 'paver')      # 왕도교회 앞
add('walk', FRONT.intersection(SITE), TS_, 'rbrickp'); add('corner', G_((1270, 440), (1300, 425), (1365, 432), (1372, 452), (1300, 520), (1276, 560), (1262, 556)).intersection(SITE), lambda x, z: np.minimum(edgeh(x, z), TS_), 'paver')      # 상가 앞마당과 교차로 모서리 보도
# ── 단 ──
def around(k, m): return foot(k).buffer(m, join_style=2)
TER = affinity.translate(foot('101'), 0, 0).buffer(4.6, join_style=2).difference(foot('101').buffer(.2)).intersection(G_((1322, 640), (1318, 606), (1345, 588), (1380, 560), (1404, 537), (1436, 520), (1450, 560), (1380, 640))); add('lawn', DECK.difference(foot('101')), TD, 'grass'); add('terr', TER, TD, 'grass')
C103 = G_((1190, 902), (1222, 925), (1246, 946), (1290, 922), (1356, 868), (1360, 850), (1326, 816), (1230, 845), (1195, 858)); add('lawn', around('102', 5).intersection(SITE.buffer(-2.6)), T102, 'grass'); add('lawn', C103.intersection(SITE.buffer(-2.6)), T103, 'grass')
C104 = G_((1360, 868), (1392, 846), (1412, 868), (1442, 905), (1456, 938), (1484, 916), (1512, 946), (1490, 968), (1456, 988), (1410, 938), (1380, 905)); add('lawn', C104, T104, 'grass')
LOW = G_((1356, 872), (1296, 924), (1276, 938), (1268, 962), (1287, 1010), (1262, 1042), (1234, 1072), (1268, 1116), (1322, 1166), (1350, 1160), (1398, 1137), (1424, 1160), (1462, 1165), (1502, 1143), (1561, 1096), (1572, 1104), (1602, 1084), (1614, 1066), (1656, 1062), (1680, 1044), (1680, 988), (1605, 984), (1548, 944), (1510, 968), (1480, 992), (1460, 1000), (1405, 940))
add('lawn', LOW, P0 + .06, 'grass')
# ── 배롱소공원: 붉은 산책로와 둥근 마당 ──
BP = curvy([(1283, 1168, 2.0), (1340, 1171, -2.6), (1396, 1172, -5.4), (1470, 1168, -7.8), (1524, 1147, -9.6), (1560, 1118, -11.8), (1577, 1104, GF_ + .3)]); PKC = D(1397, 1203); PKH = -6.2
add('plaza', Point(PKC).buffer(12), PKH, 'paver'); add('plaza', G_((1387, 1212), (1407, 1212), (1410, 1244), (1385, 1244)).intersection(SITE), lambda x, z: PKH + (edgeh(x, z) - PKH) * np.clip((np.asarray(z) - D(1397, 1222)[1]) / 12, 0, 1), 'paver'); add('path', G_((1390, 1172), (1404, 1172), (1404, 1196), (1390, 1196)), lambda x, z: -5.4 + (PKH + 5.4) * np.clip((np.asarray(z) - D(1397, 1174)[1]) / 7, 0, 1), 'paver')
add('path', BP[0].buffer(2.4, cap_style=1, join_style=1).intersection(SITE), BP[1], 'rbrickp'); add('gate', G_((1225, 1150), (1249, 1133), (1286, 1166), (1262, 1183)).intersection(SITE), lambda x, z: edgeh(x, z), 'rbrickp')
add('yard', G_((1556, 1118), (1572, 1104), (1602, 1084), (1614, 1096), (1640, 1090), (1640, 1140), (1560, 1150)).intersection(SITE), lambda x, z: np.clip(edgeh(x, z), GF_ - 1, GF_ + .6), 'rbrickp')
# ── 무학봉7길·무학봉길 쪽 벽돌 옹벽 단 ──
def tier(L, r0, r1, px0, px1, up): g = SITE.intersection(L.buffer(r1)).difference(L.buffer(r0)); b = G_((px0, 300), (px1, 300), (px1, 1300), (px0, 1300)); return g.intersection(b), (lambda x, z: edgeh(x, z) + up)
for a in ((M7.line, 14.4, 24, 1452, 1640, 3.4), (M7.line, 14.4, 21, 1640, 1722, 5.2), (MH, 19, 64, 1626, 1700, 4.6), (MH, 19, 40, 1700, 1716, 4.6)): g, f = tier(*a); add('tier', g.difference(LOW.buffer(1.5)), f, 'grass')
BZ = G_((1440, 1172), (1530, 1132), (1572, 1096), (1562, 1088), (1500, 1138), (1440, 1160)); add('tier', BZ.difference(LOW), lambda x, z: BP[1](x, z) + .3, 'grass')      # 106동 아래 옹벽 앞 잔디
add('corner', G_((1728, 960), (1790, 960), (1790, 1000), (1735, 1040), (1720, 1010)).intersection(SITE).difference(G_((1700, 960), (1742, 978), (1744, 1004), (1700, 1060))), edgeh, 'paver')
add('edge', SITE.difference(SITE.buffer(-2.6)), edgeh, 'grass')
used = reg0 = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.03), f, m))
def lowest(A):                                          # 좁은 틈: 맞닿은 구역 가운데 낮은 쪽 높이를 그대로 잇는다(벽은 높은 쪽 가장자리에 선다)
    def f(x, z):
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); o = np.full(x.shape, 1e9)
        for _, g, fn, _m in A: q = shapely.get_point(shapely.shortest_line(g, P), 0); d = shapely.distance(g, P); v = np.ravel(fn(shapely.get_x(q), shapely.get_y(q))) * np.ones(x.shape); o = np.where(d < 7, np.minimum(o, v), o)
        return np.where(o < 1e8, o, A[0][2](x, z))
    return f
_fr = SITE.difference(used).buffer(-.03).buffer(.03); _wide = _fr.buffer(-2.6).buffer(2.75); NARROW = []
for g in geoms(_fr.difference(_wide), .3):
    A_ = [r for r in REG if r[0] not in ('stair', 'base') and r[1].distance(g) < .4]
    if not A_: continue
    c = g.representative_point(); v = [float(np.ravel(r[2](*[np.array([t]) for t in r[1].boundary.interpolate(r[1].boundary.project(c)).coords[0]]))[0]) for r in A_]
    if max(v) - min(v) > 1.6: NARROW.append(('narrow', g, lowest(A_), 'grass'))
REG += NARROW; used = unary_union([used] + [r[1] for r in NARROW])
FREE = geoms(SITE.difference(used).buffer(-.03).buffer(.03), .8)
def fixed(x, z):                                        # 배열: 정해진 구역 높이(없으면 nan)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = np.full(x.shape, np.nan)
    for _, g, f, _m in REG_FIX:
        k = np.isnan(o) & shapely.intersects_xy(g, x, z)
        if k.any(): o[k] = f(x[k], z[k])
    return o
REG_FIX = list(REG); [shapely.prepare(r[1]) for r in REG_FIX]; shapely.prepare(SITE)
ST = 2; b0 = SITE.bounds; GX, GZ = floor(b0[0] / ST) * ST - 8, floor(b0[1] / ST) * ST - 8; NX, NZ = int((b0[2] - GX) / ST) + 6, int((b0[3] - GZ) / ST) + 6
gx_, gz_ = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); inside = shapely.contains_xy(SITE, gx_, gz_)
EH = outer(gx_.ravel(), gz_.ravel()).reshape(NZ, NX) + .45; H = EH.copy(); fx = fixed(gx_[inside], gz_[inside]); free = np.zeros((NZ, NX), bool); t = H[inside]; t[~np.isnan(fx)] = fx[~np.isnan(fx)]; H[inside] = t; free[inside] = np.isnan(fx)
fixm = inside & ~free; NP = np.zeros(H.shape)            # 같은 블록 안에서 가장 가까운 단의 높이
for g in geoms(SITE):
    k = inside & shapely.contains_xy(g, gx_, gz_); q = k & fixm; _i = distance_transform_edt(~q, return_distances=False, return_indices=True); NP[k] = H[_i[0], _i[1]][k]
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):                  # 둘레 길보다 1.6 넘게 높으면 끌려 내려가지 않고 돌쌓기·옹벽이 된다
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e]:
            if abs(H[a, e] - NP[j, i]) < 5: b[k] += H[a, e]; n += 1
        elif abs(H[a, e] - NP[j, i]) < 1.6: b[k] += H[a, e]; n += 1
        else: b[k] += .12 * (H[a, e] + 1.8 * np.sign(NP[j, i] - H[a, e])); n += .12      # 비탈 끝을 길 쪽으로 조금 누른다
    r_.append(k); cc.append(k); v_.append(n)
H[fj, fi] = sla.spsolve(sp.csr_matrix((v_, (r_, cc))), b)
def lap(x, z):                                          # 빈 땅: 격자 안쪽 값만으로 보간
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); u, w = np.clip((x - GX) / ST, 0, NX - 1.001), np.clip((z - GZ) / ST, 0, NZ - 1.001); i, j = u.astype(int), w.astype(int); p, q = u - i, w - j; V = W = 0
    for a, e, t in ((j, i, (1 - p) * (1 - q)), (j, i + 1, p * (1 - q)), (j + 1, i, (1 - p) * q), (j + 1, i + 1, p * q)): k = np.where(free[a, e], t + 1e-6, np.where(inside[a, e], 1e-7, 1e-12)); V = V + H[a, e] * k; W = W + k
    return V / W
for g in FREE: REG.append(('free', g, lap, 'grass'))
def gha(x, z):                                          # 걷는 바닥 높이(배열)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = fixed(x, z); k = np.isnan(o)
    if k.any(): s = shapely.distance(SITE, shapely.points(x[k], z[k])) < .3; o[k] = np.where(s, lap(x[k], z[k]), outer(x[k], z[k]) + .45)
    return o
gh = lambda x, z: float(gha(x, z)[0])
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; print('정문', HG, '상가 앞', HNW, '쪽문', HM7, '계단', HM)
    f, a = plt.subplots(figsize=(26, 22)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=-24, vmax=14); a.contour(gx_, gz_, Dd, levels=np.arange(-24, 14, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(drive='m', free='c', stair='r', path='w', lot='b').get(n, 'y'))
        if g.area > 40 and n not in ('stair',): p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=8)
    for k in PL: a.plot(*foot(k).exterior.xy, 'b-', lw=1.4); a.text(*PL[k], k, color='b')
    for g in geoms(SITE):
        for p in list(g.exterior.coords)[::3]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=8, color='r')
    plt.tight_layout(); plt.savefig('/home/claude/work/grd.jpg', dpi=74); print(len(REG))
