# 바닥: 단·경사로·계단·옹벽 화단을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(텐즈힐 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
ho = lambda px, py: float(OUT(*D(px, py))[0])
def prof(L, H):                                         # 길을 따라 높이: H = [(마디 번호, 높이)] — 마디 사이는 매끈하게
    c = list(L.coords); d = [L.project(Point(c[i])) for i, _ in H]; f = PchipInterpolator(d, [h for _, h in H]); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), d[0], d[-1]))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1, m='conc', rise=.27, n='stair'):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
from scipy.interpolate import LinearNDInterpolator
PXY = lambda p: ((p[0] - M[0][0]) / M[1][0], (p[1] - M[0][1]) / M[1][0])
def pstairs(L, w, hs, m='conc', run=1.0):                # 꺾인 선을 따라가는 계단. hs = 선을 따라 잰 높이 함수(거리)
    n = int(L.length / run); q = [np.array(L.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
    for i in range(n):
        u = q[min(n, i + 1)] - q[i]; u = u / np.hypot(*u); v = np.array((-u[1], u[0])) * w / 2; add('stair', Polygon([q[i] - v, q[i + 1] - v, q[i + 1] + v, q[i] + v]).buffer(.02), float(hs((i + 1) / n)), m)
# ── 높이(raw) ── 마당 A(1·2·7·8동) B(3·6·7동·관리사무소) C(4·5·6동) D(8·9·10동) E(5·10동)
YA, YC, YD_, YE, YP = -15.6, -5.6, -4.2, -.4, -4.2
BASE0 = {'1': -15.2, '2': -15.0, '3': -13.2, '4': -5.2, '5': 0., '6': -5.2, '7': -8.2, '8': -14.6, '9': 0., '10': .2, 'sg': -21.0}
fB = lambda x, z: np.interp((np.asarray(z) - M[0][1]) / M[1][0], [290, 330, 420, 500], [-14.4, -14.2, -12.6, -11.4])
YSCH, YPR1, YPR2 = 7., -17., -13.4                       # 금호중 대지, 신당푸르지오 대지 둘
I_, HL, PR, SG_ = BLK['yd'], BLK['hill'], BLK['pru'], BLK['sg']
SK = {k: 3.2 * S * SC[k] for k in BB}
for k in BB: add('bld', foot(k, 'base').buffer(-.35), BASE0[k] - .3, 'conc')
OFC = G_((748, 322), (781, 320), (784, 384), (751, 387)); YOF = -13.9; add('bld', OFC, YOF - .2, 'conc')
# ── 계단: 3·6동 사이(B→C), 6·5동 사이(C→E), 7동 뒤(B→P), P→E ──
stairs((905, 276), (985, 253), 3.4, -14.2, YC); stairs((1029, 432), (1029, 496), 3.4, YC, YE); stairs((880, 506), (962, 502), 3.4, -11.4, YP); stairs((990, 533), (1024, 531), 3.4, YP, YE)
# ── 마당과 찻길 ──
_bk = lambda k, d: foot(k, 'base').buffer(d, join_style=2)
CORE = I_.buffer(-1.4)
ent = lambda L, w, H: add('drive', L.buffer(w / 2, cap_style=2, join_style=1).intersection(I_), prof(L, H), 'asphalt')
ho_ = lambda px, py: float(OUT(*D(px, py))[0]) - .4
ent(L_((486, 340), (490, 390), (498, 450)), 10, [(0, ho_(486, 346)), (1, YA - .2), (2, YA)])                                    # A 입구(앞길)
ent(L_((588, 306), (640, 303), (720, 296), (800, 292)), 13, [(0, ho_(592, 306)), (1, -15.2), (2, -14.7), (3, -14.4)])           # B 입구(앞길)
ent(L_((1247, 172), (1247, 230), (1247, 290)), 11, [(0, ho_(1247, 180)), (1, YC - .1), (2, YC)])                                # C 입구(앞길)
ent(L_((1236, 614), (1206, 612), (1184, 600)), 16, [(0, ho_(1229, 613) + .35), (1, YE), (2, YE)])                                      # E 입구(동쪽길)
ent(L_((552, 803), (640, 795), (725, 787), (758, 762), (786, 722)), 9.4, [(0, ho_(560, 801)), (1, -6.4), (2, -5.4), (3, -4.7), (4, YD_)])      # 8·9동 사이 길
ent(L_((950, 728), (990, 741), (1015, 760), (1040, 806)), 8.6, [(0, YD_), (1, -3.2), (2, -1.8), (3, ho_(1036, 802))])            # D → 남쪽길
ent(L_((408, 684), (440, 692), (500, 693)), 6.4, [(0, ho_(410, 688)), (1, -16.8), (2, -16.2)]); add('pw', L_((500, 693), (600, 692), (770, 690)).buffer(2.2, cap_style=2), prof(L_((500, 693), (600, 692), (770, 690)), [(0, -16.2), (1, -15.2), (2, -14.4)]), 'tpave')      # 8동 남쪽 붉은 길
add('lot', KH[0][0].buffer(KH[0][1] + 7.2).intersection(I_).intersection(BX(772, 1232, 90, 200)), lambda x, z: OUT(x, z) - .02, 'asphalt')
add('land', G_((1018, 408), (1040, 408), (1040, 433), (1018, 433)), YC, 'paver'); add('land', G_((1018, 495), (1042, 495), (1042, 521), (1018, 521)), YE, 'paver'); add('land', G_((1023, 520), (1044, 520), (1044, 543), (1023, 543)), YE, 'paver')
LOTS = dict(A=(G_((497, 446), (732, 428), (732, 606), (505, 612)), c_(YA)), B=(G_((664, 286), (930, 272), (944, 300), (944, 492), (800, 496), (792, 400), (786, 330), (664, 316)), fB), C=(G_((1030, 272), (1254, 274), (1258, 300), (1258, 414), (1030, 414)), c_(YC)), D=(G_((778, 606), (952, 604), (960, 640), (960, 734), (778, 736)), c_(YD_)), E=(G_((1038, 514), (1200, 512), (1226, 540), (1222, 640), (1176, 668), (1040, 668)), c_(YE)))
for k, (g, f) in LOTS.items(): add('lot', g.difference(unary_union([_bk(b, 2.2) for b in BB])), f, 'asphalt')
PLZA = G_((960, 455), (1022, 455), (1022, 560), (960, 612)); add('walk', PLZA, YP, 'paver')
add('lot', R_S.line.buffer(R_S.w / 2 + R_S.sw + 7.2).intersection(I_).intersection(BX(790, 1006, 820, 900)), lambda x, z: OUT(x, z) - .4, 'asphalt')                          # 9동 남쪽 직각주차
PLGR = G_((530, 706), (650, 704), (652, 766), (536, 770)); YPG = -14.6; add('play', PLGR, YPG, 'rubberb'); add('walk', PLGR.buffer(3), YPG - .06, 'paver')
add('walk', OFC.buffer(3), YOF, 'paver')
for k in ('1', '2', '3', '4', '5', '6', '7', '8', '9', '10'): add('yard', _bk(k, 5.0).intersection(I_.buffer(-1.2)), BASE0[k] - .06, 'grass')
# ── 상가 블록: 상가 둘레 낮은 마당, 앞길 끝 주차, 아랫길 쪽 옹벽 ──
add('lot', G_((343, 322), (420, 310), (420, 350), (343, 352)).intersection(SG_), lambda x, z: np.full(np.shape(x), -17.0), 'asphalt'); add('front', RD['다산로36다길'].line.buffer(9).union(HVE.buffer(.1)).intersection(SG_).intersection(BX(150, 262, 330, 560)), OUT, 'conc')
add('yard', _bk('sg', 2.4).intersection(SG_), BASE0['sg'], 'conc'); add('front', Point(D(272, 512)).buffer(7.5).intersection(SG_), -23.4, 'tpave')
add('yard', SG_.intersection(BX(300, 372, 480, 540)), OUT, 'conc'); add('yard', SG_.intersection(BX(420, 700, 200, 400)), lambda x, z: np.full(np.shape(x), 0.) + np.interp((np.asarray(x) - M[0][0]) / M[1][0], [420, 480, 545, 572], [-16.7, -16.2, -15.8, -15.6]), 'conc')
# ── 경로당: 서문 옆 낮은 마당과 뒤 주차(서쪽길 높이) ──
add('lot', R_W.line.union(RD['신당현대 서쪽길 남'].line).buffer(4.8 + 1.6 + 7.6).intersection(HL).intersection(BX(330, 380, 560, 672)), lambda x, z: OUT(x, z) - .1, 'asphalt')
SEN = G_((301, 600), (314, 588), (332, 589), (346, 602), (345, 620), (331, 631), (313, 630), (301, 618)); YSN = -22.4; add('bld', SEN.buffer(-.2), YSN - .2, 'conc'); add('yard', HL.intersection(BX(200, 352, 540, 676)), YSN, 'grass')
# ── 모노레일: 하부 승강장·중간 승강장 자리, 레일 비탈, 옆 계단(레일·차량·건물은 나중에) ──
ML = L_((424, 737), (460, 763), (497, 806), (540, 850), (600, 908), (660, 975), (715, 1034)); _mh = PchipInterpolator([0, .06, .108, .243, .333, .4, .874, .94, 1], [-22., -22., -20., -9.6, -8.6, -7., 15.2, 18., 18.])      # make_daehyun의 레일 밑 땅 높이
fML = lambda x, z: _mh(np.clip(shapely.line_locate_point(ML, shapely.points(x, z)) / ML.length, 0, 1))
STN = G_((398, 716), (438, 728), (428, 756), (396, 752)); add('station', STN.intersection(HL), -22.0, 'paver')
MST = ML.parallel_offset(5.0, 'right' if ML.parallel_offset(5, 'right').distance(Point(D(500, 900))) < ML.distance(Point(D(500, 900))) else 'left'); MST = MST if Point(MST.coords[0]).distance(Point(ML.coords[0])) < 20 else LineString(list(MST.coords)[::-1])
pstairs(MST, 3.0, lambda t: float(_mh(min(1, t))) + .1, 'conc', 1.15); add('mono', ML.buffer(3.3, cap_style=2, join_style=1), fML, 'conc')
add('station', G_((484, 818), (498, 804), (520, 822), (506, 838)), float(_mh(.315)), 'paver'); add('station', Point(D(716, 1036)).buffer(7), 7.0, 'paver')
# ── 금호중학교 대지(건물·운동장은 나중에)와 정문 오르막 ──
SCH = G_((462, 1008), (600, 966), (690, 1078), (700, 1236), (660, 1362), (430, 1382), (318, 1330), (292, 1180), (400, 1120)); SDR = L_((-34, 1351), (0, 1349), (60, 1338), (150, 1368), (240, 1356), (330, 1300)); kr9 = lambda x, y: ((lambda kx, ky: (-472.7 + .6338 * (kx - 600), -943.6 - .6330 * (ky - 1900)))(440 + .26425 * x, 1660 - .5286 * (110 + y / 2)))      # 카카오 스카이뷰(1레벨, 두 배로 키운 조각 px) → raw
SCHB = {k: Polygon([kr9(*p) for p in q]).buffer(0) for k, q in dict(gym=[(530, 150), (765, 80), (842, 350), (622, 405)], main=[(8, 445), (98, 392), (345, 312), (580, 278), (625, 403), (650, 400), (702, 612), (688, 655), (577, 695), (520, 668), (460, 468), (82, 580), (52, 497), (20, 498)], south=[(170, 755), (560, 690), (725, 658), (748, 745), (262, 910), (222, 915)]).items()}
SCHU = unary_union(list(SCHB.values())); SCH = max(geoms(SCH.buffer(-3).buffer(3).union(SCHU.buffer(6, join_style=2)).buffer(4).buffer(-4).intersection(HL0.buffer(-1.5))), key=lambda q: q.area)      # 교사동이 들어가게 대지를 넓힌다
for q in SCHB.values(): add('bld', q.buffer(-.2), YSCH - .1, 'conc')
FIELD = Polygon([(-545, -594), (-470, -607), (-466, -586), (-541, -579)]).intersection(SCH.buffer(-3)); add('court', FIELD, YSCH + .04, 'tpave' if 0 else 'sand'); add('sch', SCH.buffer(-3).buffer(3), YSCH, 'conc'); add('drive', SDR.buffer(5.4, cap_style=2, join_style=1).intersection(HL), prof(SDR, [(0, float(OUT(*D(-30, 1351))[0]) - .1), (1, -7.0), (3, -.5), (5, YSCH)]), 'asphalt')
# ── 신당푸르지오 대지: 36길 쪽 상가 앞마당 + 두 단 ──
add('front', R36.line.union(R36B.line).buffer(5.5 + 3.4 + 9).intersection(PR).intersection(BX(60, 352, 460, 742)), OUT, 'tpave'); add('pad', PR.buffer(-1).intersection(BX(-300, 500, 300, 945)), YPR1, 'grass'); add('pad', PR.buffer(-1).intersection(BX(-300, 500, 945, 1400)), YPR2, 'grass')
# ── 숲 비탈: 36길 옆 화단 → 옹벽 → 비탈 → 대지 높이, 남쪽길 쪽은 옹벽 위 숲 ──
_b = [np.array(HL0.exterior.interpolate(s).coords[0]) for s in np.arange(0, HL0.exterior.length, 8)]
_cp = [(640, 905, -1.6), (700, 906, 1.4), (770, 900, 4.4), (860, 892, 7.2), (930, 888, 8.4), (1000, 878, 8.2), (1035, 850, 7.2), (1070, 822, 6.2), (1092, 818, 4.6), (1100, 870, 4.0), (760, 960, 7.4), (900, 960, 8.6), (1040, 960, 7.0), (760, 1080, 7.4), (900, 1080, 8.4), (1040, 1060, 8.4), (720, 1180, 7.6), (640, 940, 1.2), (560, 940, 3.0), (480, 960, 5.2), (430, 1000, 6.0), (330, 1010, 5.4), (240, 1050, 4.6), (240, 1140, 3.6), (215, 1215, 1.4), (170, 1280, -2.6), (90, 1320, -6.0), (280, 1250, 5.2)]
_cx = [D(p[0], p[1]) for p in _cp] + [tuple(p) for p in SCH.buffer(2).exterior.coords] ; _cv = [p[2] for p in _cp] + [YSCH] * len(SCH.buffer(2).exterior.coords)
for p in _b:                                            # 길이 없는 남쪽·동쪽 가장자리는 원래 지형
    if min(r.line.distance(Point(p)) - r.w / 2 - r.sw for r in ROADS) > 9: _cx.append(tuple(p)); _cv.append(float(nat(*p)[0]))
_cl = LinearNDInterpolator(np.array(_cx), np.array(_cv)); _cn = __import__('scipy.interpolate', fromlist=['x']).NearestNDInterpolator(np.array(_cx), np.array(_cv))
def fHL(x, z, low=False):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); c = _cl(x, z); c = np.where(np.isnan(c), _cn(x, z), c); d = np.maximum(0, shapely.distance(R36B.line, P) - 8.5); b = R36B.h(x, z)
    h = b + .6 + d * .32 if low else b + 2.7 + 10.4 + np.maximum(0, d - 7) * .62       # 자연석 화단 1.7m → 옹벽 6.7m → 비탈
    q = np.maximum(0, shapely.distance(R_S.line, P) - 6.1); px = (x - M[0][0]) / M[1][0]; s = R_S.h(x, z) + .4 + np.where(px < 640, .3 + q * .5, np.interp(px, [640, 700, 780, 880, 1000, 1060], [2.4, 4, 6.4, 10, 11, 9]) + q * .7)      # 남서길 쪽 낮은 돌담, 남쪽길 쪽 옹벽
    m = shapely.distance(ML, P); t = fML(x, z) + np.maximum(0, m - 7) * .8; return np.minimum(np.minimum(c, h), np.minimum(s, t))
WALL_L = R36B.line.buffer(8.5 + 7.0); add('berm', WALL_L.intersection(HL).difference(BX(200, 440, 540, 760)), lambda x, z: fHL(x, z, True), 'grass'); add('hill', HL, fHL, 'grass')
# ── 후문 육교 둘레 보도, 앞길 남쪽 직각주차 ──
for g in GB: add('front', g, OUT, 'paver')
# ── 동쪽길 옆 옹벽 띠 ──
for g in EW: add('ew', g, lambda x, z: np.maximum(OUT(x, z) + .2, _ek(x, z)), 'grass')
def _ek(x, z): q = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(KUK.buffer(-.8), shapely.points(np.atleast_1d(x), np.atleast_1d(z))), 0)); return kukf(q[:, 0], q[:, 1])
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
fixm = inside & ~free; NP = np.zeros(H.shape)            # 같은 블록 안에서 가장 가까운 단의 높이
for g in geoms(SITE):
    k = inside & shapely.contains_xy(g, gx_, gz_); q = k & fixm; _i = distance_transform_edt(~q, return_distances=False, return_indices=True); NP[k] = H[_i[0], _i[1]][k]
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):                  # 둘레 길보다 1.6 넘게 높으면 끌려 내려가지 않고 돌쌓기·옹벽이 된다
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e]:
            if abs(H[a, e] - NP[j, i]) < 4: b[k] += H[a, e]; n += 1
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
