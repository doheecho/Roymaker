# 래미안신당하이베르 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 드라이브의 카카오 스카이뷰(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_, M
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -230.0, -1280.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx']); _GS = gaussian_filter(_G, 1.6)
def _smp(A, x, z): return map_coordinates(A, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
nat = lambda x, z: _smp(_G, x, z)
nats = lambda x, z: _smp(_GS, x, z)
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d)); L_ = lambda *q: LineString(D_(*q))
# ── 난계로(그대로 둔다). 정문 앞 교차로 마디에 단지 길을 바로 잇고, 성문사 앞 샛길이 붙는 곳만 나눈다 ──
NG1 = ((-54.1, -1005.7), (-14, -1200.6), (-58.6, -1112)); r1_ = lambda p: tuple(float(round(v, 1)) for v in p)
def cut(seg, p):                                        # 휜 길을 p에 가까운 자리에서 둘로 나눈다(드 카스텔조)
    a, b, c = [np.array(v, float) for v in seg]; T = np.linspace(0, 1, 2001)[:, None]; P = (1 - T) ** 2 * a + 2 * T * (1 - T) * c + T * T * b; t = float(T[np.argmin(np.hypot(*(P - p).T))][0]); q0, q1 = a + (c - a) * t, c + (b - c) * t; m = q0 + (q1 - q0) * t; return r1_(m), (r1_(a), r1_(m), r1_(q0)), (r1_(m), r1_(b), r1_(q1))
LJ, NGa, NGb = cut(NG1, D(1975, 1066)); HJ, NGa, NGm = cut(NGa, D(1824.1, 1539.7))      # HJ: 신당현대 후문(난계로 육교 밑)
GX, NGm, NGx = cut(NGm, (-50.4, -1084.1))              # 왕십리자이 정문 앞(make_wxi의 마디와 같은 점)
OUTER = [(*NG1, 22.5), ((-14, -1200.6), (7.8, -1302.8), (7, -1251.7), 22.5), ((7.8, -1302.8), (-9.1, -1400.4), (8.6, -1351.6), 22.5), ((-9.1, -1400.4), (3, -1579.2), (-41.1, -1501.9), 22.5), ((7.8, -1302.8), (77.4, -1280.2), (49.9, -1291.4), 10.5)]
KEEP = [(LineString(bez(a, b, c, 24)), h) for a, b, c, h in OUTER]
rd_ = lambda *p: r1_(D(*p))
J = dict(E=(7.8, -1302.8), G=rd_(385, 1003), W=rd_(290, 985), NW=rd_(262, 872), A=rd_(890, 592), B=rd_(1360, 290), C=rd_(1533, 75), C2=rd_(1367, 45), S=rd_(135, 1240), Q=rd_(-50, 1065), L=LJ, H=HJ, K=rd_(431, 1590))
# ── 길: 이름, 마디(px 또는 J), 폭, 보도, 높이 {마디 번호: 높이}, 차로, 덧붙임 ──
ROADN = [
 ('하이베르 큰길', ['E', (1975, 645), (1890, 626), (1800, 612), (1738, 622), (1704, 660), (1690, 715), (1674, 800), (1655, 880), (1632, 960), (1600, 1040), (1550, 1100), (1490, 1130), (1425, 1137), (1300, 1137), (1180, 1137), (1090, 1132), (1015, 1112), (955, 1084), (895, 1062), (800, 1057), (640, 1057), (525, 1050), (450, 1027), 'G'], 11.5, 4, {0: None, 3: -12.4, 5: -13.1, 7: -13.8, 9: -15.2, 11: -18.2, 13: -20.2, 17: -21.8, 20: -23.4, 21: -24.7, 23: -26.6, 24: -27.1}, 2, ''),
 ('하이베르 후문 앞', ['G', (340, 990), 'W'], 11.5, 4, {0: -27.1, 2: -28.0}, 2, ''),
 ('다산로36가길 언덕', ['W', (252, 930), 'NW'], 11, 4, {0: -28.0, 2: -30.4}, 2, 'kind: "school", '),
 ('다산로36가길', ['NW', (330, 832), (470, 767), (620, 708), (770, 648), 'A'], 11, 4, {0: -30.4, 2: -29.4, 3: -27.9, 4: -26.2, 5: -24.6}, 2, ''),
 ('퇴계로90길', ['A', (965, 602), (1060, 655), (1160, 700), (1260, 668), (1360, 622), (1450, 590), (1520, 596), (1580, 560), (1600, 505), (1580, 440), (1552, 350), (1538, 260), (1533, 170), 'C'], 9, 3.2, {0: -24.6, 2: -21.6, 3: -20.2, 5: -22.4, 7: -24.4, 9: -25.0, 11: -25.6, 14: -26.4}, 2, ''),
 ('퇴계로90길 북', ['A', (912, 556), (1000, 505), (1120, 435), (1240, 360), 'B'], 9, 3.2, {0: -24.6, 3: -25.0, 5: -25.4}, 2, ''),
 ('퇴계로88가길', ['B', (1362, 200), (1367, 120), 'C2'], 8.5, 3, {0: -25.4, 3: -26.0}, 2, ''),
 ('퇴계로88가길 북', ['C2', (1450, 58), 'C'], 8.5, 3, {0: -26.0, 2: -26.4}, 2, ''),
 ('퇴계로88가길 끝', ['C', (1640, 80), (1720, 86), rd_(1790, 90)], 8.5, 2.6, {0: -26.4, 3: -26.0}, 2, ''),
 ('다산로36길', ['G', (320, 1070), (205, 1175), 'S'], 8, 2.6, {0: -27.1, 3: None}, 2, ''),
 ('다산로36길 남', ['S', (60, 1165), 'Q'], 8, 2.6, {0: None, 2: None}, 2, ''),
 ('다산로36길 서', ['W', (180, 980), (60, 1025), 'Q'], 9, 3, {0: -28.0, 3: None}, 2, ''),
 ('다산로36길 동', ['S', (225, 1333), (314, 1443), (390, 1540), 'K'], 8, 2, {0: None, 3: -22.6, 4: -22.3}, 2, ''),
 ('꿈누리공원 아랫길', ['K', (449.0, 1610.6), (441.9, 1636.1), (410.8, 1661.7), (375.3, 1681.5), (328.5, 1698.5), (269.0, 1711.3), (208.0, 1702.8), (131.5, 1695.7), (56.4, 1707.0), (-18.8, 1734.0), rd_(-116.6, 1763.7)], 7.4, .9, {0: -22.3, 1: -22.3, 5: -23.8, 8: -26.3, 11: -28.4}, 2, 'kind: "school", '),
 ('현대아파트 앞길', ['H', (1729.1, 1536.9), (1644.1, 1536.9), (1576.0, 1545.4), (1516.5, 1551.1), (1445.6, 1548.2), (1381.8, 1531.2), (1275.5, 1505.7), (1105.4, 1481.6), (935.3, 1453.3), (793.5, 1454.7), (658.8, 1463.2), (595.0, 1505.7), (541.2, 1565.3), (517.1, 1614.9), (493.0, 1653.2), (453.3, 1692.8), (413.6, 1724.0), (354.0, 1746.7), (283.2, 1770.8), (198.1, 1783.6), rd_(115.9, 1797.7)], 10.6, 1.4, {0: None, 4: -4.6, 6: -5.8, 8: -8.6, 9: -11.9, 11: -14.6, 13: -15.5, 17: -15.9, 19: -16.4, 21: -17.2}, 2, ''),
 ('성문사 앞길', ['L', (1895, 1122), (1822, 1200), (1762, 1290), (1686.6, 1395.1), (1644.1, 1454.7), rd_(1639.8, 1494.4)], 6, 1.2, {0: None, 4: None, 6: None}, 2, '')]
class Road:
    def __init__(s, name, nodes, w, sw, H, lanes, ex):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; nodes = [('' , n) if isinstance(n, tuple) and n in J.values() else n for n in nodes]
        s.nodes = nodes; N = [np.array(J[n] if isinstance(n, str) else (n if i in (0, len(nodes) - 1) else D(*n)), float) for i, n in enumerate([n[1] if n[0] == '' else n for n in nodes])]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L if len(N) - 1 in H else d[-1]; s.f = PchipInterpolator(d, [float(nats(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
ROADS = [Road(*r) for r in ROADN]; RD = {r.name: r for r in ROADS}; MR = ROADS[0]
FALL = 14
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중). 새 길 폭은 길 높이, 멀어지면 원래 지형
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL) * sm(dk / 14); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지: 북쪽 골목길들·난계로·성문사 앞길·남쪽 숲길 안쪽. 단지 큰길이 둘로 나눈다(n 북쪽, s 남쪽·동쪽) ──
_nl = [tuple(p) for nm in ('다산로36가길 언덕', '다산로36가길', '퇴계로90길', '퇴계로88가길 끝') for p in RD[nm].line.coords]
WX = D(212, 0)[0]                                        # 이 서쪽(현대종합상가 앞)은 make_sdhd가 맡는다
_in = Polygon([J['G'], J['W'], *_nl[1:], D(1800, 62), D(1990, 62), D(2010, 300), D(2070, 680), D(2040, 900), J['L'], *[tuple(p) for p in list(RD['성문사 앞길'].line.coords)[1:]], *[tuple(p) for p in RD['현대아파트 앞길'].line.coords if WX < p[0] < D(1650, 0)[0]], D(212, 1707), *[tuple(p) for nm in ('꿈누리공원 아랫길', '다산로36길 동', '다산로36길') for p in list(RD[nm].line.coords)[::-1] if nm != '꿈누리공원 아랫길' or p[0] > WX]])      # 남쪽은 현대아파트 앞길까지(숲), 서쪽 끝은 201동 부지
_pk = Polygon([*[tuple(p) for nm in ('다산로36길 동', '꿈누리공원 아랫길') for p in RD[nm].line.coords if p[1] > D(0, 1375)[1] and p[0] > D(196, 0)[0]], *D_((205, 1684), (156, 1675), (167, 1590), (70, 1556), (74, 1514), (-37, 1471), (3, 1393), (91, 1465), (150, 1418), (196, 1420), (240, 1372))]).buffer(0)      # 꿈누리어린이공원
_cut = unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP])
BLOCKS = [Polygon(g.exterior).simplify(.12) for g in geoms(unary_union([max(geoms(_in.buffer(0)), key=lambda q: q.area), _pk]).difference(_cut).buffer(-.6).buffer(.6), 400)]
BLK = {k: next(g for g in BLOCKS if g.contains(Point(D(*p)))) for k, p in dict(n=(1300, 1000), s=(1240, 1220), p=(200, 1500)).items()}; SITE = unary_union(list(BLK.values()))
# ── 동 자리: 스카이뷰 지붕 네모 (x0, x1, y0, y1 px), 돌리는 각(도, 반시계 +), 배율 ──
BB = {'101': (428, 613, 850, 1025), '102': (645, 958, 774, 904), '103': (620, 927, 1100, 1200), '104': (982, 1155, 787, 935), '105': (992, 1082, 960, 1102), '106': (948, 1122, 1170, 1316), '107': (1186, 1361, 820, 904), '108': (1151, 1327, 1173, 1262), '109': (1391, 1652, 686, 937), '110': (1418, 1508, 960, 1101), '111': (1351, 1697, 1155, 1341), '112': (1711, 1898, 887, 1064), '113': (1752, 1938, 676, 844), '114': (1722, 1908, 412, 580), '115': (1605, 1873, 157, 359), '201': (302, 543, 1187, 1412)}
ADJ = json.load(open(os.path.join(HERE, 'adj.json'))) if os.path.exists(os.path.join(HERE, 'adj.json')) else {}
_fp = os.path.join(HERE, 'foot.json'); FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
def _foot(k):
    import trimesh; s = trimesh.load(f'/home/claude/work/glb/{k}.glb'); A = np.concatenate([g.triangles for g in s.dump() if hasattr(g, 'triangles')]); f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
    w = lambda T: unary_union([LineString(t[[0, 1, 2, 0]][:, [0, 2]]).buffer(.08) for t in T]); lv = A[(A[:, :, 1].min(1) < 6) & (A[:, :, 1].max(1) > 6)]      # 6m 높이에서 자른 외벽
    r = lambda g, a: [[[round(a_, 2), round(b_, 2)] for a_, b_ in Polygon(q.exterior).simplify(.15).exterior.coords] for q in geoms(g, a)]
    return dict(p=r(f(A[A[:, :, 1].min(1) > 28]), 8), base=r(unary_union([Polygon(q.exterior) for q in geoms(w(lv).buffer(.5).buffer(-.5), 8)]), 8))
for k in BB:
    if k not in FT: FT[k] = _foot(k)
json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
def turn(p, r): r = radians(r); return (p[0] * cos(r) + p[1] * sin(r), -p[0] * sin(r) + p[1] * cos(r))      # 게임 rotationDeg와 같은 방향
PL = {}; ROT = {}; SC = {}
for k, (x0, x1, y0, y1) in BB.items():
    ROT[k], SC[k], *off = ADJ.get(k, (0, 1.0)); q = np.array([turn(p, ROT[k]) for r in FT[k]['base'] for p in r]) * S * SC[k]; c = D((x0 + x1) / 2 + (off[0] if off else 0), (y0 + y1) / 2 + (off[1] if off else 0)); PL[k] = (round(c[0] - (q[:, 0].min() + q[:, 0].max()) / 2, 1), round(c[1] - (q[:, 1].min() + q[:, 1].max()) / 2, 1))
def foot(k, w='p'): return unary_union([Polygon([(PL[k][0] + S * SC[k] * a, PL[k][1] + S * SC[k] * b) for a, b in (turn(p, ROT[k]) for p in r)]).buffer(0) for r in FT[k][w]])
