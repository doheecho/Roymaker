# 무학봉(mh)·대현산(dh) 공원 배치. 높이는 게임 raw(우리집 = 0), 점은 px.py. 둘레 길은 건드리지 않고 부지만 정한다
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter1d
from px import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = dict(mh=(210., -1380.), dh=(690., 110.), gh=(-1180., 380.))[SITEK]
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, f'natural_{SITEK}.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
outer = nat
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
G_ = lambda *q: Polygon(D_(*q)).buffer(0)
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
KEEP = [(LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)]), h) for a, b, c, h in json.load(open(os.path.join(HERE, f'roads_{SITEK}.json')))]; KEEPB = unary_union([l.buffer(h + .05) for l, h in KEEP])
ROADS, BIG, TOWN = [], [], []; PORTALS, AXIS = [], None      # 굴 입구(산 가장자리가 벽처럼 선다)·굴 가운데 선
def curve(q, n=5):                                      # px 점들을 매끈하게(캐트멀-롬)
    P = np.array(D_(*q)); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return LineString(np.vstack([o, P[-2]]))
exec(open(os.path.join(HERE, f'site_{SITEK}.py'), encoding='utf8').read())      # AREA 부지, BUMP 봉우리, PATHS 산책로, PADS 평평한 자리, BLD 건물
for p in PORTALS: _t = np.subtract(p['b'], p['a']); _n = np.array((-_t[1], _t[0])) / np.hypot(*_t); _m = np.add(p['a'], p['b']) / 2; p['k'] = tuple(_n if np.dot(_n, np.subtract(AXIS[1], _m)) > 0 else -_n); p['m'] = tuple(_m); p['w'] = float(np.hypot(*_t))
TUNZ = unary_union([Polygon([p['a'], p['b'], *[tuple(np.array(q) + np.array(k) * 60) for q, k in ((p['b'], 1 * np.array(p['k'])), (p['a'], 1 * np.array(p['k'])))]]) for p in PORTALS]) if PORTALS else Polygon(); KEEPB = KEEPB.difference(TUNZ)
_b = [Polygon(g.exterior).simplify(.1) for g in geoms(unary_union(AREA).difference(unary_union([KEEPB] + HOLE)).buffer(-1).buffer(1), MINA)]
SITE = unary_union(_b); BLOCKS = _b; shapely.prepare(SITE); _ed = unary_union([g.exterior for g in _b]); shapely.prepare(_ed)
PLINE = unary_union([LineString([p['a'], p['b']]) for p in PORTALS]) if PORTALS else None; _ed2 = _ed.difference(PLINE.buffer(3)) if PORTALS else _ed; shapely.prepare(_ed2); AXL = LineString(AXIS) if AXIS else None      # _ed2 = 굴 입구를 뺀 부지 둘레
def hill(x, z):                                         # 자연 지형 + 봉우리(부지 가장자리에서는 원래 높이 + 보도 두께)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); e = shapely.distance(_ed, P); h = nat(x, z) + .45
    for (cx, cz), A, rx, rz, a in BUMP: u, v = x - cx, z - cz; p, q = u * cos(a) + v * sin(a), -u * sin(a) + v * cos(a); h = h + A * np.exp(-((p / rx) ** 2 + (q / rz) ** 2)) * sm(e / EDGE)
    if PORTALS:                                         # 굴 위: 길이 산 밖으로 비치지 않게 덮고, 입구에서는 벽 높이만큼 선다
        e2 = shapely.distance(_ed2, P); h = h + 6.5 * sm((58 - shapely.distance(AXL, P)) / 20) * sm(e2 / 12)
        for p in PORTALS: d = (x - p['m'][0]) * p['k'][0] + (z - p['m'][1]) * p['k'][1]; t = np.array((-p['k'][1], p['k'][0])); u = np.abs((x - p['m'][0]) * t[0] + (z - p['m'][1]) * t[1]); w = sm((p['w'] / 2 + 34 - u) / 26) * sm((150 - d) / 70) * sm(e2 / 15) * (d > -3); h = h + np.maximum(0, p['top'] + p['sl'] * np.maximum(0, d) - h) * w
    return h
PD = [dict(n=n, g=(Point(D(*c)).buffer(r) if not isinstance(c, Polygon) else c).intersection(SITE), h=float(hill(*(D(*c) if not isinstance(c, Polygon) else (c.centroid.x, c.centroid.y)))[0]) + dh, m=m, w=w) for n, c, r, dh, m, w in PADS]
PT = []
for n, q, w, m in PATHS:
    l = curve(q); s = np.linspace(0, l.length, max(3, round(l.length / 7)) + 1); p = np.array([l.interpolate(v).coords[0] for v in s]); h = hill(p[:, 0], p[:, 1])
    for d in PD: k = shapely.distance(d['g'], shapely.points(p)); t = 1 - sm(k / 16); h = h + (d['h'] - h) * t
    h1 = gaussian_filter1d(h, 1.6, mode='nearest'); e = shapely.distance(SITE, shapely.points(p)) > 0; h1[0], h1[-1] = h[0], h[-1]; PT.append(dict(n=n, l=l, w=w, m=m, f=PchipInterpolator(s, h1), L=l.length, s=s, h=h1))
def pathh(p, x, z): return p['f'](np.clip(shapely.line_locate_point(p['l'], shapely.points(x, z)), 0, p['L']))
def TF(x, z):                                           # 완성된 땅: 산 + 평평한 자리 + 산책로 폭은 길 높이
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); h = hill(x, z); num = den = 0; W = np.zeros(x.shape); e = shapely.distance(_ed, P)
    for g, f, w in [(d['g'], d['h'], d['w']) for d in PD] + [(p, None, 9) for p in PT]:
        k = shapely.distance(g['l'], P) - g['w'] / 2 if f is None else shapely.distance(g, P); k = np.maximum(0, k); t = sm(1 - k / w); v = pathh(g, x, z) if f is None else f; q = t / (k + .15) ** 2 * (1 if f is None else 4); num = num + q * v; den = den + q; W = np.maximum(W, t)
    o = np.where(den > 0, num / np.maximum(den, 1e-9), h); r = h + (o - h) * W; rim = nat(x, z) + .45; return rim + (r - rim) * sm((shapely.distance(_ed2, P) if PORTALS else e) / 5)
if __name__ == '__main__':
    print('부지', [round(g.area) for g in _b]); [print(d['n'], round(d['h'], 1)) for d in PD]
    for p in PT: d = np.arange(0, p['L'], 4); g = np.abs(np.diff(p['f'](d)) / 4); print(p['n'], round(p['L']), '높이', round(float(p['h'][0]), 1), '→', round(float(p['h'][-1]), 1), '최대', round(float(p['h'].max()), 1), '기울기', round(float(g.max()), 2) if len(g) else 0)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    b = SITE.bounds; gx, gz = np.meshgrid(np.arange(b[0] - 20, b[2] + 20, 3), np.arange(b[1] - 20, b[3] + 20, 3)); k = shapely.contains_xy(SITE, gx, gz); H = nat(gx.ravel(), gz.ravel()).reshape(gx.shape); H[k] = TF(gx[k], gz[k]); f, a = plt.subplots(figsize=(15, 12)); c = a.contour(gx, gz, H, levels=np.arange(-40, 90, 2), cmap='jet', linewidths=.7); a.clabel(c, fontsize=7); [a.plot(*g.exterior.xy, 'k-', lw=2) for g in _b]; [a.plot(*p['l'].xy, 'm-', lw=1.5) for p in PT]; [a.plot(*q.exterior.xy, 'r-') for d in PD for q in geoms(d['g'], 0)]; [a.plot(*q['g'].exterior.xy, 'b-', lw=2) for q in BLD]; [a.plot(*l.xy, 'g--', lw=.6) for l, _ in KEEP]; a.set_xlim(b[0] - 20, b[2] + 20); a.set_ylim(b[3] + 20, b[1] - 20); a.set_aspect('equal'); plt.tight_layout(); plt.savefig(f'/home/claude/mh/lay_{SITEK}.png', dpi=75)
