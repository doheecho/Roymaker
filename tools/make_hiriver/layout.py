# 래미안금호하이리버 1단지 + 금동어린이공원 배치 — 좌표·높이는 게임 raw(우리집 = 0). px = 드라이브의 네이버 지도 캡처(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.585; SB = 1.4; OX, OZ = 60.0, 560.0                # SB: 동 GLB 배율(지도 윤곽에 맞춘 값)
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
# ── 새 도로: 무수막길(단지 남쪽)과 공원 남쪽 골목 ──
J = dict(W=(-144.1, 609.5), E=(251.5, 861.0))
ROADN = [('무수막길', ['W', (330, 1161), (430, 1189), (545, 1231), (640, 1296), (735, 1356), (828, 1405), (960, 1463), (1040, 1511), (1102, 1568), (1137, 1640), (1143, 1720), (1138, 1795), (1160, 1862), (1200, 1906)], 9.5, 2.6, 'lanes: 2'),
 ('공원 남쪽 골목', [(1200, 1906), (1262, 1884), (1330, 1874), 'E'], 6, 1.2, 'lanes: 1')]
class Road:
    def __init__(s, name, nodes, w, sw, opt):
        s.name, s.w, s.sw, s.opt = name, w, sw, opt; N = [np.array(J[n] if isinstance(n, str) else D(*n), float) for n in nodes]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        k = max(3, round(s.L / 24)); d = np.linspace(0, s.L, k); q = [s.line.interpolate(v) for v in d]; s.f = PchipInterpolator(d, nats([p.x for p in q], [p.y for p in q]))
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
ROADS = [Road(*r) for r in ROADN]; RD = {r.name: r for r in ROADS}
OLD = json.load(open(os.path.join(HERE, 'old_roads.json')))      # 그대로 두는 이웃 도로
KEEP = [(LineString(bez(r['a'], r['b'], r.get('curve'), 24)), r['width'] / 2 + r.get('sidewalk', 0)) for r in OLD]
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
FALL = 14
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중). 새 도로 폭은 길 높이, 멀어지면 원래 지형
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL) * sm(dk / 10); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 단지 둘레 = 네 길로 둘러싸인 땅(보도 안쪽까지) ──
_rb = unary_union([l.buffer(h) for l, h in KEEP] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS])
SITE = next(g for g in geoms(box(-340, 200, 420, 960).difference(_rb), 5000) if g.contains(Point(D(870, 900)))).buffer(-1).buffer(1); SITE = Polygon(SITE.exterior).simplify(.12)
# ── 동 자리: 지도 윤곽에 맞춘 (x, z, 회전도) ──
FT = json.load(open(os.path.join(HERE, 'foot.json'))); PL = json.load(open(os.path.join(HERE, 'place.json')))
def foot(k):
    x, z, t = PL[k]; c, s = cos(radians(t)), sin(radians(t)); return Polygon([(x + SB * (c * a + s * b), z + SB * (-s * a + c * b)) for a, b in FT[k][0]]).buffer(0)
DONG = sorted(PL); ALLF = unary_union([foot(k) for k in DONG])
# 단 높이: 북쪽 마당(정문·101·102, 상가 지붕) / 가운데(103~108) / 남동(109·110, 커뮤니티 지붕) / 금동어린이공원
TN, TM, TB, TP = -11.0, 2.5, -3.5, -13.0
GATE = {'정문': (655, 531, -113.2), '후문': (840, 1343, -20.8)}      # px 가운데, 회전
