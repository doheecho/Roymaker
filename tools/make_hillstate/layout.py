# 힐스테이트 서울숲리버·금호로·뚝섬로(용비교)·응봉산 배치 — 좌표는 게임 raw(실제 1m = 1.55), 높이도 raw(우리집 = 0)
# 카카오맵 좌표(WCONG) → raw: K(cx, cy). 금호사거리·금호로 삼거리·용비교·철길이 게임 도로와 모두 겹친다
# 카카오맵 스카이뷰 캡처(폭 1848px) → raw: x = 25.5 + .278px, z = 1078 + .278py
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.55; OX, OZ = 290.0, 1380.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
def K(cx, cy): return (210 + (cx - 505690) * .62, 1130 - (cy - 1124589) * .62)
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['n']).reshape(_n['nz'], _n['nx']); _GS = np.array(_n['g']).reshape(_n['nz'], _n['nx'])
def _at(A, x, z): return map_coordinates(A, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
nat = lambda x, z: _at(_G, x, z)                          # 산·강 원래 지형
n1 = lambda x, z: float(nat(x, z)[0])
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
R1 = lambda p: tuple(float(v) for v in np.round(p, 1))
def bez(a, b, c=None, n=14):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
def chain(P):                                             # 마디 → 매끈한 곡선 토막
    N = [np.array(p, float) for p in P]
    if len(N) == 2: return [(R1(N[0]), R1(N[1]), None)]
    m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)]
def pw(pts): xs, ys = zip(*pts); f = PchipInterpolator(xs, ys) if len(xs) > 2 else (lambda d: np.interp(d, xs, ys)); return lambda d: f(np.clip(d, xs[0], xs[-1]))
class Road:                                               # segs = [(a, b, 굽은 점)], f = 길을 따라간 거리 → 높이
    def __init__(s, name, segs, w, sw, lanes, f=None, ex=''):
        s.name, s.segs, s.w, s.sw, s.lanes, s.ex = name, segs, w, sw, lanes, ex; s.line = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(segs)])); s.f = f
    def buf(s, m=0, cap=2): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=cap, join_style=1)
    def d(s, p): return s.line.project(Point(p))
    def joints(s): d = [s.d(q) for q in [s.segs[0][0]] + [g[1] for g in s.segs]]; d[0], d[-1] = 0, s.line.length; return d
# ── 마디 ──
JK = (210.2, 1128.9); JM = (133.5, 1378.0); JS = (31.0, 1655.0); JW = (-40.0, 1112.6); N1 = (-12.0, 1186.0)      # 금호사거리 · 힐스테이트 앞 삼거리 · 금호로 삼거리
# ── 금호로 ──
RK1 = Road('금호로', chain([JK, (203, 1158), (190, 1212), (174, 1262), (159, 1308), (145, 1350), JM]), 26, 8, 6, pw([(0, -37.1), (90, -38.2), (180, -40), (260, -41.5)]))
RK2 = Road('금호로', chain([JM, (123, 1406), (109, 1446), (95, 1484), (81, 1522), (67, 1560), (53, 1596), (40, 1630), JS]), 26, 8, 6, pw([(0, -41.5), (120, -42.3), (220, -43), (296, -43.5)]))
# ── 독서당로: 금호사거리에서 응봉동 쪽으로 오르막 ──
RD1 = Road('독서당로', [(JK, (344.1, 1133.5), None), ((344.1, 1133.5), (478.8, 1084.4), (428.1, 1118.4)), ((478.8, 1084.4), (633.0, 985.0), None)], 30, 7, 8, pw([(0, -37.1), (134, -33.2), (205, -29.6), (279, -26.4), (370, -21.6), (462, -16.6)]))
RD0 = Road('독서당로 서쪽', [(JW, JK, None)], 30, 15, 6, pw([(0, n1(*JW)), (120, -40.2), (250.8, -37.1)]))
# ── 금호사거리 남서쪽 주택가 길 ──
RH = Road('금호로 서쪽 비스듬한 길', chain([JM, (112, 1349), (84, 1312), (56, 1274), (28, 1238), (4, 1208), N1, (-26, 1160), JW]), 13, 3.5, 2, pw([(0, -41.5), (150, -40.4), (260, -41.3), (330, n1(*JW))]))
RH2 = Road('금호로3가길', chain([N1, (40, 1179), (100, 1193), (186.6, 1213.5)]), 8, 1.6, 2, pw([(0, -41.3), (100, -40), (200, -38.3)]))
# ── 뚝섬로 본선: 금호로 삼거리 위는 고가, 양쪽은 옹벽 길, 철길 앞부터 용비교 ──
MP = [(-168.3, 1877.3), (-119, 1831), (-77, 1790), (-36, 1752), (4, 1719.5), (54, 1692), (104, 1670), (157, 1650.5), (210, 1634), (256, 1619.5), (300, 1605), (350, 1584.5), (400, 1562), (440, 1543.5), (480, 1525)]
BP = [(480, 1525), (524, 1503), (568, 1482), (612, 1466), (660, 1456.5), (706, 1453), (750, 1455.5), (794, 1464), (838, 1477), (880, 1492.5), (930, 1513), (988, 1537), (1040, 1559), (1090, 1577), (1146.3, 1590.9)]
RM = Road('뚝섬로', chain(MP), 24, 1.2, 6); RY = Road('용비교', chain(BP), 34, 4, 8)
dM = RM.d; B0, B1 = dM((-4, 1725)), dM((68, 1685.5)); DK = -33.9                   # 고가 구간(금호로에서 밑으로 지나는 길)
W0 = -47.0
RM.f = pw([(0, W0), (40, W0 + .6), (B0 - 14, DK - .15), (B0, DK), (B1, DK), (B1 + 16, DK - .2), (dM((210, 1634)), -36.6), (dM((300, 1605)), -38.2), (dM((400, 1562)), -38.0), (RM.line.length, -36.8)])
LY = RY.line.length; RY.f = pw([(0, -36.8), (60, -35.2), (150, -33), (LY, -33)])
def offs(line, d0, d1, o, n=9):                           # 본선에서 o만큼 비껴 가는 길(o: 거리 비율 0~1 → 간격, +면 북쪽)
    P = []
    for t in np.linspace(0, 1, n):
        d = d0 + (d1 - d0) * t; a, b = [np.array(line.interpolate(v).coords[0]) for v in (d - .5, d + .5)]; u = (b - a) / np.hypot(*(b - a)); P.append(tuple((a + b) / 2 + np.array((u[1], -u[0])) * (o(t) if callable(o) else o)))
    return P
GAP = 17.6; JU = R1((44.0, 1723.0)); mg = dM((306, 1602.5)); wm = dM((-132, 1843)); RWD = 8.4
NE = offs(RM.line, mg, dM((96, 1673)), lambda t: GAP - 6.5 * (1 - t) ** 3); SE = offs(RM.line, dM((84, 1678)), mg, lambda t: -(GAP - 6.5 * t ** 3)); NW = offs(RM.line, dM((-22, 1740)), wm, lambda t: GAP - 6.5 * t ** 3, 6); SW = offs(RM.line, wm, dM((-6, 1727)), lambda t: -(GAP - 6.5 * (1 - t) ** 3), 6)
G0 = -43.5                                                # 삼거리 땅 높이
def rampf(r, h0, h1, k0=18, k1=18): L = r.line.length; r.f = pw([(0, h0), (k0, h0), (L - k1, h1), (L, h1)])
RNE = Road('뚝섬로 → 금호로', chain(NE + [(62, 1664), JS]), RWD, .8, 1, ex='oneway: 1, '); RSE = Road('금호로 → 용비교', chain([JU] + SE[0:]), RWD, .8, 1, ex='oneway: 1, '); RNW = Road('금호로 → 옥수동', chain([JS, (8, 1690)] + NW), RWD, .8, 1, ex='oneway: 1, '); RSW = Road('옥수동 → 금호로', chain(SW + [(18, 1737), JU]), RWD, .8, 1, ex='oneway: 1, ')
hm = lambda d: float(RM.f(d)); rampf(RNE, hm(mg), G0, 2, 30); rampf(RSE, G0, hm(mg), 30, 2); rampf(RNW, G0, hm(wm), 34, 2); rampf(RSW, hm(wm), G0, 2, 34)
RU = Road('금호로 굴다리', [(JS, JU, (36, 1690))], 18, 1.6, 4, lambda d: np.full(np.shape(d), G0))
SURF = [RK1, RK2, RD0, RD1, RH, RH2]; RAMPS = [RNE, RSE, RNW, RSW]
# ── 땅 구역(TERRAIN_SHAPES): 뒤에 적힌 것이 이긴다 ──
def strip(name, line, f, d0, d1, wl, wr, step=16, walls='1010'):      # wl·wr = 진행 방향 왼쪽(북쪽)·오른쪽 폭
    ds = np.linspace(d0, d1, max(2, int(round((d1 - d0) / step)) + 1)); o = []; E = []
    for d in ds:
        a, b = line.interpolate(max(0, d - 1)), line.interpolate(min(line.length, d + 1)); u = np.array((b.x - a.x, b.y - a.y)); u /= np.hypot(*u); n = np.array((u[1], -u[0])); c = np.array(line.interpolate(d).coords[0]); L_ = wl(d) if callable(wl) else wl; R_ = wr(d) if callable(wr) else wr; E.append((c + n * L_, c - n * R_, float(f(d))))
    for i, ((a, b, h), (c, e, g)) in enumerate(zip(E, E[1:])): o.append((f'{name} {i + 1}', [(*R1(a), round(h, 2)), (*R1(c), round(g, 2)), (*R1(e), round(g, 2)), (*R1(b), round(h, 2))], walls))
    return o
SHAPES = [('금호로 삼거리 바닥', [(*p, G0) for p in ((8, 1636), (58, 1636), (82, 1652), (74, 1680), (64, 1712), (54, 1738), (22, 1752), (-14, 1750), (-14, 1712), (-16, 1700), (-4, 1672))], '00001110000')]
RW_ = RWD / 2 + 1.3; MW = 13.0
for r in RAMPS:
    _q = strip(r.name, r.line, r.f, 24 if r in (RSE, RNW) else 0, r.line.length - (24 if r in (RNE, RSW) else 0), RW_, RW_); _q[0] = (*_q[0][:2], '1011'); _q[-1] = (*_q[-1][:2], '1110'); SHAPES += _q     # 끝면 턱에도 벽
_wu = strip('뚝섬로 서쪽 오르막', RM.line, RM.f, 0, B0, MW, MW); _wu[-1] = (*_wu[-1][:2], '1110')     # 고가가 시작하는 끝면(교대)에도 벽
_eu = strip('뚝섬로 동쪽 옹벽길', RM.line, RM.f, B1, RM.line.length, lambda d: MW + 7.5 * np.clip((d - mg + 40) / 40, 0, 1), lambda d: MW + 7.5 * np.clip((d - mg + 40) / 40, 0, 1)); _eu[0] = (*_eu[0][:2], '1011'); SHAPES += _wu + _eu
_SH = [(Polygon([q[:2] for q in P]), P) for _, P, _ in SHAPES]
def shaped(x, z, o):
    pt = shapely.points(x, z)
    for g, P in _SH:
        k = shapely.distance(g, pt) < .05
        if not k.any(): continue
        h = [q[2] for q in P]
        if max(h) - min(h) < .001: o[k] = h[0]; continue
        c = np.linalg.lstsq(np.c_[[q[0] for q in P], [q[1] for q in P], np.ones(len(P))], np.array(h), rcond=None)[0]; o[k] = c[0] * x[k] + c[1] * z[k] + c[2]
    return o
# ── 길 둘레 땅(O = 길 높이, W = 비중): 길·보도 폭 안은 길 높이, 멀어질수록 원래 지형 ──
FALL = 70
def road_ow(x, z):
    pt = shapely.points(x, z); O = np.zeros(len(x)); W = np.zeros(len(x)); sw = np.zeros(len(x))
    for r in SURF:
        d = shapely.distance(r.line, pt); k = d < r.w / 2 + r.sw + FALL; s = shapely.line_locate_point(r.line, pt[k]); e = np.clip((d[k] - r.w / 2 - r.sw - 2) / FALL, 0, 1); w = (1 - e * e * (3 - 2 * e)); g = np.where(d[k] < r.w / 2 + r.sw + 2, 1e4, 1 / (d[k] - r.w / 2 - r.sw - 1.9) ** 2) * (1.0001 - e)
        O[k] += g * r.f(s); sw[k] += g; W[k] = np.maximum(W[k], w)
    far = shapely.distance(Point(662.8, 965.8), pt); W *= np.clip((far - 34) / 40, 0, 1); far = shapely.distance(Point(250, 1000), pt); W *= np.clip((z - 1060) / 40, 0, 1) * (x < 330) + (x >= 330); W = np.where((x < -40) & (z < 1300), W * np.clip((x + 110) / 60, 0, 1), W)
    return np.where(sw > 0, O / np.maximum(sw, 1e-9), 0), np.clip(W, 0, 1)
_Gs = lambda x, z: _at(_GS, x, z)
def outer(x, z):                                          # 게임이 보게 될 땅(단지 바깥)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); g, n = _Gs(x, z), nat(x, z); O, W = road_ow(x, z); rail = np.abs(g - n) > .3; o = np.where(rail, g, n + (O - n) * W); return shaped(x, z, o)
M24 = unary_union([RM.line.buffer(13.4)] + [r.line.buffer(RW_ + .4) for r in RAMPS] + [substring(RM.line, mg - 40, RM.line.length).buffer(21), RY.line.buffer(21.5, cap_style=2), RU.line.buffer(11), Polygon([q[:2] for q in SHAPES[0][1]])])
# ── 부지: 힐스테이트 쪽(HS)과 응봉산(EB) ──
CUT = unary_union([r.buf(0, 1) for r in SURF] + [M24, LineString([(633, 985), (662.8, 965.8), (948, 764)]).buffer(22.3)])
MID = [(441, 1090), (446, 1120), (455, 1150), (474, 1156), (500, 1168), (512, 1194), (516, 1222), (512, 1246), (492, 1264), (474, 1290), (459, 1330), (452, 1372), (436, 1408), (404, 1436), (372, 1470), (350, 1502), (330, 1530), (312, 1552), (290, 1580), (280, 1625)]
HS = max(geoms(Polygon([(160, 1120), *MID, (60, 1720), (0, 1660), (110, 1380)]).buffer(0).difference(CUT)), key=lambda g: g.area).simplify(.12).buffer(-1).buffer(1)
_rail = [(1278, 972), (1262.8, 1023.8), (1234.4, 1059.3), (1201, 1091.8), (1164.8, 1121.5), (1125.9, 1147.5), (1084.7, 1171.9), (1043, 1196.6), (1001.8, 1222.9), (961.7, 1250.3), (922.3, 1278.3), (883.1, 1306.4), (843.9, 1334.3), (804.5, 1361.7), (764.7, 1388.3), (723.1, 1411.7), (669.3, 1413.3), (620.7, 1422.9), (575.9, 1438.7), (532.6, 1457.4), (490.5, 1478.6), (440, 1503), (400, 1521), (360, 1540), (310, 1560)]
EB = max(geoms(Polygon([(430, 1060), (640, 940), (700, 902), (748, 870), (790, 866), (822, 888), (836, 925), (846, 960), (853, 1004), (905, 1000), (958, 1008), (1000, 1020), (1048, 1019), (1100, 1042), (1150, 1072), (1196, 1068), (1228, 1045)] + _rail[3:] + MID[::-1]).buffer(0).difference(CUT.union(HS.buffer(.02)))), key=lambda g: g.area).simplify(.12).buffer(-1.5).buffer(1.5).difference(HS)
EB = max(geoms(EB), key=lambda g: g.area); SITE = HS.union(EB)
# ── 아파트 동: 이름 → [(가운데 x, z, 긴 쪽, 짧은 쪽, 긴 쪽 방향(도), 층수), …] (스카이뷰 지붕에 맞춘 값) ──
T_ = {'101': [(215, 1405, 54, 18, 33.7, 15)], '102': [(251, 1335.5, 62, 16.5, 32.5, 15)], '103': [(309, 1268, 52, 14.5, 34, 13), (344, 1293.5, 33, 27, -8, 15), (355, 1268, 24, 17, -62, 13)], '104': [(301, 1367.5, 32, 27, -8, 13), (312.5, 1334, 34, 17.5, -62, 13)], '105': [(257, 1437.5, 32, 27, -8, 14), (267.5, 1406, 32, 17.5, -61, 14)], '106': [(223, 1490, 32, 26, -8, 13)], '107': [(264.5, 1518, 32, 26, -6, 13)], '108': [(302, 1477, 34, 30, -8, 15), (313.5, 1447, 25, 18, -54, 15)],
      '109': [(345.5, 1407, 37, 19, -12, 10)], '110': [(382, 1377, 33, 28, -3, 12)], '111': [(410, 1337, 34, 29, -8, 14), (389.5, 1313, 31, 15.5, 31, 14), (422.5, 1303, 40, 16.5, -65, 14)], '112': [(444.5, 1254.5, 46, 17, -57, 14), (424, 1255, 23, 16, 31, 14)], '113': [(461.5, 1178, 23, 19, 36, 14), (479, 1190, 25, 18, -50, 14), (468, 1216, 35, 18, -64, 15)], '114': [(181, 1367, 54, 17.5, -65.5, 15)], '115': [(227.5, 1282.5, 42, 16.5, -71, 11), (207.5, 1298, 27, 17, 20, 11)]}
def rect(x, z, l, w, a): a = radians(a); u = np.array((cos(a), sin(a))); v = np.array((-u[1], u[0])); c = np.array((x, z)); return Polygon([c - u * l / 2 - v * w / 2, c + u * l / 2 - v * w / 2, c + u * l / 2 + v * w / 2, c - u * l / 2 + v * w / 2])
AF = {k: unary_union([rect(*p[:5]) for p in v]).buffer(.4, join_style=2).buffer(-.4, join_style=2) for k, v in T_.items()}
# 바닥 높이(raw): 서쪽 데크 -22.5, 동쪽 산자락 단 -18.9, 정문 안마당 -25 안팎
DA, DC = -22.5, -18.9
TH = {**{k: DA for k in ('101', '102', '103', '104', '105', '106', '107', '114', '115')}, **{k: DC for k in ('108', '109', '110', '111')}, '112': -23.6, '113': -25.2}
# ── 단지 둘레 시설 ──
PUB = dict(academy=Polygon([(137, 1424), (170, 1440), (156, 1487), (140, 1482), (128, 1478), (121, 1474)]), sports=Polygon([(128, 1508), (173, 1524), (150, 1592), (104, 1575)]), sportsw=Polygon([(106, 1498), (126, 1505), (105, 1566), (86, 1559)]), sportss=Polygon([(88, 1562), (150, 1590), (147, 1601), (84, 1576)]), pump=Polygon([(78, 1586), (94, 1592), (91, 1602), (75, 1596)]), pumpg=Polygon([(83, 1604), (121, 1620), (114, 1636), (77, 1621)]), pumps=Polygon([(62, 1626), (78, 1631), (75, 1641), (60, 1636)]))
NB = dict(simmons=Polygon([(235, 1170), (261, 1171), (261, 1190), (233, 1188)]), redb=Polygon([(224, 1182), (234, 1186), (229, 1207), (216, 1207)]), cream=Polygon([(244, 1190), (261, 1191), (261, 1207), (243, 1206)]), midas=Polygon([(269, 1160), (338, 1160), (344, 1170), (343, 1184), (330, 1196), (269, 1196)]), midasb=Polygon([(269, 1196), (322, 1196), (306, 1212), (284, 1214), (270, 1208)]), church=Polygon([(351, 1168), (388, 1150), (402, 1167), (390, 1180), (390, 1200), (352, 1202)]), churchb=Polygon([(353, 1202), (392, 1202), (392, 1216), (384, 1232), (372, 1222), (353, 1218)]), vet=Polygon([(426, 1138), (452, 1130), (460, 1147), (433, 1158)]))
NH = dict(simmons=-36.2, redb=-37, cream=-36.2, midas=-34.6, midasb=-35.4, church=-31.4, churchb=-29.8, vet=-26.9)
if __name__ == '__main__':
    import cv2; im = cv2.convertScaleAbs(cv2.imread('/home/claude/w/mos.jpg'), alpha=1.4, beta=15); q = lambda p: (int((p[0] + 220) * 2), int((p[1] - 820) * 2)); pl = lambda g, c, w=2: [cv2.polylines(im, [np.array([q(p) for p in r.coords])], True, c, w) for r in [g.exterior, *g.interiors]]
    pl(HS, (0, 0, 255), 3); pl(EB, (255, 0, 255), 3)
    for r in SURF + RAMPS + [RM, RY, RU]: [pl(g, (0, 255, 0), 1) for g in geoms(r.line.buffer(r.w / 2, cap_style=2))]; cv2.polylines(im, [np.array([q(p) for p in r.line.coords])], False, (255, 255, 0), 1); [cv2.circle(im, q(g[0]), 4, (0, 255, 255), -1) for g in r.segs]
    for n, P, _ in SHAPES: cv2.polylines(im, [np.array([q(p) for p in P])], True, (255, 160, 60), 1); c = np.mean([p[:2] for p in P], 0); cv2.putText(im, f'{np.mean([p[2] for p in P]):.0f}', q(c), 0, .45, (0, 255, 255), 1)
    cv2.imwrite('/home/claude/w/lay.jpg', im[400:2160, 100:2900]); print(HS.area, HS.bounds, EB.area, EB.bounds, len(SHAPES), [(r.name, round(r.line.length)) for r in RAMPS], B0, B1, RM.line.length)
