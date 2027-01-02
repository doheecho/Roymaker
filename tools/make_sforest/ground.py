# 바닥: 구역을 겹치지 않게 나눈다(먼저 넣은 것이 우선). 높이가 다른 구역이 맞닿으면 build.py가 옹벽을 세운다
from layout import *
import layout as LY
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
PE, PW = -39.2, None                                    # 2차 동쪽 단(상가 지붕). 서쪽 윗단은 WT로 남쪽으로 낮아진다
def _rbf(P, V): return RBFInterpolator(np.array(P, float) / 40, np.array(V, float), kernel='linear', smoothing=.05)
def _dongs(ks):                                         # 동 둘레 2 raw는 그 동 바닥 높이로 평평하게, 9 raw에 걸쳐 잇는다
    G = [(DONG[k]['ft'], DONG[k]['h']) for k in ks]; [shapely.prepare(g) for g, _ in G]
    def f(x, z, h):
        P = shapely.points(x, z); W = [1 - sm((shapely.distance(g, P) - 2.2) / 9) for g, _ in G]; s = np.maximum(1, np.sum(W, 0)); return h + sum(w * (v - h) for w, (_, v) in zip(W, G)) / s
    return f
# ── 1차 ── 정문(금호삼거리) -43 에서 서쪽 산비탈 115동 -20까지 약 23m를 오르는 단지. 점 = 동 바닥 + 단지 길
K1, K2 = [k for k in DONG if k < 200], [k for k in DONG if k > 200]
_p1 = [(DONG[k]['c'], DONG[k]['h']) for k in K1] + [(r.line.interpolate(d).coords[0], float(r.f(d)) + .45) for r in INR for d in np.arange(6, r.L - 4, 14)] + [((-24, 1676), -43.05), (E1(660, 760), -42.4), (E1(600, 720), -41.0), (E1(350, 920), -39.6), (E1(300, 880), -37.4), (E1(-80, 780), -12.6), (E1(-40, 300), -9.8), (E1(560, 440), -32.0), (E1(586, 470), -33.6), (E1(-20, 850), -15.6), (E1(200, 880), -28.6)]
_r1, _d1 = _rbf([p for p, _ in _p1], [v for _, v in _p1]), _dongs(K1)
def T1(x, z): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return _d1(x, z, _r1(np.c_[x, z] / 40))
# ── 2차 서쪽 윗단(207~211) ──
_p2 = [(DONG[k]['c'], DONG[k]['h']) for k in (207, 208, 209, 210, 211)] + [(D(600, 60), -29.4), (D(660, 20), -30.8), (D(645, 240), -29.6), (D(660, 350), -32.6), (D(700, 480), -40.0), (D(790, 60), -32.6), (D(790, 230), -32.4), (D(790, 340), -34.2)]
_r2, _d2 = _rbf([p for p, _ in _p2], [v for _, v in _p2]), _dongs((207, 208, 209, 210, 211))
def T2(x, z): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return _d2(x, z, _r2(np.c_[x, z] / 40))
_p3 = [(N(590, 455), -37.6), (N(600, 400), -38.8), (N(640, 360), -40.2), (N(740, 400), -41.0), (N(820, 380), -42.0), (N(820, 440), -41.4), (N(700, 455), -39.6), (N(690, 300), -42.0), (N(740, 270), -43.0), (N(800, 250), -43.6), (N(800, 340), -43.4), (N(890, 290), -44.0), (N(830, 150), -44.3), (N(940, 400), -44.0)]
_r3, _d3 = _rbf([p for p, _ in _p3], [v for _, v in _p3]), _dongs((212,))
def T3(x, z): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return _d3(x, z, _r3(np.c_[x, z] / 40))      # 푸른어린이공원·212동
def LAWN(T, B, wall, slope):                            # 잔디 비탈: 가장자리에서 담 높이(wall)만큼 차이를 두고 비탈로 안쪽 높이에 닿는다
    ring = B.exterior; shapely.prepare(ring)
    def f(x, z):
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); q = shapely.line_interpolate_point(ring, shapely.line_locate_point(ring, P)); qx, qz = shapely.get_x(q), shapely.get_y(q); o = OUT(qx, qz); d = shapely.distance(ring, P); t = T(x, z); w = wall(qx, qz)
        return np.where(t > o, np.minimum(t, o + w + slope * d), np.maximum(t, o - w * 1.5 - slope * d))
    return f
_road1 = unary_union([r.line for r in INR]); _t3 = R_3.line
def w1(x, z):                                           # 1차: 단지 길가 1.1, 뚝섬로 옹벽 3.4, 금호로1길 2.6, 학교·숲 쪽 돌벽 5
    P = shapely.points(x, z); i = shapely.distance(_road1, P) < 7; r = np.minimum(shapely.distance(R_1A.line, P), shapely.distance(R_P.line, P)) < 9; k = np.min([shapely.distance(l, P) - h for l, h in KEEP[:3]], axis=0) < 2
    return np.where(i, 1.1, np.where(r, 2.6, np.where(k, 3.4, 4.6)))
def w2(x, z): return np.full(np.shape(x), 2.4)
# ── 2차 구역 나누기 ──
SI2 = SITE2; EAST = lambda g: g.intersection(SI2)
PARKZ = Polygon([N(*p) for p in ((400, 470), (582, 470), (776, 470), (778, 449), (786, 412), (893, 412), (900, 446), (945, 440), (965, 425), (1060, 425), (1060, 100), (400, 100))]).intersection(SI2)      # 공원·교회·212동(아랫단)
WZ = Polygon([D(*p) for p in ((400, -250), (776, -250), (776, -236), (770, -190), (790, -160), (804, -100), (806, 470), (806, 600), (400, 600))]).intersection(SI2).difference(PARKZ)
EZ = SI2.difference(unary_union([PARKZ, WZ]))
def walkline(f, w, *q): return LineString([f(*p) for p in q]).buffer(w / 2, join_style=1)
def stairs(f, a, b, w, h0, h1, m='conc', rise=.3, n='stair'):      # a(아래) → b(위) 디딤판
    a, b = np.array(f(*a)), np.array(f(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2; STL.append((tuple(a), tuple(b), w, h0, h1))
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
STL = []
# 정문(금호로1길 어귀): 단 밑 지하주차장으로 들어가는 길
GY = float(outer(*D(817, 478))[0]) + .45; RAMP = RAMP2.intersection(SI2)
add('drive', RAMP, lambda x, z: np.minimum(OUT(x, z), GY), 'asphalt')
add('apron', unary_union([LY._gf(G2P, G2A, G2S, q).buffer(1.4, join_style=2) for q in ((-10.5, -2, -5.6, 8), (4.7, -13.6, 12.2, 8))]).difference(ALLF.buffer(.3)).intersection(SI2), lambda x, z: np.minimum(OUT(x, z), GY), 'paver')      # 문주·경비실 밑
add('apron', Polygon([D(*p) for p in ((780, 468), (803, 468), (803, 520), (760, 520))]).intersection(SI2), OUT, 'paver'); add('apron', Polygon([D(*p) for p in ((831, 482), (856, 482), (880, 520), (831, 520))]).intersection(SI2), OUT, 'paver')
# 부출입구(금호로3길): 넓은 계단과 주차장 굴
G3 = float(outer(*N(1080, 535))[0]) + .45; SUB = Polygon([N(*p) for p in ((1032, 540), (1052, 560), (1100, 522), (1080, 502))]); add('drive', SUB.intersection(SI2), lambda x, z: np.minimum(OUT(x, z), G3), 'asphalt')
stairs(N, (1112, 548), (1068, 580), 22, G3, PE, 'gran'); add('apron', Polygon([N(*p) for p in ((1100, 522), (1130, 560), (1120, 600), (1090, 560))]).intersection(SI2).intersection(R_3.buf(9)), OUT, 'paver')
# 금호로 상가 가운데 계단(PRUGIO 문)
SX = R_KH.line.interpolate(SHS); _a, _b = [np.array(R_KH.line.interpolate(R_KH.line.project(SX) + e).coords[0]) for e in (-1, 1)]; KU = (_b - _a) / np.hypot(*(_b - _a)); KN = np.array((-KU[1], KU[0])) * (1 if (-KU[1]) < 0 else -1)      # KN: 금호로에서 단지 쪽(서쪽)
_e0 = np.array(SX.coords[0]) + KN * 22.4; KY = float(outer(*_e0)[0]) + .45; _idf = lambda x, z: (x, z); stairs(_idf, tuple(_e0), tuple(_e0 + KN * 13), SHW, KY, PE, 'gran')
# 윗단 ↔ 아랫단 계단
for y, h in ((-60, -34.4), (118, -34.6), (300, -35.9)): stairs(D, (806 + 26, y), (806 - 2, y), 5, PE, h1(T2, D(800, y)), 'gran')
stairs(N, (770, 452), (742, 494), 4, h1(T3, N(770, 452)), h1(T2, N(742, 494)), 'wood')
# 2차 바닥
FT1 = ALLF.buffer(3.2, join_style=2)
add('court', Polygon([N(*p) for p in ((980, 775), (1030, 720), (1068, 755), (1015, 805))]), PE, 'courtg')
add('play', Polygon([D(*p) for p in ((862, 168), (914, 166), (932, 198), (898, 238), (862, 226))]).buffer(1).difference(ALLF.buffer(1)), PE, 'rubber')
C2 = Point(N(923, 573)); add('ring', C2.buffer(18).difference(C2.buffer(11.5)), PE, 'paver'); add('bed', C2.buffer(11.5).difference(C2.buffer(5)), PE + .3, 'grass'); add('pond', C2.buffer(5), PE - .1, 'water')
add('pond', Polygon([D(*p) for p in ((836, -60), (846, -62), (850, 20), (844, 90), (834, 92), (838, 20))]).buffer(.6), PE - .4, 'water')
E_ = [walkline(D, 7, (816, -150), (816, 350)), walkline(N, 5, (816, 560), (870, 540), (900, 530)), walkline(N, 5, (816, 620), (880, 610)), walkline(N, 5, (965, 590), (1010, 590), (1068, 580)), walkline(D, 4.5, (816, 40), (860, 40), (900, 30), (960, 0), (1010, 60), (1000, 150), (950, 230), (860, 250), (816, 250)), walkline(D, 4.5, (860, 320), (830, 420)), walkline(D, 4.5, (860, 250), (880, 290), (850, 380), (860, 400)), walkline(N, 4.5, (870, 620), (890, 700), (905, 740), (960, 770)), walkline(N, 4.5, (1010, 590), (1040, 590))]
add('walk', unary_union(E_ + [FT1]).intersection(EZ), PE, 'paver'); add('lawn', EZ.difference(SITE2.buffer(-1.2)), PE, 'gran'); add('lawn', EZ, PE + .12, 'grass')
add('play', Polygon([N(*p) for p in ((628, 432), (640, 392), (700, 378), (716, 400), (690, 440))]).buffer(1), lambda x, z: T3(x, z), 'rubber')
W_ = [walkline(D, 4.6, (786, -210), (790, -60), (790, 118), (790, 300), (786, 400)), walkline(D, 4.2, (640, -60), (680, -40), (790, -60)), walkline(D, 4.2, (640, 118), (700, 190), (790, 190)), walkline(D, 4.2, (650, 300), (690, 330), (786, 340)), walkline(N, 4.2, (600, 560), (700, 590), (790, 580))]
_W2 = WZ.buffer(-1.4); add('walk', unary_union(W_ + [FT1]).intersection(_W2), T2, 'paver')
for g in geoms(WZ): add('lawn', g, LAWN(T2, max(geoms(SITE2), key=lambda q: q.intersection(g).area), w2, .55) if 0 else (lambda g: (lambda x, z: LY_W(x, z)))(g), 'grass')
_ringW = unary_union([R_1A.line, R_1B.line, R_P.line])
def LY_W(x, z):                                         # 서쪽 가장자리(금호로1길 쪽)만 비탈, 가운데 축 쪽은 옹벽
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); d = np.maximum(0, shapely.distance(_ringW, P) - 5.7); o = OUT(x, z); t = T2(x, z); return np.where(t > o, np.minimum(t, o + 1.6 + .6 * d), np.maximum(t, o - 2.6 - .6 * d))
# 푸른어린이공원 산책로, 212동·교회 둘레
K_ = [walkline(N, 4, (592, 462), (620, 458), (612, 420), (645, 380), (690, 375), (720, 400), (760, 375), (790, 400), (770, 440), (735, 425), (740, 395)), walkline(N, 4, (700, 440), (770, 452)), walkline(N, 5, (860, 330), (900, 330), (930, 322)), walkline(N, 5, (852, 160), (852, 330)), walkline(N, 5, (852, 330), (740, 335), (700, 334))]
CHURCH = Polygon([N(*p) for p in ((640, 332), (668, 290), (702, 264), (733, 258), (733, 331))]); CH_ = -42.8
add('pad', CHURCH.buffer(3), CH_, 'paver'); add('play', Polygon([N(*p) for p in ((866, 262), (880, 252), (898, 270), (898, 292), (884, 306), (866, 300))]), T3, 'rubber')
add('walk', unary_union(K_ + [DONG[212]['ft'].buffer(4.5, join_style=2)]).intersection(PARKZ.buffer(-.4)), T3, 'paver')
_gp = LAWN(T3, max(geoms(SITE2), key=lambda q: q.area), lambda x, z: np.full(np.shape(x), 1.2), .5); add('lawn', PARKZ, _gp, 'grass')
# ── 1차 바닥 ──
add('pond', Polygon([E1(*p) for p in ((612, 716), (630, 708), (650, 716), (648, 734), (626, 742), (610, 732))]).buffer(1.2).buffer(-.4), h1(T1, E1(630, 724)) - .5, 'water')
add('play', Point(E1(657, 764)).buffer(9.4), h1(T1, E1(657, 764)), 'rubber'); add('play', Point(E1(219, 884)).buffer(9.4), h1(T1, E1(219, 884)), 'rubber'); add('play', Polygon([E1(*p) for p in ((554, 424), (618, 424), (618, 492), (554, 492))]), h1(T1, E1(586, 470)), 'rubber')
add('court', Polygon([E1(*p) for p in ((-34, 812), (20, 812), (20, 858), (-34, 858))]), h1(T1, E1(-6, 836)), 'clay')
MY = -43.05; add('drive', LineString([(-60, 1667), (-48.3, 1663), (-26, 1658.6), (3, 1659.4)]).buffer(2.9, cap_style=2).difference(MALL1.buffer(1)).intersection(SITE1), MY - .1, 'asphalt'); add('pad', unary_union([MALL1.buffer(5.5, join_style=2), Polygon([(-62, 1652), (14, 1652), (14, 1668), (4, 1692), (-8, 1690), (-62, 1680)])]).intersection(SITE1), MY, 'pave2')
def lot(*q): return Polygon([E1(*p) for p in q])
LOTS = [lot((330, 792), (400, 792), (402, 880), (380, 980), (352, 980), (345, 880)), lot((196, 556), (286, 562), (284, 640), (236, 640), (232, 572), (196, 566)), lot((356, 440), (408, 440), (408, 520), (360, 516)), lot((80, 520), (128, 520), (128, 690), (88, 690)), Polygon([(-236, 1768), (-209, 1768), (-209, 1812), (-236, 1812)])]
add('drive', CANP.intersection(SITE1), h1(T1, CAN1), 'asphalt'); add('lot', unary_union(LOTS).difference(ALLF.buffer(2.5)), T1, 'asphalt')
W1 = [walkline(E1, 4.2, (586, 424), (586, 380)), walkline(E1, 4.2, (586, 492), (580, 530)), walkline(E1, 4.2, (600, 700), (600, 756), (657, 764)), walkline(E1, 4.2, (690, 760), (690, 800), (600, 880)), walkline(E1, 4.2, (219, 884), (215, 872), (150, 850)), walkline(E1, 4.2, (219, 884), (300, 872)), walkline(E1, 4.2, (340, 970), (440, 900)), walkline(E1, 4, (100, 800), (140, 800)), walkline(E1, 4, (-30, 560), (-30, 700)), walkline(E1, 4, (530, -30), (530, 160), (600, 168))]
_I1 = SITE1.buffer(-1.4); FT2 = unary_union([DONG[k]['ft'].buffer(3.4, join_style=2) for k in K1])
add('walk', unary_union(W1 + [FT2]).intersection(_I1), T1, 'paver')
for g in BL1: add('lawn', g, LAWN(T1, g, w1, .62), 'grass')
# ── 금호로 동쪽 보도 안쪽 띠(힐스테이트·공공건물 앞마당) ──
_hsu = unary_union(HSR); _hse = _hsu.boundary; shapely.prepare(_hse)
def EASTH(x, z):                                        # 보도 높이에서 힐스테이트 쪽 마당 높이로 부드럽게 잇는다(높은 옹벽 밑에서는 보도 높이 그대로)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); q = shapely.line_interpolate_point(_hse, shapely.line_locate_point(_hse, P)); qx, qz = shapely.get_x(q), shapely.get_y(q); d = np.hypot(qx - x, qz - z); k = 3.5 / np.maximum(d, .01); o = OUT(x, z); v = nat(qx + (qx - x) * k, qz + (qz - z) * k) + .03 - o; r = np.maximum(0, shapely.distance(R_KH.line, P) - R_KH.w / 2 - R_KH.sw); return np.where(np.abs(v) < 3, o + v * sm(r / np.maximum(r + d, .01)), o)
for g in BL3: add('drive', g.intersection(Polygon([(138, 1478), (132, 1506), (70, 1484), (78, 1456)])), EASTH, 'asphalt'); add('apron', g, EASTH, 'paver')      # 공공건물 사잇길은 금호로까지 잇는다
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran=(215, 215, 210), rubber=(70, 90, 150), clay=(190, 110, 70), courtg=(60, 130, 80), water=(70, 130, 200), wood=(140, 100, 60)); k = 2.6; im = Image.new('RGB', (int(540 * k), int(720 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((p[0] + 370) * k, (p[1] - 1190) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for k_, q in DONG.items(): [d.line([T(p) for p in b.exterior.coords], fill=(0, 0, 255), width=2) for b in q['bp']]; d.text(T(q['c']), f"{k_}", fill=(0, 0, 200))
    for x in range(-360, 170, 10):
        for z in range(1200, 1900, 7): s_ = SITE.contains(Point(x, z)); d.text(T((x, z)), f'{h1(gha, (x, z)) if s_ else h1(outer, (x, z)):.0f}', fill=(0, 0, 0) if s_ else (150, 150, 160))
    im.save('/home/claude/w/zones.png'); print(len(REG), 'free', [round(g.area) for g in FREE][:5], GY, G3, KY)
