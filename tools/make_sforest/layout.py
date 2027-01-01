# 서울숲푸르지오 1·2차 배치. 좌표는 게임 raw, 높이도 raw(우리집 = 0). 점은 px.py(카카오 지도 px)
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.5; SB = 1.35; OX, OZ = -60.0, 1560.0              # S: 단지 GLB 배율, SB: 동 GLB 배율(지도 윤곽 1m = 1.34)
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
# ── 길 ── 마디 (점, 높이). 높이가 None이면 원래 지형
# 금호로·뚝섬로·입체교차·굴다리는 힐스테이트 자료(tools/make_hillstate)가 놓는다. 여기 길은 그 마디에 잇기만 한다
JS = (67.8, 1654.0); JB = (-108.8, 1800.7)              # JS 금호로 삼거리, JB 뚝섬로 오르막차로(금호로 → 옥수동) 위의 1차 후문 어귀
N3, N0 = (156.8, 1457.8), (-10.6, 1194.5)               # 금호로·금호로3길, 독서당로·금호로3길
K = JS; PZ = (-38.0, 1641.0); P3 = (-0.1, 1227.6); J46 = r1_(D(560, -208)); W46 = (-324.2, 1274.2)
RB = r1_(E1(548, 722)); JA = r1_(E1(470, 776)); JB2 = r1_(E1(420, 412))
class Road:
    def __init__(s, name, nodes, w, sw, lanes, ex=''):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; N_ = [np.array(r1_(n[0]), float) for n in nodes]; hs = [n[1] for n in nodes]; n = len(N_)
        if n == 2: s.segs = [(r1_(N_[0]), r1_(N_[1]), None)]
        else: m = [N_[0]] + [(N_[i] + N_[i + 1]) / 2 for i in range(1, n - 2)] + [N_[-1]]; s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(N_[i + 1])) for i in range(len(m) - 1)]
        mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); s.line = LineString(np.vstack([np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = np.array([s.line.project(Point(p)) for p in N_]); d[0], d[-1] = 0, s.L; h = np.array([float(nat(*p)[0]) if v is None else v for p, v in zip(N_, hs)]); s.f = PchipInterpolator(d, h); shapely.prepare(s.line)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
class Ref(Road):                                          # 힐스테이트 자료가 이미 놓은 길: 모양·높이를 재는 데만 쓰고 지도에는 넣지 않는다
    def __init__(s, name, segs, w, sw):
        s.name, s.w, s.sw, s.lanes, s.ex, s.segs = name, w, sw, 2, '', segs; s.line = LineString(np.vstack([np.array([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, (a, b, c) in enumerate(segs)])); s.L = s.line.length
        d = np.linspace(0, s.L, max(3, int(s.L / 12))); s.f = PchipInterpolator(d, [float(nat(*s.line.interpolate(v).coords[0])[0]) for v in d]); shapely.prepare(s.line)
def R(*q, f=D): return [((f(*p[:2]) if len(p) == 3 else p[0]), p[-1]) for p in q]
TW = ', swStyle: "twotone"'
R_KH = Ref('금호로', [(N3, (138.6, 1496.9), None), ((138.6, 1496.9), (120, 1535.7), None), ((120, 1535.7), (101.6, 1574.7), None), ((101.6, 1574.7), (84.4, 1614.2), (92.7, 1594.3)), ((84.4, 1614.2), JS, None)], 25, 8)
R_P = Road('금호로1길 어귀', R((K, None), (835, 514, -43.5), (770, 512, -43.5), (PZ, -43.6)), 11, 1.9, 3, TW)
R_1A = Road('금호로1길', R((PZ, -43.6), (672, 474, -42.4), (642, 420, -40.4), (637, 350, -37.8), (628, 262, -34.8), (612, 190, -32.6), (614, 115, -31.3), (619, 40, -30.9), (612, -40, -31.0), (600, -100, -31.3), (567, -165, -32.2), (J46, -33.4)), 7.6, 1.8, 2, TW)
R_1B = Road('금호로1길', R((J46, -33.4), (573, -290, -36.0), (602, -368, -39.2), (655, -440, -41.6), (725, -520, -43.4), (P3, -44.7)), 7.6, 1.8, 2, TW)
N4 = (168.6, 1425.2); R_3A = Ref('금호로3길', [(P3, N0, (-5.9, 1211.2))], 9, 2)
R_3 = Ref('금호로3길', [(P3, (16.2, 1258), (5.2, 1244.3)), ((16.2, 1258), (46.7, 1292), (30.4, 1275.9)), ((46.7, 1292), (78.7, 1324.6), None), ((78.7, 1324.6), (109.6, 1358.2), (94.6, 1341)), ((109.6, 1358.2), (138.6, 1393.6), (124.3, 1375.7)), ((138.6, 1393.6), N4, None)], 9, 2)
R_46 = Road('독서당로46길', R((J46, -33.4), (505, -240, -33.6), (440, -270, -34.2), (385, -310, -35.6), (350, -365, -37.0), (300, -385, -37.2), (190, -345, -36.6), (80, -310, -36.4), (W46, None)), 7.6, 1.8, 2, TW)
RG = Road('서울숲푸르지오 정문길', [(PZ, -43.6)] + R((662, 588, -42.6), (610, 645, -41.4), (RB, -40.2), f=E1), 8, 1.4, 2)
RA = Road('서울숲푸르지오 단지길', [(RB, -40.2)] + R((535, 762, -39.8), (510, 775, -39.5), (JA, -39.0), f=E1), 8, 1.4, 2)
RC = Road('서울숲푸르지오 단지길', [(JA, -39.0)] + R((415, 776, -38.0), (360, 760, -36.6), (328, 715, -35.0), (313, 655, -33.8), (312, 600, -32.8), (290, 560, -32.2), (250, 546, -31.6), (205, 546, -31.2), f=E1), 7.4, 1.3, 2)
RD_ = Road('서울숲푸르지오 단지길', [(RB, -40.2)] + R((530, 655, -38.8), (474, 608, -36.8), (434, 545, -34.0), (424, 480, -31.4), (JB2, -29.0), f=E1), 7.4, 1.3, 2)
RE = Road('서울숲푸르지오 단지길', R((522, 296, -29.6), (513, 322, -29.5), (507, 370, -29.2), (490, 404, -29.0), (JB2, -29.0), f=E1), 7.4, 1.3, 2)
RF = Road('서울숲푸르지오 단지길', [(JB2, -29.0)] + R((360, 404, -27.6), (300, 398, -25.8), (240, 402, -23.8), (180, 408, -22.0), (120, 416, -19.9), (78, 434, -18.1), (64, 480, -17.7), (66, 540, -18.6), (70, 620, -21.6), (72, 690, -24.0), (84, 736, -25.4), (112, 748, -26.2), (132, 770, -26.8), f=E1), 7.4, 1.3, 2)
RH = Road('서울숲푸르지오 후문길', [(JA, -39.0)] + R((470, 830, -40.2), (472, 890, -42.6), (512, 935, -44.8), f=E1) + [(JB, None)], 8, 1.4, 2)
OUTR = [R_P, R_1A, R_1B, R_46]; INR = [RG, RA, RC, RD_, RE, RF, RH]; ROADS = OUTR + INR
_km = lambda a, b, c=None: LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)])
_RNW = LineString([p for a, b, c in (((67.8, 1654), (32.1, 1683.1), (51, 1669.8)), ((32.1, 1683.1), (-6.8, 1707.8), (12.5, 1695.2)), ((-6.8, 1707.8), (-43.2, 1736.1), (-25.7, 1721)), ((-43.2, 1736.1), (-76.9, 1767.4), (-60.5, 1751.2)), ((-76.9, 1767.4), (-108.8, 1800.7), (-93.3, 1783.6)), ((-108.8, 1800.7), (-139.6, 1835), None)) for p in _km(a, b, c).coords])
_RM = LineString([(-168.3, 1877.3), (-132, 1843), (-101.5, 1813.9), (-71.1, 1784.7), (-40.1, 1756.2), (-7.7, 1729.3), (27.7, 1706.5)])
KEEP = [(_RNW, 7.2), (_RM, 15), (_km((-262, 1960), (-168.3, 1877.3)), 17), (R_KH.line, 20.5), (_km((206.8, 1322.3), (168.6, 1425.2), (187, 1373.5)), 20.5), (_km((168.6, 1425.2), N3, (162.7, 1441.5)), 20.5), (R_3.line, 6.5), (R_3A.line, 6.5), (_km((231, 1222.4), (206.8, 1322.3), (220, 1289)), 20.5), (_km((116.2, 1212.3), N0, (68.7, 1209)), 24), (_km(N0, (-316.2, 1094.6), (-90, 1180)), 24), (_km((231, 1222.4), (116.2, 1212.3), (163.6, 1215.7)), 24)]      # 그대로 두는 길(가운데 선, 반폭): 힐스테이트가 놓은 오르막차로·뚝섬로·금호로와 독서당로
KEEPB = unary_union([l.buffer(h) for l, h in KEEP])
# ── 달맞이근린공원 ── 점은 사용자가 준 위성지도 px(M_). 산책로는 원래 산 모양을 따라가고 길 폭만 평평하게 다진다
M_ = lambda x, y: (.5407 * x - .0303 * y - 1098.97, .0317 * x + .5255 * y + 1383.77)
_s1o = [E1(*p) for p in ((-122, 780), (-104, 818), (-46, 850), (42, 884), (112, 909), (212, 949), (287, 959), (318, 1000), (352, 1069), (378, 1150))]; _edge = LineString(_s1o)      # 1차와 맞닿는 선
def _off(p, d=5.0):                                     # 1차 부지에서 d만큼 떨어지게 산 쪽으로 민다
    e = np.array(_edge.interpolate(_edge.project(Point(p))).coords[0]); t = _edge.project(Point(p)); a, b = [np.array(_edge.interpolate(np.clip(t + k, 0, _edge.length)).coords[0]) for k in (-1, 1)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); return tuple(e + n * d)
class Path:
    def __init__(s, name, P, w, ends=(None, None)):
        q = np.array(P, float); l = LineString(q); n = max(3, int(l.length / 3)); q = np.array([l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)])
        for _ in range(5): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        s.name, s.w, s.line = name, w, LineString(q); s.L = s.line.length; d = np.linspace(0, s.L, max(4, round(s.L / 16))); h = np.array([float(nat(*s.line.interpolate(v).coords[0])[0]) for v in d]); h[1:-1] = (h[:-2] + 2 * h[1:-1] + h[2:]) / 4
        for i, v in zip((0, -1), ends): h[i] = h[i] if v is None else v
        s.f = PchipInterpolator(d, h); shapely.prepare(s.line)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
CLR = M_(1372, 912); CLH = float(nat(*CLR)[0]) - .4; PX = M_(1284, 578); PXH = float(nat(*PX)[0]); ENT = tuple(np.array(_s1o[-1]) + (-9.0, 4.5)); ENH = -46.6
PATHS = [Path('능선길', [M_(*p) for p in ((1240, 335), (1262, 420), (1280, 540), (1284, 578))], 3.6, (None, PXH)), Path('능선길', [M_(*p) for p in ((1284, 578), (1290, 650), (1305, 730), (1330, 825), (1346, 880), (1372, 912))], 3.6, (PXH, CLH)),
    Path('푸르지오 뒷길', [ENT] + [_off(p, 6.5) for p in _s1o[-2:2:-1]] + [_off(_s1o[2], 9)] + [M_(*p) for p in ((1400, 585), (1385, 560), (1352, 528), (1320, 540), (1284, 578))], 3.6, (ENH, PXH)),
    Path('강변 숲길', [ENT] + [M_(*p) for p in ((1706, 838), (1612, 862), (1505, 842), (1460, 830), (1385, 842), (1372, 880), (1372, 912))], 3.2, (ENH, CLH))]
D1O, D2O = (-130.0, 1690.0), (30.0, 1510.0)            # 1차·2차 땅 GLB 원점(가까이 가면 바로 불러오게 단지 한가운데)
PO = (-400.0, 1800.0)                                   # 공원 GLB 원점
FALL = 15; ENDS = (P3, W46, JB, JS)
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: e = shapely.distance(q.line, P); w_ = q.w / 2 + q.sw; d = np.maximum(0, e - w_); w = (1 / (np.minimum(1, e / w_) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); near = np.min([shapely.distance(q.line, P) - q.w / 2 - q.sw for q in (R_P,)], axis=0)
    w = w * np.where(near < 1, 1, sm((dk + 6) / 12))      # 큰길 보도 안에서는 큰길 높이 그대로
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 3) / 20)
    H = n + (num / den - n) * w; dr = np.minimum(dk, d0)
    for q in PATHS: e = shapely.distance(q.line, P); t = sm(1 - (e - q.w / 2 - .6) / 5) * sm((dr + 3) / 5); H = H + (q.h(x, z) - H) * t; w = 1 - (1 - w) * (1 - t)
    for c, r, hh in ((CLR, 15.5, CLH), (ENT, 9.5, ENH)): t = sm(1 - (np.hypot(x - c[0], z - c[1]) - r) / 9) * sm((dr + 1) / 3); H = H + (hh - H) * t; w = 1 - (1 - w) * (1 - t)
    return H, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 2차: 금호로1길·3길·금호로로 둘러싸인 땅(푸른어린이공원·212동·새행복교회 포함). 1차: 학교·달맞이공원과 1길·뚝섬로 사이
_c = lambda r, rev=False: [tuple(p) for p in (r.line.coords[::-1] if rev else r.line.coords)]
_s2 = Polygon(_c(R_3) + [(162.7, 1441.5)] + _c(R_KH) + _c(R_P) + _c(R_1A) + _c(R_1B)).buffer(0)
_s1 = Polygon([PZ] + _c(R_P, True)[:0] + _c(R_1A)[:-32] + [E1(*p) for p in ((560, -62), (508, -48), (500, -8), (474, 30), (500, 150), (536, 276), (470, 330), (400, 366), (180, 390), (96, 388), (36, 322), (18, 246), (-58, 246), (-62, 400), (-46, 530), (-42, 620), (-84, 700), (-122, 780), (-104, 818), (-46, 850), (42, 884), (112, 909), (212, 949), (287, 959), (318, 1000), (352, 1069), (378, 1150), (440, 1180), (700, 980))] + [(60, 1690), K] + _c(R_P)).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB])
def _bl(g): return [Polygon(q.exterior).simplify(.08) for q in geoms(g.difference(_cut).buffer(-.5).buffer(.5), 60)]
BL2, BL1 = _bl(_s2), [g for g in _bl(_s1) if g.centroid.x + g.centroid.y < 1720 or g.area > 3000]; BLOCKS = BL1 + BL2; SITE = unary_union(BLOCKS); SITE1, SITE2 = unary_union(BL1), unary_union(BL2)
# ── 동 ── 덩어리: 네 귀(px) 또는 (x0, y0, x1, y1). h = 1층 바닥 높이, F = 층수
rc = lambda a, b, c, d: [(a, d), (c, d), (c, b), (a, b)]
DONG = {
 101: dict(h=-41.2, F=14, b=[rc(715, 606, 762, 653), rc(645, 672, 693, 716), rc(730, 654, 779, 697), rc(695, 697, 742, 736)], core=(712, 678, 30, 24, 45), k='c'),
 102: dict(h=-42.0, F=13, b=[rc(557, 757, 605, 812), rc(491, 826, 537, 873), rc(578, 811, 623, 853), rc(537, 847, 584, 891)], core=(556, 832, 30, 24, 45), k='c'),
 103: dict(h=-42.6, F=18, b=[rc(408, 917, 454, 965), rc(341, 983, 387, 1035), rc(430, 965, 471, 1011), rc(387, 1002, 434, 1050)], core=(407, 986, 30, 24, 45), k='c'),
 104: dict(h=-38.0, F=18, b=[rc(257, 818, 342, 861), rc(266, 778, 337, 818)], k='p'), 105: dict(h=-38.8, F=13, b=[rc(406, 711, 491, 755), rc(411, 671, 486, 711)], k='p'),
 106: dict(h=-39.4, F=13, b=[rc(532, 566, 618, 610), rc(539, 528, 616, 566)], k='p'), 107: dict(h=-34.6, F=13, b=[rc(446, 479, 531, 522), rc(454, 440, 527, 479)], k='p'),
 108: dict(h=-34.8, F=13, b=[rc(349, 530, 396, 673)], k='p', ew=1), 109: dict(h=-26.8, F=13, b=[rc(186, 466, 353, 514), rc(268, 428, 345, 466)], k='p'),
 110: dict(h=-30.0, F=13, b=[rc(532, 354, 616, 398), rc(536, 316, 616, 354)], k='p'), 111: dict(h=-31.2, F=5, b=[rc(548, -11, 588, 153)], k='p', ew=1),
 112: dict(h=-21.0, F=5, b=[rc(92, 443, 166, 490)], k='p'), 113: dict(h=-14.6, F=5, b=[rc(-32, 262, 12, 388)], k='p', ew=1), 114: dict(h=-15.9, F=5, b=[rc(-20, 400, 24, 528)], k='p', ew=1),
 115: dict(h=-20.6, F=5, b=[rc(1, 545, 43, 677)], k='p', ew=1), 116: dict(h=-26.0, F=5, b=[rc(137, 530, 182, 673)], k='p', ew=1),
 117: dict(h=-24.6, F=18, b=[rc(-56, 745, 25, 788), rc(-51, 705, 25, 745)], k='p'), 118: dict(h=-31.8, F=18, b=[rc(171, 734, 260, 775), rc(177, 692, 254, 734)], k='p', kid=rc(260, 700, 291, 775)), 119: dict(h=-30.0, F=18, b=[rc(36, 827, 122, 869), rc(42, 787, 118, 827)], k='p'),
 201: dict(h=-39.2, F=14, b=[[(868, 484), (958, 395), (930, 365), (839, 452)]], k='d'), 202: dict(h=-39.2, F=15, b=[[(912, 357), (1001, 271), (972, 240), (883, 324)]], k='d'),
 203: dict(h=-39.2, F=15, b=[[(942, 192), (994, 141), (950, 100), (900, 150)], rc(908, 57, 952, 108), rc(860, 105, 912, 148)], k='d')}
_n = lambda q: [(x, y - 720) for x, y in q]
DONG.update({204: dict(h=-39.2, F=15, b=[_n([(965, 745), (1074, 637), (1041, 606), (932, 708)]), _n([(925, 706), (950, 680), (910, 640), (884, 665)])], k='d'),
 205: dict(h=-39.2, F=15, b=[_n([(975, 556), (1012, 520), (983, 492), (948, 526)]), _n([(958, 523), (988, 493), (957, 461), (927, 491)]), _n([(1008, 515), (1034, 487), (1003, 463), (978, 489)])], k='d'),
 206: dict(h=-39.2, F=15, b=[_n([(862, 533), (904, 490), (868, 455), (830, 497)]), _n(rc(835, 424, 881, 468)), _n(rc(798, 461, 840, 502))], k='d'),
 207: dict(h=-34.4, F=15, b=[_n(rc(585, 482, 700, 530)), _n([(725, 563), (763, 516), (727, 489), (692, 532)])], k='d', F2=[15, 12]),
 208: dict(h=-34.4, F=15, b=[_n([(740, 735), (792, 685), (753, 643), (706, 700)]), _n(rc(712, 609, 753, 650)), _n(rc(667, 655, 715, 695))], k='d'),
 209: dict(h=-34.4, F=15, b=[[(735, 186), (789, 140), (751, 102), (702, 152)], rc(708, 56, 751, 108), rc(660, 105, 712, 148)], k='d'),
 210: dict(h=-35.6, F=15, b=[[(730, 333), (780, 287), (742, 250), (694, 297)], rc(700, 204, 743, 256), rc(652, 254, 703, 297)], k='d'),
 211: dict(h=-38.0, F=13, b=[[(731, 470), (777, 425), (746, 392), (698, 440)], rc(706, 362, 752, 408), rc(671, 400, 711, 443)], k='d'),
 212: dict(h=-43.6, F=12, b=[rc(718, 303, 826, 352), rc(756, 202, 806, 304)], k='d')})
for k, d in DONG.items():
    f = E1 if k < 200 else (D if k != 212 else N); d['bp'] = [Polygon([f(*p) for p in q]) for q in d['b']]; d['ft'] = unary_union([q.buffer(.05) for q in d['bp']])
    if 'core' in d: x, y, w, h, a = d['core']; d['corep'] = shapely.affinity.rotate(box(*(lambda c: (c[0] - w * .19, c[1] - h * .19, c[0] + w * .19, c[1] + h * .19))(f(x, y))), a, origin='centroid'); d['ft'] = unary_union([d['ft'], d['corep'].buffer(3, join_style=2)])
    d['ft'] = Polygon(d['ft'].buffer(.6, join_style=2).buffer(-.6, join_style=2).exterior) if d['ft'].geom_type == 'Polygon' else d['ft'].convex_hull
    if 'kid' in d: d['kidp'] = Polygon([f(*p) for p in d['kid']]); d['ft'] = unary_union([d['ft'], d['kidp'].buffer(.05)])
    c = d['ft'].centroid; d['c'] = (round(c.x, 1), round(c.y, 1))
PARK = Polygon([M_(*p) for p in ((1238, 330), (1315, 345), (1400, 420), (1455, 520), (1480, 600), (1560, 650), (1700, 690), (1760, 850), (1620, 965), (1500, 1070), (1380, 1160), (1290, 1225), (1215, 1130), (1135, 1080), (1112, 960), (1155, 640), (1140, 560), (1170, 420))]).difference(unary_union([SITE.buffer(.4), _cut])); PARK = Polygon(max(geoms(PARK), key=lambda g: g.area).exterior).simplify(.5)
ALLF = unary_union([d['ft'] for d in DONG.values()])
# 1차 상가동(6층): 북쪽(금호로1길) 곧은 벽에 다섯 가게, 동쪽은 둥근 유리 모서리. 모서리 점은 카카오 지도 건물 윤곽
M1A, M1B, M1C, M1D = (1.5, 1665.5), (26.2, 1659.4), (30.4, 1672.3), (8.0, 1682.0); M1P = (M1A, M1B, M1C, M1D); M1O, M1R = (24.8, 1667.0), 7.72
M1ARC = [(M1O[0] + M1R * cos(t), M1O[1] + M1R * sin(t)) for t in np.linspace(atan2(M1C[1] - M1O[1], M1C[0] - M1O[0]), atan2(M1B[1] - M1O[1], M1B[0] - M1O[0]), 10)]; MALL1 = Polygon([M1A, M1D, *M1ARC])
SH0, SH1, SHS, SHW = 13.0, 105.0, 75.0, 4.6               # 2차 상가: 금호로(R_KH)를 따라 시작·끝, 단지로 오르는 현관 계단의 가운데·폭
G1P, G1A, G1H, G1S = None, None, None, 1.5                # 1차·2차 정문 GLB(저장소 주인이 준 모델) 자리 — 아래에서 정한다
def _gate():
    l = RG.line; q = [np.array(l.interpolate(d).coords[0]) for d in (12, 16, 20)]; u = (q[2] - q[0]) / np.hypot(*(q[2] - q[0])); a = atan2(-u[0], -u[1]); r = np.array((cos(a), -sin(a))); return q[1] + r * 1.5, a, float(RG.h(*l.interpolate(23).coords[0])) + .05, u, q[1]
G1P, G1A, G1H, G1U, G1C = _gate()
_gf = lambda o, a, k, *B: unary_union([Polygon([(o[0] + k * (x * cos(a) + z * sin(a)), o[1] + k * (-x * sin(a) + z * cos(a))) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]) for x0, z0, x1, z1 in B])
CAN1, CANA, CANL = np.array((-66.9, 1677.2)), .8, 8; _cu = np.array((cos(CANA), sin(CANA))); _cv = np.array((-_cu[1], _cu[0])) * 5.0; CANP = Polygon([CAN1 - _cu * 3 - _cv, CAN1 - _cu * 3 + _cv, CAN1 + _cu * CANL * 1.5 + _cv, CAN1 + _cu * CANL * 1.5 - _cv])      # 정문 안 지하주차장 입구: 정문길 왼쪽 옆
G2P, G2A, G2S = np.array((2.0, 1634.6)), .05, 1.4; RAMP2 = Polygon([(-4.5, 1601), (9.3, 1601), (9.3, 1620), (9.0, 1648), (-6.4, 1648), (-4.9, 1620)])      # 2차 정문과 그 안 지하주차장 길
GATEF = unary_union([_gf(G1P, G1A, G1S, (-12.9, -1.3, -6, 2), (-7, -8.8, -5.8, 0), (5.7, -3.7, 12.1, 2.7)), _gf(G2P, G2A, G2S, (-9.9, -2, -5.6, 2), (4.7, -13.6, 11.5, 2))]).buffer(3)      # 문주 둘레에는 나무·관목을 심지 않는다
if __name__ == '__main__':
    print('JS', JS, 'JB', JB, 'J46', J46); [print(r.name, round(r.L), [round(dist(a, b)) for a, b, _ in r.segs], [round(float(r.f(v)), 1) for v in np.linspace(0, r.L, 6)], [round(float(v), 1) for v in np.ravel([nat(*r.line.interpolate(t, normalized=True).coords[0]) for t in np.linspace(0, 1, 6)])]) for r in ROADS]
    print('블록', [round(g.area) for g in BLOCKS]); print('길·부지와 겹침', [(k, round(d['ft'].buffer(1).difference(SITE).area)) for k, d in DONG.items() if d['ft'].buffer(1).difference(SITE).area > .5])
    from PIL import Image, ImageDraw
    for nm in ('sat', 'map'):
        im = Image.open(f'/home/claude/w/{nm}.png').convert('RGB'); g = ImageDraw.Draw(im, 'RGBA'); T = lambda c: [((p[0] + 460) * 2, (p[1] - 1130) * 2) for p in c]
        for r in ROADS: g.polygon(T(r.buf().exterior.coords), fill=(255, 220, 0, 70)); g.polygon(T(r.line.buffer(r.w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 70))
        for l, h in KEEP: g.line(T(l.coords), fill=(255, 0, 255, 255), width=2)
        for q in BLOCKS: g.line(T(q.exterior.coords), fill=(0, 255, 80), width=3)
        g.line(T(PARK.exterior.coords), fill=(0, 255, 255), width=2); [g.line(T(q.line.coords), fill=(255, 255, 255), width=4) for q in PATHS]
        g.line(T(MALL1.exterior.coords), fill=(255, 0, 0), width=2)
        for k, d in DONG.items(): [g.line(T(q.exterior.coords), fill=(0, 90, 255), width=2) for q in d['bp']]; g.text(T([d['c']])[0], str(k), fill=(255, 0, 0))
        im.save(f'/home/claude/w/plan_{nm}.png')
