# 금호파크힐스 남단(신금호공원·금호고·117동·성동중앙교회·난계로 상가·119안전센터) 배치. 좌표·높이는 게임 raw(우리집 = 0)
import json, os, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from scipy.spatial import Delaunay
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -60.0, 220.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx'])
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
def dbz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return 2 * (1 - t) * (c - a) + 2 * t * (b - c)
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
# ── 금호로: 예전 길은 폭 30·보도 10~13으로 실제(4차로)보다 훨씬 넓었다. 남쪽 가장자리(자이·하이리버와 만나는 선)는 두고 북쪽만 줄인다 ──
OLD = [((-400.5, 153.3), (-159.1, 228.2), (-311, 209), 28), ((-159.1, 228.2), (-37.1, 278.5), (-90.1, 253.1), 25), ((-37.1, 278.5), (7.4, 301.6), (-13.2, 290), 25), ((7.4, 301.6), (32, 316.2), (20.3, 308.9), 25), ((32, 316.2), (146.8, 402.9), (89.4, 359.5), 25)]
T0 = next(t for t in np.linspace(0, 1, 4001) if bz(*OLD[0][:3], t)[0] >= -275)      # 여기부터 좁아진다(서쪽은 파크힐스 상가 앞이라 그대로)
def old(u):                                             # u = 토막 번호 + 비율 → 가운데, 남쪽 방향, 예전 반폭
    i = min(int(u), 4); t = u - i; a, b, c, h = OLD[i]; p, d = bz(a, b, c, t), dbz(a, b, c, t); d = d / np.hypot(*d); hw = h - 3 * float(sm((p[0] + 190) / 60)) if i == 0 else 25; return p, np.array((-d[1], d[0])), hw
W1, SW1 = 22, 5; HF = W1 / 2 + SW1
def shift(p, hw): return (hw - HF) * float(sm((p[0] + 278) / 72)) * float(sm((150 - p[0]) / 52))
def _c0(u): p, n, hw = old(u); return p + n * shift(p, hw)
from scipy.ndimage import gaussian_filter1d
_U = np.linspace(T0, 5, 3000); _Q = np.array([_c0(u) for u in _U]); _d = np.r_[0, np.cumsum(np.hypot(*np.diff(_Q, axis=0).T))]; _D = np.linspace(0, _d[-1], 1200); _q = np.c_[np.interp(_D, _d, _Q[:, 0]), np.interp(_D, _d, _Q[:, 1])]; _st = _D[1]
_a, _b = _q[0], _q[-1]; _e0, _e1 = dbz(*OLD[0][:3], T0), dbz(*OLD[4][:3], 1); _e0, _e1 = _e0 / np.hypot(*_e0), _e1 / np.hypot(*_e1); _pn = 120      # 끝은 이어지는 길 방향으로 늘려 두고 고른다(꺾임 없애기)
_q = gaussian_filter1d(np.vstack([_a - _e0 * _st * np.arange(_pn, 0, -1)[:, None], _q, _b + _e1 * _st * np.arange(1, _pn + 1)[:, None]]), 14 / _st, axis=0)[_pn:-_pn]; _q[0], _q[-1] = _a, _b
def ctr(u): return np.array([np.interp(np.interp(u, _U, _d), _D, _q[:, k]) for k in (0, 1)])
def tan_(u): a, b = ctr(max(T0, u - .004)), ctr(min(5, u + .004)); return (b - a) / np.hypot(*(b - a))
def uat(x, lo=0.0): return next(u for u in np.arange(lo, 5.0005, .001) if old(min(u, 5))[0][0] >= x)
_xs = [-275, -257, -239, -221, -203,      # 토막 길이는 14보다 길어야 한다(더 짧으면 게임이 교차로로 묶는다)
       -181, -159.1, -122, -80, -37.1, -5, 32, 68, 104.8, 118.8, 132.8, 146.8]; US = [uat(v) if v < 146.7 else 5.0 for v in _xs]
def wd(x0, x1):                                         # 토막마다 폭·보도: 양 끝은 예전 폭으로 되돌아간다
    m = (x0 + x1) / 2
    if m < -203: k = float(sm((m + 275) / 72)) * .5 + (m + 275) / 144; return 30 - 8 * k, 13 - 8 * k
    if m > 104.8: k = (146.8 - m) / 42; return 30 - 8 * k, 10 - 5 * k
    return W1, SW1
def mid_ctrl(u0, u1):                                   # 양 끝 접선이 만나는 점
    a, b, p, q = ctr(u0), ctr(u1), tan_(u0), tan_(u1); k = p[0] * q[1] - p[1] * q[0]; l = np.hypot(*(b - a)); m = ctr((u0 + u1) / 2); m = 2 * m - (a + b) / 2
    if abs(k) < .01: return m
    t = ((b - a)[0] * q[1] - (b - a)[1] * q[0]) / k; return a + p * t if .2 * l < t < .8 * l else m
class Road:
    def __init__(s, name, segs, w, sw, H, lanes, ex=''):  # segs [(a, b, 굽은점, 폭, 보도)], H [(x 또는 비율, 높이)]
        s.name, s.w, s.sw, s.lanes, s.ex, s.segs = name, w, sw, lanes, ex, segs
        s.line = LineString(np.vstack([np.array([bz(a, b, c, t) for t in np.linspace(0, 1, 12)])[(0 if i == 0 else 1):] for i, (a, b, c, *_) in enumerate(segs)])); s.L = s.line.length; s.parts = [(LineString([bz(a, b, c, t) for t in np.linspace(0, 1, 12)]), g[0] / 2 + g[1]) for a, b, c, *g in segs]
        s.f = PchipInterpolator(*zip(*H))
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return np.min([shapely.distance(l, P) - h for l, h in s.parts], axis=0)
    def buf(s, m=0):
        g = unary_union([l.buffer(h + m) for l, h in s.parts])
        if s.name != '117동 옆 골목': return g
        e, q = map(np.array, (s.line.coords[-1], s.line.coords[-2])); u = (e - q) / np.hypot(*(e - q)); n = np.array((-u[1], u[0])); e = e - u * .3      # 막다른 끝은 둥글게 파지 않고 반듯하게
        return g.difference(Polygon([e + n * 9, e - n * 9, e - n * 9 + u * 9, e + n * 9 + u * 9]))
_seg = [(r1_(ctr(a)), r1_(ctr(b)), r1_(mid_ctrl(a, b)), *map(lambda v: round(v, 1), wd(_xs[i], _xs[i + 1]))) for i, (a, b) in enumerate(zip(US, US[1:]))]
WEST = (OLD[0][0], r1_(ctr(US[0])), r1_((1 - T0) * np.array(OLD[0][0]) + T0 * np.array(OLD[0][2])))
_gl = LineString(np.vstack([[bz(a, b, c, t) for t in np.linspace(0, 1, 12)] for a, b, c, *_ in _seg])); _sx = lambda x: _gl.project(min((Point(p) for p in _gl.segmentize(1).coords), key=lambda q: abs(q.x - x)))
GH_ = [(-275, None), (-253, -8.9), (-208, -9.1), (-159, -11.2), (-137, -12.6), (-115, -13.6), (-94, -14.4), (-74, -14.9), (-55, -15.6), (-37, -16.3), (-22, -16.8), (-5, -18.0), (10, -19.6), (24, -20.8), (54, -22.2), (73, -23.4), (91, -25.3), (110, -26.8), (128, -28.4), (146.8, None)]
R_G = Road('금호로', _seg, W1, SW1, [(_sx(x) if 0 < i < len(GH_) - 1 else (0 if i == 0 else _gl.length), h if h is not None else float(nat(*ctr(US[0 if i == 0 else -1]))[0])) for i, (x, h) in enumerate(GH_)], 4)
JN, JA = _seg[_xs.index(-37.1) - 1][1], _seg[_xs.index(-5) - 1][1]                          # 금호로 남쪽 갈림길, 117동 옆 골목 갈림길
_al = [JA, (-4.2, 290.8), (3, 280), (.5, 262), (1.5, 251), (6, 239), (10, 230), (16, 226), (23, 229), (34, 237.5)]
def smooth(N):
    N = [np.array(p, float) for p in N]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; return [(r1_(m[i]), r1_(m[i + 1]), r1_(N[i + 1]), 6.2, 1.25) for i in range(len(m) - 1)]
_as = smooth(_al); _aL = LineString(np.vstack([[bz(a, b, c, t) for t in np.linspace(0, 1, 12)] for a, b, c, *_ in _as])); _pj = lambda x, z: _aL.project(Point(x, z))
R_A = Road('117동 옆 골목', _as, 6.2, 1.25, [(0, -18.0), (_pj(-2, 295), -17.7), (_pj(3, 281), -17.1), (_pj(1, 268), -16.2), (_pj(1.5, 251), -14.2), (_pj(9, 232), -12.7), (_aL.length, -12.25)], 1)
ROADS = [R_G, R_A]; RD = {r.name: r for r in ROADS}
NK = [((62.5, 81.2), (76.1, 198.4), (55.5, 152)), ((76.1, 198.4), (146.8, 402.9), (123.8, 263.5)), ((66.3, 62.9), (62.5, 81.2), (64.4, 72))]      # 난계로(그대로)
KEEP = [(LineString([bz(*g, t) for t in np.linspace(0, 1, 40)]), 22.5) for g in NK] + [(LineString([(14.7, 59.3), (66.3, 62.9)]), 6.0)]; NKL = LineString(list(KEEP[0][0].coords) + list(KEEP[1][0].coords)[1:])
FALL = 14
def blend(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: d = np.maximum(0, r.edge(P)); q = shapely.distance(r.line, P); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    dw = np.hypot(x - WEST[1][0], z - WEST[1][1]); de = np.hypot(x - 146.8, z - 402.9); w = sm(1 - (d0 - 1.5) / FALL) * sm(dk / 9) * sm((x + 290) / 30) * sm((de - 14) / 26); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 파크힐스 옹벽선(게임 안 GLB를 위에서 찍어 잰 값)
PHL = [(-330, 163.7), (-315, 169), (-300, 173.8), (-288, 177.3), (-276, 181.2), (-269, 182.2), (-265.25, 129.5), (-241, 130.6), (-123.5, 137.7), (-123.5, 124.5), (6.75, 131.2), (3, 59)]; PH = Polygon(PHL + [(3, 0), (-330, 0)])
_all = Polygon([(-290, 125), (-265, 125), (-125, 122), (2, 122), (2, 66.4), (44, 66.4), (60, 120), (90, 220), (125, 330), (130, 385), (20, 330), (-60, 290), (-160, 250), (-290, 215)])
_ww = [(ctr(u), tan_(u)) for u in np.linspace(uat(-275), uat(-196), 40)]; _hw = lambda x: (lambda w: w[0] / 2 + w[1])(wd(x, x))
_wcut = Polygon([tuple(p) for p, _ in _ww] + [tuple(p + np.array((t[1], -t[0])) * (_hw(p[0]) - 1.3)) for p, t in _ww[::-1]]).buffer(0)      # 폭이 줄어드는 구간은 매끈한 선으로 자른다
_wl0 = LineString([bz(*WEST[:2], WEST[2], t) for t in np.linspace(0, 1, 30)]).buffer(27.4, cap_style=2)
_wg = _ww[0][0]; _wn = np.array((_ww[0][1][1], -_ww[0][1][0])); _wm = dbz(*WEST[:2], WEST[2], 1); _wm = np.array((_wm[1], -_wm[0])) / np.hypot(*_wm)
_wj = Polygon([_wg, _wg + _wm * 27.4 - (_wm[1], -_wm[0]) * np.array((-1., -1.)) * 0, _wg + _wn * 27, _wg + _wn * 5]).convex_hull.buffer(.3)
_cut = unary_union([PH.buffer(.12), _wcut, _wl0, _wj] + [R_G.buf(-.7).intersection(box(-203, 0, 300, 500)), R_A.buf()] + [l.buffer(h) for l, h in KEEP])      # 금호로 보도 밑으로 0.7 들어가서 보도가 부지 선에 맞춰 잘리게 한다
BLOCKS = sorted([Polygon(g.exterior).simplify(.1) for g in geoms(_all.difference(_cut).buffer(-.2).buffer(.2), 30)], key=lambda g: -g.area)
BLOCKS = [g for g in BLOCKS if g.centroid.y < 345 and not (g.centroid.y > R_G.line.interpolate(R_G.line.project(g.centroid)).y)]; B_W = next(g for g in BLOCKS if g.contains(Point(-60, 200))); B_E = next(g for g in BLOCKS if g.contains(Point(65, 280))); SITE = unary_union(BLOCKS)
# ── 좌표 옮기기: 스카이뷰(카카오) raw → 게임. 파크힐스 GLB가 실제보다 북동쪽으로 약 10 어긋나 있어 구역마다 조금씩 민다 ──
def PK(x, z): return (x + 6 + 5 * float(np.clip((z - 170) / 40, 0, 1)) * 0, z - 10 * float(np.clip((206 - z) / 60, 0, 1)))      # 공원
SC = lambda x, z: (x + 5, z - 6)                         # 금호고
ST_ = lambda x, z: (x + 6, z)                            # 난계로 옆 건물·교회
AP = lambda x, z: (x + 4, z)                             # 117동
sc = lambda *q: [SC(*p) for p in q]
YF, YW, YGT, YD, YCH = -8.4, -9.8, -12.3, -11.4, -11.7              # 학교 운동장·본관, 체육관 마당(신금호공원과 같은 높이), 정문, 117동 데크, 교회 앞
NKH = lambda x, z: outer(*np.array([(lambda p, q: (p.x + (q[0] - p.x) * 22.6 / max(1, hypot(q[0] - p.x, q[1] - p.y)), p.y + (q[1] - p.y) * 22.6 / max(1, hypot(q[0] - p.x, q[1] - p.y))))(NKL.interpolate(NKL.project(Point(a, b))), (a, b)) for a, b in zip(np.atleast_1d(x), np.atleast_1d(z))]).T) + .45      # 난계로 서쪽 보도 높이
hN = lambda x, z: float(NKH(x, z)[0])
# ── GLB 맞추기: 원본 점 → 게임 raw ──
def aff(src, dst): A = np.c_[np.array(src, float), np.ones(len(src))]; M, *_ = np.linalg.lstsq(A, np.array(dst, float), rcond=None); return dict(t='aff', m=[[float(v) for v in M[:, 0]], [float(v) for v in M[:, 1]]])
def tri(src, dst): return dict(t='tri', s=[list(map(float, p)) for p in src], d=[list(map(float, p)) for p in dst], f=Delaunay(np.array(src, float)).simplices.tolist())
def ym(*q): return [list(map(float, p)) for p in q]      # [(원본 높이, raw)] — 사이는 곧게, 밖은 끝 기울기로
bldy = lambda y0, h, top=60: ym((y0 - 10, h - 10 * S), (y0, h), (top, h + (top - y0) * S))
F119, F172 = -2.95, -3.05
FIT = {}
FIT['fire'] = dict(glb='place_금호119안전센터1', at=(19.8, 88.8), h=F119, groups=[dict(re='.', y=bldy(0, F119), **aff([(-6.8, -9), (6.8, -9), (6.8, 9)], [(8.8, 73.6), (30.8, 73.6), (30.8, 104)]))])
_h17, _h15, _hR, _hB = hN(38, 144), hN(42, 172), hN(38, 148), hN(40, 165)
FIT['shops'] = dict(glb='place_삼화페인트', at=(36.4, 172), h=_h15, groups=[
    dict(re='M172', y=bldy(0, F172), **aff([(-15.5, -7.8), (4.2, -7.8), (4.2, 2.8)], [(8.2, 109.4), (29.4, 109.4), (29.4, 126.8)])),
    dict(re='HM_(BrickConn|ConnRoof|ConnGate)', y=bldy(0, _h17 - .4), **aff([(-3.5, 17.2), (5.5, 17.2), (5.5, 20.2)], [(23.6, 155.4), (38.2, 155.4), (38.2, 160.4)])),
    dict(re='HM_', y=bldy(0, _h17), **aff([(-4.2, 5.5), (5.8, 5.5), (5.8, 17.2)], [(22.2, 133), (38.4, 133), (38.4, 155.4)])),
    dict(re='Rear(15|_Tan|_Green|_Solar)', y=bldy(0, _hB), **aff([(-15.4, 19.1), (-6.2, 19.1), (-6.2, 30.5)], [(9, 159.5), (21.4, 158), (25.4, 178)])),
    dict(re='Rear', y=bldy(0, _hR), **aff([(-15, 6.1), (-6, 6.1), (-6, 16.7)], [(8.8, 137.2), (20.8, 137.2), (20.8, 155)])),
    dict(re='.', y=bldy(0, _h15), **aff([(-1.3, 20.2), (6.9, 22.1), (4.3, 33.4)], [(26, 163), (39, 160.6), (44, 180.6)]))])
_main = aff([(-8.3, -.8), (5.7, -7.3), (11.6, 5.4), (-2.4, 11.9)], [ST_(30.5, 230.5), ST_(47, 217), ST_(61, 237), ST_(45, 250)]); _hall = aff([(-20.5, -15.7), (-13.5, -22.7), (1, -8.7), (-6.3, -1.5)], [ST_(-5, 195), ST_(8.5, 181.5), ST_(43.5, 211), ST_(30, 225)]); _anx = aff([(-2.8, -25.4), (3.9, -11.1), (-12.6, -20.8)], [ST_(39, 183), ST_(54, 214), ST_(15, 187)])
_cy = bldy(0, YCH)
FIT['church'] = dict(glb='place_성동중앙교회', at=ST_(45.8, 233.5), h=YCH, groups=[
    dict(re='^(Hero|Merged_(Main|SE_|Hero|East|WestSlit|WestPortico|West_|Garage1F|WestMainTer|Roof_Cross)|East_|SE_|West3F_Main)', y=_cy, **_main), dict(re='^(Merged_(Bell|Sanc|Gothic)|SancWest|Angled|West3F_Angled|Merged_WestTer_(Retain|Pave|Coping))', y=_cy, **_hall), dict(re='^(Annex|Stair|Merged_(Annex|Stair|Canopy))', y=_cy, **_anx),
    dict(poly=[(-9, -1), (5.7, -7.3), (11.6, 5.4), (-3, 13)], y=_cy, **_main), dict(poly=[(-22, -14.2), (-13.5, -23.3), (3, -7), (-7, 0)], y=_cy, **_hall)])
DECK = [(12.5, 249), (76.5, 253.6), (84, 265), (90.5, 292), (91.5, 336.5), (57, 315.5), (13.2, 288)]      # 117동 데크: 북서·북동1·북동2·동·남동 끝·남·남서
_ds = [(-24.5, -20.5), (14.5, -21.5), (21.5, -15.8), (25.1, 4.6), (22.6, 24.2), (5.8, 23), (-24.5, 9.3)]; _bs = [(-20.8, -5.5), (.5, -5.5), (.5, -19.8), (12.6, -19.8), (12.6, 17.8), (.5, 17.8), (.5, 5.5), (-20.8, 5.5)]; _bd = [AP(*p) for p in ((15.3, 272), (53, 272), (53, 256), (71, 256), (70, 307.3), (52.3, 307.3), (52.3, 289), (15.3, 289))]
_dt = tri(_ds + _bs, DECK + _bd); _pw = lambda t: tuple(np.array(DECK[0]) + (np.array(DECK[6]) - np.array(DECK[0])) * t); YTN = -16.7
FIT['a117'] = dict(glb='place_금파힐117', at=AP(48, 281), h=YD, groups=[
    dict(re='Boulders', drop=1), dict(re='^(Tunnel|Merged_(Tunnel|Portal|Monument)|Monument)', y=ym((-3.6, YTN - 5), (0, YTN), (4.6, YD), (6, YD + 1.7)), **_dt),
    dict(re='^Merged_(Spine|Win|Balc|Corr|Gable|West_|Core|ZigZag|Notch)', y=bldy(4.6, YD), **aff(_bs, _bd)), dict(re='^(Podium|Merged_(Podium|Land|Play|Tree))', y=ym((-3.6, YD - 14.6), (0, YD - 7.2), (4.6, YD), (12, YD + 7.4 * S)), **_dt),
    dict(poly=[(-27, -5), (-23.9, -5), (-23.9, 10), (-27, 10)], y=ym((-3.6, YTN - 5), (0, YTN), (4.6, YD), (6, YD + 1.7)), **_dt), dict(poly=[(-21, -6), (12.6, -20), (12.6, 18), (-21, 6)], y=bldy(4.6, YD), **aff(_bs, _bd))])
GYM = [(-122.6, 138.6), (-87, 138.6), (-87, 190), (-122.6, 190)]; _sw = sc((-88, 196), (-79, 177), (-1, 213), (-10, 232)); _nw = sc((-68, 147), (-6, 150.5), (-6.5, 171)); _lk = sc((-66.5, 148), (-39.5, 150), (-83.5, 185.5)); WALL_ = [(-88, 246.6), (-16.5, 276.4)]      # 운동장 남쪽 담
_ga = sc((-136, 233), (-107, 245.5)); _wy, _fy = bldy(10.2, YW), bldy(10.2, YF)
def seg2(a, b, a2, b2, k=None):                          # 두 점을 맞추고 직각 방향은 k배(없으면 같은 배율)
    a, b, a2, b2 = [np.array(p, float) for p in (a, b, a2, b2)]; u, v = b - a, b2 - a2; n, m = np.array((-u[1], u[0])) / np.hypot(*u), np.array((-v[1], v[0])) / np.hypot(*v); k = k or np.hypot(*v) / np.hypot(*u); return aff([a, b, a + n], [a2, b2, a2 + m * k])
_gd = seg2((-20, 14.1), (22.9, 31.7), *WALL_, .62); _sdk = (YF + 15.9) / 5.8; _gy = ym((2, YF - 8.2 * _sdk), (10.2, YF), (20, YF + 9.8 * S))
_sd = [(-14.7, 14.8), (-7.8, -2), (31.6, 14.1), (24.7, 30.9)]; _se = [(-20, 14.1), (22.9, 31.7), (29, 33.8), (31.6, 34.1), (34, 33.2), (36.4, 28.8), (37.7, 6), (31.2, -4)]
ALW = [(-8.5, 281.5), (-5, 283.2), (-2.6, 281), (-2.4, 276), (-1.2, 232), (2.6, 210)]
_yd = tri(_sd + _se, sc((-90, 246), (-77, 211), (-13, 241), (-27, 271)) + WALL_ + ALW)
FIT['school'] = dict(glb='place_금호고등학교', at=(-52, 186), h=YF, groups=[
    dict(re='^(RetainingBase|Merged_East_Weathered|Merged_(Tree|Shrub))', drop=1), dict(re='^(WestAnnex|Merged_Annex)', y=_wy, **aff([(-36.5, -26.5), (-15, -26.5), (-15, .5)], GYM[:3])), dict(re='^(Merged_SW|SouthWing)', y=_fy, **aff([(-8.6, -3.4), (-3.8, -15), (36, 1.3), (31.2, 13)], _sw)), dict(re='^Merged_NW', y=_fy, **aff([(-7.4, -30.3), (30, -28.5), (29.4, -16.1)], _nw)), dict(re='^Merged_Link', y=_fy, **aff([(-12, -20.5), (-2, -20.5), (-12, -5)], _lk)),
    dict(re='^(MainGate|Merged_(Gate|Guard))', y=bldy(10.2, YGT), **seg2((-39.2, 5.5), (-21.2, 12.8), *_ga)), dict(re='^(Garage|Merged_(Gar|South))', y=_gy, **_gd), dict(re='^(Playground|Stand|Merged_(Stand|Play|Soccer|Flag|Fence))', y=_fy, **_yd),
    dict(poly=[(-37, .4), (-18, .4), (-18, 1), (-37, 1)], y=_wy, **aff([(-36.5, -26.5), (-15, -26.5), (-15, .5)], GYM[:3])), dict(poly=[(-40, 5), (-38, 5), (-21, 12), (-23, 13)], y=bldy(10.2, YGT), **seg2((-39.2, 5.5), (-21.2, 12.8), *_ga)), dict(poly=[(-8, -3), (-7, -3), (31, 12), (30, 13)], y=_fy, **aff([(-8.6, -3.4), (-3.8, -15), (36, 1.3), (31.2, 13)], _sw)), dict(poly=[(29, 33.8), (36.5, 28.8), (37.8, 6), (31, -4), (37, 4), (36, 31)], y=_fy, **_yd)])
def apply(g, p):                                        # 점 옮기기(확인용)
    if g['t'] == 'aff': return tuple(np.array(g['m']) @ (p[0], p[1], 1))
    raise NotImplementedError
if __name__ == '__main__':
    json.dump({k: {**v, 'S': S} for k, v in FIT.items()}, open(os.path.join(HERE, 'fit.json'), 'w'), ensure_ascii=False)
    for g in _seg: print(g)
    print('W', WEST, 'JN', JN, 'JA', JA); [print('A', g) for g in _as]; print([(round(g.area), [round(v) for v in g.bounds]) for g in BLOCKS]); print('h', _h17, _h15, _hR, _hB, hN(70, 228))
    for g in FIT['church']['groups'][:3]: print(np.round(g['m'], 2).tolist())
