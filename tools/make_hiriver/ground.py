# 바닥: 단·계단·찻길·커뮤니티·공원을 겹치지 않게 나누고 남은 땅(비탈)은 매끈하게 잇는다(파크자이 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
G_ = lambda *q: Polygon(D_(*q)).buffer(0); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
def ln(L, h0, h1, s0=0, s1=0): return lambda x, z: h0 + (h1 - h0) * np.clip((shapely.line_locate_point(L, shapely.points(x, z)) - s0) / max(1, L.length - s0 - s1), 0, 1)
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1, m='conc', rise=.27, n='stair'):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
at = lambda *p: float(outer(*D(*p))[0]) + .45
def smooth(pts, r=9):                                    # 꺾은선(px)을 둥글게
    L = LineString(D_(*pts)); return L.simplify(.1).buffer(r, quad_segs=12).buffer(-r + .05).exterior if False else L
def curve(pts):                                          # 가운데 점을 지나는 부드러운 길
    P = [np.array(D(*p)) for p in pts]; m = [P[0]] + [(P[i] + P[i + 1]) / 2 for i in range(1, len(P) - 2)] + [P[-1]]; return LineString(np.vstack([bez(m[i], m[i + 1], P[i + 1], 14)[(0 if i == 0 else 1):] for i in range(len(m) - 1)]))
# ── 정문 진입로(금호로 → 북쪽 마당 → 103·104동 사이 지하주차장) ──
MAIN = curve([(556, 482), (640, 522), (724, 562), (790, 600), (768, 670), (738, 728), (712, 786)]); GN_ = at(606, 507)
_dn = lambda x, z: np.interp(shapely.line_locate_point(MAIN, shapely.points(x, z)), [0, 16, 46], [GN_ - .43, GN_ - .43, TN])
add('drive', MAIN.buffer(7.4, cap_style=2), _dn, 'asphalt'); add('side', MAIN.buffer(11, cap_style=2).intersection(G_((560, 400), (900, 400), (900, 640), (560, 760))), lambda x, z: _dn(x, z) + .22, 'paver')
add('side', MAIN.buffer(10, cap_style=2), lambda x, z: _dn(x, z) + .22, 'paver')
# ── 후문 진입로(무수막길 → 105·108동 사이 지하주차장) ──
BACK = curve([(820, 1404), (858, 1310), (915, 1180), (962, 1078), (934, 1012), (886, 991)]); GS_ = at(832, 1378); BYE = -6.0
_bs = lambda x, z: np.interp(shapely.line_locate_point(BACK, shapely.points(x, z)), [0, 14, 60, 110], [GS_ - .43, GS_ - .43, BYE, BYE])
add('drive', BACK.buffer(4.9, cap_style=2), _bs, 'asphalt'); BSIDE = BACK.buffer(7.6, cap_style=2).intersection(G_((760, 1420), (900, 1420), (1010, 1100), (980, 1010), (900, 1060), (780, 1380))).union(BACK.buffer(4.9, cap_style=2)); add('side', BSIDE, lambda x, z: _bs(x, z) + .22, 'paver')
# ── 커뮤니티센터(금호로에 면함): 꺾인 두 날개. 위층(UP)이 아래층(LOW)보다 길 쪽으로 튀어나온다 ──
UPN = [(1052, 986), (1084, 880), (1143, 908), (1140, 952), (1101, 1003)]; UPS = [(1036, 998), (1101, 1003), (1166, 1030), (1184, 1121), (1046, 1052)]
UP = unary_union([G_(*UPN), G_(*UPS)]).buffer(.4).buffer(-.4); UP = Polygon(UP.exterior)
LOW = G_((1034, 990), (1080, 884), (1136, 910), (1150, 958), (1116, 1008), (1155, 1034), (1150, 1084), (1044, 1052)); VOID = G_((1096, 905), (1170, 930), (1170, 985), (1116, 1010), (1090, 992))      # VOID: 1층 필로티 입구
CG = at(1158, 965)                                       # 커뮤니티 앞마당(보도 높이)
C1, C2, C3 = CG + 4.3 * S, TB - 5.6 * S, TB - 4.6 * S    # 1층 천장, 테라스 바닥, 떠 있는 위층 바닥
COMF = SITE.intersection(unary_union([G_((1138, 906), (1300, 896), (1300, 1160), (1180, 1150), (1140, 1092), (1150, 1034), (1114, 1006), (1130, 960)), UP.difference(LOW).buffer(1.5).intersection(G_((1120, 1010), (1300, 1010), (1300, 1200), (1120, 1200)))])).difference(LOW.difference(VOID))
add('entry', LOW.intersection(VOID), CG, 'paver'); add('com', LOW.intersection(UP), TB, 'paver'); add('terr', LOW, C2, 'paver'); add('fore', COMF, lambda x, z: np.minimum(OUT(x, z), CG + 3), 'paver')
# ── 상가(북쪽 길): 북쪽 마당이 지붕. 앞마당은 보도 높이 ──
MF = [(618, 372), (668, 352), (740, 366), (812, 392), (880, 424), (944, 470), (1000, 524), (1038, 580), (1058, 640)]      # 상가 앞면(서 → 동)
MALLF = SITE.intersection(G_(*MF, (1200, 660), (1200, 300), (560, 200), (560, 372))); add('fore', MALLF.difference(G_((560, 200), (640, 200), (640, 520), (560, 520))), OUT, 'paver')
stairs((622, 408), (660, 424), 9, at(612, 404), TN, 'conc')
# ── 금동어린이공원 ──
PARKG = SITE.intersection(G_((1100, 1612), (1162, 1600), (1352, 1566), (1450, 1560), (1450, 1950), (1100, 1950)))
stairs((1304, 1642), (1284, 1584), 5.4, TP, TB, 'conc')                                                        # 공원 → 110동 앞(커뮤니티 지붕과 같은 단)
stairs((1384, 1806), (1330, 1802), 7, at(1388, 1806), TP, 'conc'); stairs((1202, 1806), (1246, 1796), 4.6, at(1172, 1812), TP, 'conc')
add('ppath', LineString(D_((1172, 1812), (1202, 1806))).buffer(2.4, cap_style=2), at(1172, 1812), 'paver')
RUB = Polygon(D_((1256, 1672), (1290, 1656), (1304, 1660), (1310, 1690), (1294, 1716), (1296, 1738), (1276, 1750), (1252, 1744), (1246, 1706))).buffer(3).buffer(-1.5)
PLZ = Polygon(D_((1300, 1632), (1318, 1630), (1322, 1684), (1306, 1716), (1310, 1790), (1330, 1792), (1332, 1812), (1296, 1814), (1252, 1790), (1248, 1744), (1300, 1738))).buffer(2).buffer(-1)
add('sand', Point(D(1272, 1732)).buffer(4), TP + .02, 'sand'); add('play', RUB, TP, 'rubberb'); add('pplaza', PLZ, TP, 'opave')
add('plawn', G_((1212, 1640), (1340, 1626), (1350, 1826), (1230, 1826)).intersection(SITE.buffer(-5)), TP + .1, 'grass')
# ── 단 ──
CTR = Point(D(846, 638)); add('circle', CTR.buffer(10.5), TN, 'granite')
MC = unary_union([G_((462, 790), (540, 740), (610, 760), (700, 800), (745, 806), (842, 850), (900, 900), (960, 890), (1012, 900), (1008, 965), (914, 985), (930, 975), (940, 1030), (955, 1070), (936, 1130), (872, 1260), (826, 1350), (780, 1350), (690, 1262), (600, 1212), (480, 1150), (372, 1110), (358, 1050), (420, 900))] + [foot(k).buffer(1.2, join_style=2) for k in ('103', '104', '105', '106', '107', '108')]).buffer(2).buffer(-2); MC = Polygon(MC.exterior)
MC = MC.difference(unary_union([MAIN.buffer(10, cap_style=2), BSIDE])); MC = max(geoms(MC.intersection(SITE.buffer(-1.5))), key=lambda g: g.area)
BC = unary_union([G_((985, 1000), (1050, 940), (1060, 1000), (1034, 1050), (1130, 1086), (1150, 1200), (1175, 1290), (1210, 1370), (1262, 1470), (1300, 1572), (1230, 1592), (1160, 1540), (1080, 1440), (990, 1380), (880, 1330), (880, 1290), (960, 1090)), foot('109').buffer(1.6), foot('110').buffer(1.6)]).buffer(2).buffer(-2); BC = Polygon(BC.exterior).difference(unary_union([BSIDE, MC, PARKG.buffer(2.5), COMF]))
NC = SITE.intersection(G_((610, 560), (628, 420), (640, 380), (1120, 330), (1120, 640), (1010, 640), (1000, 800), (960, 900), (840, 870), (720, 820), (560, 740), (590, 600))).difference(MALLF); WALLX = [(1090, 884), (1078, 846), (1064, 812), (1072, 776), (1052, 742), (1058, 706), (1040, 674), (1044, 640), (1034, 600)]      # 꺾인 주차장 벽(남 → 북)
BOXH = lambda y: TN + (TB - TN) * sm((np.asarray(y, float) - 640) / 215)      # 벽 윗면(동쪽 산책로) 높이: 상가 쪽 낮고 커뮤니티 쪽 높다
pyz_ = lambda x, z: 1700 * 0 + (np.asarray(z, float) - A_[0][1] - A_[1][1] * (np.asarray(x, float) - A_[0][0]) / A_[1][0]) / (A_[2][1] - A_[1][1] * A_[2][0] / A_[1][0])
from px import A as A_
EG = SITE.intersection(G_(*WALLX, (1000, 600), (1000, 800), (1000, 890), (1056, 935), (1080, 884)))
CLIFF = SITE.intersection(G_(*WALLX, (1300, 590), (1300, 908), (1134, 914), (1080, 886)))
WLN = LineString(D_(*WALLX)); _E = LineString(SITE.exterior.coords); shapely.prepare(_E)
def cliff(x, z):                                         # 암벽: 보도에서 가파르게 올라 벽 밑에서 완만해진다
    P = shapely.points(x, z); a, b = shapely.distance(_E, P), shapely.distance(WLN, P); t = np.clip(a / (a + b + 1e-6), 0, 1); o = OUT(x, z); top = BOXH(pyz_(x, z)) - 9; return o + np.maximum(top - o, .5) * (.08 * t + .92 * sm(np.clip((t - .1) / .55, 0, 1)))
add('court', BX(1076, 1104, 1118, 1172), TB + .02, 'court')
PL1, PL2 = Polygon(D_((845, 712), (880, 690), (925, 712), (905, 775), (862, 790), (830, 760))).buffer(3).buffer(-1), Polygon(D_((668, 990), (720, 965), (772, 1000), (760, 1050), (720, 1070), (672, 1040))).buffer(4).buffer(-1)
add('play', PL1.difference(MC), TN + .02, 'rubber'); add('play', PL2.difference(ALLF.buffer(1.5)), TM + .02, 'rubber')
stairs((818, 905 - 32), (806, 905), 5, TN, TM, 'conc') if 0 else None
stairs((1036, 1006), (1012, 996), 5, TB, TM, 'conc')                                                            # 커뮤니티 지붕 마당 → 105동
stairs((988, 846), (984, 880), 5, TN + .4, TM, 'conc') if 0 else None
WK = [([(660, 420), (720, 400), (820, 440), (846, 520), (846, 640)], 3), ([(846, 640), (930, 650), (1010, 660)], 3), ([(700, 600), (640, 700), (560, 720)], 2.4), ([(760, 760), (860, 806), (960, 780), (990, 700)], 2.6), ([(1008, 655), (1022, 730), (1032, 830), (1026, 930), (1010, 1010)], 2.8),
      ([(450, 810), (600, 870), (800, 960), (900, 960)], 3.6), ([(470, 880), (440, 960), (500, 1090), (600, 1150), (760, 1240), (780, 1300)], 2.8), ([(600, 870), (570, 1040), (620, 1080), (720, 1100), (790, 1080), (800, 960)], 2.8), ([(690, 1100), (680, 1210)], 2.4),
      ([(1010, 1060), (1040, 1130), (1000, 1240), (960, 1340), (1040, 1420), (1130, 1480), (1190, 1580)], 3), ([(1040, 1130), (1140, 1230), (1160, 1330)], 2.6), ([(1190, 1580), (1284, 1584)], 3.2), ([(930, 1300), (900, 1290)], 3)]
WALK = unary_union([ALLF.buffer(4, join_style=2)] + [LineString(D_(*q)).buffer(w) for q, w in WK])
for g, h, n in ((MC, TM, 'pm'), (BC, TB, 'pb')): add('walk', g.intersection(WALK).buffer(-.4).buffer(.4), h, 'paver'); add('lawn', g, h + .1, 'grass')
bh = lambda x, z: BOXH(pyz_(x, z)); add('ramp', EG.intersection(WALK).buffer(-.4).buffer(.4), bh, 'paver'); add('garden', EG, lambda x, z: bh(x, z) + .1, 'grass')
add('cliff', CLIFF, cliff, 'rock')
add('walk', NC.intersection(WALK).buffer(-.4).buffer(.4), TN, 'paver'); add('lawn', NC, TN + .1, 'grass')
used = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.08), f, m))
FREE = geoms(SITE.difference(used).buffer(-.008).buffer(.012), .02)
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
        elif inside[a, e] or abs(H[a, e] - NP[j, i]) < 30: b[k] += H[a, e]; n += 1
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
    f, a = plt.subplots(figsize=(15, 21)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=-30, vmax=10); a.contour(gx_, gz_, Dd, levels=range(-32, 12, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(drive='m', free='c', stair='r').get(n, 'y'))
        if g.area > 60 and n != 'stair': p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=7)
    for k in PL: a.plot(*foot(k).exterior.xy, 'b-', lw=1); a.text(*foot(k).centroid.coords[0], k, color='b')
    P = np.array([p for p in SITE.exterior.coords]); 
    for p in P[::2]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=6, color='r')
    plt.tight_layout(); plt.savefig('/home/claude/w/hr/grd.png', dpi=60); print(len(REG), GN_, GS_)
