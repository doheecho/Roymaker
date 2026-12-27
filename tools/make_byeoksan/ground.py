# 바닥: 동 앞마당(단)·주차장·경사로를 겹치지 않게 나누고, 남은 땅은 매끈하게 잇는다. 길보다 훨씬 높거나 낮은 가장자리는 옹벽이 된다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
G_ = lambda *q: Polygon(P_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
NR = lambda n: (lambda x, z: RD[n].h(x, z) + .45)
PADS = {'p5': (BX(900, 1330, 240, 640), 3.4, 'b5'), 'p303': (G_((900, 540), (1330, 540), (1340, 760), (1280, 800), (1262, 826), (1120, 826), (1120, 692), (900, 692)), -1.0, 'b3'), 'p302': (BX(900, 1120, 692, 826), -9.0, 'b3'), 'p301': (BX(900, 1300, 826, 990), -15.0, 'b3'),
        'p207': (G_((1200, 800), (1400, 800), (1400, 1019), (1230, 1019), (1230, 940), (1200, 940)), -10.4, 'b2'), 'proof': (BX(1190, 1245, 1066, 1190), -17.0, 'b2'), 'p205': (BX(1231, 1400, 1019, 1190), -14.6, 'b2'), 'p202': (BX(1250, 1400, 1180, 1312), -16.6, 'b22'), 'p201': (BX(1250, 1480, 1312, 1500), -17.8, 'b22'),
        'p111': (BX(1280, 1700, 640, 790), -1.0, 'b1'), 'p110': (BX(1340, 1700, 790, 916), -3.0, 'b1'), 'p107': (BX(1370, 1700, 916, 1062), -8.0, 'b1'), 'p105': (BX(1370, 1700, 1062, 1212), -12.2, 'b1'), 'p103': (BX(1370, 1700, 1212, 1478), -15.2, 'b1'), 'pkg': (BX(1480, 1700, 1478, 1600), -18.0, 'b1'),
        'mall': (BX(1080, 1240, 960, 1166).intersection(box(0, 0, json.load(open(os.path.join(HERE, 'mall.json')))['o'][0] + 10 * S, 999)), -30.2, 'bm'), 'edison': (BX(1180, 1262, 1166, 1258), -22.4, 'bm'), 'hana': (G_((1180, 1258), (1262, 1258), (1262, 1322), (1290, 1366), (1180, 1366)), -32.4, 'bm')}
_rc = lambda x, z, w, h, a: Polygon([(x + u * cos(radians(a)) + v * sin(radians(a)), z - u * sin(radians(a)) + v * cos(radians(a))) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))])
WEST = json.load(open(os.path.join(HERE, 'west.json')))
PADS.update({'plib': (box(60, 46, 140, 106), 5.0, 'bw1'), 'pkid': (box(60, 106, 140, 152), 5.2, 'bw1'), 'pisr': (_rc(WEST[2][3], WEST[2][4], 19, 31, WEST[2][6]), -18.6, 'bk')})
# 옹벽이 서는 비탈(길 옆 폭 3)만 길 높이로 잡아 주는 자리: (길, 블록)
VERGE = [('서쪽 진입로2', 'bk'), ('서쪽 진입로', 'bk'), ('서쪽 진입로2', 'b2'), ('서쪽 순환로 끝', 'b2'), ('난계로 옆길', 'bw1'), ('서쪽 순환로3', 'bm'), ('상가 뒷길', 'bm')]
DRIVE = [((1180, 402), (1140, 418)), ((968, 445), (1005, 452)), ((1302, 690), (1255, 692)), ((1000, 690), (1052, 700)), ((1013, 745), (1052, 836)), ((1373, 912), (1325, 914)), ((1373, 1068), (1330, 1066)), ((1226, 1016), (1226, 1072)), ((1384, 1212), (1330, 1196)), ((1463, 1376), (1425, 1376)), ((1330, 790), (1372, 776)), ((1371, 850), (1415, 850)), ((1373, 950), (1425, 950)), ((1373, 1088), (1420, 1088)), ((1463, 1302), (1505, 1302)), ((1492, 1504), (1540, 1506))]
LOTS = {'p5': [(1070, 1140, 372, 450), (1088, 1150, 450, 560), (1010, 1090, 356, 382)], 'p303': [(1252, 1296, 640, 745), (1000, 1120, 674, 690)], 'p302': [(1000, 1040, 694, 822), (1040, 1118, 694, 702)], 'p301': [(1035, 1230, 828, 845)], 'p207': [(1232, 1325, 910, 1012), (1325, 1366, 898, 921)], 'proof': [(1206, 1243, 1072, 1172)], 'p205': [(1262, 1326, 1056, 1136), (1326, 1364, 1056, 1074)],
        'p202': [(1268, 1284, 1190, 1306), (1284, 1326, 1190, 1296), (1326, 1366, 1186, 1206)], 'p201': [(1360, 1452, 1356, 1392)], 'p111': [(1330, 1450, 766, 787)], 'p110': [(1380, 1442, 800, 883)], 'p107': [(1390, 1497, 922, 1022)], 'p105': [(1390, 1509, 1060, 1168)], 'p103': [(1476, 1535, 1220, 1317), (1476, 1538, 1347, 1462)], 'pkg': [(1505, 1545, 1484, 1512)]}
ALLF = unary_union([foot(k) for k in PL] + list(EMPTY.values()))
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
TENNIS = Polygon([(379, 212), (410, 210), (420, 262), (388, 264)]).buffer(0) if 0 else BX(1212, 1262, 632, 690); PLAY = [BX(1440, 1482, 938, 1000), BX(1285, 1318, 925, 985), BX(1070, 1112, 470, 520)]
reg = []; PADG = {}
for n, (g, h, b) in PADS.items():
    g = g.intersection(BLK[b]).buffer(-2.4, join_style=2)
    if n in ('mall', 'edison', 'hana', 'proof', 'p201', 'plib', 'pkid', 'pisr'): g = g.intersection(SITE.buffer(-1.0, join_style=2))
    PADG[n] = g
def dh(a, b, rn, h):
    L = LineString([a, b]); r = min(ROADS, key=lambda r: r.line.distance(Point(a))); h0 = float(r.h(*a)) + .45; s0 = r.w / 2 + r.sw
    return lambda x, z: h0 + (h - h0) * np.clip((shapely.line_locate_point(L, shapely.points(x, z)) - s0) / max(1, L.length - s0 - 2), 0, 1)
for a, b in DRIVE:
    a, b = R_(*a), R_(*b); n = next((n for n, g in PADG.items() if g.contains(Point(b))), None); assert n, b; L = LineString([a, b]); reg.append(('drive', L.buffer(5.2, cap_style=2).intersection(SITE), dh(a, b, None, PADS[n][1]), 'asphalt'))
for n, q in LOTS.items():
    for t in q: reg.append(('lot', BX(*t).intersection(PADG[n].buffer(.5)).difference(ALLF.buffer(1.2)), c_(PADS[n][1]), 'asphalt'))
for k, g in EMPTY.items(): h = next(PADS[n][1] for n, p in PADG.items() if p.buffer(4).contains(g.centroid)); reg.append(('slab', g.intersection(SITE), c_(h + .18), 'conc'))
reg.append(('tennis', TENNIS.intersection(PADG['p303']).difference(ALLF.buffer(1)), c_(-1.0), 'court'))
for p in PLAY: h = next(PADS[n][1] for n, q in PADG.items() if q.contains(p.centroid)); reg.append(('play', p.difference(ALLF.buffer(1)), c_(h), 'rubber'))
_ap = unary_union([ALLF.buffer(6.5)]); _lot = unary_union([r[1] for r in reg if r[0] in ('lot', 'drive')]).buffer(2.4)
for n, g in PADG.items():
    h = PADS[n][1]
    if n in ('mall', 'proof', 'edison', 'hana', 'plib', 'pkid', 'pisr'): reg.append(('pave', g, c_(h), 'paver')); continue
    reg.append(('walk', g.intersection(unary_union([_ap, _lot])).buffer(-.6).buffer(.6), c_(h), 'paver')); reg.append(('lawn', g, c_(h + .1), 'grass'))
for n, b in VERGE:
    f = NR(n); reg.append(('verge', RD[n].buf(9 if n == '상가 뒷길' else 3).intersection(BLK[b]).difference(unary_union([PADG['mall'].buffer(3), PADG['hana'].buffer(3), PADG['pisr'].buffer(1.5), PADG['p207'].buffer(2)] if n not in ('난계로 옆길', '상가 뒷길') else [PADG['mall'].buffer(.05)])), f, 'grass'))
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
shop_ = shapely.contains_xy(BLK['bt'].buffer(.1), gx_, gz_)       # 금호힐 블록: 둘레 길 높이를 그대로 이어받는 땅
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e] or shop_[j, i] or abs(H[a, e] - NP[j, i]) < 1.8: b[k] += H[a, e]; n += 1
    r_.append(k); cc.append(k); v_.append(n)
H[fj, fi] = sla.spsolve(sp.csr_matrix((v_, (r_, cc))), b)
def lap(x, z):                                          # 빈 땅: 격자 안쪽 값만으로 보간
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); u, w = np.clip((x - GX) / ST, 0, NX - 1.001), np.clip((z - GZ) / ST, 0, NZ - 1.001); i, j = u.astype(int), w.astype(int); p, q = u - i, w - j; V = W = 0
    for a, e, t in ((j, i, (1 - p) * (1 - q)), (j, i + 1, p * (1 - q)), (j + 1, i, (1 - p) * q), (j + 1, i + 1, p * q)): k = np.where(free[a, e], t + 1e-6, np.where(inside[a, e], 1e-7, 1e-12)); V = V + H[a, e] * k; W = W + k
    return V / W
PARK = G_((1178, 1212), (1197, 1238), (1197, 1286), (1182, 1290), (1174, 1284), (1172, 1246))
for g in FREE:
    if BLK['bt'].contains(g.representative_point()): REG += [('slope', q, lap, 'asphalt') for q in geoms(g.intersection(PARK))] + [('slope', q, lap, 'conc') for q in geoms(g.difference(PARK))]
    else: REG.append(('free', g, lap, 'grass'))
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
    f, a = plt.subplots(figsize=(15, 26)); D = np.where(inside, H, EH); im = a.imshow(D, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=-36, vmax=24); a.contour(gx_, gz_, D, levels=range(-36, 30, 2), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(lot='r', drive='m', slab='w', free='c').get(n, 'y'))
        if n in ('lot', 'slab', 'lawn', 'free', 'pave') and g.area > 150: p = g.representative_point(); a.text(p.x, p.y, f'{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=7)
    for k in PL: [a.plot(*g.exterior.xy, 'b-', lw=1) for g in geoms(foot(k))]
    plt.tight_layout(); plt.savefig('/home/claude/w/bs/grd.png', dpi=62); print(len(REG), 'FREE', round(sum(g.area for g in FREE)))
