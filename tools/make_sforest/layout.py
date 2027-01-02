# 서울숲푸르지오 1·2차 배치. 좌표는 게임 raw, 높이도 raw(우리집 = 0). 점은 px.py의 좌표식(브이월드 지도 자리)
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
import junction as JN
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; SB = 1.56; OX, OZ = -130.0, 1560.0           # 실제 1m = raw 1.56 — 땅·동 모두 실제 크기
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
# ── 길 ── 마디 (점, 높이). 높이가 None이면 원래 지형
# 금호로(금호3가길 아래)·금호로3길·삼거리·굴다리·뚝섬로 서쪽은 여기서 놓는다(힐스테이트 자료가 놓은 옛 자리 길은 apply_map.py가 지운다)
JS, JB, WN, WE = JN.JS, JN.JB, JN.WN, JN.WE            # 금호로 삼거리, 1차 후문 어귀, 뚝섬로 서쪽 마디
KN0 = (213.5, 1128.8); KN = (187.5, 1226.6); N0 = (-4.5, 1200.4); P3 = (-21.8, 1170.3)      # 금호사거리, 금호로3가길 어귀, 금호로3길의 3가길·1길 어귀
N3 = (127.6, 1391.0); GT = (131.9, 1377.3)              # 금호로3길 끝, 힐스테이트 시계탑 쪽 입구
K = JS; PZ = (-66.5, 1648.4); J46 = (-155.6, 1331.4); W46 = (-324.2, 1274.2)
RB = r1_(VB(900, 274)); JA = r1_(VB(1052, 163)); JB2 = r1_(VA(835, 395))      # 정문길 끝 네거리, 단지길 갈림, 109동 앞
class Road:
    def __init__(s, name, nodes, w, sw, lanes, ex=''):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; N_ = [np.array(r1_(n[0]), float) for n in nodes]; hs = [n[1] for n in nodes]; n = len(N_)
        if n == 2: s.segs = [(r1_(N_[0]), r1_(N_[1]), None)]
        else: m = [N_[0]] + [(N_[i] + N_[i + 1]) / 2 for i in range(1, n - 2)] + [N_[-1]]; s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(N_[i + 1])) for i in range(len(m) - 1)]
        mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); s.line = LineString(np.vstack([np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = np.array([s.line.project(Point(p)) for p in N_]); d[0], d[-1] = 0, s.L; h = np.array([float(nat(*p)[0]) if v is None else v for p, v in zip(N_, hs)]); s.f = PchipInterpolator(d, h); shapely.prepare(s.line)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
    def split(s, p):                                      # p에서 가장 가까운 자리에서 토막을 나누고 그 점을 돌려준다(모양은 그대로)
        m = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); T = np.linspace(.04, .96, 93); _, i, t = min((float(np.hypot(*(bz(g[0], g[1], m(g), t) - np.array(p)))), i, t) for i, g in enumerate(s.segs) for t in T); a, b, c = s.segs[i]; k = m(s.segs[i]); q = r1_(bz(a, b, k, t)); mix = lambda u, v: r1_(np.array(u) + (np.array(v) - u) * t)
        s.segs[i:i + 1] = [(a, q, mix(a, k) if c else None), (q, b, mix(k, b) if c else None)]; return q
class Ref(Road):                                          # 힐스테이트 자료가 이미 놓은 길: 모양·높이를 재는 데만 쓰고 지도에는 넣지 않는다
    def __init__(s, name, segs, w, sw):
        s.name, s.w, s.sw, s.lanes, s.ex, s.segs = name, w, sw, 2, '', segs; s.line = LineString(np.vstack([np.array([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, (a, b, c) in enumerate(segs)])); s.L = s.line.length
        d = np.linspace(0, s.L, max(3, int(s.L / 12))); s.f = PchipInterpolator(d, [float(nat(*s.line.interpolate(v).coords[0])[0]) for v in d]); shapely.prepare(s.line)
def R(*q, f=D): return [((f(*p[:2]) if len(p) == 3 else p[0]), p[-1]) for p in q]
TW = ', swStyle: "twotone"'
R_K0 = Road('금호로', [(KN0, None), ((204.5, 1178), None), (KN, None)], 25, 8, 6, TW)
R_KH = Road('금호로', [(KN, None), ((172, 1270), None), ((155.5, 1310), None), ((143.5, 1345), None), (GT, None), (N3, None), ((118, 1420), None), ((104.5, 1451), None), ((93, 1480), None), ((77, 1520), None), ((61, 1560), None), ((46.5, 1598), None), ((36.5, 1627), None), (JS, JN.G0)], 29, 8, 6)
N3, GT = R_KH.split(N3), R_KH.split(GT)
R_P = Road('금호로1길 어귀', [(K, JN.G0), ((9.5, 1651.2), -43.5), ((-10, 1646.6), -43.5), ((-36, 1645.6), -43.6), (PZ, -43.4)], 15, 1.9, 4, TW)
R_1A = Road('금호로1길', [(PZ, -43.4), ((-98, 1640), None), (VC(447, 200), None), (VC(446, 130), None), (VC(440, 60), None), (VE(365, 680), None), (VE(325, 570), None), (VE(307, 490), None), (VE(310, 400), None), (VE(320, 300), None), (VE(325, 210), None), (VE(335, 130), None), (VE(326, 30), None), (VF(255, 680), None), (VF(253, 590), None), (VF(240, 515), None), (J46, None)], 7.6, 1.8, 2, TW)
R_1B = Road('금호로1길', [(J46, None), (VF(228, 400), None), (VF(270, 310), None), (VF(340, 200), None), (VF(420, 110), None), (VF(480, 40), None), ((-76, 1194), None), ((-60, 1177), None), (P3, None)], 7.6, 1.8, 2, TW)
R_3T = Road('금호로3길', [((-35.2, 1138.1), None), ((-28.8, 1154.3), None), (P3, None)], 9, 2, 2)
R_3A = Road('금호로3길', [(P3, None), ((-15.2, 1186.5), None), (N0, None)], 9, 2, 2)
R_3 = Road('금호로3길', [(N0, None), ((12.4, 1227), None), ((26.5, 1250), None), ((40.6, 1270), None), ((57.6, 1294.5), None), ((71.7, 1314.8), None), ((85.8, 1336), None), ((99.9, 1356), None), ((111, 1371), None), (N3, None)], 9, 2, 2)
R_46 = Road('독서당로46길', [(J46, None), ((-192, 1316.5), None), ((-215.4, 1295), None), ((-228.7, 1268), None), ((-238, 1247), None), ((-265.2, 1251.7), None), ((-295, 1265), None), (W46, None)], 7.6, 1.8, 2, TW)
R_W = Road('뚝섬로', [(JN.WJ, None), (WN, None), ((-210, 1937.4), None), ((-239, 1967.5), None), ((-276, 2003), None), ((-315.3, 2038.6), None), ((-362.7, 2082), None), (WE, None)], 27, 3, 6)
WN = R_W.split(WN)
RG = Road('서울숲푸르지오 정문길', [(PZ, -43.4), (VC(560, 352), -43.2), (VC(490, 415), -42.6), (VC(400, 490), -41.8), (JA, -41.0), (VB(1004, 222), -40.6), (VB(952, 266), -40.4), (RB, -40.4)], 8, 1.4, 2); JA = RG.split(JA)
RC = Road('서울숲푸르지오 단지길', [(RB, -40.4), (VB(800, 270), -38.8), (VB(720, 255), -36.8), (VB(688, 190), -35.2), (VB(678, 130), -33.8), (VB(678, 50), -32.0), (VA(678, 665), -30.4), (VA(650, 612), -29.0), (VA(600, 588), -27.8)], 7.4, 1.3, 2)
RD_ = Road('서울숲푸르지오 단지길', [(JA, -41.0), (VA(1000, 740), -39.0), (VA(920, 670), -36.2), (VA(850, 590), -32.4), (VA(836, 500), -28.6), (JB2, -25.4)], 7.4, 1.3, 2)
RE = Road('서울숲푸르지오 단지길', [(VA(966, 262), -25.0), (VA(966, 330), -25.0), (VA(958, 380), -25.1), (VA(900, 392), -25.2), (JB2, -25.4)], 7.4, 1.3, 2)
RF = Road('서울숲푸르지오 단지길', [(JB2, -25.4), (VA(760, 357), -23.6), (VA(650, 355), -20.6), (VA(500, 370), -16.8), (VA(385, 378), -14.4), (VA(296, 390), -12.8), (VA(266, 450), -12.4), (VA(266, 520), -12.8), (VA(284, 590), -13.8), (VA(287, 700), -15.4), (VA(287, 800), -16.6), (VB(290, 150), -17.6)], 7.4, 1.3, 2)
RH = Road('서울숲푸르지오 후문길', [(RB, -40.4), (VB(900, 330), -41.4), (VB(903, 410), -42.8), (VB(945, 495), -44.6), (VB(995, 550), -46.0), (JB, JN.W0 + .2)], 8, 1.4, 2)
OUTR = [R_K0, R_KH, R_P, R_1A, R_1B, R_3T, R_3A, R_3, R_46, R_W]; INR = [RG, RC, RD_, RE, RF, RH]; ROADS = OUTR + INR
_km = lambda a, b, c=None: LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)])
_RNW = JN.RNW.line; _RM = JN.RM.line
KEEP = [(_RNW, 5.0), (JN.RNW2.line, 5.0), (_RM, 13.2), (JN.RSW.line, 5.0), (JN.RSE.line, 5.0), (JN.RNE.line, 5.0), (JN.RU.line, 10.6), (_km(KN0, (92.9, 1135), (142.7, 1128.9)), 24), (_km((92.9, 1135), (-35.2, 1138.1), (42.9, 1141.3)), 24), (_km((-35.2, 1138.1), (-316.2, 1094.5), (-102.6, 1132.1)), 24), (_km(KN0, (229.8, 1032.5), (227.5, 1055.2)), 20.5), (_km(KN0, (262.8, 1135.7)), 21)] + [(_km(*q), 5.6) for q in ((N0, (44.6, 1194), (19.7, 1195.9)), ((44.6, 1194), (94.3, 1197), (69.7, 1192.2)), ((94.3, 1197), (143.5, 1206), (119, 1201.1)), ((143.5, 1206), KN))]      # 그대로 두는 길(가운데 선, 반폭): 삼거리 입체교차(junction.py), 독서당로, 금호로3가길
KEEPB = unary_union([l.buffer(h) for l, h in KEEP])
# ── 달맞이근린공원 ── 점은 사용자가 준 위성지도 px(M_). 산책로는 원래 산 모양을 따라가고 길 폭만 평평하게 다진다
_q = (complex(*VH(645, 715)) - complex(*VH(517, 190))) / complex(1372 - 1284, 912 - 578); M_ = lambda x, y: (lambda w: (w.real, w.imag))(complex(*VH(517, 190)) + complex(x - 1284, y - 578) * _q)
_s1o = [VH(*p) for p in ((665, 215), (668, 245), (685, 278), (770, 320), (880, 348), (1005, 405), (1080, 412), (1105, 450), (1140, 490), (1170, 560))]; _edge = LineString(_s1o)      # 1차와 맞닿는 선
def _off(p, d=5.0):                                     # 1차 부지에서 d만큼 떨어지게 산 쪽으로 민다
    e = np.array(_edge.interpolate(_edge.project(Point(p))).coords[0]); t = _edge.project(Point(p)); a, b = [np.array(_edge.interpolate(np.clip(t + k, 0, _edge.length)).coords[0]) for k in (-1, 1)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); return tuple(e + n * d)
class Path:
    def __init__(s, name, P, w, ends=(None, None)):
        q = np.array(P, float); l = LineString(q); n = max(3, int(l.length / 3)); q = np.array([l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)])
        for _ in range(5): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        s.name, s.w, s.line = name, w, LineString(q); s.L = s.line.length; d = np.linspace(0, s.L, max(4, round(s.L / 16))); h = np.array([float(nat(*s.line.interpolate(v).coords[0])[0]) for v in d]); h[1:-1] = (h[:-2] + 2 * h[1:-1] + h[2:]) / 4
        for i, v in zip((0, -1), ends): h[i] = h[i] if v is None else v
        s.f = PchipInterpolator(d, h); shapely.prepare(s.line)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
CLR = VH(645, 715); CLH = float(nat(*CLR)[0]) - .4; PX = VH(517, 190); PXH = float(nat(*PX)[0]); ENT = VH(1140, 580); ENH = -46.6
PATHS = [Path('능선길', [VH(*p) for p in ((500, 0), (503, 60), (505, 120), (517, 190))], 3.6, (None, PXH)), Path('능선길', [VH(*p) for p in ((517, 190), (527, 270), (535, 350), (545, 420), (600, 490), (620, 560), (650, 615), (650, 670), (645, 715))], 3.6, (PXH, CLH)),
    Path('푸르지오 뒷길', [ENT] + [_off(p, 7) for p in _s1o[-2:2:-1]] + [VH(*p) for p in ((676, 282), (662, 243), (630, 197), (570, 180), (517, 190))], 3.6, (ENH, PXH)),
    Path('강변 숲길', [ENT] + [VH(*p) for p in ((1100, 632), (1000, 662), (950, 665), (870, 640), (780, 608), (700, 612), (658, 650), (645, 715))], 3.2, (ENH, CLH))]
D1O, D2O = (-220.0, 1700.0), (-20.0, 1470.0)            # 1차·2차 땅 GLB 원점(가까이 가면 바로 불러오게 단지 한가운데)
PO = (-470.0, 1850.0)                                   # 공원 GLB 원점
FALL = 15; ENDS = (KN0, (-35.2, 1138.1), W46, JB, JS, WE, JN.WJ)
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: e = shapely.distance(q.line, P); w_ = q.w / 2 + q.sw; d = np.maximum(0, e - w_); w = (1 / (np.minimum(1, e / w_) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); near = np.min([shapely.distance(q.line, P) - q.w / 2 - q.sw for q in (R_P, R_KH)], axis=0)
    w = w * np.where(near < 1, 1, sm((dk + 6) / 12))      # 큰길 보도 안에서는 큰길 높이 그대로
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 3) / 20)
    H = n + (num / den - n) * w; dr = np.minimum(dk, d0)
    for q in PATHS: e = shapely.distance(q.line, P); t = sm(1 - (e - q.w / 2 - .6) / 5) * sm((dr + 3) / 5); H = H + (q.h(x, z) - H) * t; w = 1 - (1 - w) * (1 - t)
    for c, r, hh in ((CLR, 15.5, CLH), (ENT, 9.5, ENH)): t = sm(1 - (np.hypot(x - c[0], z - c[1]) - r) / 9) * sm((dr + 1) / 3); H = H + (hh - H) * t; w = 1 - (1 - w) * (1 - t)
    return H, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 2차: 금호로1길·3길·금호로로 둘러싸인 땅(푸른어린이공원·212동·새행복교회 포함). 1차: 학교·달맞이공원과 1길·뚝섬로 사이
_c = lambda r, rev=False: [tuple(p) for p in (r.line.coords[::-1] if rev else r.line.coords)]
_kd = R_KH.line.project(Point(N3)); _khl = substring(R_KH.line, _kd, R_KH.L)
_s2 = Polygon(_c(R_3A) + _c(R_3) + list(_khl.coords) + _c(R_P) + _c(R_1A) + _c(R_1B)).buffer(0)
_s1 = Polygon(list(substring(R_1A.line, 0, R_1A.line.project(Point(VE(330, 40)))).coords) + [E1(*p) for p in ((556, -66), (508, -48), (500, -8), (474, 30), (500, 150), (536, 276), (470, 330), (400, 366), (180, 390), (96, 388), (36, 322), (18, 246), (-58, 246), (-62, 400), (-46, 530), (-44, 620), (-100, 690))] + _s1o + [(-215, 1905), WN, JN.WJ, (-60, 1776), (-5, 1727), (12, 1690), K] + _c(R_P)).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB])
def _bl(g): return [Polygon(q.exterior).simplify(.08) for q in geoms(g.difference(_cut).buffer(-.5).buffer(.5), 60)]
_hs = open(ROOT + 'hillstate_ground_data.js', encoding='utf8').read(); _hs = json.loads(_hs[_hs.index('{', _hs.index('HILLSTATE_GROUND')):].split('};')[0] + '}'); HSR = [Polygon([(x * _hs['fit'][2] + _hs['fit'][0], z * _hs['fit'][2] + _hs['fit'][1]) for x, z in r]).buffer(0) for r in [_hs['edge']] + _hs.get('rings', [])]
BL2, BL1 = _bl(_s2), [g for g in _bl(_s1) if g.centroid.x + g.centroid.y < 1720 or g.area > 3000]; BL1 = [g for g in BL1 if g.area > 400]
SITE1, SITE2 = unary_union(BL1), unary_union(BL2)
# 금호로 동쪽 보도와 힐스테이트·인문아카데미·금호스포츠센터 부지 사이 띠: 보도블록 마당으로 메운다
_kd0 = R_KH.line.project(Point(150, 1326)); _eb = substring(R_KH.line, 24, R_KH.L - 6).buffer(64, cap_style=2, single_sided=True); _eb = _eb if _eb.contains(Point(170, 1326)) else substring(R_KH.line, 24, R_KH.L - 6).buffer(-64, cap_style=2, single_sided=True)
BL3 = [g for g in _bl(_eb.difference(unary_union(HSR + [LineString([GT, (156.6, 1390.6)]).buffer(6.9, cap_style=3), LineString([KN, (206.3, 1229.9)]).buffer(5.4, cap_style=3)])).buffer(-.6).buffer(.6)) if g.area > 60]; SITE3 = unary_union(BL3); BLOCKS = BL1 + BL2 + BL3; SITE = unary_union(BLOCKS)
# ── 동 ── 덩어리: 네 귀(px) 또는 (x0, y0, x1, y1). h = 1층 바닥 높이, F = 층수
rc = lambda a, b, c, d: [(a, d), (c, d), (c, b), (a, b)]
exec(open(os.path.join(HERE, 'outline.py'), encoding='utf8').read())      # DN: 동 윤곽(브이월드 지도 건물 선, raw)
DONG = {
 101: dict(h=-41.6, F=14, k='c'), 102: dict(h=-42.0, F=13, k='c'), 103: dict(h=-41.6, F=18, k='c'), 104: dict(h=-36.4, F=18, k='p'), 105: dict(h=-38.4, F=13, k='p'), 106: dict(h=-38.2, F=13, k='p'), 107: dict(h=-30.6, F=13, k='p'),
 108: dict(h=-31.6, F=13, k='p', ew=1), 109: dict(h=-22.2, F=13, k='p'), 110: dict(h=-25.4, F=13, k='p'), 111: dict(h=-25.0, F=5, k='p', ew=1), 112: dict(h=-16.6, F=5, k='p'), 113: dict(h=-10.8, F=5, k='p', ew=1), 114: dict(h=-10.8, F=5, k='p', ew=1),
 115: dict(h=-13.4, F=5, k='p', ew=1), 116: dict(h=-21.8, F=5, k='p', ew=1), 117: dict(h=-14.4, F=18, k='p'), 118: dict(h=-27.4, F=18, k='p'), 119: dict(h=-20.2, F=18, k='p'),
 201: dict(h=-39.2, F=14, k='d'), 202: dict(h=-39.2, F=15, k='d'), 203: dict(h=-39.2, F=15, k='d'), 204: dict(h=-39.2, F=15, k='d'), 205: dict(h=-39.2, F=15, k='d'), 206: dict(h=-39.2, F=15, k='d'),
 207: dict(h=-34.8, F=15, k='d', F2=[15, 12]), 208: dict(h=-33.2, F=15, k='d'), 209: dict(h=-31.6, F=15, k='d'), 210: dict(h=-31.8, F=15, k='d'), 211: dict(h=-35.6, F=13, k='d'), 212: dict(h=-43.6, F=12, k='d')}
for k, d in DONG.items():
    d['bp'] = [Polygon(q) for q in DN[k]]; d['ft'] = unary_union([q.buffer(.05) for q in d['bp']])
    if k in CORE: x, y = CORE[k]; d['corep'] = shapely.affinity.rotate(box(x - 6.6, y - 5.3, x + 6.6, y + 5.3), 45, origin='centroid'); d['ft'] = unary_union([d['ft'], d['corep'].buffer(3, join_style=2)])
    d['ft'] = Polygon(d['ft'].buffer(.6, join_style=2).buffer(-.6, join_style=2).exterior) if d['ft'].geom_type == 'Polygon' else d['ft'].convex_hull
    if k == 118: d['kidp'] = Polygon(KID); d['ft'] = unary_union([d['ft'], d['kidp'].buffer(.05)])
    c = d['ft'].centroid; d['c'] = (round(c.x, 1), round(c.y, 1))
PARK = Polygon([VH(*p) for p in ((470, -30), (780, -30), (780, 90), (755, 155), (660, 210), (668, 250), (690, 285), (775, 325), (880, 355), (1005, 410), (1080, 418), (1140, 500), (1185, 590), (1080, 700), (960, 800), (880, 870), (760, 960), (640, 960), (560, 860), (440, 820), (380, 700), (350, 560), (420, 420), (390, 300), (400, 200), (470, 150))]).difference(unary_union([SITE1.buffer(.4), _cut])); PARK = Polygon(max(geoms(PARK), key=lambda g: g.area).exterior).simplify(.5)
ALLF = unary_union([d['ft'] for d in DONG.values()])
# 1차 상가동(6층): 북쪽(금호로1길) 곧은 벽에 다섯 가게, 동쪽은 둥근 유리 모서리. 모서리 점은 카카오 지도 건물 윤곽
M1A, M1B, M1C, M1D = (-41.2, 1675.1), (-13.6, 1662.8), (-8.6, 1680.4), (-33.0, 1692.3); M1P = (M1A, M1B, M1C, M1D); M1O, M1R = (-12.5, 1672.0), 9.27
M1ARC = [(M1O[0] + M1R * cos(t), M1O[1] + M1R * sin(t)) for t in np.linspace(atan2(M1C[1] - M1O[1], M1C[0] - M1O[0]), atan2(M1B[1] - M1O[1], M1B[0] - M1O[0]), 10)]; MALL1 = Polygon([M1A, M1D, *M1ARC])
SHW = 4.8; _od = lambda x, z: R_KH.line.project(Point(D(*(lambda a, b: (((a - 505180) / .625 + 540) * .9, ((1123800 - b) / .625 + 496) * .9))(*(lambda q, u, v: (505794 + (-1.305 * u - .048 * v) / q * 2.5, 1124587 + (1.355 * v - .08 * u) / q * 2.5))(1.355 * -1.305 - .048 * .08, x - 231, z - 1222.4)))))
SH0, SH1 = _od(116, 1465.6), _od(87.2, 1533.6); SHS = SH0 + (SH1 - SH0) * .674      # 2차 상가: 금호로(R_KH)를 따라 시작·끝(카카오 지도 상가 줄), 단지로 오르는 현관 계단의 가운데·폭
G1P, G1A, G1H, G1S = None, None, None, 1.56                # 1차·2차 정문 GLB(저장소 주인이 준 모델) 자리 — 아래에서 정한다
def _gate():
    l = RG.line; q = [np.array(l.interpolate(d).coords[0]) for d in (28, 32, 36)]; u = (q[2] - q[0]) / np.hypot(*(q[2] - q[0])); a = atan2(-u[0], -u[1]); r = np.array((cos(a), -sin(a))); return q[1] + r * 1.5, a, float(RG.h(*l.interpolate(39).coords[0])) + .05, u, q[1]
G1P, G1A, G1H, G1U, G1C = _gate()
_gf = lambda o, a, k, *B: unary_union([Polygon([(o[0] + k * (x * cos(a) + z * sin(a)), o[1] + k * (-x * sin(a) + z * cos(a))) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]) for x0, z0, x1, z1 in B])
CAN1, CANA, CANL = np.array((-66.9, 1677.2)), .8, 8; _cu = np.array((cos(CANA), sin(CANA))); _cv = np.array((-_cu[1], _cu[0])) * 5.0; CANP = Polygon([CAN1 - _cu * 3 - _cv, CAN1 - _cu * 3 + _cv, CAN1 + _cu * CANL * 1.5 + _cv, CAN1 + _cu * CANL * 1.5 - _cv])      # 정문 안 지하주차장 입구: 정문길 왼쪽 옆
G2P, G2A, G2S = np.array((-40.0, 1633.0)), .165, 1.4; RAMP2 = Polygon([(-46.6, 1580), (-33, 1580), (-33, 1642), (-47, 1642), (-46.8, 1612)])      # 2차 정문과 그 안 지하주차장 길
GATEF = unary_union([_gf(G1P, G1A, G1S, (-12.9, -1.3, -6, 2), (-7, -8.8, -5.8, 0), (5.7, -3.7, 12.1, 2.7)), _gf(G2P, G2A, G2S, (-9.9, -2, -5.6, 2), (4.7, -13.6, 11.5, 2))]).buffer(3)      # 문주 둘레에는 나무·관목을 심지 않는다
if __name__ == '__main__':
    print('JS', JS, 'JB', JB, 'J46', J46); [print(r.name, round(r.L), [round(dist(a, b)) for a, b, _ in r.segs], [round(float(r.f(v)), 1) for v in np.linspace(0, r.L, 6)], [round(float(v), 1) for v in np.ravel([nat(*r.line.interpolate(t, normalized=True).coords[0]) for t in np.linspace(0, 1, 6)])]) for r in ROADS]
    print('블록', [round(g.area) for g in BLOCKS]); print('길·부지와 겹침', [(k, round(d['ft'].buffer(1).difference(SITE).area)) for k, d in DONG.items() if d['ft'].buffer(1).difference(SITE).area > .5])
    from PIL import Image, ImageDraw
    k0 = 2.2; x0, z0 = -620, 1110; im = Image.new('RGB', (int(900 * k0), int(1060 * k0)), (225, 228, 222)); g = ImageDraw.Draw(im, 'RGBA'); T = lambda c: [((p[0] - x0) * k0, (p[1] - z0) * k0) for p in c]
    for q in HSR: g.polygon(T(q.exterior.coords), fill=(200, 170, 220, 120), outline=(120, 60, 160))
    for l, h in KEEP: [g.polygon(T(q.exterior.coords), fill=(255, 0, 255, 60)) for q in geoms(l.buffer(h, cap_style=2))]
    for r in ROADS: g.polygon(T(r.buf().exterior.coords), fill=(255, 200, 0, 90)); g.polygon(T(r.line.buffer(r.w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 90))
    for q, c in [(b, (0, 130, 60)) for b in BL1 + BL2] + [(b, (0, 160, 200)) for b in BL3]: g.polygon(T(q.exterior.coords), fill=(*c, 40), outline=c)
    g.line(T(PARK.exterior.coords), fill=(0, 120, 255), width=2); [g.line(T(q.line.coords), fill=(90, 60, 30), width=4) for q in PATHS]; g.polygon(T(MALL1.exterior.coords), fill=(255, 0, 0, 120)); [g.polygon(T(q.exterior.coords), fill=(0, 0, 0, 150)) for q in geoms(GATEF.buffer(-3), .1)]; g.polygon(T(CANP.exterior.coords), fill=(0, 200, 255, 120)); g.polygon(T(RAMP2.exterior.coords), fill=(80, 80, 80, 120))
    for k, d in DONG.items(): [g.polygon(T(q.exterior.coords), fill=(0, 90, 255, 120)) for q in d['bp']]; g.text(T([d['c']])[0], str(k), fill=(255, 0, 0))
    for q in (R_KH,): a, b = [np.array(q.line.interpolate(v).coords[0]) for v in (SH0, SH1)]; g.line(T([a, b]), fill=(255, 255, 255), width=3)
    im.save('/home/claude/w/plan.png')
