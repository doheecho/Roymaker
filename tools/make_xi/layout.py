# 금호센트럴자이·하이리버 2단지·금호2,3가동주민센터 블록 배치. 좌표는 게임 raw(m), 높이도 raw(우리집 = 0)
# px = 네이버 지도 캡처(가로 2408 기준) → 게임 도로(금호로·무수막길)에 맞춘 식. 오차 약 2
import json, os, re, subprocess, numpy as np
from math import *
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union
from shapely import prepared
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.585                                              # 모델 1m = raw 1.585 (이웃 단지와 같음)
R_ = lambda px, py: (-675.04 + .38984 * px + .00206 * py, 45.41 - .00243 * px + .37399 * py)
P_ = lambda *q: [R_(*p) for p in q]
OX, OZ = (round(v, 1) for v in R_(1150, 800)); BASE = 0.0    # 모델 원점(높이 0 = raw 0)
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: (h - BASE) / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = {k: np.array(_n[k]).reshape(_n['nz'], _n['nx']) for k in 'og'}
def bil(A, x, z):
    u = min(max((x - _n['x0']) / _n['c'], 0), _n['nx'] - 1.001); v = min(max((z - _n['z0']) / _n['c'], 0), _n['nz'] - 1.001); i, j = int(u), int(v); p, q = u - i, v - j
    return float((A[j, i] * (1 - p) + A[j, i + 1] * p) * (1 - q) + (A[j + 1, i] * (1 - p) + A[j + 1, i + 1] * p) * q)
nat = lambda x, z: bil(_G['o'], x, z)                    # 원래 지형
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
# ── 원래 있던 도로(그대로 두는 것) ──
KEEP = [((-400.5, 153.3), (-159.1, 228.2), (-311, 209), 30, 13), ((-159.1, 228.2), (7.4, 301.6), (-59, 264.3), 30, 10), ((-483.6, 227.3), (-467.2, 212.7), None, 7, 2.4), ((-467.2, 212.7), (-400.5, 153.3), None, 7, 2.4)]
# 금호로 북쪽 선 위에서 새 삼거리 점(곡선을 이 점에서 둘로 나눈다)
KB = bez(*KEEP[1][:2], KEEP[1][2], 400); _k = int(np.argmin(np.hypot(*(KB - R_(1630, 640)).T))); JT = _k / 399; J0 = tuple(round(float(v), 1) for v in KB[_k])
rr = lambda p: tuple(round(float(v), 1) for v in p)
A0 = (-483.6, 227.3); W0 = (-337.1, 546.3)               # 초등학교 앞 갈림길, 무수막길이 끊겨 있던 자리
# ── 새 도로: (이름, [(시작, 끝, 휘는 점)], 폭, 보도, 차로, 종류, [높이: 각 마디]) ──
q = lambda x, y: rr(R_(x, y))
GATE = q(1604, 962); SW = q(1143, 1495); SE_ = q(1354, 1517)
NEW = [
 ('무수막18길', [(A0, q(835, 777), q(662, 668)), (q(835, 777), q(1020, 799), q(915, 805)), (q(1020, 799), q(1190, 832), q(1110, 806)), (q(1190, 832), q(1290, 965), q(1300, 872)), (q(1290, 965), q(1240, 1160), None), (q(1240, 1160), SW, None)], 9.5, 3.5, 2, 'school', [None, 1.2, -.3, -.2, 2.6, 9.3, 15.6]),
 ('금호로 남쪽', [(J0, q(1628, 790), None), (q(1628, 790), GATE, q(1624, 890)), (GATE, q(1480, 1200), None), (q(1480, 1200), SE_, None)], 22, 6, 4, None, [None, -14.4, -11.5, -2.8, 9.0]),
 ('무수막길 동쪽', [(W0, SW, q(975, 1478)), (SW, SE_, None)], 10, 3, 2, None, [None, 15.6, 9.0])]
class Road:
    def __init__(s, name, segs, w, sw, lanes, kind, hs):
        s.name, s.segs, s.w, s.sw, s.lanes, s.kind = name, segs, w, sw, lanes, kind; pts = []; d = [0]
        for a, b, c in segs: Q = bez(a, b, c, 24); pts.append(Q if not pts else Q[1:]); d.append(d[-1] + float(np.hypot(*np.diff(Q, axis=0).T).sum()))
        s.line = LineString(np.vstack(pts)); s.d = d; s.hs = [nat(*segs[0][0]) if v is None else v for v in hs]
        from scipy.interpolate import PchipInterpolator; s.f = PchipInterpolator(d, s.hs)
    def h(s, x, z): return float(s.f(min(max(s.line.project(Point(x, z)), 0), s.d[-1])))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=1)
ROADS = [Road(*n) for n in NEW]; RD = {r.name: r for r in ROADS}
KL = [(LineString(bez(a, b, c, 40)), w, sw) for a, b, c, w, sw in KEEP]
# ── 블록 터: 둘레 도로 보도 안쪽 ──
_ring = [*bez(*KEEP[2][:2]), *bez(*KEEP[3][:2])[1:], *bez(*KEEP[0][:2], KEEP[0][2])[1:], *KB[1:_k + 1:12], J0, *list(RD['금호로 남쪽'].line.coords)[1:], *list(LineString(bez(*NEW[2][1][1])).coords)[::-1][1:], *list(RD['무수막18길'].line.coords)[::-1][1:]]
ROADBUF = unary_union([l.buffer(w / 2 + sw) for l, w, sw in KL] + [r.buf() for r in ROADS])
SITE = max(((lambda g: g.geoms if hasattr(g, 'geoms') else [g])(Polygon(_ring).buffer(0).difference(ROADBUF).buffer(-1.5).buffer(1.5))), key=lambda g: g.area).simplify(.12)
SITE = Polygon(SITE.exterior)
KEEP2 = [(LineString(bez(a, c_, k, 30)), w, sw) for a, c_, k, w, sw in KEEP + [((-497.3, 210), (-483.6, 227.3), None, 9, 4), ((-483.6, 227.3), (-479.3, 355.1), (-479.6, 282.4), 15, 5), ((-406.9, 492.9), (-337.1, 546.3), (-346.2, 528.3), 15, 5)]]
FALL = 48; sm = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1))
def road_ow(x, z):                                      # 단지 밖 땅: (길에서 이어지는 높이, 그 비중) — 비중 0이면 원래 지형
    p = Point(x, z); D3 = sorted(((max(0, r.line.distance(p) - r.w / 2 - r.sw), r) for r in ROADS), key=lambda t: t[0]); d0 = D3[0][0]
    ws = [(1 / (min(1, r.line.distance(p) / (r.w / 2 + r.sw)) + d + .2) ** 3, r) for d, r in D3]; dk = min(l.distance(p) - w / 2 - sw for l, w, sw in KEEP2)
    return sum(w * r.h(x, z) for w, r in ws) / sum(w for w, _ in ws), sm(1 - (d0 - 2) / (FALL - 4)) * sm(dk / 16)
def edge_h(x, z): o, w = road_ow(x, z); n = nat(x, z); return n + (o - n) * w + .45      # 둘레(보도 윗면) 높이 = 길 높이 + 보도 턱
# ── 단 높이 ──
D = .5                                                 # 자이 데크(101~104동 앞마당)
H1, H2 = 4.5, 7.0                                      # 하이리버 201동 단, 202동 단
GH = -11.3                                             # 정문 안길
LOT = 3.2                                              # 주민센터 앞마당
HOUSE = 14.0                                           # 무수막길 48 빌라 필로티 바닥
