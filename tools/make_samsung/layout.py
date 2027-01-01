# 금호삼성래미안·둘레 주택가·하나아파트 배치. 높이는 게임 raw(우리집 = 0), 점은 px.py(스카이뷰 px). 지붕은 houses.txt
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
E = D
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 400.0, 950.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 이 구역을 만들기 전 게임 지형(하이베르 포함)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p); R1 = r1_
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q))
# ── 길 ── 마디: ('r', raw)는 그대로 두는 길의 끝. 금호사거리와 독서당로는 실제 자리(스카이뷰)로 옮긴다
def split(a, b, c, t): a, b, c = map(np.array, (a, b, c)); m = bz(a, b, c, t); return r1_(m), r1_(a + (c - a) * t), r1_(c + (b - c) * t)
r = lambda p: ('r', p)
N0, NS, NW_, NE9 = (205.7, 655.9), (10.0, 1702.0), (-316.2, 1094.6), (1130.7, 490.8)      # 금호로 북쪽·남쪽 끝, 독서당로 서쪽·동쪽 끝
M55, N57 = (630.5, 993.5), (662.8, 965.8)               # 55길 고가·아래 차로가 모이는 마디, 57길 남쪽 마디
_51 = ((280.2, 706.0), (333.0, 724.8), (296.1, 720.3)); JF, _f1, _f2 = split(*_51, .58)      # 51길 북쪽 길에서 안길이 갈라지는 자리
JX, JP, JA, JK, JE, JG = (265, 1200), (328, 550), (326, 723), (358, 1211), (1087, 895), (1190, 832); J4, J5 = (488, 729), (482, 765)
class Road:                                             # 마디 사이 가운데를 지나는 부드러운 길. J = 갈림길이라 꼭 지나야 하는 마디 번호
    def __init__(s, name, nodes, W, lanes, J=(), ex=''):
        s.name, s.lanes, s.ex = name, lanes, ex; N = [np.array(r1_(n[1]) if n[0] == 'r' else r1_(D(*n)), float) for n in nodes]; n = len(N); J = {0, n - 1, *J}; s.segs = []; ks = sorted(J); s.wi = []; s.N = N
        for a, b in zip(ks, ks[1:]):
            if b - a == 1: s.segs.append((r1_(N[a]), r1_(N[b]), None)); s.wi.append(a); continue
            m = [N[a]] + [(N[i] + N[i + 1]) / 2 for i in range(a + 1, b - 1)] + [N[b]]
            for i in range(len(m) - 1): s.segs.append((r1_(m[i]), r1_(m[i + 1]), r1_(N[a + 1 + i]))); s.wi.append(a + 1 + i)
        s.W = [W(i) if callable(W) else W for i in s.wi]; s.w, s.sw = s.W[-1]; mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); pt = [np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.parts = [(LineString(q), a / 2 + b) for q, (a, b) in zip(pt, s.W)]
        k = max(2, round(s.L / 28)); d = np.linspace(0, s.L, k + 1); q = np.array([s.line.interpolate(v).coords[0] for v in d]); h = nat(q[:, 0], q[:, 1]); s.f = PchipInterpolator(d, h)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return np.min([shapely.distance(l, P) - h for l, h in s.parts], axis=0)
    def buf(s, m=0): return unary_union([l.buffer(h + m) for l, h in s.parts])
R_G = Road('금호로', [r(N0), (250, 283), (274, 350), (303, 430), (320, 500), JP, (332, 610), (332, 665), JA, (318, 820), (308, 900), (299, 980), (290, 1070), JX], lambda i: (25, 6) if i < 3 else (25, 8), 6, (1, 5, 8))
R_G2 = Road('금호로 남쪽', [r(r1_(D(*JX))), (243, 1320), (190, 1440), r((120, 1560)), r(NS)], (25, 8), 6)
R_DW = Road('독서당로 서쪽', [r(r1_(D(*JX))), (130, 1188), (-60, 1176), r((-90, 1180)), r(NW_)], lambda i: (30, 9), 8)
R_D = Road('독서당로', [r(r1_(D(*JX))), JK, (440, 1214), (530, 1205), (590, 1190), (660, 1157), (740, 1113), (820, 1064), (900, 1012), (1000, 950), JE, JG, (1300, 762), (1400, 700), (1500, 640), (1610, 570), (1730, 480), (1848, 350), r((1092, 668)), r(NE9)], (30, 6), 8, (1, 10, 11))
R_51 = Road('독서당로51길', [r(JF), (410, 345), (423, 395), (438, 428), (454, 465), (467, 500), (478, 530), (487, 562), (492, 600), (495, 650), (491, 700), J4, J5, (475, 800), (462, 830), (451, 860), (438, 890), (421, 925), (405, 962), (390, 1000), (379, 1040), (372, 1080), (366, 1120), (361, 1160), JK], (7.5, 1.2), 2, (11, 12))
R_5E = Road('독서당로51길 옹벽 옆길', [J5, (513, 790), (511, 830), (506, 860), (496, 900), (486, 950), (478, 1000), (470, 1040), (462, 1078)], (6, 1.15), 1)
R_C4 = Road('금호로~51길 가로길', [JA, (400, 727), J4], (4.8, 1.15), 1)
R_JE = Road('독서당로55길 남쪽 끝', [r(M55), (1076, 850), JE], (18, 2), 4)
R_57 = Road('독서당로57길 남쪽 끝', [r(N57), r((688, 974)), JG], (9, 2), 2)
R_PK = Road('금동어린이공원 남쪽 골목', [r((197.0, 863.0)), r((222, 860)), JP], (6, 1.2), 1)
BIG = [R_G, R_G2, R_DW, R_D]; TOWN = [R_51, R_5E, R_C4, R_JE, R_57, R_PK]; ROADS = BIG + TOWN
def _flat(q):                                           # 골목이 큰길에 닿는 어귀: 큰길 보도 끝까지는 큰길 높이 그대로(보도가 꺼지지 않게)
    f0, g0 = q.f, []
    for d0 in (0, q.L):
        p = q.line.interpolate(d0); r_ = min(BIG, key=lambda b: b.line.distance(p))
        if r_.line.distance(p) < .6: g0.append((d0, float(r_.h(p.x, p.y)), r_.w / 2 + r_.sw + 1))
    if g0:
        def f(v):
            v = np.asarray(v, float); h = f0(v)
            for d0, H, L0 in g0: h = H + (h - H) * sm((np.abs(v - d0) - L0) / 26)
            return h
        q.f = f
for q in TOWN: _flat(q)
# 그대로 두는 둘레 길(부지에서 뺄 것)
_g = json.load(open(os.path.join(HERE, 'keep_roads.json'))); KEEP = [(LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)]), h) for a, b, c, h in _g]; KEEPB = unary_union([l.buffer(h) for l, h in KEEP])
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
def _rings(f): q = _load(f); f_ = q['fit']; return unary_union([Polygon([(f_[0] + f_[2] * t, f_[1] + f_[2] * u) for t, u in w]).buffer(0) for w in [q['edge']] + q.get('rings', [])])
OTH = unary_union([_rings('byeoksan_ground_data.js'), _rings('hiriver_ground_data.js')])
FALL = 14; ENDS = (N0, NS, NW_, NE9, N57, JF, (197.0, 863.0))
def blend(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: d = np.maximum(0, q.edge(P)); e = shapely.distance(q.line, P); w = (1 / (np.minimum(1, e / (q.w / 2 + q.sw)) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL)
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 4) / 22)
    w = w * sm(np.where(shapely.contains_xy(OTH, x, z), 0, shapely.distance(OTH, P)) / 7); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 금호로·독서당로·55길·51길 사이의 블록들과 금호로 서쪽 틈
_all = Polygon([tuple(p) for p in R_G.line.coords] + [tuple(p) for p in R_D.line.coords if p[0] < D(*JE)[0]] + [M55, (601, 979.5), (549, 932), (483, 873), (436, 832.5), (390.1, 792.9), (350.1, 758), (333, 724.8), JF, (280.2, 706), (247.4, 677.9), (230.6, 664.1)]).buffer(0)
_west = Polygon([D(250, 290), D(331, 580), D(330, 545), (200, 862), (200, 720)]).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB, OTH.buffer(.03)])
_bl = [Polygon(g.exterior).simplify(.08) for q in (_all, _west) for g in geoms(q.difference(_cut).buffer(-.4).buffer(.4), 60)]
SITE = unary_union(_bl); BLOCKS = _bl
at = lambda x, y: next((g for g in _bl if g.contains(Point(D(x, y)))), None)
RZ = G_((606, 458), (590, 490), (568, 510), (546, 520), (542, 545), (506, 556), (512, 600), (521, 640), (529, 668), (516, 706), (510, 742), (524, 775), (525, 800), (519, 860), (509, 900), (499, 950), (491, 1000), (483, 1040), (476, 1092), (480, 1126), (600, 1134), (616, 1180), (1150, 870), (900, 560), (640, 430)).intersection(SITE)      # 래미안 단지
RZ = max(geoms(RZ), key=lambda q: q.area)
# ── 집 ──
def houses():
    o = []; g = None
    for l in open(os.path.join(HERE, 'houses.txt'), encoding='utf8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        if l[0] == '@': g = l[1:]; continue
        t = l.split(); nm = t.pop()[1:] if t[-1][0] == '#' else ''; c = t.pop()
        if t[0] == 'P': P = [tuple(map(float, q.split(','))) for q in t[1:]]
        else: a, b, c_, d = map(float, t); P = [(a, b), (c_, b), (c_, d), (a, d)]
        o.append(dict(g=g, p=Polygon(D_(*P)).buffer(0), roof=c[0], nf=int(c[1:]), nm=nm))
    return o
HS = houses(); _rb = unary_union([q.buf(.12) for q in ROADS] + [KEEPB])
for i, h in enumerate(HS):                              # 길에 걸친 곳은 깎고, 겹친 곳은 뒤엣것을 깎는다
    q = h['p']; q0 = q.area; q = q.difference(_rb)
    for w in HS[:i]:
        if w['p'].intersects(q): q = q.difference(w['p'].buffer(.12, join_style=2))
    q = max(geoms(q, .5) or [Polygon()], key=lambda v: v.area); q = q.buffer(-.6, join_style=2).buffer(.6, join_style=2).simplify(.35); q = max(geoms(q, .5) or [Polygon()], key=lambda v: v.area); h['cut'] = 1 - q.area / q0; h['p'] = Polygon(q.exterior) if q.area else q
HS = [h for h in HS if h['p'].area > 18]
HN = {h['nm']: h for h in HS if h['nm']}
if __name__ == '__main__':
    for q in ROADS: print(q.name, round(q.L), [round(dist(a, b)) for a, b, _ in q.segs], [round(float(q.f(v)), 1) for v in np.linspace(0, q.L, 7)])
    print('블록', [round(g.area) for g in _bl], '집', len(HS)); print('많이 깎인 집', [(i, h['nm'], h['g'], round(h['cut'], 2)) for i, h in enumerate(HS) if h['cut'] > .15]); print('부지 밖', [(i, h['nm']) for i, h in enumerate(HS) if h['p'].difference(SITE).area > 1])
    from PIL import Image, ImageDraw
    im = Image.open('/home/claude/rm/sat.png').convert('RGB'); g = ImageDraw.Draw(im, 'RGBA'); f = lambda c: [P_(*q[:2]) for q in c]
    for q in ROADS:
        for l, h in q.parts: g.polygon(f(l.buffer(h, cap_style=2).exterior.coords), fill=(255, 220, 0, 70))
        for (l, h), (w, s) in zip(q.parts, q.W): g.polygon(f(l.buffer(w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 60)); c = f(l.coords)[0]; g.ellipse([c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3], fill=(0, 255, 255))
    for q in _bl: g.line(f(q.exterior.coords), fill=(0, 255, 80), width=2)
    for i, h in enumerate(HS): g.line(f(h['p'].exterior.coords), fill=(255, 0, 255), width=2); c = P_(h['p'].centroid.x, h['p'].centroid.y); g.text((c[0] - 6, c[1] - 5), str(i), fill=(255, 255, 255))
    im.crop((150, 150, 1750, 1385)).save('/home/claude/rm/plan.png')
