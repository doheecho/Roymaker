# 응봉동 대림1차·광희중·응봉초 일대 배치. 높이는 게임 raw(우리집 = 0), 점은 px.py(스카이뷰 px). 집 지붕은 houses.txt
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
E = D
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 1300.0, 560.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p); R1 = r1_
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q))
r = lambda p: ('r', p)
# ── 길 ── 마디: ('r', raw)는 그대로 두는 길의 끝. 독서당로는 실제 자리로 옮기고, 금호삼성래미안이 옮겨 둔 (772.8, 962)에서 다시 만난다
N_D, S_D = (1240.9, 209.1), (772.8, 962.0)
JB = (1440.4, 157.0)                                    # 고산자로: 응봉교 오르막이 시작되는 마디. 양쪽 옆길이 여기서 갈라진다
JW, JE = (1467.9, 403.0), (1518.4, 409.8); NS = (1434.5, 124.3)      # NS = 고산자로에서 양쪽 옆길이 갈라지는 마디(응봉교 앞 도로 토막을 여기서 나눈다)
#              # 응봉교 밑 교차로(서쪽·동쪽)
JR = (1486.1, 570.5); N_R = (1956.1, 178.5)             # 철길 옆 길: 응봉역 앞 ~ 동쪽 끝
X4, JF, JL, JS = tuple(float(v) for v in P_(880.5, 804.9)), (1008, 1456), (806, 1553), (2173, 706)      # 독서당로 사거리, 62길 갈림(학교 앞 길·아랫길), 아랫길 시작, 고산자로2길과 철길 옆 길이 만나는 곳
class Road:                                             # 마디 사이 가운데를 지나는 부드러운 길. J = 꼭 지나는 마디 번호, H = 마디마다 높이(없으면 원래 지형)
    def __init__(s, name, nodes, W, lanes, J=(), ex='', H=None):
        s.name, s.lanes, s.ex = name, lanes, ex; N = [np.array(r1_(n[1]) if n[0] == 'r' else r1_(D(*n)), float) for n in nodes]; n = len(N); J = {0, n - 1, *J}; s.segs = []; ks = sorted(J); s.wi = []; s.N = N
        for a, b in zip(ks, ks[1:]):
            if b - a == 1: s.segs.append((r1_(N[a]), r1_(N[b]), None)); s.wi.append(a); continue
            m = [N[a]] + [(N[i] + N[i + 1]) / 2 for i in range(a + 1, b - 1)] + [N[b]]
            for i in range(len(m) - 1): s.segs.append((r1_(m[i]), r1_(m[i + 1]), r1_(N[a + 1 + i]))); s.wi.append(a + 1 + i)
        s.W = [W(i) if callable(W) else W for i in s.wi]; s.w, s.sw = s.W[-1]; mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); pt = [np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.parts = [(LineString(q), a / 2 + b) for q, (a, b) in zip(pt, s.W)]
        if H is None: k = max(2, round(s.L / 30)); d = np.linspace(0, s.L, k + 1); q = np.array([s.line.interpolate(v).coords[0] for v in d]); h = nat(q[:, 0], q[:, 1])
        else:
            d = np.array([s.line.project(Point(p)) for p in N]); d[0], d[-1] = 0, s.L; h = np.array([float(nat(*p)[0]) if v is None else v for p, v in zip(N, H)]); k = [v is not False for v in H]; d, h = d[k], h[k].astype(float)
        s.f = PchipInterpolator(d, h)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return np.min([shapely.distance(l, P) - h for l, h in s.parts], axis=0)
    def buf(s, m=0): return unary_union([l.buffer(h + m) for l, h in s.parts])
# 62길·옆길·고산자로2길·철길 옆 길은 브이월드 영상에서 찻길 가운데를 다시 짚은 자리(2027-01-02)
F_ = False
class Keep(Road):                                       # 이미 놓인 길(응봉네단지가 옮긴 독서당로, dokseo.json): 자리·높이를 그대로 쓰고 새로 내보내지 않는다
    def __init__(s, name, K, lanes):
        s.name, s.lanes, s.ex = name, lanes, ''; s.segs = [(tuple(a), tuple(b), c and tuple(c)) for a, b, c, _, _ in K]; s.W = [(w, v) for *_, w, v in K]; s.w, s.sw = max(s.W); mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); pt = [np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.parts = [(LineString(q), a / 2 + b) for q, (a, b) in zip(pt, s.W)]; d = np.linspace(0, s.L, int(s.L / 8) + 1); q = np.array([s.line.interpolate(v).coords[0] for v in d]); s.f = PchipInterpolator(d, nat(q[:, 0], q[:, 1]))
R_D = Keep('독서당로', json.load(open(os.path.join(HERE, 'dokseo.json'))), 8)
R_62 = Road('독서당로62길', [r(JW), (1535, 756), (1480, 765.5), (1438, 776), (1399, 792), (1370, 826), (1349, 857), (1320, 909), (1299, 948), (1259, 1017), (1236, 1052), (1213, 1100), (1199, 1137), (1191, 1162), (1184, 1190), (1179, 1236), (1167, 1262), (1150, 1291), (1137, 1318), (1104, 1356), (1061, 1401), JF, (955, 1463), (905, 1479), (850, 1516), JL, (768, 1568), (738, 1574), (690, 1566), (650, 1559), (575, 1551), (540, 1535), X4], lambda i: (11.4, 2.6) if i < 17 else (10.4, 1.6) if i < 21 else (11, 2.4), 2, (4, 21, 25), H=[None, -37.7, -35.4, -33.8, -32.4, -30.9, -30.3, -29.7, -29.5, -29.3, -29.2, -29.2, -29.2, -29.2, -29.2, -29.1, -29, -28.8, -28.6, -28.2, -27.5, -26.8, -26, -25.2, -24.4, -23.8, -22.9, F_, F_, F_, F_, F_, None])
R_LO = Road('독서당로62길 아랫길', [JL, (840, 1576), (912, 1583), (979, 1590), (1030, 1598), (1072, 1610), (1098, 1627)], (7.5, 1.3), 2, H=[-23.8, -25.1, -27.9, -30.9, -33, -35.3, -36.8])
R_AL = Road('독서당로62길 안골목', [JF, (975, 1500), (967, 1535), (965, 1587.5)], (5, .9), 1, H=[-26.8, -28, -29, -30.3])
R_W = Road('고산자로 서쪽 옆길', [r(NS), (1512, 262), (1522, 298), (1531, 318), (1540, 364), (1551, 415), (1562, 478), (1576, 541), (1591, 603), (1604, 658), (1611, 700), r(JW)], (7, 2.6), 1, ex=', oneway: 1', H=[None, F_, F_, F_, -26.6, -28.6, -31, -33.4, -35.9, -38.1, -39.2, None])
R_E = Road('고산자로 동쪽 옆길', [r(JE), (1700, 690), (1691, 650), (1683, 590), (1673, 541), (1660, 480), (1648, 402), (1634, 338), (1622, 292), (1600, 250), r(NS)], (7, 1.4), 1, ex=', oneway: 1', H=[None, -36.8, -35.8, -34, -33, -31.4, -29.3, F_, F_, F_, None])
R_UB = Road('응봉교 밑', [r(JW), r(JE)], (13, 2), 2)
R_R = Road('고산자로 철길 옆 길', [r(JR), (1716, 1036), (1796, 992), (1872, 946), (1945, 886), (2027, 823), (2108, 759), JS, (2262, 630), r((1893, 283)), r(N_R)], (16, 2.6), 4, (7,), H=[None, -44.4, -42.7, -40.3, -37.4, -34.2, -32.4, -31.6, -31.4, -34.5, None])
R_2 = Road('고산자로2길', [r(JE), (1724, 777), (1760, 782), (1793, 782.5), (1838, 779), (1877, 773.5), (1916, 757), (1954, 739), (1996, 720), (2035, 705), (2068, 691), (2094, 685), (2146, 699), JS], (8, 1.8), 2, H=[None, F_, F_, -37.5, -36.4, -35.3, -34.3, -33.3, -32.6, -32, -31.7, -31.5, -31.5, -31.6])
BIG = [R_D]; TOWN = [R_62, R_LO, R_AL, R_W, R_E, R_UB, R_R, R_2]; ROADS = BIG + TOWN
def _flat(q):                                           # 골목이 큰길에 닿는 어귀: 큰길 보도 끝까지는 큰길 높이 그대로(보도가 꺼지지 않게)
    f0, g0 = q.f, []
    for d0 in (0, q.L):
        p = q.line.interpolate(d0); c = [b for b in ROADS if b is not q and b.w >= q.w and b.line.distance(p) < .6]
        if c: r_ = max(c, key=lambda b: b.w); g0.append((d0, float(r_.h(p.x, p.y)), r_.w / 2 + r_.sw + 1))
    if g0:
        def f(v):
            v = np.asarray(v, float); h = f0(v)
            for d0, H, L0 in g0: h = H + (h - H) * sm((np.abs(v - d0) - L0) / 26)
            return h
        q.f = f
for q in (R_LO, R_AL, R_2): _flat(q)
# 그대로 두는 것: 응봉교(다리)와 그 앞 고산자로, 응봉역 터
_br = [((1413.6, -4), JB, 25), (JB, (1522.3, 516), 19), ((1522.3, 516), (1539.7, 577.2), 19), ((1539.7, 577.2), (1559.9, 668.1), 19)]
DECK = unary_union([LineString([a, b]).buffer(h, cap_style=2) for a, b, h in _br[1:]]); KEEP = [(LineString([a, b]), h) for a, b, h in _br[:1]]; KEEPB = unary_union([l.buffer(h) for l, h in KEEP] + [LineString([(1240.9, 209.1), (1407, -37.4), (1440, -90)]).buffer(22)])
STN = Polygon([(1526.8, 655.6), (1487.9, 634.4), (1506.2, 600.6), (1509.5, 586.2), (1515.9, 564.4), (1508.9, 562.4), (1497.2, 572.3), (1485.9, 567.1), (1469.7, 588), (1449.7, 613.3), (1439.6, 625.8), (1393.9, 709.2), (1392.7, 723), (1373.8, 765.1), (1351.5, 817.9), (1338.7, 852.4), (1337.1, 876.8), (1323.4, 905.4), (1292.3, 962.5), (1337.6, 987.1), (1362.7, 957.5), (1514.1, 678.9)])      # tools/make_eungbong_station/apply_map.mjs의 구역과 같다
ENDS = ((N_D, 1), (NS, 1), (JB, 1), (N_R, 1))
# 응봉역 앞마당 북쪽 끝은 광희중 운동장 모퉁이가 덮는다(역 GLB의 옛 진입로 토막이 그 밑에 묻힌다). GC = 역 앞 길 → 철길 옆 길 진입로
GC = np.array([bz((1490.6, 575.4), (1496, 565.5), (1506.6, 558.3), t) for t in np.linspace(0, 1, 15)]); GCL = LineString(GC)
EXT = Polygon([(1440, 525), (1440, 640), (1440.6, 626.3), (1450.6, 613.8), (1470.8, 588.7), (1485.4, 570.4), (1487.3, 566.9), (1497, 560), (1508, 552), (1508, 525)]).difference(LineString(list(GC) + [(1540, 540)]).buffer(7.2))
# 학교 동쪽 끝: 역 GLB의 나무띠까지 실제 학교 땅이라 역 주차장 가장자리까지 넓힌다(브이월드 기준 응봉초 동쪽 동이 5m 잘려 있었다)
EXT = EXT.union(Polygon([D(x - 3.2, y - .6) for x, y in ((1555, 1191.7), (1456.7, 1359), (1453, 1386.7), (1371, 1558.7), (1355, 1592), (1318, 1670))] + [D(1290, 1670), D(1300, 1300), D(1440, 1150)])).difference(LineString(list(GC) + [(1540, 540)]).buffer(7.2))
OTH = STN.buffer(1.5).difference(EXT).buffer(-.3).buffer(.3)
_dl = np.array(R_D.line.coords); _ds = np.r_[0, np.cumsum(np.hypot(*np.diff(_dl, axis=0).T))]
def _east(x, z):                                        # 독서당로 가운데선의 동쪽(응봉동 쪽)이면 1. 서쪽은 응봉네단지 땅이라 건드리지 않는다
    s = shapely.line_locate_point(R_D.line, shapely.points(x, z)); i = np.clip(np.searchsorted(_ds, s) - 1, 0, len(_dl) - 2); a, b = _dl[i], _dl[i + 1]; return (((b[..., 0] - a[..., 0]) * (z - a[..., 1]) - (b[..., 1] - a[..., 1]) * (x - a[..., 0])) < 0).astype(float)
def blend(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; w0 = np.zeros(x.shape)
    for q in ROADS:
        d = np.maximum(0, q.edge(P)); e = shapely.distance(q.line, P); k_ = _east(x, z) if q is R_D else 1; w = k_ * (1 / (np.minimum(1, e / (q.w / 2 + q.sw)) + d + .2)) ** 3; hq = q.h(x, z)
        num = num + w * hq; den = den + w
        fall = np.clip(np.abs(hq - n) * 1.7, 12, 30); w0 = np.maximum(w0, k_ * sm(1 - (d - 1.5) / fall))      # 높이 차가 클수록 넓게 풀어 비탈로 잇는다
    w = w0
    for p, _ in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 4) / 24)
    w = np.where(_east(x, z) > 0, w, w * sm(R_D.edge(P) / 16))      # 독서당로 서쪽 절반은 놓인 높이 그대로
    w = w * sm(np.where(shapely.contains_xy(OTH, x, z), 0, shapely.distance(OTH, P)) / 7); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ──
_cut = unary_union([q.buf() for q in ROADS if q is not R_R] + [substring(R_R.line, 24, R_R.L).buffer(10.6), KEEPB, DECK.buffer(1), OTH])
def blk(*q, m=.4): return [Polygon(g.exterior).simplify(.08) for g in geoms(G_(*q).difference(_cut).buffer(-m).buffer(m), 60)]
_A = blk((1420, 20), (1500, 20), (1560, 300), (1640, 690), (1620, 752), (1480, 765.5), (1399, 792), (1370, 826), (1320, 909), (1259, 1017), (1213, 1100), (1191, 1162), (1179, 1236), (1150, 1291), (1104, 1356), JF, (905, 1479), JL, (738, 1574), (650, 1559), (540, 1535), X4, (645, 1400), (805, 1270), (890, 1115), (1000, 765), (1103, 556), (1179, 380))
_B = blk((1399, 792), (1480, 765.5), (1640, 752), (1660, 800), (1672, 870), (1700, 1010), (1690, 1046), (1650, 1068), (1620, 1140), (1475, 1366), (1440, 1470), (1390, 1563), (1340, 1700), (1337, 1683), (1188, 1627), (1133, 1616), (1098, 1627), (1072, 1610), (1030, 1598), (965, 1589), (967, 1535), JF, (1104, 1356), (1150, 1291), (1179, 1236), (1191, 1162), (1213, 1100), (1259, 1017), (1320, 909), (1370, 826))
_C = blk(JF, (967, 1535), (965, 1589), (912, 1583), (840, 1576), JL, (853, 1517), (905, 1479))
_E = blk((1724, 777), (1793, 782.5), (1877, 773.5), (1954, 739), (2035, 705), (2094, 685), JS, (2027, 823), (1872, 946), (1796, 992), (1758, 1006))
_bl = [max(k, key=lambda g: g.area) for k in (_A, _B, _C, _E)]
SITE = unary_union(_bl); BLOCKS = _bl
at = lambda x, y: min(_bl, key=lambda g: g.distance(Point(D(x, y))))
RA, RB_, RC, RE = at(1200, 800), at(1420, 950), at(930, 1520), at(1850, 850)
# 응봉초와 주택가 사이 담, 광희중과 응봉초 사이 담으로 세 조각
GHS = G_((1392, 700), (1720, 700), (1720, 1130), (1500, 1262), (1478, 1345), (1462, 1356), (1405, 1318), (1344, 1276), (1262, 1236), (1212, 1228), (1150, 1222), (1180, 1095), (1300, 890)).intersection(RB_)
EBS = G_((1150, 1222), (1212, 1228), (1262, 1236), (1344, 1276), (1405, 1318), (1462, 1356), (1480, 1346), (1480, 1720), (1180, 1700), (1120, 1640), (1118, 1608), (1146, 1566), (1160, 1512), (1196, 1492), (1204, 1456), (1236, 1400), (1268, 1352), (1276, 1326), (1234, 1306), (1196, 1288), (1176, 1276), (1140, 1290)).intersection(RB_).difference(GHS)
HOU = RB_.difference(GHS).difference(EBS)
GHS, EBS, HOU = [max(geoms(g), key=lambda q: q.area) for g in (GHS, EBS, HOU)]
# ── 대림1차 동 ── 스카이뷰 지붕 네 귀퉁이(px), 종류(h 복도식, s 계단식), 층수
DONG = {1: ([(1309, 740), (1340, 759), (1218, 968), (1186, 949)], 's', 12), 2: ([(1015, 1017), (1169, 962), (1178, 996), (1027, 1052)], 's', 12), 3: ([(1001, 1082), (1034, 1071), (1085, 1211), (1052, 1224)], 's', 12), 5: ([(926, 1325), (1068, 1275), (1078, 1306), (936, 1358)], 's', 12), 6: ([(733, 1457), (945, 1380), (956, 1413), (744, 1489)], 's', 12), 7: ([(1410, 701), (1556, 661), (1563, 694), (1419, 733)], 's', 12),
        8: ([(1317, 528), (1478, 485), (1483, 519), (1328, 563)], 'h', 12), 10: ([(1166, 641), (1198, 659), (1092, 842), (1059, 831)], 'h', 12), 11: ([(1228, 506), (1256, 523), (1192, 632), (1162, 613)], 'h', 12)}
N9 = ([(1301, 334), (1430, 300), (1447, 300), (1450, 331), (1310, 370)], [(1434, 341), (1468, 331), (1503, 465), (1472, 467)])
def rect(P): q = Polygon(D_(*P)).minimum_rotated_rectangle; C = [np.array(c) for c in list(q.exterior.coords)[:4]]; C = C if np.hypot(*(C[1] - C[0])) > np.hypot(*(C[2] - C[1])) else C[1:] + C[:1]; return C       # 긴 변이 0-1
DR = {k: rect(v[0]) for k, v in DONG.items()}; DR['9a'] = rect(N9[0]); DR['9b'] = rect(N9[1]); DPOL = {k: Polygon(v) for k, v in DR.items()}
# ── 그 밖의 큰 건물 윤곽(px) ──
AION = [(1432, 124), (1451, 141), (1456, 184), (1444, 212), (1420, 243), (1396, 256), (1360, 255), (1339, 237), (1353, 222), (1359, 198), (1396, 139)]
JUMIN = [(1216, 391), (1253, 405), (1229, 474), (1191, 456)]
NOSUN = [(925, 1150), (962, 1170), (899, 1276), (872, 1262)]
PARIS = [(634, 1487), (645, 1509), (656, 1521), (647, 1539), (576, 1530), (574, 1516), (599, 1502)]
GH = dict(west=[(1346, 944), (1366, 944), (1366, 956), (1388, 957), (1388, 1067), (1331, 1067), (1331, 966), (1346, 966)], link=[(1331, 1067), (1388, 1067), (1386, 1094), (1354, 1142), (1324, 1098)], east=[(1386, 1094), (1473, 1142), (1458, 1199), (1354, 1142)], gym=[(1247, 1142), (1324, 1098), (1349, 1139), (1271, 1188)], ann=[(1516, 1161), (1542, 1180), (1507, 1244), (1470, 1223)], an1=[(1404, 1192), (1447, 1216), (1414, 1280), (1365, 1266)], an2=[(1464, 1242), (1502, 1261), (1472, 1329), (1426, 1302)])
EB = dict(hall=[(1262, 1248), (1344, 1284), (1324, 1317), (1258, 1284)], nb=[(1328, 1280), (1400, 1328), (1385, 1352), (1364, 1356), (1316, 1333)], ne=[(1354, 1369), (1435, 1421), (1416, 1457), (1352, 1426)], mid=[(1335, 1378), (1354, 1369), (1362, 1400), (1310, 1502), (1278, 1495)], so=[(1298, 1496), (1383, 1521), (1361, 1552), (1294, 1527)], gym=[(1238, 1407), (1283, 1428), (1245, 1503), (1200, 1478)])
BLD = {**{'D' + str(k): Polygon(v) for k, v in DR.items()}, 'aion': G_(*AION), 'jumin': G_(*JUMIN), 'nosun': G_(*NOSUN), 'paris': G_(*PARIS), **{'g' + k: G_(*v) for k, v in GH.items()}, **{'e' + k: G_(*v) for k, v in EB.items()}}
BLD = {k: max(geoms(g.difference(_cut.buffer(.15))), key=lambda q: q.area) for k, g in BLD.items()}
# ── 집 ──
def houses():
    o = []; g = None
    for l in open(os.path.join(HERE, 'houses.txt'), encoding='utf8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        if l[0] == '@': g = l[1:]; continue
        t = l.split(); nm = t.pop()[1:] if t[-1][0] == '#' else ''; c = t.pop(); o.append(dict(g=g, p=Polygon(D_(*[tuple(map(float, q.split(','))) for q in t[1:]])).buffer(0), roof=c[0], nf=int(c[1:]), nm=nm))
    return o
HS = houses(); _rb = unary_union([q.buf(.12) for q in ROADS] + [KEEPB, DECK.buffer(1)])
for i, h in enumerate(HS):                              # 길에 걸친 곳은 깎고, 겹친 곳은 뒤엣것을 깎는다
    q = h['p']; q0 = q.area; q = q.difference(_rb)
    for w in HS[:i]:
        if w['p'].intersects(q): q = q.difference(w['p'].buffer(.12, join_style=2))
    q = max(geoms(q, .5) or [Polygon()], key=lambda v: v.area); q = q.buffer(-.6, join_style=2).buffer(.6, join_style=2).simplify(.35); q = max(geoms(q, .5) or [Polygon()], key=lambda v: v.area); h['cut'] = 1 - q.area / q0; h['p'] = Polygon(q.exterior) if q.area else q
HS = [h for h in HS if h['p'].area > 18]; HN = {h['nm']: h for h in HS if h['nm']}
if __name__ == '__main__':
    for q in ROADS: print(q.name, round(q.L), [round(dist(a, b)) for a, b, _ in q.segs], [round(float(q.f(v)), 1) for v in np.linspace(0, q.L, 9)])
    print('블록', [(round(g.area), [round(v) for v in P_(g.centroid.x, g.centroid.y)]) for g in _bl], '집', len(HS)); print('많이 깎인 집', [(i, h['nm'], h['g'], round(h['cut'], 2)) for i, h in enumerate(HS) if h['cut'] > .12]); print('부지 밖', [(i, h['nm']) for i, h in enumerate(HS) if h['p'].difference(SITE).area > 1], [k for k, g in BLD.items() if g.difference(SITE).area > 1])
    from PIL import Image, ImageDraw
    im = Image.open('/mnt/user-data/uploads/88f26e9a-image.png').convert('RGB'); im2 = Image.new('RGB', (2560, 1800)); im2.paste(im); im = im2; g = ImageDraw.Draw(im, 'RGBA'); f = lambda c: [P_(*q[:2]) for q in c]
    for q in ROADS:
        for (l, h), (w, s) in zip(q.parts, q.W): g.polygon(f(l.buffer(h, cap_style=2).exterior.coords), fill=(255, 220, 0, 60)); g.polygon(f(l.buffer(w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 70)); c = f(l.coords)[0]; g.ellipse([c[0] - 4, c[1] - 4, c[0] + 4, c[1] + 4], fill=(0, 255, 255))
    for q in _bl: g.line(f(q.exterior.coords), fill=(0, 255, 80), width=3)
    for q in (GHS, EBS, HOU): g.line(f(q.exterior.coords), fill=(255, 255, 255), width=2)
    for k, q in BLD.items(): g.line(f(q.exterior.coords), fill=(80, 160, 255), width=3)
    for i, h in enumerate(HS): g.line(f(h['p'].exterior.coords), fill=(255, 0, 255), width=2); c = P_(h['p'].centroid.x, h['p'].centroid.y); g.text((c[0] - 6, c[1] - 5), str(i), fill=(255, 255, 255))
    g.line(f(STN.exterior.coords), fill=(255, 160, 0), width=2); im.crop((400, 0, 2400, 1750)).save('/home/claude/w/plan.jpg', quality=90)
