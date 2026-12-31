# 성동고등학교·신당초·둘레 주택가 배치. 높이는 게임 raw(우리집 = 0), 점은 px.py(스카이뷰 px). 지붕은 houses.txt
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
E = D; KP = K
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -290.0, -1610.0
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
U_ = lambda f, *q: Polygon([D(*f(*p)) for p in q]).buffer(0)      # 돌린 좌표 다각형
UL = lambda f, *q: LineString([D(*f(*p)) for p in q])
UB = lambda f, a, b, c, d: U_(f, (a, b), (c, b), (c, d), (a, d))
# ── 길 ── 마디: ('r', raw)는 그대로 두는 길의 끝. 하이베르가 만든 길은 88가길 동쪽 끝만 실제 자리로 조금 옮긴다
NK = (-82.7, -1846.1)                                   # 퇴계로×난계로
P1, P2, P3, PW = r1_(D(1026, 354)), r1_(D(905, 318)), r1_(D(786, 303)), (-627.9, -1931.8)      # 퇴계로(가운뎃줄을 실제 자리로 옮긴 마디): 90길, 마장로 갈래, 88길
NE_, J90, JIN = (-32.9, -1740.0), (-320.9, -1327.3), (-375.3, -1303.4)      # 난계로×44길, 하이베르 90길 마디, 다산로36가길 마디
H29 = ((-457.5, -1269.5), (-417.1, -1286.8), (-438.0, -1278.6)); J11 = r1_(bz(*H29, .5))
def split(a, b, c, t): a, b, c = map(np.array, (a, b, c)); m = bz(a, b, c, t); return r1_(m), r1_(a + (c - a) * t), r1_(c + (b - c) * t)
_n0 = ((-9.1, -1400.4), (3.0, -1579.2), (-41.1, -1501.9)); NN, _nc1, _nc2 = split(*_n0, .80)      # 난계로×42길
r = lambda p: ('r', p)
J1, J2, J3, J4, J5, J6, J7, J8 = (997, 528), (893, 940), (856, 1055), (842, 1197), (765, 465), (473, 972), (531, 887), FS(355, 351)
J9, JT = FF(338, 8), FF(424, 10); J10, J12, J13 = FG(-20, 337), FG(119, 337), (618, 1008); HE = (-100.9, -1469.1); H50, H44 = (-188.8, -1447.7), (-141.1, -1432.3)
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
R_90 = Road('퇴계로90길', [r(P1), (1010, 452), J1, (985, 582), (970, 640), (955, 700), (940, 760), (926, 818), (908, 880), J2, (880, 990), J3, (857, 1112), (846, 1155), J4, (858, 1238), (874, 1283), (897, 1336), (912, 1388), r(J90)], (8, 1.5), 2, (2, 9, 11, 14), 'school')
R_44E = Road('다산로44길 동', [J1, FN(90, 3), FN(180, 3), FN(270, 2.5), FN(360, 2.5), FN(425, 4), r(NE_)], (8, 1.6), 2, (), 'school')
R_44W = Road('다산로44길 서', [J1, FA(200, 2), FA(140, 2), FA(70, 2), J5], (8, 1.8), 2)
R_88N = Road('퇴계로88길 북', [r(P3), (780, 350), (772, 410), J5], (8, 2), 2)
R_88 = Road('퇴계로88길', [J5, (722, 532), (690, 585), (655, 643), (621, 690), (602, 730), (584, 768), (568, 806), (546, 850), J7, (505, 928), J6], (8, 1.5), 2, (9,))
R_42 = Road('다산로42길', [J7, (560, 894), (620, 904), (712, 914), (800, 926), J2, FS(130, 351), FS(200, 351), FS(280, 351), J8, FS(420, 348), FS(500, 346), FS(552, 341), FS(588, 333), r(NN)], (7.5, 1.5), 2, (5, 9), 'school')
R_88G = Road('퇴계로88가길', [J6, FW(50, 3.5), J13, FW(210, 3), FW(300, 3), J3, FF(70, 6), FF(140, 6), FF(210, 6), FF(275, 6), J9, JT, r(HE)], lambda i: (6, 1.2) if i < 6 else (6.6, 1.3), 2, (2, 5, 10, 11))
R_SE = Road('세로길', [J8, (1190, 1062), J9, r(H50)], (7, 1.4), 2, (2,))
R_HT = Road('하이베르 옆길 북쪽 끝', [r(H44), JT], (8, 2), 2)
R_88B = Road('퇴계로88나길', [J6, FG(-14, 45), FG(-20, 110), FG(-20, 190), FG(-20, 270), J10, FG(-20, 400), FG(-19, 470), FG(-18, 530), FG(-10, 572), r(J11)], (8, 1.5), 2, (5,))
R_337 = Road('퇴계로88나길 가로길', [J10, FG(50, 337), J12, FG(190, 337), J4], (8, 1.5), 2, (2,))
R_IN = Road('안쪽 세로길', [J13, FG(117, 150), FG(118, 210), FG(119, 270), J12, FG(119, 400), FG(119, 470), FG(119, 530), r(JIN)], (6.8, 1.3), 2, (4,))
def raw_road(name, a, b, c, W, lanes): s = Road(name, [r(a), r(b)], W, lanes); s.segs = [(r1_(a), r1_(b), r1_(c))]; q = LineString([bz(a, b, c, t) for t in np.linspace(0, 1, 24)]); s.line = q; s.L = q.length; s.parts = [(q, W[0] / 2 + W[1])]; d = np.linspace(0, s.L, max(3, round(s.L / 28) + 1)); p = np.array([q.interpolate(v).coords[0] for v in d]); s.f = PchipInterpolator(d, nat(p[:, 0], p[:, 1])); return s
R_T1 = raw_road('퇴계로', NK, P1, (-160, -1877), (25, 13), 6); R_T2 = raw_road('퇴계로', P1, P2, tuple((np.array(P1) + P2) / 2 + (1, -1)), (25, 13), 6); R_T3 = raw_road('퇴계로', P2, P3, tuple((np.array(P2) + P3) / 2 + (0, -1)), (25, 13), 6); R_T4 = raw_road('퇴계로', P3, PW, (-510, -1945.3), (25, 13), 6)
R_N1 = raw_road('난계로', _n0[0], NN, _nc1, (25, 10), 6); R_N2 = raw_road('난계로', NN, _n0[1], _nc2, (25, 10), 6)
R_36 = raw_road('다산로36가길', H29[0], J11, split(*H29, .5)[1], (11, 4), 2); R_36B = raw_road('다산로36가길', J11, H29[1], split(*H29, .5)[2], (11, 4), 2)
BIG = [R_T1, R_T2, R_T3, R_T4]; NAN = [R_N1, R_N2]; TOWN = [R_90, R_44E, R_44W, R_88N, R_88, R_42, R_88G, R_SE, R_HT, R_88B, R_337, R_IN]; ROADS = BIG + NAN + TOWN + [R_36, R_36B]; RD = {q.name: q for q in ROADS}
# 그대로 두는 둘레 길(부지에서 뺄 것): 난계로 나머지, 하이베르 90길·옆길·36가길
_kp = [((-32.9, -1740), (-26.1, -1725.6), None, 22.5), ((-26.1, -1725.6), (3, -1579.2), (31.7, -1655.2), 22.5), ((-82.7, -1846.1), (-32.9, -1740), None, 22.5), ((7.8, -1302.8), (-9.1, -1400.4), (8.6, -1351.6), 22.5), ((-417.1, -1286.8), (-375.3, -1303.4), (-396.2, -1295), 9.5), ((-375.3, -1303.4), (-320.9, -1327.3), (-354.4, -1311.7), 9.5), ((-100.9, -1469.1), (-70.2, -1467.2), (-89.7, -1468.3), 6.85),
       ((-320.9, -1327.3), (-286.8, -1317.1), (-300.1, -1324.5), 7.7), ((-286.8, -1317.1), (-259.7, -1303.5), (-273.6, -1309.8), 7.7), ((-259.7, -1303.5), (-231.8, -1301.7), (-245.7, -1297.2), 7.7), ((-231.8, -1301.7), (-203.9, -1312.6), (-217.9, -1306.1), 7.7), ((-203.9, -1312.6), (-177.5, -1323.4), (-190, -1319), 7.7), ((-177.5, -1323.4), (-155.2, -1327), (-164.9, -1327.9), 7.7), ((-155.2, -1327), (-137.1, -1331.2), (-145.4, -1326.2), 7.7), ((-137.1, -1331.2), (-125.9, -1343.9), (-128.7, -1336.2), 7.7), ((-125.9, -1343.9), (-125.9, -1360.6), (-123.1, -1351.6), 7.7), ((-125.9, -1360.6), (-132.6, -1382.2), (-128.7, -1369.7), 7.7), ((-132.6, -1382.2), (-138.5, -1407.3), (-136.5, -1394.7), 7.7), ((-138.5, -1407.3), (-141.1, -1432.3), (-140.4, -1419.8), 7.7),
       ((-320.9, -1327.3), (-302.6, -1344.5), (-314.8, -1337.3), 7.7), ((-302.6, -1344.5), (-273.6, -1361.3), (-290.3, -1351.6), 7.7), ((-273.6, -1361.3), (-240.2, -1381.5), (-256.9, -1371.1), 7.7), ((-240.2, -1381.5), (-190, -1411.5), (-223.4, -1392), 7.7), ((-190, -1411.5), (-188.8, -1447.7), (-189.4, -1436.5), 7.25)]
KEEP = [(LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)]), h) for a, b, c, h in _kp]; KEEPB = unary_union([l.buffer(h) for l, h in KEEP])
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
def _rings(f): q = _load(f); f_ = q['fit']; return unary_union([Polygon([(f_[0] + f_[2] * t, f_[1] + f_[2] * u) for t, u in w]).buffer(0) for w in [q['edge']] + q.get('rings', [])])
OTH = _rings('hyver_ground_data.js')
FALL = 14; ENDS = (NK, PW, NE_, J90, JIN, HE, H50, H44, H29[0], H29[1], _n0[0], _n0[1], P2)
def blend(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: d = np.maximum(0, q.edge(P)); e = shapely.distance(q.line, P); w = (1 / (np.minimum(1, e / (q.w / 2 + q.sw)) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL)
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 4) / 22)
    w = w * sm(np.where(shapely.contains_xy(OTH, x, z), 0, shapely.distance(OTH, P)) / 7); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 큰길·하이베르·88길 사이의 블록들
_all = Polygon([P3, P2, P1, NK, NE_, (-26.1, -1725.6), (12, -1650), (3, -1579.2), NN, D(1490, 1150), D(1396, 1172), HE, D(*JT), H44, (-138.5, -1407.3), (-132.6, -1382.2), (-125.9, -1360.6), (-125.9, -1343.9), (-137.1, -1331.2), (-155.2, -1327), (-177.5, -1323.4), (-203.9, -1312.6), (-231.8, -1301.7), (-259.7, -1303.5), (-286.8, -1317.1), J90, JIN, (-417.1, -1286.8), J11] + [tuple(p) for p in list(R_88B.line.coords)[::-1]] + [tuple(p) for p in list(R_88.line.coords)[::-1]] + [tuple(p) for p in list(R_88N.line.coords)[::-1]]).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB, OTH.buffer(.03)])
_bl = [Polygon(g.exterior).simplify(.08) for g in geoms(_all.difference(_cut).buffer(-.4).buffer(.4), 60)]
SITE = unary_union(_bl); BLOCKS = _bl
at = lambda f, u, v: next((g for g in _bl if g.contains(Point(D(*f(u, v))))), None)
B_SCH = at(FS, 200, 260)
# ── 집 ──
def houses():
    o = []; f = g = None
    for l in open(os.path.join(HERE, 'houses.txt'), encoding='utf8'):
        l = l.split('  //')[0].strip()
        if not l or l[0] == '#': continue
        t = l.split()
        if l[0] == '@': g = t[0][1:]; f = fr(*map(float, t[1:4])); continue
        nm = t.pop()[1:] if t[-1][0] == '#' else ''; c = t.pop()
        if t[0] == 'P': P = [tuple(map(float, q.split(','))) for q in t[1:]]
        else: a, b, c_, d = map(float, t); P = [(a, b), (c_, b), (c_, d), (a, d)]
        o.append(dict(g=g, p=Polygon([D(*f(*q)) for q in P]).buffer(0), roof=c[0], nf=int(c[1:]), nm=nm))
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
    im = Image.open('/home/claude/sd/ph/sat.png').convert('RGB'); g = ImageDraw.Draw(im, 'RGBA'); f = lambda c: [P_(*q[:2]) for q in c]
    for q in ROADS:
        for l, h in q.parts: g.polygon(f(l.buffer(h, cap_style=2).exterior.coords), fill=(255, 220, 0, 70))
        for (l, h), (w, s) in zip(q.parts, q.W): g.polygon(f(l.buffer(w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 60)); c = f(l.coords)[0]; g.ellipse([c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3], fill=(0, 255, 255))
    for q in _bl: g.line(f(q.exterior.coords), fill=(0, 255, 80), width=2)
    for i, h in enumerate(HS): g.line(f(h['p'].exterior.coords), fill=(255, 0, 255), width=2); c = P_(h['p'].centroid.x, h['p'].centroid.y); g.text((c[0] - 6, c[1] - 5), str(i), fill=(255, 255, 255))
    im.crop((440, 260, 1580, 1600)).save('/home/claude/sd/plan.png')
