# 남산공원 일대(백범광장 ~ 교육연구정보원·안중근의사기념관 ~ 남산도서관 ~ 한양도성유적전시관 ~ N서울타워 오름길) 배치
# 좌표·높이는 모두 게임 raw(실제 1m = 가로 1.56, 땅 높이 1m = 1). 자리는 카카오 스카이뷰 캡처를 게임 위성 배경에 맞춰(어긋남 1~2 raw) 읽었다
import json, os, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); S = 1.56
A1 = lambda v: np.atleast_1d(np.asarray(v, float))
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['g'])
if _G.ndim == 1: _G = _G.reshape(_n['nz'], _n['nx'])
def nat(x, z): return map_coordinates(_G, [(A1(z) - _n['z0']) / _n['c'], (A1(x) - _n['x0']) / _n['c']], order=1, mode='nearest')   # 만들기 전 게임 땅(서울역앞·N서울타워 포함)
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
geoms = lambda g, a=1.: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
big = lambda g: max(geoms(g, 0), key=lambda q: q.area)
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
PG = lambda *q: Polygon(q).buffer(0)
rnd = lambda g, r=3: g.buffer(-r).buffer(2 * r).buffer(-r)
def curve(q, n=6):                                      # 점들을 매끈하게(캐트멀-롬)
    P = np.array(q, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return LineString(np.vstack([o, P[-2]]))
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b

# ══ 길 ══ 게임 도로로 놓는다. H = {마디 번호: 높이(None이면 지금 땅)}
class Road:
    def __init__(s, name, nodes, w, sw, lanes, H, ex=''):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; P = [np.array(p, float) for p in nodes]
        m = [P[0]] + [(P[i] + P[i + 1]) / 2 for i in range(1, len(P) - 2)] + [P[-1]]; s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(P[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([np.array([bz(a, b, c, t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, (a, b, c) in enumerate(s.segs)])); s.L = s.line.length
        d = [s.line.project(Point(P[k])) for k in H]; s.f = PchipInterpolator(d, [float(nat(*P[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0.): return s.line.buffer(s.w / 2 + s.sw + m)
    def core(s, m=0.): return s.line.buffer(s.w / 2 + m, cap_style=2)
    def edge(s, P): return shapely.distance(s.line, P) - s.w / 2 - s.sw
W0, J3S, JN, P0 = (-6364.5, 17.2), (-6183., 297.), (-5872., -48.), (-6206.5, -242.2)
SOWOL = [W0, (-6322, 47), (-6286, 78), (-6263, 117), (-6253, 165), (-6245, 212), (-6222, 250), J3S, (-6150, 334), (-6108, 372), (-6065, 404), (-6020, 420), (-5970, 420), (-5925, 416), (-5885, 412), (-5848, 417), (-5822, 431), (-5784, 463), (-5720, 543), (-5675, 612), (-5640, 672), (-5616, 740), (-5602, 810), (-5592, 880)]
SOPA = [P0, (-6168, -226), (-6120, -196), (-6070, -163), (-6015, -126), (-5965, -92), (-5918, -66), JN, (-5831, -30), (-5792, -2), (-5757, 21), (-5728, 29), (-5700, 26), (-5665, 10), (-5630, -22), (-5600, -64), (-5578, -98), (-5569, -140), (-5564, -190), (-5550, -232), (-5515, -258), (-5470, -272), (-5434, -302), (-5408, -334), (-5360, -350), (-5305, -378), (-5272, -430), (-5238, -465), (-5172, -487), (-5140, -512), (-5116, -560)]
S3 = [J3S, (-6189, 262), (-6193, 220), (-6190, 172), (-6175, 126), (-6150, 84), (-6122, 46), (-6084, 12), (-6048, -10), (-6010, -25), (-5975, -34), (-5930, -40), (-5900, -44), JN]

T = 55.0                                                # 위 광장(정보원·안중근기념관 앞) 바닥
ST0 = T - 12 * S                                        # 정보원 GLB의 길가 바닥(모델 y=0)
EDU = (-5928.5, 27.0)                                   # 정보원 GLB 자리(계단 끝이 길을 물지 않게 위성 자리보다 5m쯤 안쪽)
_hw = [None, 21.0, 21.8, 21.6, 20.9, 20.9, 22.6, 26.0, 30.2, 35.0, 39.4, 42.8, 45.2, 46.3, 46.4, 45.8, 45.0, 43.2, 39.2, 37.4, 35.4, 33.0, 31.4, None]; _iw = SOWOL.index(J3S)
_hp = [None, 10.6, 16.6, 22.2, 26.4, 28.4, 30.0, 32.0, 34.6, 37.4, 39.4, 39.4, 37.9, 34.6, 29.8, 24.8, 20.4, 15.4, 9.8, 6.6, 6.4, 9.0, 10.6, 10.4, 10.2, 8.4, 4.2, .9, -2.2, -3.2, None]; _ip = SOPA.index(JN)
part = lambda q, h, a, b: (q[a:b], dict(enumerate(h[a:b])))
R_W, _h = [Road('소월로', _q, 22, 4, 4, _d) for _q, _d in (part(SOWOL, _hw, 0, _iw + 1), part(SOWOL, _hw, _iw, len(SOWOL)))]; R_W2 = _h
R_P, R_P2 = [Road('소파로', _q, 22, 4, 4, _d) for _q, _d in (part(SOPA, _hp, 0, _ip + 1), part(SOPA, _hp, _ip, len(SOPA)))]
R_3 = Road('소월로3길', S3, 14, 2.6, 2, {0: 26.0, 1: 27.2, 2: 28.8, 3: 30.6, 4: 32.2, 5: 33.4, 6: 34.2, 7: 34.9, 8: 35.3, 9: 35.3, 10: 35.0, 11: 33.9, 12: 32.8, 13: 32.0}, '')
ROADS = [R_W, R_W2, R_P, R_P2, R_3]; FALL = 16
def blend(x, z):
    x, z = A1(x), A1(z); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS:
        e = r.edge(P); d = np.maximum(0, e); q = shapely.distance(r.line, P); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    k = np.minimum(1, np.minimum(np.hypot(x - W0[0], z - W0[1]), np.hypot(x - P0[0], z - P0[1])) / 26); w = sm(1 - (d0 - 1.5) / FALL) * sm(k); return n + (num / den - n) * w, w      # 서울역앞 길과 만나는 끝은 지금 땅 그대로
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
outer = lambda x, z: blend(x, z)[0]
OLDR = [(LineString([(-6539.9, -238.5), (-6554.4, -179.9), (-6576.7, -115.6)]), 20), (LineString([(-6576.7, -115.6), (-6508.5, -84.3), (-6459.7, -50.2), (-6410.9, -16), W0]), 15), (LineString([(-6539.9, -238.5), (-6460, -248.2), (-6411.2, -254), (-6362.5, -259.8), (-6313.8, -265.2), (-6265, -270.5), P0]), 16)]      # 이미 있던 길(폭/2 + 보도)
OLDB = unary_union([l.buffer(w) for l, w in OLDR])
def near(x, z): P = shapely.points(A1(x), A1(z)); return np.min([np.maximum(0, r.edge(P)) for r in ROADS] + [np.maximum(0, shapely.distance(l, P) - w) for l, w in OLDR], axis=0)
OUT = lambda x, z: outer(x, z) + .06 + .39 * sm(1 - near(x, z) / 5)      # 길가는 보도 윗면, 숲 쪽은 원래 땅 바로 위

# ══ 부지 ══
cut = unary_union([r.buf() for r in ROADS] + [OLDB]).buffer(.02)
HULLA = PG((-6539.9, -238.5), (-6411, -254), (-6313.8, -265), *SOPA[:8], *S3[::-1], *SOWOL[:7][::-1], (-6459.7, -50.2), (-6576.7, -115.6))
SA = Polygon(big(big(HULLA.difference(cut)).buffer(-1.5).buffer(1.5)).exterior.simplify(.12))      # 백범광장
SA2 = None
# 성곽(맵 에디터의 한양도성 성곽 울타리) — 유적전시관 동쪽 끝에서 N서울타워 옆 성곽까지
WALL = [(-5540, 259.5), (-5505, 250), (-5470, 231), (-5425, 197), (-5400, 172), (-5372, 142), (-5352, 142.5), (-5328, 158), (-5290, 186), (-5262, 205), (-5242, 229), (-5222, 255), (-5206, 291), (-5193, 321), (-5179, 339.5), (-5165.4, 352.6)]
_wl = curve(WALL, 4); _wr = substring(_wl, _wl.project(Point(-5322, 162)), _wl.length)
_of = _wr.parallel_offset(6.2, 'left') if _wr.parallel_offset(6.2, 'left').distance(Point(-5270, 180)) < _wr.parallel_offset(6.2, 'right').distance(Point(-5270, 180)) else _wr.parallel_offset(6.2, 'right')
_oc = list(_of.coords); _oc = _oc if _oc[0][0] < _oc[-1][0] else _oc[::-1]
CLIMB = [(-5508, 244), (-5488, 232), (-5472, 217), (-5463, 200), (-5470, 178), (-5473, 158), (-5464, 141), (-5446, 128), (-5437, 112), (-5433, 95), (-5414, 84), (-5394, 80), (-5374, 82), (-5362, 94), (-5354, 114), (-5340, 136)] + [tuple(LineString(_oc).interpolate(d).coords[0]) for d in np.arange(4, LineString(_oc).length - 20, 15)] + [(-5164.6, 343.3), (-5157.6, 350.9)]      # 계단길
TOWER = PG((-5160.8, 352.7), (-5155.4, 347.9), (-5135.1, 370.6), (-5123, 380), (-5111, 379), (-5090, 420), (-5079, 483), (-5140.3, 375.6)).buffer(.3)
_hc = curve(CLIMB, 4)
_t = open(ROOT + 'namsan_ground_data.js', encoding='utf8').read(); _t = json.loads(_t[_t.index('= {') + 2:_t.rindex('}') + 1]); TWR = Polygon([(_t['fit'][0] + _t['fit'][2] * a, _t['fit'][1] + _t['fit'][2] * b) for a, b in _t['edge']]).buffer(0)      # N서울타워 GLB 둘레
RIDGE = unary_union([substring(_hc, 0, _hc.length).buffer(44), LineString(WALL).buffer(40)]).intersection(PG((-5700, -100), (-5166, -100), (-5146, 340), (-5152, 372), (-5158, 420), (-5700, 420))).difference(TWR.buffer(.25))
HULLB = PG(*S3[1:], *SOPA[7:13], (-5690, 60), (-5668, 110), (-5640, 150), (-5606, 178), (-5560, 190), (-5530, 200), (-5530, 300), (-5600, 296), (-5650, 300), (-5690, 330), (-5706, 380), (-5712, 440), (-5716, 510), *SOWOL[7:18][::-1])
SB = Polygon(big(big(unary_union([HULLB, RIDGE]).difference(cut).difference(TWR.buffer(.25))).buffer(-1.5).buffer(1.5)).exterior.simplify(.12))      # 위 광장 ~ 도서관 ~ 유적전시관 ~ 오름길
SITES = dict(a=SA, b=SB)
if __name__ == '__main__':
    import sys; sys.path.insert(0, '/home/claude/work'); import cv2; from ov import view
    def ex(im, f):
        pl = lambda g, c, w=2: [cv2.polylines(im, [np.int32([f(p) for p in (q.exterior if q.geom_type == 'Polygon' else q).coords])], q.geom_type == 'Polygon', c, w) for q in getattr(g, 'geoms', [g])]
        for r in ROADS: pl(r.core(), (0, 255, 255), 1); pl(r.buf(), (0, 160, 255), 1)
        pl(SA, (0, 0, 255)); pl(SB, (0, 0, 255)); pl(LineString(WALL), (255, 0, 255), 3); pl(curve(CLIMB), (255, 255, 0), 2)
    view((-6620, -420, -5020, 620), 1.1, out='/home/claude/work/lay.jpg', roads=False, grid=100, extra=ex)
    for r in ROADS: d = np.arange(0, r.L, 5); g = np.abs(np.diff(r.f(d)) / 5); print(r.name, round(r.L), '최대 기울기', round(float(g.max()), 3))
    d = np.arange(0, _hc.length, 12); print([(round(p.x), round(p.y), round(float(nat(p.x, p.y)[0]), 1)) for p in [_hc.interpolate(v) for v in d]])
