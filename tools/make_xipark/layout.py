# 신금호파크자이 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 드라이브의 네이버 지도 캡처(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.585; SB = 1.45; OX, OZ = -740.0, -140.0            # SB: 동 GLB 배율(지도 윤곽에 맞춘 값)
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
# ── 둘레 도로 ── 매봉18길은 지도보다 서쪽으로 12쯤 어긋나 있어서 새로 그린다. 높이는 원래 지형을 따른다
HS = {'매봉18길': [(0, None), (45, 19.6), (95, 21.2), (150, 23.4), (205, 25.6), (250, 28), (285, 30.2), (330, 31.8)], '금호중앙교회 앞길': [(0, None), (18, 14.4), (40, 18.4), (64, 23.2), (88, 27.2), (112, 30.6), (140, 34.6)]}      # 거리뷰대로 높인 길: (시작부터 잰 거리, 높이). 그 뒤는 원래 지형
J = dict(G=(-606.2, -382.3), C=(-701, 135.7), M1=D(222, 1905), M2=D(500, 2085))
ROADN = [  # 이름, 마디(px 또는 J), 폭, 보도, 옵션
 ('매봉18길', ['G', (1200, 440), (1120, 440), (1050, 458), (960, 479), (880, 466), (800, 442), (735, 443), (680, 462), (620, 492), (570, 530), (538, 585), (522, 650), (492, 715), (440, 775), (395, 830), (364, 910), (345, 1000), (326, 1100), (314, 1200), (312, 1290), (286, 1360), (240, 1430), (212, 1500), (206, 1580), (214, 1670), (224, 1760), (228, 1840), 'M1'], 11, 2.6, "lanes: 2, kind: 'school'"),
 ('매봉18길 남쪽', ['M1', (205, 1960), (188, 2030), (170, 2110)], 11, 2.6, "lanes: 2, kind: 'school'"),
 ('금호산15가길', [(334, 1130), (352, 1185), (385, 1270), (420, 1335), (424, 1380), (400, 1420), (372, 1478), (356, 1541), (358, 1610), (376, 1692), (390, 1770), (396, 1870), (412, 1950), (455, 2030), 'M2'], 5, 0, 'lanes: 1, kind: \'alley\''),
 ('금호산15가길 갈래', ['M1', (280, 1916), (340, 1908), (398, 1892)], 4.5, 0, 'lanes: 1, kind: \'alley\''),
 ('금호중앙교회 앞길', ['C', (940, 1957), (900, 1960), (850, 1964), (812, 1971), (760, 1990), (679, 2020), (610, 2047), (560, 2067), 'M2'], 6.4, 1.2, "lanes: 1")]
class Road:
    def __init__(s, name, nodes, w, sw, opt):
        s.name, s.w, s.sw, s.opt = name, w, sw, opt; N = [np.array(J[n] if isinstance(n, str) else D(*n), float) for n in nodes]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        k = max(3, round(s.L / 24)); d = np.linspace(0, s.L, k); H = HS.get(name, []); d = np.array([v for v, _ in H] + [v for v in d if not H or v > H[-1][0] + 22]); q = [s.line.interpolate(v) for v in d]; y = nats([p.x for p in q], [p.y for p in q]); y[:len(H)] = [y[i] if h is None else h for i, (_, h) in enumerate(H)]; s.f = PchipInterpolator(d, y)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
ROADS = [Road(*r) for r in ROADN]; RD = {r.name: r for r in ROADS}
OLD = json.load(open(os.path.join(HERE, 'old_roads.json')))      # 그대로 두는 이웃 도로
KEEP = [(LineString(bez(r['a'], r['b'], r.get('curve'), 24)), r['width'] / 2 + r.get('sidewalk', 0)) for r in OLD]
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# 금호중앙교회 터: 앞(동쪽)은 금호로13길 높이, 뒤로 갈수록 옆길을 따라 오른다. GLB는 앞이 0, 뒤 현관이 9m 위
CS = 1.585; CK = 1.25; CR = 9.6; CY = 13.0            # CK: 실제 길이에 맞춰 가로로 늘린 비율(GLB에 넣음), CR: 옆길과 나란한 각도(도)
_cu = np.array((cos(radians(CR)), -sin(radians(CR)))); _cv = np.array((sin(radians(CR)), cos(radians(CR)))); _cm = np.array(D(793, 1884)) + _cu * 3.7 * CK * CS; CX, CZ = float(_cm[0]), float(_cm[1])
CW = lambda a, b: tuple(_cm + _cu * a * CK * CS + _cv * b * CS)      # 교회 GLB 좌표(원래 m) → raw
LOT = Polygon([CW(-26, -11.6), CW(24.6, -11.6), CW(24.6, 11.8), CW(-26, 11.8)])
lot_h = lambda x, z: CY + 13.9 * np.clip((9 - ((np.asarray(x, float) - CX) * _cu[0] + (np.asarray(z, float) - CZ) * _cu[1]) / (CK * CS)) / 32, 0, 1)
FALL = 16
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중). 새 도로 폭은 길 높이, 멀어지면 원래 지형
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    fl = FALL + 16 * sm((-300 - z) / 40); w = sm(1 - (d0 - 1.5) / fl) * sm(dk / 12)
    H, wl = n + (num / den - n) * w, sm(1 - (shapely.distance(LOT, P) - .5) / 9) * np.where(d0 > .3, 1, 0) * sm(dk / 2.5); wl = np.where(shapely.distance(LOT, P) < .01, wl, wl * sm(d0 / 5))
    return H + (lot_h(x, z) - H) * wl, 1 - (1 - w) * (1 - wl)
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 단지 둘레 ──
_o = [(458, 1843), (458, 805), (490, 770), (520, 715), (545, 655), (565, 590), (605, 540), (690, 500), (790, 484), (870, 505), (960, 520), (1060, 500), (1130, 484), (1218, 484), (1246, 540), (1262, 600), (1275, 700), (1290, 800), (1296, 870), (1296, 1185), (1270, 1235), (1210, 1262), (1160, 1310), (1115, 1370), (1080, 1450), (1080, 1560), (1040, 1660), (995, 1740), (985, 1799), (698, 1828), (660, 1838)]
_rb = unary_union([l.buffer(h) for l, h in KEEP] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS]); SITE = max(geoms(Polygon(D_(*_o)).buffer(6).difference(_rb).intersection(Polygon(D_(*_o)).union(Polygon(D_((1000, 760), (1340, 760), (1340, 1260), (1200, 1320), (1120, 1420), (1110, 1600), (1000, 1790), (960, 1790)))) ).buffer(-1).buffer(1)), key=lambda g: g.area); SITE = Polygon(SITE.exterior).simplify(.12)
# ── 동 자리: 지도 윤곽의 한가운데(px) ──
CT = {'106': (655, 721), '107': (849, 670), '109': (1127, 662), '110': (583, 966), '105': (838, 987), '108': (1125, 983), '102': (588, 1310), '104': (840, 1307), '101': (584, 1595), '103': (828, 1575)}
def tris(k): return np.fromfile(f'/home/claude/w/px/m/{k}.f32', np.float32).reshape(-1, 3, 3)
_fp = os.path.join(HERE, 'foot.json')
if not os.path.exists(_fp):
    o = {}
    for k in CT:
        A = tris(k); T = A[(A[:, :, 1].max(1) < 14)][:, :, [0, 2]]; g = unary_union([t for t in (Polygon(t).buffer(.02) for t in T) if t.area > .05]).buffer(.3).buffer(-.3); g = max(geoms(g), key=lambda q: q.area); B = A[A[:, :, 1].min(1) > 18]
        o[k] = dict(p=[[round(a, 2), round(b, 2)] for a, b in Polygon(g.exterior).simplify(.15).exterior.coords], b=[float(v) for v in (B[:, :, 0].min(), B[:, :, 0].max(), B[:, :, 2].min(), B[:, :, 2].max())])
    json.dump(o, open(_fp, 'w'))
FT = json.load(open(_fp)); PL = {}
for k, c in CT.items(): c = D(*c); b = FT[k]['b']; PL[k] = (round(c[0] - SB * (b[0] + b[1]) / 2, 1), round(c[1] - SB * (b[2] + b[3]) / 2, 1))
def foot(k): return Polygon([(PL[k][0] + SB * a, PL[k][1] + SB * b) for a, b in FT[k]['p']]).buffer(0)
ALLF = unary_union([foot(k) for k in CT])
T1, T2, T3, T4 = 26.0, 22.5, 18.2, 18.6                 # 단 높이: 서쪽(101·102·110·106) · 가운데(103·104·105·107) · 108과 상가 지붕 · 109
