# 신평화패션타운 블록(장충단로·청계천로·마장로1길·마장로 안쪽) 배치 — 높이는 게임 raw, 좌표는 카카오 스카이뷰(폭 2419px)
import json, os, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
# 게임의 청계천로(카카오 기준)와 DDP 블록이 놓은 마장로(네이버 위성 기준)가 남북으로 18쯤 어긋나 있어, 그 사이에 맞도록 남북만 12% 줄였다
KX, KZ, X0_, Z0_ = .275, .24, -2181.9, -2683.5
def D(x, y): return (X0_ + KX * x, Z0_ + KZ * y)
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return ((x - X0_) / KX, (z - Z0_) / KZ)
S = 1.55; OX, OZ = -1790.0, -2455.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['r']).reshape(_n['nz'], _n['nx'])
def outer(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p); R1 = r1_
# ── 게임에 있던 마디 ── JD 장충단로·마장로, JE 장충단로·신평화 뒷길, E9 마장로 동쪽 끝(바깥 길과 이어진다)
JD, JE, E9 = (-2004.2, -2461.6), (-2007.5, -2551.7), (-1613.1, -2322.9)
N1 = (r1_(D(1862, 0))[0], -2596.0); CGA, CGB = (-1764.0, -2596.4), (-1641.6, -2595.9)      # 청계천로 남쪽 한 토막을 N1에서 나눈다
J1, J2, J3 = [r1_(D(*p)) for p in ((1264, 809), (1597, 786), (1871, 746))]
# 마장로는 DDP 블록(tools/make_ddp)이 놓은 길을 쓴다. 북쪽 차로 한 토막만 제일평화 동쪽길이 만나는 M2에서 둘로 나눈다
M1 = (-1826.0, -2378.0); MNA, MNB, MNC = (-1697.0, -2333.5), (-1747.0, -2350.5), (-1722.0, -2338.0); MT = .7
_mx = lambda a, b, t: tuple(round(a[k] + (b[k] - a[k]) * t, 1) for k in (0, 1))
MC1, MC2 = _mx(MNA, MNC, MT), _mx(MNC, MNB, MT); M2 = _mx(MC1, MC2, MT)
class Road:
    def __init__(s, name, nodes, w, sw, lanes, ex=''):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; N = [np.array(n[1] if n[0] == 'r' else D(*n), float) for n in nodes]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(N[i + 1])) for i in range(len(m) - 1)] if len(N) > 2 else [(r1_(N[0]), r1_(N[1]), None)]
        s.line = LineString(np.vstack([np.array([bz(a, b, c if c else (np.array(a) + b) / 2, t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, (a, b, c) in enumerate(s.segs)])); s.L = s.line.length
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
r = lambda p: ('r', p)
ROADS = [
 Road('마장로1길 1', [r(N1), (1863, 480), (1864, 610), r(J3)], 17, 5, 2), Road('마장로1길 2', [r(J3), (1893, 900), (1925, 1100), (1965, 1290), r(E9)], 17, 5, 2),
 Road('신평화 뒷길', [r(JE), (770, 558), (900, 563), (992, 562), (1004, 612), (1012, 680), (1026, 770), (1050, 803), (1130, 806), r(J1)], 6.4, .6, 2),
 Road('남평화 앞길 1', [r(J1), (1400, 808), (1510, 800), r(J2)], 8, .5, 2), Road('남평화 앞길 2', [r(J2), (1700, 763), (1790, 752), r(J3)], 8, .5, 2),
 Road('맥스타일 동쪽길', [r(J1), (1264, 900), (1264, 1100), r(M1)], 8, 1.6, 2, 'oneway: 1, '), Road('제일평화 동쪽길', [r(M2), (1621, 1300), (1606, 1050), (1594, 880), r(J2)], 5.6, .3, 1, 'oneway: 1, ')]
RD = {q.name: q for q in ROADS}
KEEP = [(LineString([(-2110.3, -2596.7), (-2009.2, -2597.4), (-1886.6, -2596.2), (-1845.5, -2596.3), (-1764, -2596.4), (-1641.6, -2595.9), (-1519.1, -2596.1)]), 13.6), (LineString([(-2009.2, -2597.4), JE, JD]), 26.0), (LineString([JD, (-2026.3, -2421.5)]), 32.0)]      # 청계천로 남쪽, 장충단로
_q = lambda a, b, c: [tuple(bz(a, b, c, t)) for t in np.linspace(0, 1, 16)]
MJ = _q(JD, (-1915, -2429), (-1950, -2447)) + _q((-1915, -2429), M1, (-1880, -2411))[1:]; MJN = _q(E9, MNA, (-1672, -2329)) + _q(MNA, MNB, MNC)[1:] + _q(MNB, M1, (-1772, -2363))[1:]      # 마장로, 북쪽 차로(동→서)
KEEP += [(LineString(MJ), 18.0), (LineString(MJN), 11.0)]
BOUND = _all = Polygon([(-2009.2, -2597.4), N1] + list(RD['마장로1길 1'].line.coords)[1:] + list(RD['마장로1길 2'].line.coords)[1:] + MJN[1:] + MJ[::-1][1:] + [JE]).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [l.buffer(h) for l, h in KEEP])
_bl = [Polygon(g.exterior).simplify(.08) for g in geoms(_all.difference(_cut).buffer(-.4).buffer(.4), 60)]
_pk = lambda *p: min(_bl, key=lambda g: g.distance(Point(D(*p)))); BLK = dict(max=_pk(930, 900), north=_pk(1200, 650), jeil=_pk(1450, 1050), kh=_pk(1740, 1050)); SITE = unary_union(list(BLK.values()))
_arc = lambda cx, cy, rx, ry, a0, a1, n: [(cx + rx * cos(radians(a0 + (a1 - a0) * i / n)), cy + ry * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
# ── 건물 윤곽(px) ──
B0 = dict(
 sp=[(796, 434), (1772, 428), (1774, 468), (1799, 468), (1799, 541), (1350, 543), (1350, 532), (796, 534)], yogo=[(1700, 547), (1797, 547), (1797, 583), (1760, 576), (1700, 563)],
 np=[(1024, 582), (1330, 569), (1412, 562), (1431, 738), (1300, 750), (1068, 762), (1044, 741), (1032, 650)], ep=[(1433, 586), (1468, 580), (1470, 563), (1486, 561), (1492, 567), (1598, 561), (1599, 599), (1609, 599), (1618, 712), (1444, 729)], sh=[(1640, 619), (1796, 616), (1796, 692), (1640, 703)],
 mx=[(872, 607), (943, 607), (946, 640), (971, 637), (980, 690), (990, 745), (1000, 790), (1034, 853), (1084, 842), (1110, 872), (1160, 921), (1211, 954), (1213, 1006), (1220, 1010), (1222, 1114), (1168, 1090), (1114, 1062), (1066, 1028), (1024, 992), (992, 974), (940, 930), (912, 870), (893, 800), (879, 730), (870, 680)],
 si=[(1293, 1060), (1364, 1057), (1361, 1200), (1322, 1200), (1293, 1184)], je=[(1294, 896), (1390, 891), (1390, 860), (1523, 854), (1523, 885), (1572, 882), (1582, 1212), (1499, 1217), (1376, 1222), (1373, 1040), (1300, 1043)], jn=[(1524, 852), (1571, 849), (1571.5, 881.5), (1524, 884.5)],
 jb=[(1402, 1222.5), (1498, 1217.5), (1491, 1272), (1462, 1270), (1402, 1242)], jl=[(1499.5, 1217.5), (1583, 1212.5), (1600, 1346), (1562, 1329), (1492, 1286)],
 kh=[(1608, 824), (1748, 813), (1746, 797), (1799, 788), (1843, 1052), (1637, 1062)], ks=[(1638, 1062.5), (1843, 1052.5), (1858, 1190), (1861, 1219), (1650, 1238)], bp=[(1650, 1238.5), (1861, 1219.5), (1870, 1290)] + _arc(1760, 1305, 110, 110, 0, 180, 22) + [(1648, 1290)])
B = {}
for k in B0:
    p = G_(*B0[k]); q = geoms(p.intersection(SITE.buffer(-.25, join_style=2)), 4); B[k] = Polygon(max(q, key=lambda g: g.area).simplify(.12).exterior) if q else p
    if B[k].area < p.area * .985: print('부지 밖으로 나감', k, round(B[k].area / p.area, 3))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    print({k: round(g.area) for k, g in BLK.items()}, len(_bl)); im = Image.open('/home/claude/ref/sky0.png').convert('RGB').resize((2419, 1512)); d = ImageDraw.Draw(im); q_ = lambda g, c, w=2: [d.line([P_(*p) for p in e.exterior.coords], fill=c, width=w) for e in geoms(g, .1)]
    for q in ROADS: q_(q.buf(), (255, 220, 0)); q_(q.line.buffer(q.w / 2, cap_style=2), (255, 70, 60))
    for l, h in KEEP: q_(l.buffer(h), (255, 160, 0))
    for g in BLK.values(): q_(g, (0, 255, 255))
    for g in B.values(): q_(g, (255, 0, 255), 3)
    im.crop((560, 330, 2090, 1512)).save('/home/claude/w/lay.png')
