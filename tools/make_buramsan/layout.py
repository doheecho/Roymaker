# 불암산 힐링타운 땅(장충단공원 make_jangchung와 같은 방식). 높이는 게임 raw(우리집 = 0), 둘레 도로는 건드리지 않는다
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter1d
from px import *
import roads as RO
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); SITEK = 'bs'
S = 1.56; OX, OZ = (7760., -17400.)
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
outer = nat
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
G_ = lambda *q: Polygon(D_(*q)).buffer(0)
KEEP = [(l, h) for l, h in RO.keep()]; KEEPB = unary_union([l.buffer(h + .05, cap_style=2) for l, h in KEEP])
ROADS, BIG, TOWN = [], [], []
def curve(q, n=5):                                      # px 점들을 매끈하게(캐트멀-롬)
    P = np.array(D_(*q)); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return LineString(np.vstack([o, P[-2]]))
exec(open(os.path.join(HERE, 'site.py'), encoding='utf8').read())
_b = [Polygon(g.exterior).simplify(.1) for g in geoms(unary_union(AREA).difference(unary_union([KEEPB] + HOLE)).buffer(-1).buffer(1), MINA)]
SITE = unary_union(_b); BLOCKS = _b; shapely.prepare(SITE); _ed = unary_union([g.exterior for g in _b]); shapely.prepare(_ed); [shapely.prepare(w['l']) for w in WATERS]; shapely.prepare(POND)
def hill(x, z):                                         # 자연 지형 + 봉우리(부지 가장자리에서는 원래 높이 + 보도 두께)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); e = shapely.distance(_ed, P); h = nat(x, z) + .45
    for (cx, cz), a_, rx, rz, a in BUMP: u, v = x - cx, z - cz; h = h + a_ * np.exp(-((u / rx) ** 2 + (v / rz) ** 2)) * sm(e / EDGE)
    return h
PD = []
for n, g, dh, m, w in PADS:
    g = g.intersection(SITE); g = max(geoms(g, 0), key=lambda q: q.area); c = g.representative_point() if not g.contains(g.centroid) else g.centroid; b = np.array(g.exterior.coords)
    h = float(np.mean(hill(b[:, 0], b[:, 1]))) + dh if n not in PADH else float(nat(*D(*K((62, 390))[0]))[0]) + .45 if PADH[n] == 'edge' else PADH[n]; PD.append(dict(n=n, g=g, h=h, m=m, w=w))
PT = []
for n, q, w, m in PATHS:
    l = curve(q); s = np.linspace(0, l.length, max(3, round(l.length / 7)) + 1); p = np.array([l.interpolate(v).coords[0] for v in s]); h = hill(p[:, 0], p[:, 1])
    for o in PT:                                        # 먼저 놓은 길과 만나는 자리는 그 높이에서 시작
        k = shapely.distance(o['l'], shapely.points(p)); t = 1 - sm(k / 14); h = h + (o['f'](shapely.line_locate_point(o['l'], shapely.points(p))) - h) * t
    for d in PD: k = shapely.distance(d['g'], shapely.points(p)); t = 1 - sm(k / 16); h = h + (d['h'] - h) * t
    h1 = gaussian_filter1d(h, 1.8, mode='nearest'); h1[0], h1[-1] = h[0], h[-1]; PT.append(dict(n=n, l=l, w=w, m=m, f=PchipInterpolator(s, h1), L=l.length, s=s, h=h1))
def pathh(p, x, z): return p['f'](np.clip(shapely.line_locate_point(p['l'], shapely.points(x, z)), 0, p['L']))
def TF(x, z, water=True):                               # 완성된 땅: 산 + 평평한 자리 + 산책로 폭은 길 높이
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); h = hill(x, z); num = den = 0; W = np.zeros(x.shape); e = shapely.distance(_ed, P)
    for g, f, w in [(d['g'], d['h'], d['w']) for d in PD] + [(p, None, 9) for p in PT]:
        k = shapely.distance(g['l'], P) - g['w'] / 2 if f is None else shapely.distance(g, P); k = np.maximum(0, k); t = sm(1 - k / w); v = pathh(g, x, z) if f is None else f; q = t / (k + .15) ** 2 * (1 if f is None else 4); num = num + q * v; den = den + q; W = np.maximum(W, t)
    o = np.where(den > 0, num / np.maximum(den, 1e-9), h); r = h + (o - h) * W; rim = nat(x, z) + .45; r = rim + (r - rim) * sm(e / 5)
    if water:                                           # 개울·연못 바닥을 판다. 길이 지나가는 자리는 그대로(다리)
        q = np.ones(x.shape)
        for p in PT: q = q * sm((shapely.distance(p['l'], P) - p['w'] / 2) / 2.5)
        for w in WATERS: r = r - w['d'] * (1 - sm((shapely.distance(w['l'], P) - w['w'] * .55) / 2.6)) * sm((e - 2) / 5) * q
        r = r - 1.5 * sm(-np.where(shapely.contains_xy(POND, x, z), -shapely.distance(POND.exterior, P), 0) / 3.5) * q
    return r
if __name__ == '__main__':
    print('부지', [round(g.area) for g in _b], SITE.bounds); [print(d['n'], round(d['h'], 1), '원래', np.round(np.percentile(nat(*np.array(d['g'].exterior.coords).T), [0, 100]), 1)) for d in PD]
    for p in PT: d = np.arange(0, p['L'], 4); g = np.abs(np.diff(p['f'](d)) / 4); print(p['n'], round(p['L']), '높이', round(float(p['h'][0]), 1), '→', round(float(p['h'][-1]), 1), '최대', round(float(p['h'].max()), 1), '기울기', round(float(g.max()), 2) if len(g) else 0)
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; im = plt.imread('/mnt/user-data/uploads/77cc4eda-image.png'); b = SITE.bounds; gx, gz = np.meshgrid(np.arange(b[0] - 20, b[2] + 20, 4), np.arange(b[1] - 20, b[3] + 20, 4)); k = shapely.contains_xy(SITE, gx, gz); H = nat(gx.ravel(), gz.ravel()).reshape(gx.shape); H[k] = TF(gx[k], gz[k])
    f, a = plt.subplots(figsize=(20, 16)); a.imshow(im, extent=(D(0, 0)[0], D(2560, 0)[0], D(0, 1600)[1], D(0, 0)[1])); c = a.contour(gx, gz, H, levels=np.arange(-40, 90, 2), cmap='autumn', linewidths=.6); a.clabel(c, fontsize=7); [a.plot(*g.exterior.xy, 'w-', lw=2) for g in _b]; [a.plot(*p['l'].xy, '-', color='#ff40ff', lw=1.3) for p in PT]; [a.plot(*q.exterior.xy, 'r-', lw=1) for d in PD for q in geoms(d['g'], 0)]; [a.plot(*q['g'].exterior.xy, 'c-', lw=1.5) for q in BLD]; [a.plot(*w['l'].xy, 'b-', lw=2) for w in WATERS]; a.plot(*FIELD.exterior.xy, 'y-', lw=1); [a.plot(*l.xy, 'g--', lw=2) for l, _ in KEEP]; a.set_xlim(b[0] - 20, b[2] + 20); a.set_ylim(b[3] + 20, b[1] - 20); a.set_aspect('equal'); plt.tight_layout(); plt.savefig(sys.argv[1] if len(sys.argv) > 1 else 'lay.png', dpi=75)
