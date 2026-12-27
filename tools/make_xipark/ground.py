# 바닥: 단·계단·경사로·주차장 입구를 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(벽산아파트 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
def ln(L, h0, h1, s0=0, s1=0): return lambda x, z: h0 + (h1 - h0) * np.clip((shapely.line_locate_point(L, shapely.points(x, z)) - s0) / max(1, L.length - s0 - s1), 0, 1)
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1, m='conc', rise=.27, n='stair'):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
ST_ = float(outer(*D(1296, 808))[0]) + .45; BG_ = float(outer(*D(1085, 1450))[0]) + .45; SS_ = float(outer(*D(1140, 1318))[0]) + .45; CH_ = float(outer(*D(986, 1759))[0]) + .45
# ── 상가 앞 광장(써브웨이 모퉁이·웰픽마켓 앞), 남동 지하주차장 입구, 큰 계단 ──
PLAZA = G_((1310, 1162), (1172, 1192), (1140, 1212), (1160, 1330), (1330, 1260))
add('hole', G_((1212, 1183), (1176, 1191), (1173, 1180), (1209, 1172)), 7.6, 'asphalt')                 # 13길 쪽 주차장 굴
stairs((1148, 1302), (1108, 1204), 13, SS_, T3, 'conc')
add('ev', G_((1172, 1192), (1146, 1199), (1140, 1172), (1166, 1165)), T3, 'paver')
add('plaza', PLAZA, OUT, 'paver')
PORT = {}
# ── 정문 진입로(금호로 → 107·105 밑 지하주차장) ──
MAIN = LineString(D_((1300, 808), (948, 808))); GY = 16.6
add('drive', LineString(D_((1304, 808), (974, 808))).buffer(8.2, cap_style=2), ln(MAIN, ST_, GY, 4, 40), 'asphalt')
add('side', LineString(D_((1304, 808), (978, 808))).buffer(11.4, cap_style=2), ln(MAIN, ST_ + .22, GY + .3, 4, 40), 'paver')
# ── 후문 진입로(금호로13길 → 104·103 밑 지하주차장)와 옆 계단 ──
BACK = LineString(D_((1092, 1450), (972, 1446))); BY_ = BG_ + 1.0
add('drive', LineString(D_((1096, 1450), (973, 1446))).buffer(6.6, cap_style=2), ln(BACK, BG_, BY_, 3, 8), 'asphalt')
stairs((1062, 1416), (988, 1413), 5, BG_ + .3, T2, 'conc', .28)
add('side', LineString(D_((1096, 1417), (1060, 1416))).buffer(3.2, cap_style=2), OUT, 'paver')
add('shelf', SITE.difference(SITE.buffer(-4)).intersection(G_((1138, 1322), (1200, 1340), (1140, 1425), (1040, 1408), (1090, 1330))), lambda x, z: OUT(x, z) + 4, 'grass')      # 13길 모퉁이 붉은 벽돌 옹벽
# ── 어린이집·놀이터 앞마당, 남쪽 비상차로 ──
PLAYK = BX(1000, 1050, 1601, 1672).intersection(SITE.buffer(-2.2)).buffer(-.3).buffer(.3); KID = G_((984, 1470), (1090, 1470), (1090, 1600), (984, 1600)); KY = float(outer(*D(1066, 1500))[0]) + .55
add('kid', KID, lambda x, z: np.minimum(OUT(x, z), 12.5), 'paver')
add('play', PLAYK, 11.6, 'rubber')
FIRE = LineString(D_((986, 1759), (905, 1764), (712, 1781), (640, 1788)))
add('drive', LineString(D_((1010, 1757), (905, 1764), (712, 1781), (650, 1787))).buffer(4.6, cap_style=2, join_style=1), ln(FIRE, CH_, T1, 4, 2), 'asphalt')
# ── 단 사이 계단과 완만한 길 ──
for y in (1120, 1437): add('ramp', LineString(D_((712, y), (664, y))).buffer(5, cap_style=2), ln(LineString(D_((712, y), (664, y))), T2, T1, .4, .4), 'paver')
add('ramp', LineString(D_((752, 610), (700, 640))).buffer(4.4, cap_style=2), ln(LineString(D_((752, 610), (700, 640))), T2, T1, .4, .4), 'paver')
stairs((1032, 1118), (985, 1118), 9, T3, T2, 'conc'); stairs((1024, 530), (985, 530), 7, T4, T2, 'conc')
stairs((516, 1140), (461, 1140), 5, T1, float(outer(*D(456, 1140))[0]) + .2, 'wood', .28)                      # 금호산15가길로 오르는 나무 계단
# ── 단 ──
PADS = {'p109': (G_((984, 440), (1330, 440), (1330, 776), (984, 776)), T4), 'p108': (G_((984, 838), (1330, 838), (1330, 1163), (1172, 1192), (1130, 1201), (984, 1201)), T3),
        'pm': (G_((730, 440), (984, 440), (984, 1201), (1000, 1201), (1040, 1230), (1040, 1400), (984, 1408), (984, 1738), (688, 1760), (688, 640), (730, 640)), T2), 'pw': (G_((400, 440), (730, 440), (730, 640), (688, 640), (688, 1768), (560, 1812), (400, 1850)), T1)}
CORE = {'p109': SITE.buffer(-2.4), 'p108': unary_union([SITE.buffer(-3).intersection(BX(900, 1180, 700, 1300)), SITE.intersection(BX(1100, 1340, 838, 1240))]), 'pm': SITE.buffer(-9), 'pw': SITE.intersection(BX(505, 740, 640, 1812))}
PADG = {n: g.intersection(CORE[n]) for n, (g, h) in PADS.items()}
add('court', BX(994, 1030, 1270, 1352), T2, 'court')
for q in (BX(722, 770, 850, 890), BX(735, 775, 1458, 1500), BX(552, 600, 770, 815)): add('play', q.difference(ALLF.buffer(1.5)), T2 if q.centroid.x > D(688, 0)[0] else T1, 'rubber')
add('play', BX(1052, 1100, 858, 886).difference(ALLF.buffer(1)), T3, 'rubber')
POND = Polygon(D_((822, 800), (838, 792), (886, 792), (890, 838), (850, 848), (820, 838))).buffer(2).buffer(-1); add('pond', POND, T2 - .5, 'water')
WALK = unary_union([ALLF.buffer(5.5, join_style=2)] + [LineString(D_(*q)).buffer(w) for q, w in (([(484, 830), (480, 1000), (480, 1300), (484, 1700), (500, 1760), (560, 1784), (660, 1788)], 3), ([(484, 830), (520, 760), (600, 680), (700, 620), (760, 600)], 3), ([(664, 1120), (500, 1130)], 4), ([(664, 1437), (484, 1440)], 4), ([(700, 660), (700, 1775)], 4), ([(968, 520), (968, 1722)], 3.4), ([(712, 1120), (985, 1118)], 5), ([(712, 1437), (980, 1437)], 5), ([(1032, 1118), (1190, 1130), (1110, 1200)], 4.6), ([(1000, 850), (1000, 1190)], 3.4), ([(1000, 850), (1280, 850)], 3), ([(1024, 530), (1230, 530), (1262, 690), (1270, 770), (1000, 770), (1000, 530)], 3.2), ([(760, 540), (980, 530)], 3.2), ([(700, 1742), (970, 1716)], 3))])
for n, g in PADG.items(): h = PADS[n][1]; add('walk', g.intersection(WALK).buffer(-.4).buffer(.4), h, 'paver'); add('lawn', g, h + .1, 'grass')
used = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.08), f, m))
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
from scipy.ndimage import distance_transform_edt
fixm = inside & ~free; NP = np.zeros(H.shape)            # 같은 블록 안에서 가장 가까운 단의 높이
for g in geoms(SITE):
    k = inside & shapely.contains_xy(g, gx_, gz_); q = k & fixm
    if q.any(): _i = distance_transform_edt(~q, return_distances=False, return_indices=True); NP[k] = H[_i[0], _i[1]][k]
    else: NP[k] = EH[k].max()
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e] or abs(H[a, e] - NP[j, i]) < (7.5 if gx_[j, i] < -850 or gz_[j, i] < -300 else 2.2): b[k] += H[a, e]; n += 1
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
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(15, 23)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=2, vmax=38); a.contour(gx_, gz_, Dd, levels=range(0, 44, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(drive='m', free='c', stair='r').get(n, 'y'))
        if g.area > 60 and n != 'stair': p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=7)
    for k in PL: a.plot(*foot(k).exterior.xy, 'b-', lw=1); a.text(*foot(k).centroid.coords[0], k, color='b')
    P = np.array([p for p in SITE.exterior.coords]); 
    for p in P[::2]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=6, color='r')
    plt.tight_layout(); plt.savefig('/home/claude/w/px/grd.png', dpi=60); print(len(REG), ST_, BG_, SS_, CH_)
