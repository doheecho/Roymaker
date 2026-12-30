# 무학중·무학여고 블록 배치 — 좌표와 높이는 게임 raw(우리집 = 0). px = 카카오 스카이뷰 캡처(폭 1707px)
import json, os, re, base64, gzip, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
M = ((762., -667.), (.3906, 0.), (0., .3906))            # 게임의 행당로·고산자로·골목 도로에 겹쳐 맞춘 식. 실제 1m = raw 1.56
def D(x, y): return (M[0][0] + M[1][0] * x, M[0][1] + M[2][1] * y)
def D_(*q): return [D(*p) for p in q]
PXY = lambda p: ((p[0] - M[0][0]) / M[1][0], (p[1] - M[0][1]) / M[1][0])
S = 1.56; OX, OZ = 1100.0, -500.0                         # GLB 원점(raw)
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
G_ = lambda *q: Polygon(D_(*q)).buffer(0)
L_ = lambda *q: LineString(D_(*q))
C1 = lambda *q: G_(*[(x / 3, 120 + y / 3) for x, y in q])          # 확대 그림 좌표: 서쪽 주택가(3배)
C2 = lambda *q: G_(*[(560 + x / 3, 100 + y / 3) for x, y in q])    # 무학중(3배)
C3 = lambda *q: G_(*[(900 + x / 2, 420 + y / 2) for x, y in q])    # 무학여고 남쪽(2배)
C4 = lambda *q: G_(*[(1000 + x / 2.5, y / 2.5) for x, y in q])     # 북동쪽(2.5배)
r1_ = lambda p: tuple(float(round(v, 1)) for v in p)
# ── 길이 만나는 점 ── raw 값은 게임에 이미 있는 도로의 마디
J = dict(W0=(746.2, -507.7), CN=(855., -566.1), AL=(978.7, -605.4), N17=(1265.9, -675.7), XX=(1349.6, -695.9), S59=(1343.2, -226.7), GS=(1407., -37.4), G6=(892.4, -411.7), SS=(1131.7, -265.5),
         W6=r1_(D(219, 435)), CX=r1_(D(298, 431)), A8=r1_(D(540, 483)), TOP=r1_(D(1350, 880)), G17=r1_(D(1517, 274)), GC=r1_(D(1576, 1117)), LN=r1_(D(566, 254)))
# 행당로는 자리·높이(원래 지형)를 그대로 두고 폭·보도만 실제에 맞춘다(a, b, curve, 폭, 보도, 차로)
HD0 = [((701.9, -481.6), (746.2, -507.7), (729.5, -498.8), 26, 6, 6), ((746.2, -507.7), (796.2, -534.5), (762.8, -516.6), 26, 6, 6), ((796.2, -534.5), (855., -566.1), (827.1, -553.), 22, 5, 4), ((855., -566.1), (867.9, -572.), None, 20, 5, 4), ((867.9, -572.), (919., -590.2), (895., -583.8), 20, 5, 4)]
HD = [((919., -590.2), (978.7, -605.4), None, 20, 5, 4), ((978.7, -605.4), (1054.8, -624.8), None, 20, 5, 4), ((1054.8, -624.8), (1265.9, -675.7), None, 20, 5, 4), ((1265.9, -675.7), (1349.6, -695.9), None, 20, 5, 4)]
HD += HD0
# 이름, 마디(px 또는 J), 폭, 보도, {마디: 높이(None = 원래 지형)}, 차로, 도로 덧붙임, 바깥으로 이어 붙이는 거리
ROADN = [
 ('고산자로 1', ['XX', (1497, 70), (1508, 180), 'G17'], 30, 9, {0: None, 1: None, 3: None}, 6, '', 60),
 ('고산자로 2', ['G17', (1528, 420), (1543, 580), (1553, 730), (1562, 880), (1570, 1010), 'GC'], 30, 9, {0: None, 2: None, 4: None, 6: None}, 6, '', 60),
 ('고산자로 3', ['GC', (1590, 1240), (1622, 1440), 'GS'], 30, 9, {0: None, 1: None, 3: None}, 6, '', 40),
 ('무학여고 정문길(행당로17길)', ['N17', (1298, 36), (1312, 100), (1335, 150), (1366, 196), (1408, 226), (1460, 250), 'G17'], 9, 2.6, {0: None, 2: None, 5: None, 7: None}, 2, 'kind: "school", ', 12),
 ('행당로8길 1', ['W0', (30, 436), (110, 441), (175, 437), 'W6'], 10, 3, {0: None, 4: -26.6}, 2, 'kind: "school", ', 12),
 ('행당로8길 2', ['W6', 'CX'], 10, 3, {0: -26.6, 1: -28.6}, 2, '', 12),
 ('행당로8길 3', ['CX', (380, 429), (455, 451), 'A8'], 10, 3.2, {0: -28.6, 1: -31.6, 2: -35.0, 3: -37.6}, 2, '', 14),
 ('행당로8길 4', ['A8', (683, 541), (798, 602), (900, 658), (1048, 722), (1145, 773), (1230, 812), (1300, 845), 'TOP'], 10, 3.4, {0: -37.6, 1: -38.2, 2: -37.6, 3: -36.6, 4: -35.2, 5: -34., 6: -32.9, 8: -31.0}, 2, '', 40),
 ('행당로8길 5', ['TOP', (1386, 908), (1398, 965), (1424, 1035), 'S59'], 10, 3, {0: -31.0, 2: -31.8, 3: -32.8, 4: None}, 2, '', 20),
 ('독서당로59길 끝', ['S59', 'GC'], 10, 3, {0: None, 1: None}, 2, '', 14),
 ('행당역 이음길', ['CN', (258, 310), (282, 380), 'CX'], 12, 3, {0: None, 1: -31.0, 2: -30.2, 3: -28.6}, 3, '', 12),
 ('무학로(행당로8길 골목) 1', ['AL', 'LN'], 7, .8, {0: None, 1: -35.4}, 1, '', 8),
 ('무학로(행당로8길 골목) 2', ['LN', (574, 310), (582, 356), (593, 402), (572, 440), 'A8'], 7, .8, {0: -35.4, 2: -36.5, 4: -37.4, 5: -37.6}, 1, '', 8),
 ('행당로 안쪽 골목', ['LN', (520, 252), (500, 262), (501, 320), (503, 384)], 5, .5, {0: -35.4, 2: -35.0, 4: -35.5}, 1, '', 8),
 ('행당로6길 들머리', ['W6', (215, 500), (214, 560), (246, 622), 'G6'], 8.4, 1, {0: -26.6, 1: -26.4, 2: -26.5, 3: -26.4, 4: -26.0}, 2, '', 12),
 ('신성교회 옆길', ['TOP', (1300, 915), (1225, 952), (1140, 994), (1040, 1022), 'SS'], 9, 2.4, {0: -31.0, 1: -31.4, 3: None, 5: None}, 2, '', 24)]
class Road:
    def __init__(s, name, nodes, w, sw, H, lanes, ex, fall):
        s.name, s.w, s.sw, s.lanes, s.ex, s.fall = name, w, sw, lanes, ex, fall; N = [np.array(J[n] if isinstance(n, str) else D(*n), float) for n in nodes]; N[-1] = np.round(N[-1], 1)
        if len(N) == 2: s.segs = [(N[0], N[1], None)]
        else:
            m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L; s.f = PchipInterpolator(d, [float(nats(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
class Given(Road):                                       # 게임에 있던 선을 그대로 쓰는 길
    def __init__(s, name, segs, H, fall):
        s.name, s.w, s.sw, s.lanes, s.ex, s.fall = name, segs[0][3], segs[0][4], segs[0][5], '', fall; s.raw = segs; s.segs = [(np.array(a), np.array(b), None if c is None else np.array(c)) for a, b, c, *_ in segs]; s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length; s.f = PchipInterpolator([s.line.project(Point(p)) for p in [segs[0][0]] + [q[1] for q in segs]], H)
HDR = ()                                                 # 행당로는 모두 원래 지형 높이(KEEP)
ROADS = [Road(*r) for r in ROADN] + list(HDR); RD = {r.name: r for r in ROADS}; GSJ = [r for r in ROADS if r.name.startswith('고산자로')]; R8 = RD['행당로8길 4']; R8E = RD['행당로8길 5']; R17 = RD['무학여고 정문길(행당로17길)']
KEEP = [(LineString(bez(a, b, c, 24)), w / 2 + sw) for a, b, c, w, sw, _ in HD]
KEEP_N = [(LineString(bez((1349.6, -695.9), (1452.4, -729.2), (1396.6, -711.))), 11.5), (LineString(bez((1338.7, -825.5), (1349.6, -695.9))), 24.), (LineString(bez((1343.2, -226.7), (1285.8, -143.3), (1361.5, -178.8))), 10.)]
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
_h = _load('hanjin_ground_data.js'); HJ = Polygon([(_h['fit'][0] + _h['fit'][2] * t, _h['fit'][1] + _h['fit'][2] * u) for t, u in _h['edge']]).buffer(0)      # 행당한진타운 부지
def blend(x, z):                                        # 부지 밖 땅: (높이, 비중)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP + KEEP_N], axis=0); num = den = 0; W = np.zeros(x.shape)
    for r in ROADS:
        q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; W = np.maximum(W, sm(1 - (d - 1.5) / r.fall))
    W = W * sm(dk / 13) * sm(shapely.distance(HJ, P) / 10); return n + (num / den - n) * W, W
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지: 길로 나뉜 덩이 ── sch 두 학교와 남동쪽 상가, ne 새마을금고·세종빌딩, house 주택가, wedge 행당역 쪽 상가, church 성광교회, herb 무학한의원
_all = unary_union([Polygon(D_((-40, 408), (90, 335)) + [J['CN']] + D_((300, 236), (402, 197)) + [J['AL'], J['N17'], J['XX']] + [tuple(p) for r in GSJ[:2] for p in r.line.coords] + [J['S59']] + [tuple(p) for r in (R8E, R8, RD['행당로8길 3'], RD['행당로8길 2'], RD['행당로8길 1']) for p in list(r.line.coords)[::-1]]).buffer(0),
    G_((26, 442), (219, 440), (215, 500), (214, 575), (185, 572), (178, 566), (132, 596), (100, 590), (24, 520)), G_((219, 440), (300, 440), (296, 505), (268, 572), (222, 562), (214, 520))])
_cut = unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP] + [HJ.buffer(1)])
BLOCKS = [Polygon(g.exterior).simplify(.1) for g in geoms(_all.difference(_cut).buffer(-.6).buffer(.6), 40)]
_pt = dict(sch=(900, 400), ne=(1400, 60), house=(400, 330), wedge=(150, 370), church=(110, 520), herb=(255, 520)); BLK = {}
for k, p in _pt.items(): BLK[k] = min(BLOCKS, key=lambda g: g.distance(Point(D(*p))))
BLK['lane'] = unary_union([g for g in BLOCKS if not any(g.equals(q) for q in BLK.values()) and g.distance(BLK['house']) < 14 and g.area > 60])      # 골목으로 잘린 주택가 나머지
BLK = {k: v for k, v in BLK.items() if not v.is_empty}; SITE = unary_union(list(BLK.values()))
