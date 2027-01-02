# 응봉동 신동아 · 금호현대 · 대림2차 · 행당동 신동아 배치. 점은 sky px(px.py), 높이는 게임 raw(우리집 = 0). 실제 1m = raw 1.56(건물), 땅 높이 1m = raw 1
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import D, D_, P_, jac
from dongs import DONGS, PXM
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 940.0, 560.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 이 구역을 만들기 전 게임 땅 높이(다시 뽑지 않는다)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p); R1 = r1_
DP = lambda *q: [tuple(p) for p in D_(q)]
G_ = lambda *q: Polygon(DP(*q)).buffer(0); L_ = lambda *q: LineString(DP(*q))
# ── 길 ── 마디 (x, y[, 높이]) = sky px, ('r', (x, z)[, 높이]) = raw(그대로 두는 길과 만나는 끝). 높이를 안 적으면 원래 땅
class Road:                                             # 마디 사이 가운데를 지나는 부드러운 길. J = 꼭 지나야 하는 마디 번호
    def __init__(s, name, nodes, W, lanes, J=(), ex=''):
        s.name, s.lanes, s.ex = name, lanes, ex; N = [np.array(r1_(n[1]) if n[0] == 'r' else r1_(D(*n[:2])), float) for n in nodes]; n = len(N); J = {0, n - 1, *J}; s.segs = []; ks = sorted(J); s.N = N; s.hn = [(i, q[2]) for i, q in enumerate(nodes) if len(q) > 2]
        for a, b in zip(ks, ks[1:]):
            if b - a == 1: s.segs.append((r1_(N[a]), r1_(N[b]), None)); continue
            m = [N[a]] + [(N[i] + N[i + 1]) / 2 for i in range(a + 1, b - 1)] + [N[b]]
            for i in range(len(m) - 1): s.segs.append((r1_(m[i]), r1_(m[i + 1]), r1_(N[a + 1 + i])))
        s.w, s.sw = W; mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); pt = [np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.hw = s.w / 2 + s.sw
        d = sorted((s.line.project(Point(N[i])), h) for i, h in s.hn); e = [(v, float(nat(*s.line.interpolate(v).coords[0])[0])) for v in (0, s.L) if all(abs(v - q) > 1 for q, _ in d)]; d = np.array(sorted(d + e)); s.f = PchipInterpolator(d[:, 0], d[:, 1])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return shapely.distance(s.line, P) - s.hw
    def buf(s, m=0): return s.line.buffer(s.hw + m, cap_style=2).union(s.line.buffer(s.hw + m - .01))
# 벽산·래미안의 길이 실제 자리로 옮겨지기 전에는(MOVED=False) 그 길들 대신 스카이뷰에서 딴 57길로 경계를 잡는다
MOVED = os.path.exists(os.path.join(HERE, 'moved.json'))
N_E, N_57S = (1123.3, 504.6), (686.8, 938.7)          # 독서당로 마디(대림2차 남쪽), 57길 남쪽 끝(금호삼성래미안이 놓은 마디라 그대로)
N_N1, N_DN = (1197.9, 299.9), (1240.9, 209.1)          # 대림2차 앞 마디 둘. 독서당로는 전 구간을 브이월드 찻길 가운데에서 다시 짚었다(2027-01-02)
T57 = [(799, 1170), (826, 1290), (862, 1390), (900, 1490), (930, 1560), (936, 1594), (930, 1625), (912, 1690), (901, 1770), (890, 1840), (878, 1895), (868, 1950), (860, 2005), (834, 2062), (800, 2115), (772, 2165), (752, 2215), (745, 2262), (750, 2305), (785, 2338), (835, 2350), (880, 2352)]
N_59, N_63 = (1013.9, 360.5), (1039.9, 275.8)          # 마을 아랫길·63길 네거리(이미 있는 마디)
N_X = (1369.5, 9.3)      # 63길이 독서당로에서 갈라지는 자리
r = lambda p, *h: ('r', p, *h)
R_D = Road('독서당로', [r(N_57S), r((703.5, 924.2)), r((721.5, 910.6)), r((745.9, 893.0)), r((770.4, 876.2)), r((799.8, 857.1)), r((829.0, 837.8), -17.5), r((854.2, 821.5)), (1235, 2146), r((910.7, 785.5), -20), r((935.3, 768.3)), r((963.1, 750.4)), r((985.2, 734.6)), r((1006.9, 716.2)), r((1028.2, 694.5), -16.5), r((1047.6, 671.0)), r((1064.5, 645.7)), r((1079.5, 619.2), -10), r((1092.1, 591.6)), r((1101.0, 568.0)), r((1109.4, 544.4), -4.5), r((1117.2, 523.8)), r(N_E, -4.3)], (27, 4.5), 6, (8,))
R_DN = Road('독서당로(대림2차 앞)', [r(N_E, -4.3), r((1149.0, 434.2), -3.4), r((1175.0, 362.8), -4.2), r(N_N1, -5.6), r((1219.6, 237.0)), r(N_DN)], (30, 7), 8, (3,))      # 옆 비탈을 타며 출렁이던 높이를 고른다
R_59 = Road('독서당로59길', [('r', r1_(D(1235, 2146))), (1165, 2146, -16.8), (1095, 2122), (1046, 2096, -14.5), (1036, 2040), (1034, 1965, -8), (1036, 1900), (1046, 1838), (1064, 1775, 3), (1092, 1720), (1122, 1664, 12), (1160, 1618), (1195, 1570, 17), (1228, 1515), (1258, 1462, 21), (1300, 1420), (1375, 1392, 26.5), (1440, 1362), r(N_59)], (9.5, 2), 2, (10,))
R_63 = Road('독서당로63길', [r(N_X), (2120, 628), (2050, 645, -26.5), (1985, 664), (1935, 682, -22), (1888, 708), (1846, 750, -16.5), (1800, 808), (1765, 858, -8), (1728, 918), (1695, 968, 3), (1650, 1030), (1612, 1082, 16), r(N_63)], (10, 2), 2)
ROADS = [R_D, R_DN, R_59, R_63]
def _flat(q):                                           # 골목이 큰길에 닿는 어귀는 큰길 보도 끝까지 큰길 높이
    f0, H, L0 = q.f, float(R_D.h(*q.line.coords[0])) if q is R_59 else float(nat(*q.line.coords[0])[0]), 24
    q.f = lambda v: (lambda v: H + (f0(v) - H) * sm((v - L0) / 30))(np.asarray(v, float))
[_flat(q) for q in (R_59, R_63)]
# 그대로 두는 둘레 길(부지에서 뺀다)
_OLDB = lambda a, b: not MOVED and min(a[0], b[0]) < 740 and max(a[1], b[1]) > 300 or not MOVED and {a[0], b[0]} & {772.8, 822.8, 875.2, 932.7, 992.1, 1056.8}
KEEP_ = [l for l in json.load(open(os.path.join(HERE, 'keep_roads.json'))) if not _OLDB(l[0], l[1])]; KEEP = [(LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)]), h) for a, b, c, h in KEEP_] + ([] if MOVED else [(LineString(DP(*T57)), 6.5)]); KEEPB = unary_union([l.buffer(h) for l, h in KEEP])
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
def _rings(f): q = _load(f); f_ = q['fit']; return unary_union([Polygon([(f_[0] + f_[2] * t, f_[1] + f_[2] * u) for t, u in w]).buffer(0) for w in [q['edge']] + q.get('rings', [])])
OTH = unary_union([_rings('byeoksan_ground_data.js'), _rings('samsung_ground_data.js')]) if MOVED else Point(0, 0).buffer(1)
FALL = 16; ENDS = (N_57S, N_DN, N_59, N_63, N_X)
def blend(x, z):                                        # 새 길 둘레 땅: 길 폭 안은 길 높이, 멀어질수록 원래 땅
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: d = np.maximum(0, q.edge(P)); e = shapely.distance(q.line, P); w = (1 / (np.minimum(1, e / q.hw) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL)
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 4) / 22)
    w = w * sm(np.where(shapely.contains_xy(OTH, x, z), 0, shapely.distance(OTH, P)) / 7); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 셋 ── 응봉신동아 / 금호현대·대림2차·교회 / 행당신동아
_ld = lambda q, a=0, b=1: [tuple(p) for p in substring(q.line, a, b, normalized=True).coords]
RAW_57 = DP(*T57[6:])
_j59 = R_59.line.project(Point(D(1122, 1664))) / R_59.L; _jx = R_D.line.project(Point(R_59.line.coords[0])) / R_D.L
S_A = Polygon(RAW_57 + _ld(R_D, 0, _jx) + _ld(R_59, 0, _j59) + DP((1060, 1655), (960, 1655), (925, 1650))).buffer(0)
S_H = Polygon(_ld(R_59, 0, .86) + DP((1420, 1425), (1475, 1452), (1510, 1500), (1526, 1505), (1524, 1450), (1552, 1350), (1580, 1282), (1602, 1225), (1626, 1168), (1628, 1085)) + _ld(R_63)[::-1][6:] + [N_X, N_DN, N_N1, N_E] + _ld(R_D, _jx, 1)[::-1]).buffer(0)
S_B = Polygon(_ld(R_63) + [(1039.9, 275.8), (1040, 239), (1032.1, 187.7), (1020, 130), (985.8, 82.3), (991, 62), (1000.8, 46), (1040, 8), (1094, -17.2), (1121, -15), (1159.4, -30.1), (1215, -66), (1258, -103)] + DP((2040, 455), (2076, 455), (2076, 312), (2170, 312)) + [N_X, tuple(np.array(N_X) + 1.25 * (np.array((1407, -37.4)) - N_X))]).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB, OTH.buffer(.03)])
SITES = {k: [Polygon(g.exterior).simplify(.08) for g in geoms(q.difference(_cut).buffer(-.5).buffer(.5), 150)] for k, q in (('A', S_A), ('H', S_H), ('B', S_B))}
BLOCKS = [g for v in SITES.values() for g in v]; SITE = unary_union(BLOCKS)
# ── 동 ── 가운데(raw)와 도는 각. 모양은 실제 크기 그대로(막대끼리 자리도 그대로), 땅만 길에 맞춰 늘고 준다
FLOOR = dict(A101=-11, A102=-10.4, A103=.5, A104=7, H101=3.5, H102=14.5, H103=19.5, H104=20, H105=15, H106=8, H107=-8.5, H108=-3.5, H109=5, D101=12.5, D102=5.5, D103=-1.5, B101=-25.5, B102=-20, B103=-10.5, B104=-4.5, B105=-5.5, B106=-4, B107=-5.5, B108=-4.5)
TW = {}
for k, d in DONGS.items():
    Lb = [np.hypot(*(np.array(b) - a)) for a, b, *_ in d['bars']]; c = sum((np.array(a) + b) / 2 * l for (a, b, *_), l in zip(d['bars'], Lb)) / sum(Lb); t = jac(*c); R_ = np.array([[cos(t), -sin(t)], [sin(t), cos(t)]]); o = np.array(D(*c))
    bars = []
    for a, b, w, nf, nu in d['bars']: A, B = [R_ @ ((np.array(p, float) - c) * PXM) for p in (a, b)]; u = (B - A) / np.hypot(*(B - A)); n = np.array((-u[1], u[0])) * w * PXM / 2; bars.append(dict(a=A, b=B, w=w * PXM, nf=nf, nu=nu, poly=Polygon([A - n, B - n, B + n, A + n])))      # 모델 m, +n = 앞(발코니)
    TW[k] = dict(d, c_=r1_(o), h=FLOOR[k], B=bars, core=unary_union([q['poly'] for q in bars]).buffer(2.5, join_style=2).buffer(-2.5, join_style=2))      # 꺾인 동은 막대 사이 틈을 메운다
    TW[k]['foot'] = shapely.affinity.translate(shapely.affinity.scale(TW[k]['core'], S, S, origin=(0, 0)), *TW[k]['c_'])
FOOT = unary_union([t['foot'] for t in TW.values()])
if __name__ == '__main__':
    for q in ROADS: print(q.name, round(q.L), [round(dist(a, b)) for a, b, _ in q.segs], [round(float(q.f(v)), 1) for v in np.linspace(0, q.L, 12)])
    print({k: [round(g.area) for g in v] for k, v in SITES.items()}); out = [(k, round(t['foot'].difference(SITE).area)) for k, t in TW.items() if t['foot'].difference(SITE).area > 1]; print('부지 밖으로 나간 동', out)
    ks = list(TW); print('겹친 동', [(a, b) for i, a in enumerate(ks) for b in ks[i + 1:] if TW[a]['foot'].intersects(TW[b]['foot'])])
