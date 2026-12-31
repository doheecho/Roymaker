# 신당푸르지오·상가동·동화동주민센터·예수소망교회·동화어린이공원·다산로36길 상가 배치. 높이는 게임 raw(우리집 = 0), px는 px.py
import json, os, re, shapely.affinity, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import D, D_, P_, K as KP, A0
E = D
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -720.0, -850.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx'])      # 이 블록을 만들기 전 게임 지형(예전 길 포함)
def _n0(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
R1 = r1_
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
# ── 그대로 두는 길: 신당현대가 만든 다산로36길(P0→청구로)·서문길·36다길 ──
P0, KK, NC, W0 = (-655.8, -969.3), (-714.7, -614.3), (-1083.3, -1375.8), (-942.4, -896.0)
K36 = json.load(open(os.path.join(HERE, 'keep_roads.json')))      # [[a, b, curve, 폭, 보도], ...] 36길, 서문길, 36다길
def _ln(L): return LineString(np.vstack([np.array([bz(a, b, c, t) for t in np.linspace(0, 1, 10)])[(0 if i == 0 else 1):] for i, (a, b, c, *_) in enumerate(L)]))
KEEP = [(_ln(g), g[0][3] / 2 + g[0][4]) for g in K36['r36'] + K36['side']]; R36L = _ln([s for g in K36['r36'] for s in g]); KH = []
for l, w in KEEP: _t = np.linspace(0, 1, 120); _p = np.array([l.interpolate(t, normalized=True).coords[0] for t in _t]); KH.append((l, w, _n0(*_p.T)))
def nat(x, z):                                          # 원래 지형 + 그대로 두는 길 폭 안은 그 길 가운데 높이
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = _n0(x, z); P = shapely.points(x, z)
    for l, w, h in KH: d = shapely.distance(l, P); k = np.clip(1 - (d - w - .4) / 2.5, 0, 1); v = np.interp(shapely.line_locate_point(l, P) / l.length, np.linspace(0, 1, len(h)), h); o = o + (v - o) * k
    return o
h36 = lambda x, z: np.interp(shapely.line_locate_point(R36L, shapely.points(x, z)), *_K36H)
_t = np.linspace(0, R36L.length, 260); _p = np.array([R36L.interpolate(t).coords[0] for t in _t]); _K36H = (_t, _n0(*_p.T))
# ── 새로 놓는 길 ── 이름, 마디(px, 또는 raw 튜플을 'r'로), 폭, 보도, {마디: 높이}, 차로
class Road:
    def __init__(s, name, nodes, w, sw, H, lanes, ex='', wd=None):
        s.name, s.w, s.sw, s.lanes, s.ex, s.wd = name, w, sw, lanes, ex, wd; N = [np.array(n[1] if n[0] == 'r' else D(*n), float) for n in nodes]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(N[i + 1])) for i in range(len(m) - 1)]; s.W = [(wd or {}).get(i, (w, sw)) for i in range(len(s.segs))]; pt = [np.array([bz(*g, t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.parts = [(LineString(q), a / 2 + b) for q, (a, b) in zip(pt, s.W)]
        d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L if len(N) - 1 in H else d[-1]; s.f = PchipInterpolator(d, [float(nat(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return np.min([shapely.distance(l, P) - h for l, h in s.parts], axis=0)
    def buf(s, m=0): return unary_union([l.buffer(h + m) for l, h in s.parts])
# 청구로: 예전 길은 굽은 곳이 실제보다 8쯤 동쪽·북쪽으로 밀려 있었다. 교회 앞은 공원보다 두 층쯤 높다
R_C = Road('청구로', [('r', W0), (262, 293), (308, 243), (390, 224), (500, 243), (592, 268), (650, 293), (694, 342), (712, 420), (713, 510), (717, 600), (720, 700), (725, 800), (738, 880), (758, 938), (786, 992), ('r', KK)], 22, 8.5, {0: None, 2: -23.6, 3: -21.2, 4: -19.4, 6: -17.8, 7: -16.6, 8: -15.0, 9: -12.8, 10: -10.4, 11: -8.0, 12: -6.6, 14: -6.4, 16: None}, 4)
# 다산로36길 북쪽: 주민센터 앞과 같은 폭(2차로 11·보도 3.4)으로 좁힌다. 사진 밖 북서쪽은 예전 폭 그대로 두고 천천히 줄인다
_d36 = np.array(P0) - NC; _u36 = _d36 / np.hypot(*_d36); _at = lambda q: tuple(np.array(P0) - _u36 * q)
JL, J36 = r1_(_at(23.5)), r1_(_at(56)); NQ = [r1_(_at(v)) for v in (170, 145, 120)]
class Poly(Road):                                       # 곧은 토막들(갈림길 마디를 지킨다)
    def __init__(s, name, pts, W, H, lanes, ex=''):
        s.name, s.lanes, s.ex = name, lanes, ex; s.w, s.sw = W[-1]; s.W = W; s.segs = [(a, b, tuple((np.array(a) + b) / 2)) for a, b in zip(pts, pts[1:])]; s.line = LineString(pts); s.L = s.line.length; s.parts = [(LineString([a, b]), w / 2 + q) for a, b, (w, q) in zip(pts, pts[1:], W)]; d = [s.line.project(Point(p)) for p in pts]; s.f = PchipInterpolator(d, [float(nat(*p)[0]) if v is None else v for p, v in zip(pts, H)])
R_N = Poly('다산로36길 북쪽', [NQ[0], NQ[1], NQ[2], J36, JL, P0], [(14, 8), (12, 5.6), (11, 3.4), (11, 3.4), (11, 3.4)], [None] * 6, 2)
hJL = float(nat(*JL)[0]); R_L = Road('동화어린이공원길', [('r', JL), (877, 143), (838, 151), (782, 150), (735, 149), (690, 140), (643, 124), (598, 107)], 7, 1.4, {0: hJL, 1: hJL - .15, 2: -28.5, 4: -27.5, 5: -27.4, 7: -28.0}, 2)
ROADS = [R_C, R_N, R_L]; RD = {r.name: r for r in ROADS}
FALL = 14
def blend(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: d = np.maximum(0, r.edge(P)); q = shapely.distance(r.line, P); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    e = [np.hypot(x - p[0], z - p[1]) for p in (W0, NQ[0])]; w = sm(1 - (d0 - 1.5) / FALL) * np.where(np.hypot(x - P0[0], z - P0[1]) < 1, 0, sm((dk + 2) / 7)) * sm((e[0] - 6) / 30) * sm((e[1] - 6) / 30); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 서쪽(공원·교회·푸르지오·주민센터), 북쪽 띠(공원길 북쪽 화단), 36길 북쪽 상가
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
def _rings(f): q = _load(f); f_ = q['fit']; return unary_union([Polygon([(f_[0] + f_[2] * t, f_[1] + f_[2] * u) for t, u in r]).buffer(0) for r in [q['edge']] + q.get('rings', [])])
OTH = _rings('sdhd_ground_data.js').union(_rings('hyver_ground_data.js'))
_all = G_((318, 190), (336, 128), (366, 62), (388, 26), (440, 6), (520, 2), (574, 24), (604, 60), (620, 92), (640, 98), (700, 112), (752, 118), (786, 96), (800, 66), (842, 52), (1000, 180), (1400, 520), (1340, 760), (1090, 1060), (760, 1080), (700, 700), (700, 380), (560, 240))
_shop = G_((836, -14), (862, -40), (956, -36), (988, 26), (1006, 62), (1044, 98), (1092, 76), (1180, 262), (1126, 296), (1090, 300), (960, 170))
_ea = np.array(R_L.segs[-1][1]); _ed = _ea - np.array(R_L.segs[-1][2]); _ed = _ed / np.hypot(*_ed); _em = np.array((-_ed[1], _ed[0])); _end = Polygon([_ea - _em * 6, _ea + _em * 6, _ea + _em * 6 + _ed * 7, _ea - _em * 6 + _ed * 7])      # 막다른 끝은 반듯하게
_cut = unary_union([r.buf() if r is not R_L else r.buf().difference(_end) for r in ROADS] + [l.buffer(h) for l, h in KEEP] + [OTH.buffer(.03)])
_bl = lambda a: [Polygon(g.exterior).simplify(.1) for g in geoms(a.difference(_cut).buffer(-.2).buffer(.2), 30)]
_pk = lambda L, *p: next(g for g in L if g.contains(Point(D(*p)))); B_W = _pk(_bl(_all), 1015, 565); B_S = _pk(_bl(_shop), 1030, 140); BLOCKS = [B_W, B_S]; SITE = unary_union(BLOCKS)
# ── 동 자리: 스카이뷰 지붕 네 귀(px). 앞 두 점 = GLB 정면 처마 쪽 변 ──
RC = {'101': [(891, 966), (1000, 963), (999, 921), (891, 924)], '102': [(886, 933), (881, 743), (836, 743), (841, 933)], '103': [(890, 742), (1022, 740), (1021, 688), (890, 690)], '104': [(883, 689), (878, 500), (832, 500), (836, 689)], '105': [(764, 317), (848, 227), (819, 198), (735, 288)],
      '106': [(905, 288), (974, 354), (1004, 321), (935, 257)], '107': [(929, 488), (1014, 399), (985, 370), (900, 460)], '108': [(1029, 398), (1155, 517), (1184, 486), (1058, 367)], '109': [(1182, 655), (1271, 560), (1237, 527), (1147, 622)]}
YPL, YCT = -15.2, -12.9                                  # 중앙광장 단, 101~103동 안마당 단
BASE = {'101': YCT, '102': YCT, '103': YPL, '104': YPL, '105': YPL, '106': YPL, '107': YPL, '108': YPL, '109': YPL}
if __name__ == '__main__':
    for r in ROADS: print(r.name, round(r.L), [round(dist(a, b), 1) for a, b, _ in r.segs], r.segs[0], r.segs[-1])
    print([(round(g.area), [round(v) for v in P_(*g.bounds[:2]) + P_(*g.bounds[2:])]) for g in BLOCKS]); print('JL', JL, P_(*JL), hJL)
