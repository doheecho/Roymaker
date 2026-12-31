# 청구이편한세상(101~115동)·단지 상가와 둘레 길(청구로 서쪽·청구로4길·다산로32길·34길·36길 북서쪽) 배치. 높이는 게임 raw(우리집 = 0), 점은 px.py
import json, os, re, shapely.affinity, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import D, D_, P_, K as KP, A0
E = D
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -1050.0, -1010.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 이 단지를 만들기 전 게임 지형(예전 길·신당푸르지오 포함)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
R1 = r1_
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
# ── 길 ── 그대로 두는 마디: 청구역 쪽 A1, 푸르지오 청구로 시작 W0, 36길 북서 끝 NC, 푸르지오가 좁힌 36길 J36
A1, W0, NC, J36 = (-1358.1, -956.1), (-942.4, -896.0), (-1083.3, -1375.8), (-696.4, -1007.9)
class Road:                                             # 마디(px 또는 ('r', raw)) 사이 가운데를 지나는 부드러운 길. J = 갈림길이라 꼭 지나야 하는 마디 번호
    def __init__(s, name, nodes, W, H, lanes, J=(), ex=''):
        s.name, s.lanes, s.ex = name, lanes, ex; N = [np.array(n[1] if n[0] == 'r' else D(*n), float) for n in nodes]; n = len(N); J = {0, n - 1, *J}; s.segs = []; ks = sorted(J); s.wi = []
        for a, b in zip(ks, ks[1:]):
            if b - a == 1: s.segs.append((r1_(N[a]), r1_(N[b]), None)); s.wi.append(a); continue
            m = [N[a]] + [(N[i] + N[i + 1]) / 2 for i in range(a + 1, b - 1)] + [N[b]]
            for i in range(len(m) - 1): s.segs.append((r1_(m[i]), r1_(m[i + 1]), r1_(N[a + 1 + i]))); s.wi.append(a + 1 + i)
        s.W = [W(i) if callable(W) else W for i in s.wi]; s.w, s.sw = s.W[-1]; mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); pt = [np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.parts = [(LineString(q), a / 2 + b) for q, (a, b) in zip(pt, s.W)]
        d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L; s.f = PchipInterpolator(d, [float(nat(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return np.min([shapely.distance(l, P) - h for l, h in s.parts], axis=0)
    def buf(s, m=0): return unary_union([l.buffer(h + m) for l, h in s.parts])
J4, J32, J34 = (672, 1132), (826, 788), (1256, 524)      # 청구로×4길, 4길×32길, 34길×36길
C_N = [('r', A1), J4, (722, 1160), (790, 1190), (870, 1228), (936, 1256), (1000, 1278), (1060, 1288), (1120, 1285), (1180, 1267), (1222, 1245), (1262, 1215), ('r', W0)]
R_C = Road('청구로 서쪽', C_N, (22, 8.5), {0: None, 1: -35.4, 3: -34.4, 5: -31.4, 7: -28.7, 9: -27.3, 12: None}, 4, (1,))
R_4 = Road('청구로4길', [J4, (716, 1035), (756, 940), (793, 860), J32, (862, 695), (907, 570), (950, 485), (1000, 402), ('r', NC)], lambda i: (13, 3.2) if i < 4 else (9, 2.4), {0: -35.4, 2: -35.6, 4: -35.7, 6: -36.2, 9: None}, 2, (4,))
R_32 = Road('다산로32·34길', [J32, (893, 818), (938, 836), (962, 815), (984, 770), (1016, 696), (1046, 632), (1085, 638), (1140, 660), (1184, 664), (1210, 612), J34], lambda i: (9, 2.4), {0: -35.7, 2: -34.9, 5: -35.6, 6: -36.0, 9: -35.8, 11: -36.3}, 2)
R_36 = Road('다산로36길 북서쪽', [('r', NC), (1140, 408), J34, (1336, 594), (1428, 674), (1472, 720), (1552, 806), (1636, 890), (1700, 953), ('r', J36)], lambda i: (13, 5) if i < 8 else (11.5, 4) if i == 8 else (11, 3.4), {0: None, 2: -36.3, 3: -35.8, 5: -34.3, 6: -32.9, 7: -31.8, 9: None}, 2, (2,))
ROADS = [R_C, R_4, R_32, R_36]; RD = {r.name: r for r in ROADS}
R_4.f = PchipInterpolator([0, *[R_4.line.project(Point(D(*p))) for p in ((756, 940), J32, (907, 570))], R_4.L], [float(R_C.h(*D(*J4))[()]), -35.6, -35.7, -36.2, float(nat(*NC)[0])])
FALL = 14; ENDS = (A1, W0, NC, J36)
def blend(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: d = np.maximum(0, r.edge(P)); q = shapely.distance(r.line, P); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL)
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 6) / 30)
    w = w * sm(np.where(shapely.contains_xy(OTH, x, z), 0, shapely.distance(OTH, P)) / 9 + np.where(d0 < 1, 1, 0) * .0); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 네 길과 신당푸르지오 블록 사이
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
def _rings(f): q = _load(f); f_ = q['fit']; return unary_union([Polygon([(f_[0] + f_[2] * t, f_[1] + f_[2] * u) for t, u in r]).buffer(0) for r in [q['edge']] + q.get('rings', [])])
OTH = _rings('prugio_ground_data.js')
R_CP = LineString([W0, (-928.6, -913.6), (-919.5, -923.5), (-910.4, -931.4), (-894.2, -937.1), (-878, -938.6), (-856.3, -937.1)])      # 신당푸르지오가 만든 청구로
_all = G_((672, 1132), (756, 940), (826, 788), (893, 818), (938, 836), (984, 770), (1046, 632), (1140, 660), (1184, 664), (1210, 612), (1256, 524), (1336, 594), (1428, 674), (1552, 806), (1745, 1000), (1757, 1008), (1740, 1034), (1670, 1040), (1500, 1060), (1420, 1080), (1366, 1086), (1360, 1200), (1262, 1215), (1120, 1285), (936, 1256))
_cut = unary_union([r.buf() for r in ROADS] + [OTH.buffer(.03), LineString([J36, (-672.8, -985.5)]).buffer(8.9), R_CP.buffer(19.53)])
_bl = [Polygon(g.exterior).simplify(.1) for g in geoms(_all.difference(_cut).buffer(-.3).buffer(.3), 60)]
B_M = max(_bl, key=lambda g: g.area); BLOCKS = [B_M]; SITE = B_M
# ── 동 ── reg.json = 스카이뷰 지붕에 맞춘 값(원본 px 자리, 돌림, 길이·폭 배율), footprint.json = 1층 둘레(원본 px)
REGP = json.load(open(os.path.join(HERE, 'reg.json'))); FPR = {k: Polygon([(A0[0] + .526527 * x, A0[1] + .526527 * y) for x, y in v]).buffer(0) for k, v in json.load(open(os.path.join(HERE, 'footprint.json'))).items()}
AX = {k: (26 if int(k) < 114 else 44) for k in REGP}
def dl(k, x, z):                                        # 동 GLB 안 자리(m) → raw
    p = REGP[k]; th = radians(AX[k]); t = th - p[2]; u, w = (x * cos(t) + z * sin(t)) * p[3], (-x * sin(t) + z * cos(t)) * p[4]; return (A0[0] + .526527 * p[0] + S * (u * cos(th) - w * sin(th)), A0[1] + .526527 * p[1] + S * (u * sin(th) + w * cos(th)))
T1, T2, T3 = -31.0, -25.6, -30.1                        # 정문 안 큰마당 단, 107동·놀이마당 단, 상가 뒤(112·113동) 단
BASE = {'101': T1, '102': T1, '103': T1, '104': T1, '105': T1, '106': T1, '107': T2, '108': T1, '109': T1 + .2, '110': T3 - .1, '111': T1 - .7, '112': T3, '113': T3, '114': -32.2, '115': -30.7}
if __name__ == '__main__':
    for r in ROADS: print(r.name, round(r.L), [(round(dist(a, b)), w) for (a, b, _), w in zip(r.segs, r.W)])
    print([(round(g.area)) for g in _bl]); [print(k, '부지 밖', round(q.difference(SITE).area, 1), '둘레 길 높이', [round(float(v), 1) for v in outer(*np.array(q.exterior.coords)[::6].T)]) for k, q in FPR.items()]
    from PIL import Image, ImageDraw
    im = Image.open('/home/claude/ep/satb.png').convert('RGB'); g = ImageDraw.Draw(im, 'RGBA'); f = lambda c: [P_(*q) for q in c]
    for r in ROADS:
        for l, h in r.parts: g.polygon(f(l.buffer(h, cap_style=2).exterior.coords), fill=(255, 220, 0, 60))
        for (l, h), (w, s) in zip(r.parts, r.W): g.polygon(f(l.buffer(w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 60)); q = f(l.coords)[0]; g.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(0, 255, 255))
    for q in geoms(OTH): g.line(f(q.exterior.coords), fill=(255, 150, 0), width=2)
    g.line(f(SITE.exterior.coords), fill=(0, 255, 80), width=2); [g.line(f(q.exterior.coords), fill=(255, 0, 255), width=2) for q in FPR.values()]
    im.crop((520, 280, 1920, 1380)).save('/home/claude/ep/plan.png')
