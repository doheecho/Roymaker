# 바닥: 단·길·주차장·계단을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(텐즈힐 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
ho = lambda px, py: float(OUT(*D(px, py))[0])
def prof(L, H):                                         # 길을 따라 높이: H = [(마디 번호, 높이)]
    c = list(L.coords); d = [L.project(Point(c[i])) for i, _ in H]; f = PchipInterpolator(d, [h for _, h in H]); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), d[0], d[-1]))
def curvy(q, n=6):                                      # (px, py, 높이 또는 없음) 마디 → 둥글린 선과 높이 함수
    p = [np.array(D(*t[:2]), float) for t in q]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): m0, m1 = (a + b) / 2, (b + c) / 2; r = min(9, dist(a, b) / 2, dist(b, c) / 2); u = b + (a - b) / dist(a, b) * r; v = b + (c - b) / dist(b, c) * r; o += list(bez(u, v, b, n))
    L = LineString([tuple(t) for t in o + [p[-1]]]); H = [(L.project(Point(p[i])), t[2]) for i, t in enumerate(q) if len(t) > 2]; f = PchipInterpolator([h[0] for h in H], [h[1] for h in H]); return L, (lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), H[0][0], H[-1][0])))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m)); STAIRS = []
def stairs(a, b, w, h0, h1, m='conc', rise=.27, rail=True):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    STAIRS.append((a, b, w, h0, h1, rail)); a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add('stair', Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
C, F, Gh, Hh, Ih, Jh = (T[k] for k in 'CFGHIJ')
# ── 단지 안 길(px, 높이). 북문(무학봉길·무학봉7길 삼거리) → 102·103동 → 104·105동 → 106·111동 앞 → 가운뎃길 → 정문(난계로4길) ──
HN = float(OUT(*D(1762, 100))[0]); HG = float(OUT(*D(1378, 1186))[0])
W_ = 6 * S / 2                                          # 길 반폭
MAIN = curvy([(1752, 86, HN), (1772, 116, HN), (1800, 145, -19.3), (1822, 180), (1822, 215), (1800, 238, -19.35), (1760, 243), (1700, 233, -19.2), (1640, 258), (1566, 323, -19), (1509, 366, -18.8), (1450, 409, -18.2), (1354, 477, -16.8), (1250, 545, -15.5), (1195, 585, -15), (1140, 643, -14.7), (1095, 671, -14.1), (1000, 710, -12.4), (940, 733, -11.3), (880, 748, -10.8), (740, 780, -10.8), (612, 780, -10.8)])
GF = curvy([(862, 758, -10.8), (862, 800, -10.6), (862, 935, -6.95), (862, 975, -6.8)])
FW = curvy([(885, 958, -6.8), (862, 952, -6.75), (780, 952, -5.2), (620, 952, -2.6), (567, 950, -2.2), (556, 948, -2.2)])
FE = curvy([(850, 955, -6.8), (905, 965, -6.8), (960, 990, -6.6), (1020, 1002, -6.4), (1150, 1003, -6.1), (1200, 1020, -5.9), (1250, 1065, -5.7), (1340, 1145, -5.7), (1374, 1180, HG), (1398, 1204, HG)])
SH = curvy([(1132, 640, -14.7), (1160, 672, -14.8), (1205, 735, -14.8), (1240, 790, -15), (1244, 846, -15.2)])
LANES = dict(MAIN=MAIN, GF=GF, FW=FW, FE=FE, SH=SH)
# ── 건물 밑 ──
for k in PL: add('base', foot(k).buffer(.25), PADH[k] - .14, 'conc')
ECCG, KIDG = Polygon(D_(*ECC)), Polygon(D_(*KID)); add('base', ECCG, Jh, 'paver'); add('base', KIDG, TK, 'paver')
# ── 주차장 입구 셋: 115동 앞마당 밑, 104동 밑, 107동 앞마당 밑 ──
UND = {'115': ((612, 799), (612, 762), Gh), '104': ((1396, 508), (1368, 478), Ih), '107': ((1229, 846), (1261, 846), -15.2)}
_a, _b = np.array(D(*UND['104'][0])), np.array(D(*UND['104'][1])); _u = (_b - _a) / dist(_a, _b); _n = np.array((_u[1], -_u[0])) * 6.2 * S; _q = Polygon([_a, _b, _b + _n, _a + _n]); add('under', _q, Ih - .02, 'asphalt')
# ── 계단 ──
HS = ho(870, 1425); stairs((870, 1296), (870, 1366), 12, C, HS); HW = float(OUT(-37, -775)[0]); WBR = G_((370, 893), (497, 893), (497, 917), (370, 917)); add('bridge', WBR, HW, 'paver'); stairs((508, 976), (508, 897), 6.2, C, HW); add('bridge', G_((497, 886), (519, 886), (519, 917), (497, 917)), HW, 'paver')
stairs((1276, 784), (1284, 856), 5.4, Hh, T107); stairs((848, 1000), (838, 1052), 5, F, C - .1); stairs((884, 858), (884, 822), 3.4, PLZ, -8.6)
reg = [r for r in reg if not (r[0] == 'stair' and abs(r[1].centroid.x - D(884, 840)[0]) < 1.5 and abs(r[1].centroid.y - D(884, 840)[1]) < 9)]; STAIRS.pop()
# ── 길 ──
for n, (L, f) in LANES.items(): add('drive', L.buffer(W_, cap_style=2, join_style=1), f, 'asphalt')
# ── 주차장 ──
LOTS = {'yard': (G_((540, 915), (600, 915), (598, 965), (592, 985), (606, 1003), (655, 982), (808, 980), (806, 1240), (715, 1240), (715, 1085), (700, 1070), (590, 1065), (575, 1040), (545, 985)), C), 'I': (unary_union([G_((1478, 360), (1545, 335), (1548, 368), (1605, 430), (1508, 560), (1492, 543), (1470, 520), (1443, 498), (1396, 508), (1368, 478), (1425, 455), (1500, 440), (1525, 410), (1510, 385), (1490, 385)), L_((1470, 372), (1510, 410)).buffer(6)]), Ih),
        'J': (G_((1720, 246), (1775, 250), (1757, 290), (1760, 310), (1722, 352), (1668, 335), (1700, 290), (1715, 262)), Jh), 'H': (G_((1192, 640), (1275, 560), (1320, 550), (1350, 570), (1262, 660), (1215, 720), (1172, 690)), Hh), 'G': (G_((612, 762), (795, 756), (845, 728), (905, 740), (895, 790), (845, 795), (620, 814), (612, 814)), Gh), 'deck': (G_((508, 745), (612, 745), (612, 843), (538, 843), (538, 915), (508, 915)), C)}
for n, (g, h) in LOTS.items(): add('lot', g, h, 'asphalt')
# ── 놀이터·운동장·광장 ──
PLAY = {'106': (Polygon([(D(1085, 745)[0] + 15 * cos(t) * (1.15 if cos(t) > 0 else 1), D(1085, 745)[1] + 11.5 * sin(t)) for t in np.linspace(0, 2 * pi, 25)[:-1]]), PLZ, 'rubberb'), 'yard': (Point(D(655, 1145)).buffer(12.5), C, 'rubberg'), '105': (G_((1312, 650), (1350, 612), (1398, 655), (1392, 690), (1350, 712), (1318, 690)), Hh, 'rubberb')}
for k, (g, h, m) in PLAY.items(): add('play', g, h + .02, m)
SPT = affinity.scale(Point(D(1022, 1128)).buffer(1), 24, 15.5); add('court', SPT, -3.2, 'courtg')
GPZ = G_((1300, 1078), (1335, 1066), (1420, 1062), (1420, 1150), (1346, 1174), (1330, 1112)); add('plaza', GPZ, lambda x, z: -5.7 + (edgeh(x, z) + 5.7) * np.clip(1 - (shapely.distance(SITE.exterior, shapely.points(x, z)) - 1) / 9, 0, 1), 'rbrickp')
add('gate', G_((835, 1366), (905, 1366), (905, 1450), (835, 1450)), lambda x, z: HS + (edgeh(x, z) - HS) * np.clip((np.asarray(z) - D(870, 1370)[1]) / 12, 0, 1), 'rbrickp')
add('side', G_((1782, 60), (1812, 90), (1838, 150), (1842, 230), (1860, 235), (1876, 200), (1926, 152), (1990, 150), (1960, 60), (1880, 20)).difference(ECCG.buffer(.01)).intersection(ECCG.buffer(5.5)), lambda x, z: np.clip(OUT(x, z), -21.4, Jh), 'paver')
# ── 단 ──
def around(k, m): return foot(k).buffer(m, join_style=2)
KIDY = G_((1872, 182), (1926, 136), (2012, 218), (1948, 292), (1862, 236))
yardz = G_((520, 990), (905, 1010), (905, 1300), (850, 1390), (690, 1390), (600, 1330), (540, 1300))
PADS = {'corr': (G_((534, 812), (846, 812), (846, 930), (534, 930)), C, 0), 'plz': (G_((880, 772), (905, 748), (960, 735), (1080, 700), (1128, 680), (1150, 690), (1190, 730), (1215, 775), (1222, 850), (1212, 890), (880, 890)), PLZ, 1), 'p107': (unary_union([G_((1262, 850), (1290, 850), (1290, 920), (1278, 1000), (1250, 1010), (1235, 980), (1226, 860), (1226, 850)), around('107', 4)]), T107, 1), 'p108': (around('108', 5.5), T108, 1),
        'ht': (G_((1240, 690), (1345, 565), (1368, 545), (1450, 628), (1480, 655), (1299, 848), (1262, 846), (1250, 790)), Hh, 0), 'p104': (around('104', 4), Hh, 1), 'p105': (around('105', 4), Hh, 1), 'p102': (around('102', 4.5), Ih, 1), 'p103': (around('103', 4), Ih, 1), 'p101': (around('101', 4), Jh, 1), 'kid': (KIDY, TK, 0), 'sport': (SPT.buffer(3), -3.2, 1),
        **{f'p{k}': (around(k, 4 if k in ('114', '115') else 5.5), C, 1) for k in ('109', '110', '111', '112', '113', '114', '115')}, 'yard': (yardz, C, 0)}
hP = lambda *q: curvy(q, 5)
PATHS = [(hP((905, 1052, C), (922, 1052, -2.6), (930, 1090, -3.1)), 4), (hP((905, 1262, C), (980, 1250, -2.6), (1010, 1208, -3.1)), 4), (hP((1010, 1255, -2.8), (1080, 1262, -3.2), (1112, 1238, -4.2)), 4), (hP((1112, 1140, -3.3), (1160, 1120, -4), (1212, 1090, -5), (1236, 1068, -5.7)), 4), (hP((1112, 1230, -4.3), (1160, 1165, -4.4), (1226, 1108, -4.7), (1286, 1108, -5.5)), 4), (hP((1026, 1072, -3.2), (1030, 1040, -4.6), (1034, 1018, -6.3)), 4), (hP((1290, 1108, -5.6), (1320, 1130, -5.6)), 5)]
for (L, f), w in PATHS: add('path', L.buffer(w * S / 2 * .9, cap_style=1, join_style=1).intersection(SITE), f, 'paver')
EXT = LineString(SITE.exterior.coords); NW_ = SITE.intersection(NANL.buffer(22.5 + 10.5)).intersection(box(-60, -872, 60, -640)).buffer(-.1).buffer(.1)
def edgeh(x, z): p = shapely.line_interpolate_point(EXT, shapely.line_locate_point(EXT, shapely.points(x, z))); return OUT(shapely.get_x(p), shapely.get_y(p))
for n, (g, h, w) in PADS.items():
    k = n[1:]; g = g.intersection(SITE)
    if k in PL: add('walk', g.intersection(around(k, 3)), h, 'paver'); add('lawn', g.difference(NANL.buffer(22.5 + 2.6)), h + .1, 'grass')
    elif n == 'plz': add('walk', g, h, 'vpave')
    elif n == 'sport': add('walk', g, h, 'paver')
    elif n in ('kid', 'corr'): add('walk', g, h, 'paver')
    else: add('lawn', g, h + .1, 'grass')
add('bank', NW_, edgeh, 'grass')                          # 난계로 쪽 방음벽 뒤 나무 띠: 길 높이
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
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; print('북문', HN, '정문', HG, '남문', HS, '서문', HW)
    f, a = plt.subplots(figsize=(26, 22)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=-24, vmax=10); a.contour(gx_, gz_, Dd, levels=np.arange(-24, 10, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(drive='m', free='c', stair='r', path='w', lot='b').get(n, 'y'))
        if g.area > 40 and n not in ('stair',): p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=8)
    for k in PL: a.plot(*foot(k).exterior.xy, 'b-', lw=1.4); a.text(*PL[k], k, color='b')
    for g in geoms(SITE):
        for p in list(g.exterior.coords)[::3]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=8, color='r')
    plt.tight_layout(); plt.savefig('/home/claude/work/grd.jpg', dpi=74); print(len(REG))
