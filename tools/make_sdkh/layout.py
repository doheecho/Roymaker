# 신당KCC스위첸(101~103동)·신당파인힐하나유보라(101~106동)·난계로변 주택 블록과 둘레 길. 높이는 게임 raw(우리집 = 0), 점은 px.py(브이월드 기준)
import json, os, re, shapely.affinity, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import D, D_, P_, K as KP, LL
E = D
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 90.0, -1640.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 이 블록을 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = R1 = lambda p: tuple(float(round(float(v), 1)) for v in p)
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
# ── 게임에 이미 있는 길 ── 난계로는 브이월드와 맞아 그대로 둔다. 왕십리로는 바깥선을 그대로 두고 차도만 실제 폭(8차로)으로 넓힌다
def line3(*seg): return LineString(np.vstack([np.array([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 15)])[(0 if i == 0 else 1):] for i, (a, b, c) in enumerate(seg)]))
JN, K1, K2, J10, J42 = (-82.7, -1846.1), (-32.9, -1740), (-26.1, -1725.6), (3, -1579.2), (-11.6, -1547.3)
NAN = line3((JN, K1, None), (K1, K2, None), (K2, J10, (31.7, -1655.2)), (J10, J42, (-5.8, -1563.7)), (J42, (-9.1, -1400.4), (-34.7, -1481.6)))
WS = LineString([JN, (220.6, -1828.5)]); HN_, HW_ = 22.5, 27.5      # 난계로·왕십리로 가운데에서 보도 바깥선까지
WSR = (40, 7.5, 8)                                      # 왕십리로 차도 폭·보도·차로
class Road:                                             # 마디(px 또는 ('r', raw)) 사이 가운데를 지나는 부드러운 길
    def __init__(s, name, nodes, w, sw, H, lanes, ex=''):
        s.name, s.lanes, s.ex, s.w, s.sw = name, lanes, ex, w, sw; N = [np.array(n[1] if n[0] == 'r' else D(*n), float) for n in nodes]; n = len(N); m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, n - 2)] + [N[-1]]
        s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(N[1 + i])) for i in range(len(m) - 1)]; s.line = line3(*s.segs); s.L = s.line.length; h = w / 2 + sw; s.half = h
        if H: d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L; s.f = PchipInterpolator(d, [float(nat(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.half + m)
R10 = Road('난계로10길', [('r', J10), (140, 1022), (190, 1018), (240, 1036), (298, 1066), (345, 1084), (388, 1080), (432, 1052), (480, 1024), (525, 1020), (566, 1056), (590, 1112), (644, 1152), (652, 1216)], 11.5, 2.3,
           {0: None, 1: -24.3, 3: -23.2, 5: -21.3, 7: -19.4, 9: -17.2, 11: -14.6, 12: -13.7, 13: -14.2}, 2, 'kind: "school", ')
R39 = Road('왕십리로39길', [('r', R1(WS.interpolate(WS.project(Point(D(688, 240)))).coords[0])), (692, 330), (712, 430), (732, 520), (746, 610), (757, 690), (768, 765), (786, 860)], 8.5, 1.6, None, 2)
ROADS = [R10]; FALL = 11
def blend(x, z):                                        # 난계로10길만 새 높이. 나머지 길은 게임 높이 그대로
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); d = np.maximum(0, shapely.distance(R10.line, P) - R10.half)
    w = sm(1 - (d - 1.2) / FALL) * sm((shapely.distance(NAN, P) - 12) / 16)
    w = w * np.where(d < .6, 1, sm(shapely.distance(PARK, P) / 5)); return n + (R10.h(x, z) - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── A = 하나유보라 + 서쪽 주택, B = KCC스위첸
def _rings(f): s = open(ROOT + f, encoding='utf8').read(); q = json.loads(s[s.index('= ') + 2:].strip().rstrip(';')); f_ = q['fit']; return unary_union([Polygon([(f_[0] + f_[2] * t, f_[1] + f_[2] * u) for t, u in r]).buffer(0) for r in [q['edge']] + q.get('rings', [])])
PARK = _rings('muhakbong_ground_data.js')
_cut = unary_union([NAN.buffer(HN_), WS.buffer(HW_), R10.buf(), PARK.buffer(.05)])
_cl = lambda g: max((Polygon(q.exterior).simplify(.1) for q in geoms(g.difference(_cut).buffer(-.4).buffer(.4), 60)), key=lambda q: q.area)
A_ = _cl(G_((-90, 250), (561, 285), (561, 418), (549, 430), (549, 700), (547, 985), (560, 1000), (560, 1060), (400, 1100), (60, 1020), (110, 800), (60, 600), (-120, 300)))
B_ = _cl(G_((60, 1040), (300, 1030), (560, 1020), (640, 1060), (665, 1200), (640, 1238), (618, 1246), (470, 1330), (250, 1410), (130, 1450), (90, 1450), (20, 1400), (20, 1150)))
# 난계로10길 모퉁이에서 게임 보도가 끊기는 자리는 부지를 차도 옆까지 늘려 보도로 메운다
_on = lambda L, p, d: (lambda c, q: (c[0] + (q[0] - c[0]) * d / hypot(q[0] - c[0], q[1] - c[1]), c[1] + (q[1] - c[1]) * d / hypot(q[0] - c[0], q[1] - c[1])))(L.interpolate(L.project(Point(p))).coords[0], p)
GATES = [('하나유보라 정문', _on(NAN, D(150, 787), 15.8), D(173, 786.5), 22)]      # 큰길 가장자리에서 3 넘게 떨어져 시작해야 게임이 교차로로 보지 않고(보도가 양쪽 다 끊긴다) 보도만 낮춘다
_bd = NAN.buffer(HN_ + .05).difference(NAN.buffer(12.8))
CORN = _bd.intersection(R10.buf(8.6)).difference(R10.buf())
_jn = lambda g: max(geoms(unary_union([g] + [q.buffer(.06, join_style=2) for q in geoms(CORN, .5) if q.distance(g) < .5])), key=lambda q: q.area).buffer(-.03).buffer(.03)
A_, B_ = [Polygon(_jn(g).exterior) for g in (A_, B_)]
BLOCKS = [A_, B_]; SITE = unary_union(BLOCKS); OTH = PARK
# ── 동 ── reg.json = 지도 건물 윤곽에 맞춘 값(자리, 돌림, 길이·폭 배율, 좌우·앞뒤 뒤집기), footprint.json = 1층 둘레(GLB m)
REG0 = json.load(open(os.path.join(HERE, 'reg.json'))); FT = json.load(open(os.path.join(HERE, 'footprint.json')))
def dl(k, x, z): v = REG0[k]; r = radians(v['rot']); a, b = x * v['mx'] * v['sx'] * S, z * v['mz'] * v['sz'] * S; return (a * cos(r) - b * sin(r) + v['x'], a * sin(r) + b * cos(r) + v['z'])
FPR = {k: Polygon([dl(k, *p) for p in FT['HN' if k[0] == 'H' else k]]).buffer(0) for k in REG0}
def F_(k, m=0): return FPR[k].buffer(m, join_style=2)
# ── 단 높이 ──
HP, HS_, KD = -26.6, -22.8, -13.0                       # 유보라 회차로·안마당(101~104동), 105·106동 단, KCC 윗마당
BASE = {'HN101': HP, 'HN102': HP, 'HN103': HP, 'HN104': HP, 'HN105': HS_, 'HN106': HS_, 'KCC101': KD, 'KCC102': KD, 'KCC103': KD}
if __name__ == '__main__':
    print([round(g.area) for g in BLOCKS], R10.L, [round(float(v), 1) for v in R10.f(np.linspace(0, R10.L, 14))]); print({k: round(q.difference(SITE).area, 1) for k, q in FPR.items()})
    import cv2; im = cv2.imread('/home/claude/work/sky.png'); f = lambda c: np.array([P_(*q) for q in c]).round().astype(int)
    for g, c in ((A_, (0, 255, 0)), (B_, (0, 255, 0)), (PARK, (255, 120, 0)), (R10.line.buffer(R10.w / 2), (0, 200, 255)), (R10.buf(), (0, 120, 255)), (R39.line.buffer(R39.w / 2), (0, 200, 255)), (R39.buf(), (0, 120, 255)), (WS.buffer(20), (0, 200, 255)), *[(q, (255, 0, 255)) for q in FPR.values()]):
        for q in geoms(g): cv2.polylines(im, [f(q.exterior.coords)], True, c, 2)
    for d in np.arange(0, R10.L, 15): p = R10.line.interpolate(d); cv2.putText(im, f'{float(R10.f(d)):.1f}', tuple(int(v) for v in P_(p.x, p.y)), 0, .4, (255, 255, 255), 1)
    cv2.imwrite('/home/claude/work/lay.png', im[260:1468, 0:900])
