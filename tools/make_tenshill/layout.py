# 텐즈힐 1단지 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 드라이브의 카카오 스카이뷰(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 530.0, -2400.0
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
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
# ── 둘레 큰길(그대로 두는 길). 단지 길이 새로 붙는 두 곳(A의 남북 끝)은 길을 나눈다 ──
MJ = ((686.5, -2157.2), (219.7, -2252.6)); NG = ((299.1, -2722.9), (646.1, -2604)); _on = lambda s, p: (lambda l: tuple(np.round(l.interpolate(l.project(Point(D(*p)))).coords[0], 1)))(LineString(s))
J = dict(AS=_on(MJ, (1008, 1325)), AN=_on(NG, (1173, 512)), G=(646.1, -2604.0), CS=(686.5, -2157.2), AB=tuple(np.round(D(1114, 703), 1)), BG=tuple(np.round(D(1549, 836), 1)), BC=tuple(np.round(D(1719, 892), 1)))
SPLIT = [(MJ, 'AS', 'width: 25, sidewalk: 5, lanes: 6'), (NG, 'AN', 'width: 15, sidewalk: 10')]
OUTER = [(MJ[1], MJ[0], None, 17.5), ((-98.4, -2318), MJ[1], None, 17.5), (MJ[0], (807.9, -2132.4), None, 17.5), ((807.9, -2132.4), (827.8, -2441.3), None, 20), ((827.8, -2441.3), (835.7, -2564.3), None, 20), (*NG, None, 17.5), (NG[1], (835.7, -2564.3), (745.4, -2560.8), 17.5), ((225, -2495.6), NG[0], None, 10), ((225, -2495.6), (221.1, -1897.9), None, 10)]
KEEP = [(LineString(bez(a, b, c, 24)), h) for a, b, c, h in OUTER]
# ── 단지 길: 이름, 마디(px 또는 J), 폭, 보도, 높이 [(마디 번호, 높이)], 옵션 ──
ROADN = [
 ('텐즈힐 서쪽길 남', ['AS', (1012, 1262), (1022, 1200), (1033, 1130), (1043, 1060), (1053, 990), (1061, 930), (1067, 885), (1077, 835), (1090, 785), (1103, 740), 'AB'], 11, 4, {0: None, 1: -40.0, 2: -39.3, 4: -38.2, 5: -38.0, 7: -38.8, 8: -38.2, 9: -37.2, 11: -36.0}, 2),
 ('텐즈힐 서쪽길 북', ['AB', (1128, 662), (1143, 610), (1156, 565), 'AN'], 11, 4, {0: -36.0, 1: -37.0, 2: -39.6, 3: -42.0, 4: None}, 2),
 ('텐즈힐 가운뎃길', ['AB', (1180, 722), (1260, 747), (1340, 772), (1420, 796), (1490, 818), 'BG'], 9.5, 3.4, {0: -36.0, 3: -35.2, 6: -34.5}, 2),
 ('텐즈힐 가운뎃길 동', ['BG', (1605, 855), (1660, 873), 'BC'], 9.5, 3.4, {0: -34.5, 3: -34.4}, 2),
 ('텐즈힐 정문길', ['G', (1588, 732), (1567, 788), 'BG'], 14, 4, {0: None, 1: -38.4, 2: -35.6, 3: -34.5}, 3),
 ('텐즈힐 동쪽길', ['BC', (1717, 950), (1712, 1020), (1708, 1090), (1704, 1160), (1700, 1230), (1696, 1300), (1692, 1370), 'CS'], 10, 4, {0: -34.4, 1: -34.1, 2: -33.6, 3: -33.0, 4: -32.5, 6: -32.1, 8: None}, 2)]
class Road:
    def __init__(s, name, nodes, w, sw, H, lanes):
        s.name, s.w, s.sw, s.lanes = name, w, sw, lanes; N = [np.array(J[n] if isinstance(n, str) else D(*n), float) for n in nodes]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; s.f = PchipInterpolator(d, [float(nats(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
ROADS = [Road(*r) for r in ROADN]; RD = {r.name: r for r in ROADS}; A1, A2, B1, B2, GR, C1 = ROADS
FALL = 14
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중). 새 길 폭은 길 높이, 멀어지면 원래 지형
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL) * sm(dk / 14); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 블록: 큰길 네 개 안쪽을 단지 길로 나눈 네 덩이 ──
_in = Polygon([(219.7, -2252.6), (686.5, -2157.2), (807.9, -2132.4), (827.8, -2441.3), (835.7, -2564.3), *[tuple(p) for p in bez((835.7, -2564.3), NG[1], (745.4, -2560.8), 20)], NG[0], (225, -2495.6)])
BLOCKS = [Polygon(g.exterior).simplify(.12) for g in geoms(_in.difference(unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP])).buffer(-1.6).buffer(1.6), 200)]
BLK = {k: next(g for g in BLOCKS if g.contains(Point(D(*p)))) for k, p in dict(w=(960, 1070), n=(1300, 700), c=(1300, 1050), e=(1800, 1000)).items()}; SITE = unary_union(list(BLK.values()))
# ── 상가 밑동(118~121동 서쪽 아래)과 2층 연결다리 ──
POD = {'121': [(1003, 566), (1036, 577), (1001, 684), (966, 672)], '120': [(960, 688), (997, 701), (962, 812), (924, 801)], '119': [(908, 866), (949, 868), (942, 1018), (901, 1016)], '118': [(898, 1030), (935, 1031), (935, 1152), (898, 1151)]}   # 북서 → 북동 → 남동 → 남서
PODG = {k: Polygon(D_(*q)) for k, q in POD.items()}
BRG = {'120-119': [(924, 801), (934, 804), (917, 867), (908, 866)], '119-118': [(901, 1016), (911, 1016.5), (908, 1030.5), (898, 1030)]}
FLOOR1, FLOOR2, PTOP = 0.0, 3.8, 10.6                    # 상가 1층·2층 바닥, 밑동 지붕(m, 1층 바닥에서)
MALL = [(896, 1204), (1002, 1207), (990, 1274), (934, 1263), (931, 1253), (925, 1243), (917, 1234), (907, 1227), (896, 1222)]; MALLG = Polygon(D_(*MALL))
PARKR = [(902, 1198), (906, 1186), (916, 1177), (930, 1172), (1000, 1173), (1000, 1199)]; PARKRG = Polygon(D_(*PARKR))
# ── 동 자리: 스카이뷰 지붕 네모 (x0, x1, y0, y1 px), 돌리는 각(도, 반시계 +), 가로 배율 ──
BB = {'101': (1720, 1847, 1329, 1425), '102': (1728, 1856, 1184, 1280), '103': (1737, 1860, 1041, 1134), '104': (1745, 1867, 899, 993), '105': (1751, 1876, 756, 850), '106': (1609, 1712, 734, 833), '107': (1361, 1479, 668, 771), '108': (1174, 1291, 610, 711),
      '109': (1098, 1210, 743, 886), '110': (1227, 1388, 801, 982), '111': (1363, 1508, 974, 1071), '112': (1502, 1600, 868, 1009), '113': (1485, 1650, 1092, 1210), '114': (1590, 1661, 1216, 1290), '115': (1576, 1647, 1328, 1402), '116+117': (1036, 1258, 1037, 1291)}
ADJ = {'111': (-9, 1.02), '110': (0, 1.06), '112': (0, 1.05), '109': (0, 1.03), '116+117': (0, 1.19), '107': (4, 1.0), '108': (4, 1.0)}      # 나머지는 0°, 1.0
def tris(k): return np.fromfile(f'/home/claude/work/tri/{k}.f32', np.float32).reshape(-1, 3, 3)
_fp = os.path.join(HERE, 'foot.json'); FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
for k in [*BB, '숭신초', '청계열린교회', '118', '119', '120', '121', '정문', '후문']:
    if k in FT: continue
    A = tris(k); T = A if k in ('숭신초', '청계열린교회', '정문', '후문') else A[A[:, :, 1].min(1) > 8]; f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
    FT[k] = dict(p=[[[round(a, 2), round(b, 2)] for a, b in q.simplify(.15).exterior.coords] for q in geoms(f(T), 8)], base=[[[round(a, 2), round(b, 2)] for a, b in q.simplify(.15).exterior.coords] for q in geoms(f(A[A[:, :, 1].min(1) < 3]), 8)])
json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
def turn(p, r): r = radians(r); return (p[0] * cos(r) + p[1] * sin(r), -p[0] * sin(r) + p[1] * cos(r))      # 게임 rotationDeg와 같은 방향
PL = {}; ROT = {}; SC = {}
for k, (x0, x1, y0, y1) in BB.items():
    ROT[k], SC[k] = ADJ.get(k, (0, 1.0)); q = np.array([turn(p, ROT[k]) for r in FT[k]['p'] for p in r]) * S * SC[k]; c = D((x0 + x1) / 2, (y0 + y1) / 2); PL[k] = (round(c[0] - (q[:, 0].min() + q[:, 0].max()) / 2, 1), round(c[1] - (q[:, 1].min() + q[:, 1].max()) / 2, 1))
def place(k, x, z, r=0, s=1.0): PL[k], ROT[k], SC[k] = (round(x, 1), round(z, 1)), r, s
place('숭신초', *D(1343, 1231), 0, 1.02); place('청계열린교회', *D(1098, 551), 0, 1.0)
def foot(k, w='p'): return unary_union([Polygon([(PL[k][0] + S * SC[k] * a, PL[k][1] + S * SC[k] * b) for a, b in (turn(p, ROT[k]) for p in r)]).buffer(0) for r in FT[k][w]])
# ── 118~121동: GLB의 아파트 서쪽 벽 선(m, 북→남)을 상가 앞면 바로 안쪽에 맞춘다. (배율, GLB의 상가 지붕 높이) ──
WLINE = {'121': ((-13.4, -23.0), (-24.2, 11.0), 1.04, 9.65), '120': ((-11.0, -26.9), (-23.4, 12.0), 1.02, 9.1), '119': ((-19.9, -26.1), (-19.9, 26.1), 1.02, 10.6), '118': ((-18.3, -21.3), (-19.4, 19.0), 1.08, 9.1)}; LIFT = {}
for k, (a, b, s, top) in WLINE.items():
    p, q = [np.array(D(*POD[k][i])) for i in (0, 3)]; u = (q - p) / np.hypot(*(q - p)); n = np.array((-u[1], u[0])); r = degrees(atan2(b[1] - a[1], b[0] - a[0]) - atan2(u[1], u[0])); m = turn(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), r); c = (p + q) / 2 - n * .3 * S; place(k, c[0] - m[0] * S * s, c[1] - m[1] * S * s, round(r, 1), s); LIFT[k] = PTOP - top * s      # LIFT: 상가 1층 바닥에서 GLB y=0까지(m)
# ── 문주: 앞(+z)이 바깥을 본다. 차로 사이 섬이 길 한가운데 오게 놓는다 ──
def gate(k, px, r, ax, s=1.0): c = D(*px); u = turn((1, 0), r); place(k, c[0] - u[0] * ax * S * s, c[1] - u[1] * ax * S * s, r, s)
_c = GR.line.interpolate(GR.line.project(Point(D(1590, 700)))); _d = C1.line.interpolate(C1.line.project(Point(D(1690, 1414))))
IV = lambda p: (lambda a, b: np.linalg.solve(np.array([[M[1][0], M[2][0]], [M[1][1], M[2][1]]]), (p[0] - M[0][0], p[1] - M[0][1])))(0, 0)
from px import M
gate('정문', IV((_c.x, _c.y)), 160.5, 1.1, .92); gate('후문', IV((_d.x, _d.y)), -5, 0, .92)
STRETCH = {'116+117': 1.19}                             # 가로·세로만 늘려 저장하는 GLB(높이는 그대로)
