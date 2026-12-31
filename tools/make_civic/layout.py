# 성동구청·성동경찰서 블록 배치 — 좌표는 게임 raw(가로 1m = 1.525쯤), 높이도 raw(우리집 = 0)
# 카카오 스카이뷰 캡처(폭 2419로 본 px) → raw: D(px, py). 왕십리역·왕십리광장 모델과 겹쳐 맞춘 값
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.ndimage import map_coordinates, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 1720.0, -1480.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
def D(x, y): return (935.5 + .55123 * x, -1923.8 + .5494 * y)
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = gaussian_filter(np.array(_n['n']).reshape(_n['nz'], _n['nx']), 1.2)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
n1 = lambda x, z: float(nat(x, z)[0])
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
R1 = lambda p: tuple(float(v) for v in np.round(p, 1))
pw = lambda pts: (lambda d, a=tuple(zip(*pts)): float(np.interp(d, a[0], a[1])))
P_ = lambda *q: Polygon([D(*p) for p in q]).buffer(0)       # px 다각형
def bez(a, b, c=None, n=14):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
class Road:
    def __init__(s, name, segs, w, sw, lanes, ex=''): s.name, s.segs, s.w, s.sw, s.lanes, s.ex = name, segs, w, sw, lanes, ex; s.line = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(segs)]))
    def buf(s, m=0, cap=2): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=cap, join_style=1)
def chain(P):                                           # 마디 → 매끈한 곡선 토막
    N = [np.array(p, float) for p in P]
    if len(N) == 2: return [(R1(N[0]), R1(N[1]), None)]
    m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)]
DD = lambda *q: [D(*p) for p in q]
# ── 이미 게임에 있는 길(그대로 둔다) ──
NE0 = (1602.4, -1322.9); J = (1544.8, -1147.2); RGN = (1744.6, -1167.5); GN = (1653.2, -1630.1); GM = (1668.9, -1770.8); GT = (1672.2, -1800.0); GU = (1695.2, -2007.1); SQN = (1869.8, -1408.9)
G1 = Road('고산자로', [(NE0, GN, (1636.8, -1435.6)), (GN, GM, None), (GM, GT, None)], 25, 15, 6)
GS = Road('고산자로 옆길', [(NE0, (1610.9, -1303.3), None), ((1610.9, -1303.3), (1584.7, -1223.5), None), ((1584.7, -1223.5), (1565, -1208.9), None)], 10, .6, 2)
GW = LineString([(1617.7, -1298.9), (1593.4, -1224.8)]); GMN = Road('고산자로 오거리 앞', [((1565, -1208.9), J, None)], 38, 8, 8)
RG1 = Road('왕십리광장로', [(J, (1616.1, -1160), None), ((1616.1, -1160), RGN, None)], 30, 7, 6)
# ── 새 길: 고산자로14길 ──
RT, JE, JW = R1(D(1565, 533)), R1(D(1545, 818)), R1(D(1432, 1160))      # 회전교차로 · 북동 갈림길 · 광장 앞 갈림길
RA = Road('고산자로14길 북', chain([GT, D(1376, 262), D(1412, 303), D(1465, 362), D(1498, 425), D(1532, 493), RT]), 12, 3, 2)
RB = Road('고산자로14길 동', chain([RT, D(1583, 585), D(1590, 625), D(1584, 700), D(1576, 785), JE]), 10, 1.8, 2)
RC = Road('고산자로14길 남', chain([JE, D(1527, 855), D(1521, 910), D(1523, 985), D(1525, 1050), D(1527, 1092), D(1512, 1130), D(1478, 1155), JW]), 10, 2, 2)
RD_ = Road('고산자로14길 서', chain([JW, D(1424, 1133), D(1404, 1117), D(1365, 1111), D(1310, 1104), D(1262, 1099), NE0]), 8, .9, 2)
RE = Road('경찰서 옆길', chain([JW, D(1430, 1200), D(1431, 1245), D(1446, 1280), D(1445, 1320), RGN]), 7, .6, 1, 'oneway: 1, ')
RF = Road('왕십리광장로 이음길', chain([JE, D(1600, 832), D(1645, 868), SQN]), 9, 2, 2)
ROADS = [RA, RB, RC, RD_, RE, RF]
# 둘레에서 빠져 있던 길(위성사진 자리). 끝이 이미 있는 길 가운데에 닿으면 apply_map.py가 그 길을 거기서 나눈다
NEAR = [Road('왕십리로24나길', chain([GN, D(1200, 537), D(1105, 522), D(960, 502), D(822, 484)]), 10, 2.5, 2), Road('왕십리로20길 북', chain([D(1131, 243), D(1130, 390), D(1128, 526)]), 8, 1.5, 2), Road('왕십리로20길 남', chain([D(1128, 526), D(1103, 620), D(1098, 710), D(1083, 790), D(1030, 885), D(990, 950), (1471.4, -1377.6)]), 7, 1.5, 2), Road('고산자로16길', chain([RT, D(1606, 497), D(1630, 440), D(1655, 370), D(1668, 325)]), 7, 1.5, 2)]
RFL = RF.line.length; STN = -39.3; _e = RF.line.interpolate(RFL - 52); RFF = pw([(0, n1(*JE)), (RFL - 95, n1(*RF.line.interpolate(RFL - 95).coords[0])), (RFL - 40, STN), (RFL, STN)])
def strip(name, line, f, d0, d1, w, step=14):
    ds = np.linspace(d0, d1, max(2, int(round((d1 - d0) / step)) + 1)); E = []; o = []
    for d in ds: a, b = line.interpolate(max(0, d - 1)), line.interpolate(min(line.length, d + 1)); u = np.array((b.x - a.x, b.y - a.y)); u /= np.hypot(*u); n = np.array((u[1], -u[0])); c = np.array(line.interpolate(d).coords[0]); E.append((c + n * w, c - n * w, f(d)))
    for i, ((a, b, h), (c, e, g)) in enumerate(zip(E, E[1:])): o.append((f'{name} {i + 1}', [(*R1(a), round(h, 2)), (*R1(c), round(g, 2)), (*R1(e), round(g, 2)), (*R1(b), round(h, 2))]))
    return o
SHAPES = strip('왕십리광장로 이음길', RF.line, RFF, RFL - 95, RFL - 40, 7)
outer = lambda x, z: nat(x, z)                          # 둘레 땅은 게임 지형 그대로
# ── 부지: A = 구청·교육지원청·구의회·청소년센터, B = 경찰서 ──
_cut = unary_union([r.buf(0, 1) for r in (G1, GS, GMN, RG1, *ROADS)] + [GW.buffer(2.6, cap_style=2), Point(RT).buffer(15.5)]); NPL = Polygon([(1838, -1291), (1790, -1297), (1744.5, -1290), (1729.5, -1262), (1730, -1240), (1741, -1222), (1736.4, -1189.1), (1850.7, -1195.6)])
def ring(*L): return Polygon(np.vstack(L)).buffer(0)
c_ = lambda r: np.array(r.line.coords)
_big = lambda g: max(geoms(g), key=lambda q: q.area)
def clean(g): g = _big(g); return _big(Polygon(g.exterior).simplify(.15).buffer(-1).buffer(1))
SITE_A = clean(ring(c_(G1), c_(RA), c_(RB), c_(RC), c_(RD_)).difference(_cut)); SITE_B = clean(ring(c_(GS), c_(GMN), c_(RG1), c_(RE)[::-1], c_(RD_)).difference(_cut.union(NPL.buffer(.6)))); SITES = [SITE_A, SITE_B]; SITE = unary_union(SITES)
# ── 건물 자리(스카이뷰 지붕 윤곽, px) ──
F = {'edu': ((1373, 430), (1424, 440), (1419, 498), (1486, 505), (1480, 559), (1440, 556), (1400, 551), (1364, 539), (1367, 492)),
     'edustair': ((1395, 430), (1418, 432), (1417, 440), (1394, 438)),
     'tower': ((1400, 668), (1496, 680), (1490, 735), (1393, 726)), 'towern': ((1412, 647), (1498, 658), (1496, 680), (1410, 669)), 'pod': ((1391, 645), (1412, 647), (1410, 669), (1400, 668), (1393, 726), (1391, 727), (1384, 726)), 'atr': ((1397, 630), (1473, 640), (1471, 655), (1412, 648), (1395, 646)),
     'annex': ((1498, 602), (1568, 602), (1561, 690), (1552, 797), (1473, 788), (1482, 735), (1490, 735), (1496, 680), (1492, 658)), 'annst': ((1497, 590), (1523, 593), (1522, 604), (1496, 602)),
     'council': None, 'wing': ((1441, 888), (1467, 886), (1475, 820), (1489, 821), (1486, 843), (1482, 865), (1500, 866), (1497, 889), (1481, 888), (1475, 954), (1438, 950)),
     'kid': ((1439, 958), (1495, 963), (1492, 995), (1436, 990)), 'youth': ((1321, 968), (1342, 970), (1341, 978), (1402, 983), (1390, 1085), (1290, 1080)),
     'riot': ((1263, 1115), (1340, 1123), (1336, 1165), (1259, 1157)), 'riotlow': ((1340, 1125), (1392, 1130), (1416, 1146), (1415, 1153), (1338, 1147)), 'round': None, 'police': ((1260, 1182), (1403, 1196), (1399, 1262), (1386, 1261), (1386, 1258), (1256, 1246)), 'polback': ((1403, 1197), (1421, 1199), (1419, 1226), (1400, 1240)), 'pollow': ((1308, 1250), (1345, 1254), (1343, 1272), (1306, 1268)), 'annexp': ((1398, 1268), (1434, 1272), (1429, 1325), (1391, 1321))}
_t = np.linspace(pi / 2, 3 * pi / 2, 25); COUN = [(1472 + 69 * cos(t), 852.5 - 33.5 * sin(t)) for t in _t]      # 반타원(왼쪽이 둥글다)
COUN = [(x - (y - 819) * .11 * (1 if x > 1440 else (x - 1403) / 37), y) for x, y in COUN]; F['council'] = COUN; F['round'] = [(1390 + 29 * cos(t), 1178 + 29 * sin(t)) for t in np.linspace(0, 2 * pi, 33)[:-1]]
FP = {k: P_(*v) for k, v in F.items()}; OK_ = {k: g.difference(SITE).area for k, g in FP.items()}
if __name__ == '__main__':
    import cv2; K = 2; x0, z0 = 1540, -1830; im = cv2.imread('/home/claude/work/sat.png'); M = np.array([[.55123, 0, 935.5 - x0], [0, .5494, -1923.8 - z0]]) * K; im = cv2.convertScaleAbs(cv2.warpAffine(im, M, (int(340 * K), int(690 * K))), alpha=1.4, beta=12); q = lambda p: tuple(int(v) for v in ((p[0] - x0) * K, (p[1] - z0) * K)); pl = lambda g, c, w=2: [cv2.polylines(im, [np.array([q(p) for p in r.coords])], True, c, w) for r in [g.exterior, *g.interiors]]
    for g in SITES: pl(g, (0, 0, 255), 2)
    for r in (G1, GS, GMN, RG1, *ROADS): [pl(g, (0, 255, 0), 1) for g in geoms(r.line.buffer(r.w / 2, cap_style=2))]
    for g in FP.values(): pl(g, (255, 160, 0), 1)
    pl(NPL, (0, 255, 255), 1); cv2.imwrite('/home/claude/work/lay.jpg', im); print([round(g.area) for g in SITES], {k: round(v, 1) for k, v in OK_.items() if v > .1}, 'JW', JW, [round(n1(*p), 1) for p in (JE, JW, RT, SQN)], RFL)
