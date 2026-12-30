# 서울숲삼부·왕십리역 광장·왕십리로 블록 배치 — 좌표는 게임 raw(가로 1m = 1.525쯤), 높이도 raw(우리집 = 0)
# 카카오 스카이뷰 캡처(폭 2419로 본 px) → raw: D(px, py). 게임 위성 배경과 맞춘 값이고 왕십리역 모델과도 딱 맞는다
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 1800.0, -950.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
def D(x, y): return (1065.3308 + .55122793 * x + .00054674 * y, -1355.1394 - .00049852 * x + .54939723 * y)
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = gaussian_filter(np.array(_n['n']).reshape(_n['nz'], _n['nx']), 1.2)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
n1 = lambda x, z: float(nat(x, z)[0])
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
R1 = lambda p: tuple(float(v) for v in np.round(p, 1))
def bez(a, b, c=None, n=14):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
STN = -39.3                                             # 왕십리역 터 높이
TOP = -35.4                                             # 왕십리로가 철길을 넘기 전 교차로 높이
# ── 도로 마디 ──
J = (1544.8, -1147.2); PZ = (1870.0, -1174.7); P0 = (1882.1, -1121.9); PA = (1906.0, -1078.7); PB = (1912.0, -1062.0); PC = (1974.0, -858.0); JN = (2012.0, -662.0); AB = (2030.0, -642.6)
G0 = (1752.0, -846.0); KN = (1773.0, -815.5); SE_ = (2047.9, -438.4)
# (이름, 점들[(x, z)], 폭, 보도, 차로, 덧붙임)
class Road:
    def __init__(s, name, segs, w, sw, lanes, ex='', zone=True): s.name, s.segs, s.w, s.sw, s.lanes, s.ex, s.zone = name, segs, w, sw, lanes, ex, zone; s.line = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(segs)]))
    def buf(s, m=0, cap=2): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=cap, join_style=1)
def chain(P):                                           # 마디 → 매끈한 곡선 토막
    N = [np.array(p, float) for p in P]
    if len(N) == 2: return [(R1(N[0]), R1(N[1]), None)]
    m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)]
RW1 = Road('왕십리로 북', chain([J, (1570, -1106), (1601, -1060), (1641, -1001), (1682, -949), (1722, -891), G0]), 36, 4.6, 8)
RW2 = Road('왕십리로 가운데', [(G0, KN, None)], 38, 6, 8)
RW3 = Road('왕십리로 남', chain([KN, (1802, -778), (1842, -744), (1900, -711), (1950, -688), JN]), 38, 6, 8)
RG1 = Road('왕십리광장로 1', [(J, (1616.1, -1160.0), None), ((1616.1, -1160.0), (1744.6, -1167.5), None), ((1744.6, -1167.5), PZ, None)], 30, 7, 6)
RG2 = Road('왕십리광장로 2', [(PZ, P0, None), (P0, PA, None)], 15, 3, 2)
RGW = Road('왕십리광장로 남쪽 방향', chain([PA, (1912, -1063), (1915, -1045), (1917.6, -1025), (1920.6, -1005), (1925.6, -975), (1931.6, -942), (1941.6, -911), (1953.5, -885), PC]), 6.4, 4, 2, 'oneway: 1, ')
RGE = Road('왕십리광장로 북쪽 방향', chain([PA, (1921, -1068), (1931, -1050), (1934, -1024), (1938.8, -998), (1945.4, -975), (1947.6, -953), (1953, -930), (1965.5, -898), PC]), 7, 0, 2, 'oneway: -1, ')
RG3 = Road('왕십리광장로 오르막', chain([PC, (1988, -815), (2003, -740), (2010, -700), JN]), 24, 4, 5)
RS = Road('왕십리로 남쪽 내리막', chain([JN, (2022, -622), (2034, -545), SE_]), 15, 5, 3, zone=False)
ROADS = [RW1, RW2, RW3, RG1, RG2, RGW, RGE, RG3, RS]
# ── 왕십리역 주차장: 북쪽에서 올라가고 남쪽으로 내려오는 고가 램프(일방통행), 건물 2층 입구, 건물 남쪽 지하 입구 ──
KP = (1938.6, -985.5); FLY = -29.2
NRP = Road('주차장 램프(오르막)', chain([PA, (1918, -1064), (1921.6, -1044), (1924.2, -1024), (1927.6, -1005), (1932, -992), KP]), 5, 0, 1, zone=False); SRP = Road('주차장 램프(내리막)', chain([KP, (1934.2, -976), (1934.6, -960), (1938, -941), (1944, -924), (1953.6, -904), (1960, -890), PC]), 5, 0, 1, zone=False)
from scipy.interpolate import interp1d
def pw(pts): xs, ys = zip(*pts); return lambda d: float(np.interp(d, xs, ys))
NL, SL = NRP.line.length, SRP.line.length; NRF = pw([(0, STN), (17, STN), (27, STN + .8), (NL - 14, FLY - .4), (NL, FLY)]); SRF = pw([(0, FLY), (12, FLY - .4), (SL - 40, STN + .8), (SL - 30, STN), (SL, STN)])
def joints(r, f): d = [r.line.project(Point(q)) for q in [r.segs[0][0]] + [g[1] for g in r.segs]]; d[0], d[-1] = 0, r.line.length; return [(x, round(f(x), 2)) for x in d]
NRJ, SRJ = joints(NRP, NRF), joints(SRP, SRF); NRF, SRF = pw(NRJ), pw(SRJ)      # 게임 길 토막과 같은 높이로
BRP = [(PC, (1978.6, -915), (1984.6, -884)), ((1978.6, -915), (1973.4, -972), (1977.6, -945))]; BRI = [((1973.4, -972), (1971.8, -996), STN, STN), ((1971.8, -996), (1967, -1036), STN, STN - 10)]      # 남측 주차장 고객용 입구 → 지하
# ── 높이를 새로 정하는 길: 길 따라 띠(raw 높이) ──
def prof(line, H): f = PchipInterpolator([d for d, _ in H], [h for _, h in H]); lo, hi = H[0][0], H[-1][0]; return lambda d: float(f(min(max(d, lo), hi)))
L3 = RW3.line.length; d0 = RW3.line.project(Point(1846, -741)); W3 = prof(RW3.line, [(0, n1(*KN)), (d0, n1(1846, -741)), (d0 + 40, n1(1846, -741) + 1.2), (L3 - 22, TOP - .1), (L3, TOP)])
L4 = RG3.line.length; G3 = prof(RG3.line, [(0, STN), (12, STN + .15), (L4 - 24, TOP - .1), (L4, TOP)])
L5 = RS.line.length; RSF = prof(RS.line, [(0, TOP), (22, TOP - .1), (118, n1(*RS.line.interpolate(118).coords[0])), (L5, n1(*SE_))])
def strip(name, line, f, d0, d1, wl, wr, step=16):      # 길을 따라 네모 조각(왼쪽·오른쪽 폭 = 진행 방향 기준). 이어진 변에는 옹벽을 세우지 않는다
    ds = np.linspace(d0, d1, max(2, int(round((d1 - d0) / step)) + 1)); o = []; E = []
    for d in ds:
        a, b = line.interpolate(max(0, d - 1)), line.interpolate(min(line.length, d + 1)); u = np.array((b.x - a.x, b.y - a.y)); u /= np.hypot(*u); n = np.array((u[1], -u[0])); c = np.array(line.interpolate(d).coords[0]); L_ = wl(d) if callable(wl) else wl; R_ = wr(d) if callable(wr) else wr; E.append((c + n * L_, c - n * R_, f(d)))
    for i, ((a, b, h), (c, e, g)) in enumerate(zip(E, E[1:])): o.append((f'{name} {i + 1}', [(*R1(a), round(h, 2)), (*R1(c), round(g, 2)), (*R1(e), round(g, 2)), (*R1(b), round(h, 2))], '1010'))
    return o
SHAPES = []
SHAPES += [('왕십리광장로 터', [(1905, -1076, STN), (1916, -1079, STN), (1926, -1063, STN), (1932, -1044, STN), (1943, -976, STN), (1957, -976, STN), (1985, -873, STN), (1991, -858, STN), (1960, -853, STN), (1943, -890, STN), (1932.4, -920, STN), (1924.6, -945, STN), (1918, -968, STN), (1911.2, -1010, STN), (1907.6, -1044, STN), (1905, -1062, STN)], None)]
SHAPES += strip('왕십리로 오르막', RW3.line, W3, d0, L3 - 12, 25.4, 25.4) + strip('왕십리광장로 오르막', RG3.line, G3, 0, L4 - 14, 13.4, 16.4) + strip('왕십리로 남쪽 내리막', RS.line, RSF, 14, 118, 12.8, 12.8)
SHAPES += [('왕십리로 철길 앞 교차로', [(1976, -697, TOP), (1994, -702, TOP), (2024, -704, TOP), (2030, -672, TOP), (2041.5, -655, TOP), (2036, -634, TOP), (2024, -630, TOP), (2010, -628, TOP), (1996, -638, TOP), (1978, -648, TOP)], None)]
# ── 성동지하차도(고산자로): 오거리 양쪽에서 내려가는 길. 굴 안은 입구까지만 ──
UN = {}
def under(name, a, b, wide, deep, h0, h1):              # a = 내려가기 시작, b = 굴 입구. 옆 차로는 바깥으로 벌어진다
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); hw = wide / 2; UN[name] = dict(a=a, b=b, u=u, n=n, hw=hw, h0=h0, h1=h1, L=float(np.hypot(*(b - a))))
    q = lambda s, o, h: (*R1(a + u * s + n * o), round(h, 2)); L = UN[name]['L']; k = 5; hw += .9
    for i in range(k): s0, s1 = L * i / k, L * (i + 1) / k; g = lambda s: h0 + (h1 - h0) * s / L; SHAPES.append((f'성동지하차도 {name} 내리막 {i + 1}', [q(s0, -hw, g(s0)), q(s1, -hw, g(s1)), q(s1, hw, g(s1)), q(s0, hw, g(s0))], None))
SW0 = np.array((1413.7, -1006.5)); us = (np.array(J) - SW0) / np.hypot(*(np.array(J) - SW0)); NE0 = np.array((1602.4, -1322.9)); un = (np.array(J) - NE0) / np.hypot(*(np.array(J) - NE0))
A1, M1 = SW0 + us * 20, SW0 + us * 104; A2, M2 = NE0 + un * 22, NE0 + un * 100
under('남서쪽', A1, M1, 17, 8, n1(*A1), min(n1(*A1), n1(*M1)) - 7.6); under('북동쪽', A2, M2, 17, 8, n1(*A2), min(n1(*A2), n1(*M2)) - 7.6)
def side(name, C0, u, sgn, s_, o=14.2):                 # 옆 일방통행 길
    n = np.array((-u[1], u[0])) * sgn; P = [C0, C0 + u * 16 + n * o, C0 + u * s_ + n * o, C0 + u * (s_ + 20)]; return P
SIDE = []
for nm, C0, u, s_ in (('남서', SW0, us, 104), ('북동', NE0, un, 100)):
    for sg in (1, -1): P = side(nm, C0, u, sg, s_); SIDE.append(Road(f'고산자로 {nm} {"오른쪽" if sg > 0 else "왼쪽"} 옆길', [(R1(P[0]), R1(P[1]), None), (R1(P[1]), R1(P[2]), None), (R1(P[2]), R1(P[3]), None)], 10, .6, 2, 'oneway: %d, ' % (1 if sg > 0 else -1), zone=False))
def tun(M1, M2):                                       # 오거리 밑을 도는 굴: 양쪽 입구를 곧게 지나 가운데서 휜다
    return LineString(bez(M1, M2, np.array(J), 26))
SDT = tun(M1, M2); SDH = pw([(0, UN['남서쪽']['h1']), (SDT.length, UN['북동쪽']['h1'])]); SDM = SDT.interpolate(.5, normalized=True); SDM = R1((SDM.x, SDM.y))
SWALK = []                                              # 옆길 바깥 보도
for C0, u, s_ in ((SW0, us, 104), (NE0, un, 100)):
    for sg in (1, -1): n = np.array((-u[1], u[0])) * sg; SWALK.append((R1(C0 + u * 18 + n * 22), R1(C0 + u * (s_ - 4) + n * 22)))
MM1, MM2 = R1(SW0 + us * 124), R1(NE0 + un * 120); MAIN = [Road('고산자로 남서(오거리 앞)', [(MM1, J, None)], 38, 8, 8, zone=False), Road('고산자로 북동(오거리 앞)', [(MM2, J, None)], 38, 8, 8, zone=False)]
JW2 = SIDE[1 if (np.array((-us[1], us[0])) @ (np.array((1241.6, -1212.7)) - SW0)) < 0 else 0]        # 서쪽에서 오는 길이 만나는 옆길
_o = 1 if JW2 is SIDE[0] else -1; W5 = R1(SW0 + us * 56 + np.array((-us[1], us[0])) * 14.2 * _o)
a, b, c = JW2.segs[1]; JW2.segs[1:2] = [(a, W5, None), (W5, b, None)]
ALLR = ROADS + SIDE + MAIN
# ── 철길 동쪽 마조로1길: 행당지하차도 동쪽 입구 앞이 움푹 내려가 있다 ──
EN = (2079.5, -727.0); EH_ = -46.5; EPX = 2069.6
MJN = Road('마조로1길 북', chain([EN, (2077.5, -752), (2075.5, -790), (2076, -830), (2078.5, -880)]), 9, 1.5, 2, zone=False); MJS = Road('마조로1길 남', chain([EN, (2082, -704), (2098, -680), (2124, -659), (2160, -649), (2205, -650), (2252.9, -665.4)]), 9, 1.5, 2, zone=False)
def rise(r, L=66): e = r.line.interpolate(L); return pw([(0, EH_), (9, EH_), (L, n1(e.x, e.y))])
SHAPES += strip('행당지하차도 동쪽 마조로1길 북', MJN.line, rise(MJN), 9, 66, 7.4, 7.4, 9) + strip('행당지하차도 동쪽 마조로1길 남', MJS.line, rise(MJS), 9, 66, 7.4, 7.4, 9) + [('행당지하차도 동쪽 입구 앞', [(EPX, -738.5, EH_), (2086.6, -737, EH_), (2089.4, -717, EH_), (2073.5, -713.5, EH_), (EPX, -714.5, EH_)], '01010')]
ALLR += [MJN, MJS]
# ── 새 높이가 들어간 바깥 땅 ──
_SH = [(Polygon([q[:2] for q in P]), P) for _, P, _ in SHAPES]
def outer(x, z):                                        # 게임이 보게 될 땅 높이(단지 바깥)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = nat(x, z); pt = shapely.points(x, z)
    for g, P in _SH:
        k = shapely.distance(g, pt) < .05
        if not k.any(): continue
        h = [q[2] for q in P]
        if max(h) - min(h) < .001: o[k] = h[0]; continue
        A = np.c_[[q[0] for q in P], [q[1] for q in P], np.ones(len(P))]; c = np.linalg.lstsq(A, np.array(h), rcond=None)[0]; o[k] = c[0] * x[k] + c[1] * z[k] + c[2]
    return o
# ── 단지·광장 부지: 길로 둘러싸인 덩어리에서 길과 보도를 뺀 자리 ──
_hull = Polygon(np.vstack([RG1.line.coords, RG2.line.coords, RGW.line.coords, RG3.line.coords, np.array(RW3.line.coords)[::-1], np.array(RW2.line.coords)[::-1], np.array(RW1.line.coords)[::-1]])).buffer(0)
PAD = Polygon([(1860.8, -1125.3), (1873.8, -1127.4), (1877.8, -1102.6), (1864.8, -1100.5)])      # 6-1번 출구 육교 계단(왕십리역 모델에 있음)
_cut = unary_union([r.buf(0, 1) for r in (RG1, RG2, RGW, RG3, RW1, RW2, RW3)] + [PAD.buffer(.2, join_style=2), Polygon([(1976, -697), (1994, -702), (2024, -704), (2030, -672), (1978, -648)])] + [Polygon([q[:2] for q in P]).buffer(.05) for n_, P, _ in SHAPES if n_.startswith(('왕십리로 오르막', '왕십리광장로 오르막'))])
SITE = max(geoms(_hull.difference(_cut)), key=lambda g: g.area); SITE = max(geoms(Polygon(SITE.exterior, [h for h in SITE.interiors if Polygon(h).area > 60]).simplify(.15).buffer(-1).buffer(1)), key=lambda g: g.area)
NPL = Polygon([D(*p) for p in ((1183, 312), (1222, 312), (1226, 262), (1205, 232), (1200, 180), (1228, 130), (1268, 98), (1330, 84), (1392, 88), (1405, 130), (1426, 262), (1434, 296), (1424, 312), (1452, 320), (1460, 330), (1180, 330))]).buffer(0)
NPL = max(geoms(Polygon([(1744.5, -1290), (1790, -1297), (1838, -1291), (1843.5, -1262), (1850, -1206), (1852.5, -1170), (1734, -1160), (1737, -1196), (1741, -1222), (1730, -1240), (1729.5, -1262)]).difference(unary_union([RG1.buf(0, 1), LineString([PZ, (1854.3, -1271.3), (1869.8, -1408.9)]).buffer(15.2)]))), key=lambda g: g.area)
SITES = [SITE, NPL]; ALLS = unary_union(SITES)
# ── 아파트·상가 자리(스카이뷰 지붕에 맞춘 값): 이름 → x, z, 회전, 배율 ──
APT = {'101': (1833.6, -1038, 0, 1.49), '102': (1839.3, -956.2, 6.2, 1.55), '103': (1903, -918.2, -83.4, 1.48), '104': (1858.8, -867.3, 1, 1.5), '105': (1932.6, -819, -83.6, 1.5), '106': (1720.5, -1061, -49.7, 1.55), '107': (1752.5, -989.0, 0, 1.46)}
SHP = {'스시도쿠': (1667, -1126, 2, 1.45), '블루라군': (1677.2, -1105.8, 0, 1.69), '서울숲삼부상가': (1875.2, -812.5, 0, 1.73)}
P_ = lambda *q: Polygon(q).buffer(0)
AF = {'101': P_((1773.5, -1041), (1891.5, -1054.5), (1894, -1033.5), (1777, -1020)), '102': P_((1789.5, -959.5), (1887, -970), (1889, -951), (1791.5, -940.5)), '103': P_((1888, -948), (1908.5, -950), (1915.5, -888), (1895, -886)), '104': P_((1818, -873.5), (1897.5, -882.5), (1899.5, -860.5), (1820, -852)), '105': P_((1917, -864.5), (1938, -866.5), (1948, -774), (1927.5, -771.5)), '106': P_((1705, -1091), (1748, -1041), (1734, -1030), (1692, -1080)), '107': P_((1737, -1015.5), (1757.5, -1017), (1760, -990.5), (1767.5, -991), (1770.5, -963), (1750.5, -961), (1748, -988), (1740, -987.5))}
SF = {'스시도쿠': unary_union([P_((1641, -1138), (1705, -1141), (1706.5, -1125), (1690, -1122), (1655, -1119), (1642, -1117)), P_((1621, -1119), (1634, -1127), (1642, -1115), (1629, -1106))]), '블루라군': P_((1652, -1108), (1658.8, -1114.8), (1666.2, -1109.2), (1672, -1111), (1690, -1116), (1700, -1119), (1709, -1117), (1720, -1104), (1706.8, -1093.1), (1700.7, -1092.8), (1689, -1081), (1679, -1080.5)), '서울숲삼부상가': P_((1844, -838), (1857, -838), (1899, -842.5), (1905, -791), (1897, -786), (1846, -822))}
# ── 왕십리로 상가 줄(건물 바닥 네모: 길 쪽 북 → 길 쪽 남 → 뒤 남 → 뒤 북) ──
ST = {'b0': ((1609.5, -1097.5), (1616.5, -1089.5), (1630, -1099.5), (1622, -1108.5)), 'sol': ((1613.8, -1086.2), (1626.2, -1069.2), (1637.8, -1080.8), (1624.8, -1094.6)), 'fine': ((1632.0, -1071.0), (1648.0, -1044.5), (1667.5, -1057.5), (1650.5, -1080.5)), 'jeon': ((1648.4, -1042.6), (1654.6, -1034.8), (1661.8, -1040.2), (1656.2, -1047.4)),
      'kwae': ((1656.6, -1032.4), (1669.6, -1015.2), (1681.2, -1027.2), (1668.4, -1044.6)), 'gacha': ((1669.6, -1012.8), (1684.0, -1001.6), (1688.0, -1006.4), (1673.4, -1018.0)), 'beige': ((1689.6, -1000.2), (1702.0, -985.6), (1707.0, -993.0), (1698.6, -1008.6)), 'lime': ((1677.0, -993.2), (1688.4, -979.6), (1696.2, -985.6), (1685.6, -996.4)), 'print': ((1688.8, -979.2), (1700.0, -964.4), (1707.4, -970.8), (1696.4, -985.2)), 'black': ((1700.4, -963.8), (1706.2, -955.0), (1715.0, -962.0), (1708.0, -970.2)),
      'soom': ((1706.6, -954.4), (1720.0, -938.4), (1730.4, -949.0), (1715.4, -961.8)), 's284': ((1721.0, -937.2), (1733.6, -919.6), (1744.0, -930.6), (1732.6, -944.4)), 'pink': ((1733.8, -916.0), (1746.6, -893.4), (1768.6, -912.4), (1750.6, -931.6)), 'vet': ((1751.6, -895.4), (1768.4, -879.8), (1778.6, -889.6), (1761.4, -907.6))}
STF = {k: Polygon(v) for k, v in ST.items()}
if __name__ == '__main__':
    import cv2; K = 2.4; x0, z0 = 1390, -1345; M = np.array([[.55122793, .00054674, 1065.3308 - x0], [-.00049852, .54939723, -1355.1394 - z0]]) * K; im = cv2.warpAffine(cv2.resize(cv2.imread('/home/claude/work/sat.png'), (2419, 1512)), M, (int(690 * K), int(920 * K))); im = cv2.convertScaleAbs(im, alpha=1.4, beta=12); q = lambda p: tuple(int(v) for v in ((p[0] - x0) * K, (p[1] - z0) * K)); pl = lambda g, c, w=2: [cv2.polylines(im, [np.array([q(p) for p in r.coords])], True, c, w) for r in [g.exterior, *g.interiors]]
    for g in SITES: pl(g, (0, 0, 255), 3)
    for r in ALLR: [pl(g, (0, 255, 0), 1) for g in geoms(r.line.buffer(r.w / 2, cap_style=2))]; cv2.polylines(im, [np.array([q(p) for p in r.line.coords])], False, (255, 255, 0), 1)
    for n, P, _ in SHAPES: cv2.polylines(im, [np.array([q(p) for p in P])], True, (255, 0, 255), 1); c = np.mean([p[:2] for p in P], 0); cv2.putText(im, f'{np.mean([p[2] for p in P]):.0f}', q(c), 0, .4, (0, 255, 255), 1)
    for g in [*AF.values(), *SF.values(), *STF.values()]: [pl(h, (255, 120, 0), 1) for h in geoms(g)]
    cv2.imwrite('/home/claude/work/lay.jpg', im); print('부지', round(SITE.area), round(NPL.area), SITE.bounds, '오르막', round(L3), round(L4), len(SHAPES))
