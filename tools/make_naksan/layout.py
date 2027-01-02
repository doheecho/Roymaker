# 낙산구간 땅 높이(raw, 우리집 = 0)와 성곽 줄. 자리는 site.py, 둘레 길·집 쪽 땅은 건드리지 않는다
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter1d, gaussian_filter
from px import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -2300., -4350.
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
A1 = lambda v: np.atleast_1d(np.asarray(v, float))
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = gaussian_filter(np.array(_nt['o']).reshape(_nt['nz'], _nt['nx']), .8)      # 만들기 전 게임 지형(6 raw 격자)
def nat(x, z): return map_coordinates(_G, [(A1(z) - _nt['z0']) / _nt['c'], (A1(x) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
KEEP = [(LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 24)]), h) for a, b, c, h in json.load(open(os.path.join(HERE, 'roads.json')))]
KEEPB = unary_union([l.buffer(h + .05) for l, h in KEEP]); KEEPB = KEEPB.union(KEEPB.buffer(9).buffer(-9)); ROADS, BIG, TOWN = [], [], []      # 흥인지문 교차로 모퉁이 보도도 비워 둔다
def curve(q, n=5):                                      # 점들을 매끈하게(캐트멀-롬)
    P = np.array(q, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return LineString(np.vstack([o, P[-2]]))
exec(open(os.path.join(HERE, 'site.py'), encoding='utf8').read())
# ── 성곽 ── 에디터에 놓는 토막 = 마디를 그대로 잇는 곧은 선. 암문 자리에는 곧은 GW 토막을 끼운다
def gated(P):
    L = LineString(P); o = [(L.project(Point(p)), tuple(p), 0) for p in P]
    for n, g in GATES:
        s = L.project(Point(g))
        if L.distance(Point(g)) > 6: continue
        i = max(k for k, v in enumerate(o) if v[0] <= s and v[2] == 0 or v[0] <= s); a, b = [L.interpolate(s + k * GW / 2).coords[0] for k in (-1, 1)]; o = [v for v in o if not s - GW / 2 - 5 < v[0] < s + GW / 2 + 5] + [(s - GW / 2, a, 1), (s + GW / 2, b, 2)]; o.sort(key=lambda v: v[0])
    return [(r1_(p[1]), r1_(q[1]), p[2] == 1) for p, q in zip(o, o[1:])]
SEGS = gated(WN) + gated(WS_); WALLS = [LineString([a for a, _, _ in g] + [g[-1][1]]) for g in (gated(WN), gated(WS_))]
WL = LineString(list(WALLS[0].coords) + list(WALLS[1].coords)); GP = [((np.array(a) + b) / 2) for a, b, g in SEGS if g]; GS = [WL.project(Point(p)) for p in GP]; GAP = [WL.project(Point(WALLS[0].coords[-1])), WL.project(Point(WALLS[1].coords[0]))]
INP = Polygon([(-4000, -6400), (-2800, -6400)] + list(WL.coords) + [(-2014, -2500), (-4000, -2500)]); shapely.prepare(INP)      # 성 안쪽(서쪽)
_b = [Polygon(g.exterior, g.interiors).simplify(.1) for g in geoms(unary_union(AREA + [curve(q).buffer(w / 2 + 3.5) for _, q, w, _, _ in PATHS]).union(WL.buffer(7)).difference(unary_union([KEEPB] + HOLE)).buffer(-1).buffer(1), MINA)]
SITE = unary_union(_b); BLOCKS = _b; shapely.prepare(SITE); _ed = unary_union([SITE.boundary]); shapely.prepare(_ed); shapely.prepare(KEEPB)
def lift(x, z): return .3 + .15 * (1 - sm((shapely.distance(KEEPB, shapely.points(x, z)) - 4) / 10))      # 큰길 쪽은 보도 윗면과 같게, 집·골목 쪽은 땅에 붙인다
outer = lambda x, z: nat(x, z) + lift(A1(x), A1(z)) - .45
rim_ = lambda x, z: nat(x, z) + lift(A1(x), A1(z))
# 성곽 안팎 단차: 바깥 녹지가 넓은 곳만 낮추고, 암문·낙산길·양 끝에서는 없앤다
_ss = np.arange(0, WL.length + 6, 6.); _p = np.array([WL.interpolate(s).coords[0] for s in _ss]); _u = np.gradient(_p, axis=0); _u /= np.hypot(*_u.T)[:, None]; _n = np.c_[-_u[:, 1], _u[:, 0]]      # 안쪽 방향
def _room(sg): r = np.zeros(len(_ss)); ok = np.ones(len(_ss), bool); [(ok.__iand__(shapely.contains_xy(SITE, *(_p + _n * sg * d).T)), r.__setitem__(ok, d)) for d in range(2, 44, 2)]; return r
_gf = np.min([sm((np.abs(_ss - g) - 7) / 18) for g in GS] + [sm((np.maximum(GAP[0] - _ss, _ss - GAP[1]) - 4) / 20), sm((_ss - 8) / 24), sm((WL.length - 8 - _ss) / 24)], axis=0)
DROP, RISE = 4.6, 1.5
_D = gaussian_filter1d(DROP * sm((_room(-1) - 9) / 12), 2) * _gf; _R = gaussian_filter1d(RISE * sm((_room(1) - 6) / 10), 2) * _gf
def side(x, z): return shapely.contains_xy(INP, x, z)
def hill(x, z, sd=None):                                # 자연 지형 + 성곽 안팎 단차
    x, z = A1(x), A1(z); P = shapely.points(x, z); h = rim_(x, z); d = shapely.distance(WL, P); k = d < 26
    if k.any():
        i = side(x[k], z[k]) if sd is None else np.full(int(k.sum()), sd); s = shapely.line_locate_point(WL, P[k]); h[k] += np.where(i, np.interp(s, _ss, _R) * (1 - sm((d[k] - 6) / 18)), -np.interp(s, _ss, _D) * (1 - sm((d[k] - 6) / 18)))
    return h
FOLLOW = {'붉은 마당', '길가 마당', '광장', '박물관 앞마당', '계단 아래'}      # 평평하게 깎지 않고 땅을 따라가는 마당
PD = []
for n, c, r, dh, m, w in PADS:
    g = (c if isinstance(c, Polygon) else Point(c).buffer(r)).intersection(SITE); i = bool(side(*[A1(v) for v in (g.centroid.x, g.centroid.y)])[0]); g = g.intersection(INP) if i else g.difference(INP); g = max(geoms(g, 0), key=lambda q: q.area); PD.append(dict(n=n, g=g, h=float(hill(g.centroid.x, g.centroid.y, i)[0]) + dh, m=m, w=w, i=i, flat=n not in FOLLOW))
WB = WL.buffer(1.1)
PT = []
for n, q, w, m, sd in PATHS:
    l = curve(q); i = dict(i=True, o=False, x=None)[sd]
    if i is not None:                                   # 성곽과 너무 붙은 점은 밀어낸다(안쪽은 성곽에 딸린 순성길 폭까지 비운다)
        need = w / 2 + (4.2 if i else 2.2); c = np.array(l.coords)
        for k, p in enumerate(c):
            d = WL.distance(Point(p)); u = np.array(WL.interpolate(WL.project(Point(p))).coords[0]); j = int(np.argmin(np.hypot(*(_p - u).T))); ins = (p - u) @ _n[j] > 0
            if d < need or ins != i: c[k] = u + _n[j] * (need if i else -need)
        l = LineString(c).simplify(.3)
    s = np.linspace(0, l.length, max(3, round(l.length / 7)) + 1); p = np.array([l.interpolate(v).coords[0] for v in s]); h = hill(p[:, 0], p[:, 1], i)
    for d in PD:
        if d['flat'] and (i is None or d['i'] == i): k = shapely.distance(d['g'], shapely.points(p)); t = 1 - sm(k / 26); h = h + (d['h'] - h) * t
    h1 = gaussian_filter1d(h, 1.6, mode='nearest'); h1[0], h1[-1] = h[0], h[-1]; PT.append(dict(n=n, l=l, w=w, m=m, i=i, f=PchipInterpolator(s, h1), L=l.length, s=s, h=h1))
for p in PT: shapely.prepare(p['l'])
def pathh(p, x, z): return p['f'](np.clip(shapely.line_locate_point(p['l'], shapely.points(x, z)), 0, p['L']))
def TF(x, z, sd=None):                                  # 완성된 땅: 지형 + 성곽 단차 + 평평한 자리 + 산책로 폭은 길 높이
    x, z = A1(x), A1(z); P = shapely.points(x, z); h = hill(x, z, sd); I = side(x, z) if sd is None else np.full(x.shape, sd); num = np.zeros(x.shape); den = np.zeros(x.shape); W = np.zeros(x.shape); e = shapely.distance(_ed, P)
    for g, f, w, i in [(d['g'], d['h'], d['w'], d['i']) for d in PD if d['flat']] + [(p, None, 8, p['i']) for p in PT]:
        b = (g['l'] if f is None else g).bounds; r = w + (g['w'] if f is None else 0); k0 = np.flatnonzero((x > b[0] - r) & (x < b[2] + r) & (z > b[1] - r) & (z < b[3] + r) & (True if i is None else I == i))
        if not len(k0): continue
        k = np.maximum(0, shapely.distance(g['l'], P[k0]) - g['w'] / 2 if f is None else shapely.distance(g, P[k0])); t = sm(1 - k / w); j = t > 0; k0, k, t = k0[j], k[j], t[j]
        if not len(k0): continue
        v = pathh(g, x[k0], z[k0]) if f is None else f; q = t / (k + .15) ** 2 * (1 if f is None else 4); num[k0] += q * v; den[k0] += q; W[k0] = np.maximum(W[k0], t)
    o = np.where(den > 0, num / np.maximum(den, 1e-9), h); r = h + (o - h) * W; rim = rim_(x, z); return rim + (r - rim) * sm(e / 5)
TFI = lambda x, z: TF(x, z, True)
TFO = lambda x, z: TF(x, z, False)
if __name__ == '__main__':
    print('부지', [round(g.area) for g in _b], '성곽', round(sum(w.length for w in WALLS)), '토막', len(SEGS), '암문', [r1_(p) for p in GP]); [print(d['n'], round(d['h'], 1), '안' if d['i'] else '밖', round(float(np.ptp(hill(*np.array(d['g'].exterior.coords).T, d['i']))), 1)) for d in PD]
    for p in PT: d = np.arange(0, p['L'], 4); g = np.abs(np.diff(p['f'](d)) / 4); print(p['n'], round(p['L']), '높이', round(float(p['h'][0]), 1), '→', round(float(p['h'][-1]), 1), '기울기', round(float(g.max()), 2), '성곽까지', round(p['l'].distance(WL), 1), '부지 밖', round(p['l'].difference(SITE).length))
    import cv2; M = cv2.imread('/home/claude/w/m_sat.png'); q_ = lambda g: np.int32((np.array(g.coords) - (-3130, -5775)) * 2); M = cv2.convertScaleAbs(M, alpha=1.3, beta=10)
    for g in _b: [cv2.polylines(M, [q_(r)], True, (0, 255, 255), 2) for r in (g.exterior, *g.interiors)]
    for d in PD: cv2.polylines(M, [q_(d['g'].exterior)], True, (0, 0, 255), 2)
    for p in PT: cv2.polylines(M, [q_(p['l'])], False, (255, 120, 0) if p['i'] else (255, 0, 255), max(1, int(p['w'] * 2)) if 0 else 3)
    for a, b, g in SEGS: cv2.line(M, *[tuple(int(v) for v in (np.array(p) - (-3130, -5775)) * 2) for p in (a, b)], (0, 255, 0) if g else (255, 255, 0), 4)
    cv2.imwrite('/home/claude/w/lay.png', M); [cv2.imwrite(f'/home/claude/w/lay{i}.jpg', cv2.resize(M[a:b, c:d], None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA)) for i, (a, b, c, d) in enumerate(((0, 2000, 400, 2400), (1500, 3700, 900, 2400), (3300, 5750, 1300, 2500)))]
    H = nat(*[v.ravel() for v in np.meshgrid(np.arange(-2800, -1990, 30), np.arange(-5750, -2940, 120))]).reshape(-1, 27); print(np.round(H[:, ::3]).astype(int))
