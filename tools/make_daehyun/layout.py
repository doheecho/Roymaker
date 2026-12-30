# 대현산배수지공원 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). D(x, y) = 카카오 좌표(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import D, D_, U, M
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -340.0, -450.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['s']).reshape(_n['nz'], _n['nx'])      # 손대기 전 게임 땅 높이(이웃 단지 바닥 포함)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G_ = lambda *q: Polygon(D_(*q)); L_ = lambda *q: LineString(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
# ── 부지: zone.json에서 이웃 단지와 게임 도로를 뺀다(zone.json은 신당현대 layout.py도 읽어 그만큼 비워 둔다) ──
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
_k = _load('kukdong_ground_data.js'); KUK = Polygon([(_k['fit'][0] + _k['fit'][2] * t, _k['fit'][1] + _k['fit'][2] * u) for t, u in _k['edge']]).buffer(0); GBK = Polygon(_load('geumbuk_ground_data.js')['edge']).buffer(0)
_segs = [(tuple(map(float, m[:2])), tuple(map(float, m[2:4])), float(m[4]), tuple(map(float, m[5:7])) if m[5] else None, float(m[8]) if m[8] else 0.) for m in re.findall(r'\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)(?:, curve: \[([-\d.]+), ([-\d.]+)\])?(, sidewalk: ([\d.]+))?', open(ROOT + 'map_data.js', encoding='utf8').read())]
_zb = box(-640, -900, -150, 0); RDL = [(LineString(bez(a, b, c, 24)), w / 2 + sw) for a, b, w, c, _, sw in [(s[0], s[1], s[2], s[3], 0, s[4]) for s in _segs] if LineString([a, b]).intersects(_zb)]
# 신당현대 쪽 비탈과 만나는 가장자리는 그쪽 바닥 높이를 그대로 쓴다
import gzip, base64
_sg = _load('sdhd_ground_data.js'); _ht, _hs, _hq, _hc, _hr = _sg['i']; _HJ = np.cumsum(np.frombuffer(gzip.decompress(base64.b64decode(_sg['J'])), '<i2').reshape(_hr, _hc).astype(np.int64), 1) / 100; SDH = unary_union([Polygon([(_sg['fit'][0] + _sg['fit'][2] * t, _sg['fit'][1] + _sg['fit'][2] * u) for t, u in r]).buffer(0) for r in [_sg['edge']] + _sg['rings']])
def outer(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = nat(x, z); P = shapely.points(x, z); d = shapely.distance(SDH, P); k = d < 2.2
    if k.any(): q = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(SDH.buffer(-.8), P[k]), 0)); f = _sg['fit']; o[k] = map_coordinates(_HJ, [((q[:, 1] - f[1]) / f[2] - _hs) / _hq, ((q[:, 0] - f[0]) / f[2] - _ht) / _hq], order=1, mode='nearest')
    return o
def outer_sd(x, z): q = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(SDH.buffer(-3), shapely.points(x, z)), 0)); f = _sg['fit']; return map_coordinates(_HJ, [((q[:, 1] - f[1]) / f[2] - _hs) / _hq, ((q[:, 0] - f[0]) / f[2] - _ht) / _hq], order=1, mode='nearest')
ZONE = Polygon(json.load(open(os.path.join(HERE, 'zone.json')))).buffer(0)
SITE = max(geoms(ZONE.difference(unary_union([KUK.buffer(.05), GBK.buffer(.05)] + [l.buffer(h + .05) for l, h in RDL]))), key=lambda g: g.area); SITE = max(geoms(Polygon(SITE.exterior).simplify(.1).buffer(-.8).buffer(.8)), key=lambda g: g.area)
# ── 높이 ── 윗공원(잔디운동장·광장) / 중부수도사업소 마당 / 남쪽 공원. 북문길 끝은 17.2
PK, YD, SP = 20.0, 19.2, 17.6
# ── 모노레일: 레일 가운데 줄과 차 바닥 높이(raw). 시점 승강장 → 신당현대아파트 → 대현산배수지공원 ──
MLP = [(-514.5, -846.2), (-506.5, -841.2), (-497.9, -833.8), (-483.3, -816.8), (-466.3, -799.5), (-442.6, -776.5), (-418.9, -750.1), (-397.6, -727.2)]
def _curve(P, n=8):
    p = [np.array(q) for q in P]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): m0, m1 = (a + b) / 2, (b + c) / 2; o += list(bez(m0, m1, b, n)) if a is not p[0] else list(bez(a, m1, b, n))[1:]
    return LineString([tuple(q) for q in o + [p[-1]]])
ML = _curve(MLP); MS = [6.0, ML.project(Point(-479.5, -812.9)), ML.length - 7.0]      # 역 자리(시작점에서 raw)
MF = [-20.4, -6.6, PK + .05]; _h = PchipInterpolator([0, 10, 18, MS[1] - 8, MS[1] + 7, MS[1] + 18, MS[2] - 14, MS[2] - 3, ML.length], [MF[0], MF[0], -18.2, -7.6, MF[1], -5.0, 17.2, MF[2], MF[2]])
fRF = lambda s: _h(np.clip(s, 0, ML.length)); RAILD = 1.75       # 레일 윗면 = 차 바닥 - 1.75
ORG = dict(북=(-320., -540.), 남=(-420., -190.), mono=(-460., -785.))      # GLB마다 기준점(게임이 이 자리에서 가까운 것부터 불러온다)
PL = {}; foot = lambda k: Polygon()
if __name__ == '__main__':
    print('부지', round(SITE.area), [round(v) for v in SITE.bounds], 'ML', round(ML.length, 1), [round(s, 1) for s in MS], [tuple(round(v, 1) for v in ML.interpolate(s).coords[0]) for s in MS]); s = np.linspace(0, ML.length, 60); print('레일 최대 경사', round(float(np.max(np.gradient(fRF(s), s))), 2))
