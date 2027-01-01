# 베네치아메가몰(황학동 롯데캐슬 베네치아) 배치: 둘레 길, 부지, 상가·동 윤곽. 높이는 게임 raw(우리집 = 0), 점은 px.py
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -400.0, -2810.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 지형
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p); R1 = r1_
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q))
# ── 길 ── 마디: px 또는 ('r', raw). 난계로·청계천로는 게임 길 그대로 두고 만나는 자리에서만 나눈다
NV0, NV1 = (-117.4, -2884.8), (-98.4, -2318.0)          # 난계로(황학교 남쪽 ~ 황학사거리)
nv = lambda z: r1_((NV0[0] + (NV1[0] - NV0[0]) * (z - NV0[1]) / (NV1[1] - NV0[1]), z))
YD = (-695.7, -2825.8)                                   # 영도교 남쪽: 마장로9길이 시작하는 마디
JU, J23, JS = nv(-2769.5), nv(-2741.6), nv(-2826.0)
CGA, CGB, CGC = (-215.5, -2951.2), (-118.7, -2923.7), (-167.1, -2942.5)      # 청계천로 남쪽 마지막 토막(오른쪽 길이 갈라진다)
_m = .46; JT = r1_(bz(CGA, CGB, CGC, _m)); CT1 = r1_(np.array(CGA) + (np.array(CGC) - CGA) * _m); CT2 = r1_(np.array(CGC) + (np.array(CGB) - CGC) * _m)
J1, J2, JC, JD = (228, 1130), (252, 1215), (1530, 1092), (1548, 1146)
class Road:                                             # 마디 사이 가운데를 지나는 부드러운 길. J = 꼭 지나는 마디 번호, H = 마디 높이(None이면 원래 지형)
    def __init__(s, name, nodes, W, lanes, J=(), H=None, ex=''):
        s.name, s.lanes, s.ex = name, lanes, ex; N = [np.array(r1_(n[1]) if n[0] == 'r' else r1_(D(*n)), float) for n in nodes]; n = len(N); J = {0, n - 1, *J}; s.segs = []; ks = sorted(J); s.wi = []; s.N = N
        for a, b in zip(ks, ks[1:]):
            if b - a == 1: s.segs.append((r1_(N[a]), r1_(N[b]), None)); s.wi.append(a); continue
            m = [N[a]] + [(N[i] + N[i + 1]) / 2 for i in range(a + 1, b - 1)] + [N[b]]
            for i in range(len(m) - 1): s.segs.append((r1_(m[i]), r1_(m[i + 1]), r1_(N[a + 1 + i]))); s.wi.append(a + 1 + i)
        s.W = [W(i) if callable(W) else W for i in s.wi]; s.w, s.sw = s.W[-1]; mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); pt = [np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)]) for g in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length; s.parts = [(LineString(q), a / 2 + b) for q, (a, b) in zip(pt, s.W)]
        if H: d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L; h = [float(nat(*N[k])[0]) if v is None else v for k, v in H.items()]
        else: k = max(2, round(s.L / 28)); d = np.linspace(0, s.L, k + 1); q = np.array([s.line.interpolate(v).coords[0] for v in d]); h = nat(q[:, 0], q[:, 1])
        s.f = PchipInterpolator(d, h)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def edge(s, P): return np.min([shapely.distance(l, P) - h for l, h in s.parts], axis=0)
    def buf(s, m=0): return unary_union([l.buffer(h + m) for l, h in s.parts])
r = lambda p: ('r', p)
DK = -25.3                                               # 상가 뒤 윗길(데크) 높이. 아랫길(−40.9)보다 실제 10.0m 위(사진에서 잰 값)
up_ = lambda p: round(float(min(DK - .3, -40.9 + (float(nat(*D(*p))[0]) + 40.9) * 1.75)), 1)      # 윗길과 맞닿는 뒷동네 길: 원래 비탈을 그만큼 키운다
R_9 = Road('마장로9길', [r(YD), (100, 905), (152, 992), J1, J2, (266, 1310), (276, 1420), (284, 1540)], (18, 4.5), 4, (3, 4))
h1_, h2_ = [float(R_9.h(*D(*j))[()]) for j in (J1, J2)]
R_U = Road('롯데캐슬 윗길', [J1, (300, 1117), (385, 1106), (476, 1180), (570, 1136), (668, 1066), (720, 1038), (820, 1054), (925, 1082), (1020, 1092), (1130, 1139), (1230, 1184), (1320, 1228), (1400, 1240), (1470, 1152), JC, (1580, 1078), (1800, 1073), (2000, 1069), (2110, 1066), r(JU)], (9, 1.6), 2, (15,), {0: h1_, 2: h1_ + .5, 3: -38.0, 5: -32.6, 6: -30.4, 7: -27.4, 8: DK, 15: DK, 16: DK, 17: -27.6, 18: -33.4, 19: -37.4, 20: None})
R_23 = Road('난계로23길', [JC, JD, (1700, 1140), (1950, 1141), (2120, 1146), r(J23)], (9, 2), 2, (1,), {0: DK, 1: DK - .1, 2: -27.6, 3: -33.0, 4: -37.0, 5: None})
R_21 = Road('난계로21길', [J2, (330, 1194), (400, 1188), (470, 1258), (556, 1240), (622, 1190), (736, 1096), (826, 1148), (938, 1218), (990, 1132), (1110, 1196), (1240, 1264), (1360, 1306), (1442, 1330), (1500, 1198), JD], (8, 1.5), 2, (), {0: h2_, 2: up_((400, 1188)), 4: up_((556, 1240)), 6: up_((736, 1096)), 8: -35.0, 10: -31.8, 12: -27.2, 13: -25.7, 15: DK - .1})
R_S = Road('청계천로 오른쪽 길', [r(JT), (2062, 462), (2112, 516), (2150, 580), (2180, 690), (2206, 790), r(JS)], (6.5, 1.5), 1, ())
ROADS = [R_9, R_U, R_23, R_21, R_S]; RD = {q.name: q for q in ROADS}
cv = lambda a, b, c: LineString([bz(a, b, c, t) for t in np.linspace(0, 1, 20)])
KEEP = [(cv((-695.7, -2825.8), (-606, -2883.5), (-650.5, -2856)), 12.6), (cv((-606, -2883.5), (-514.3, -2928.7), (-562, -2910.5)), 12.6), (cv((-514.3, -2928.7), (-415.9, -2955.9), (-465.5, -2947.1)), 12.6), (cv((-415.9, -2955.9), (-316.2, -2963.3), (-365.9, -2963.7)), 12.6), (cv((-316.2, -2963.3), CGA, (-266.1, -2961.3)), 12.6), (cv(CGA, CGB, CGC), 12.6), (LineString([CGB, NV0]), 20.5), (LineString([NV0, NV1]), 22.5)]
KEEPB = unary_union([l.buffer(h) for l, h in KEEP]); FALL = 46; ENDS = (YD, JU, J23, JS, JT, D(284, 1540))
def blend(x, z):                                         # 둘레 땅: 새 길 높이로 잇는다
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: d = np.maximum(0, q.edge(P)); e = shapely.distance(q.line, P); w = (1 / (np.minimum(1, e / (q.w / 2 + q.sw)) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL)
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 4) / 22)
    w = w * sm(shapely.distance(KEEPB, P) / 9 + np.where(d0 < .5, .25, 0)); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 청계천로·난계로·마장로9길·21길·23길 사이
_all = Polygon([YD, *KEEP[0][0].coords, *KEEP[1][0].coords, *KEEP[2][0].coords, *KEEP[3][0].coords, *KEEP[4][0].coords, *KEEP[5][0].coords, NV0, J23, *list(R_23.line.coords)[::-1][1:-14], *list(R_21.line.coords)[::-1], D(*J2), *substring(R_9.line, 0, R_9.line.project(Point(D(*J2)))).coords[::-1]]).buffer(0)
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB]); BLOCKS = sorted([Polygon(g.exterior).simplify(.08) for g in geoms(_all.difference(_cut).buffer(-.4).buffer(.4), 100)], key=lambda g: -g.area); SITE = unary_union(BLOCKS); MAIN = BLOCKS[0]
# ── 상가 아랫길 ── 데크 옆·동 밑을 지나는 길(모델 안 길)
B0 = -40.9
LOW = LineString(shapely.LineString(D_((262, 1116), (318, 1112), (372, 1096), (428, 1072), (484, 1046), (560, 1010), (630, 980), (700, 960), (750, 955), (810, 963), (870, 981), (930, 994), (1000, 993), (1100, 988), (1500, 985), (2000, 985), (2165, 985))).segmentize(6).coords); LW = 4.3; WK_ = 3.0      # 길 반폭, 상가 쪽 보도 폭(raw)
def _smooth(l, n=3):
    P = np.array(l.coords)
    for _ in range(n): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return LineString(P)
LOW = _smooth(LOW, 6)
_big = box(-900, -3100, 0, -2500); _w0 = Point(LOW.coords[0]); NORTH = max(geoms(Polygon([(-900, -3100), (0, -3100), (0, LOW.coords[-1][1]), *list(LOW.coords)[::-1], (-900, LOW.coords[0][1])]).buffer(0)), key=lambda g: g.area); SOUTH = _big.difference(NORTH)
lowoff = lambda d: LOW.buffer(d, cap_style=2, join_style=1)
# ── 상가(포디움) ── 북서 원통 C1, 북동 원통 C2(px 가운데, 반지름 px)
C1, C2 = ((392, 968), 104), ((2035, 655), 52); CYL = [Point(D(*c)).buffer(q * K, 48) for c, q in (C1, C2)]
POD0 = G_((330, 885), (400, 815), (480, 765), (560, 714), (640, 672), (735, 636), (830, 607), (930, 580), (1011, 560), (1018, 551), (1058, 546), (1054, 527), (1178, 512), (1181, 531), (1224, 526), (1290, 520), (1400, 518), (1560, 530), (1690, 548), (1850, 592), (1990, 640), (2035, 655), (2086, 690), (2104, 800), (2108, 962), (2108, 1060), (1000, 1060), (400, 1060))
POD = max(geoms(unary_union([POD0, CYL[0], CYL[1]]).intersection(NORTH).difference(lowoff(LW + WK_)).intersection(MAIN.buffer(-1)).buffer(-.3).buffer(.3)), key=lambda g: g.area).simplify(.12); POD = Polygon(POD.exterior)
HROOF, H1F = 28.4, 5.2                                   # 상가 지붕(아랫길 0 기준 실제 m), 1층 높이
GATE_A = ((1054, 527), (1178, 512))                       # 북쪽 정문 앞면(px)
PASS = G_((1588, 1000), (1588, 500), (1682, 500), (1682, 1000)).intersection(POD)      # 이마트·GS25 가운데 통로(남북으로 뚫린다)
# ── 동 ── 스카이뷰 지붕 윤곽. 틀(px, 헬기장 가운데 = 0, 아래 = 남쪽 날개)을 동마다 돌린다. HALF = 오른쪽 반(왼쪽은 뒤집는다)
HALF = [(18, -72), (18, -135), (80, -175), (100, -144), (120, -161), (159, -101), (145, -90), (163, -63), (65, -6), (65, 72), (84, 72), (84, 142), (8, 142), (8, 112)]
OUTL = HALF + [(-x, y) for x, y in HALF[::-1]]
TOWN = {'101': ((494, 987), -37), '102': ((842, 794), -21), '103': ((1248, 940), 0), '104': ((1558, 728), 0), '105': ((1915, 905), 0)}
def loc(k, x, y): (cx, cy), a = TOWN[k]; c, s = cos(radians(a)), sin(radians(a)); return D(cx + x * c - y * s, cy + x * s + y * c)
T_ = lambda k, P: Polygon([loc(k, *p) for p in P]).buffer(0)
TW = {k: dict(G=T_(k, OUTL)) for k in TOWN}
T106 = dict(G=G_((1030, 557), (1236, 557), (1236, 585), (1250, 585), (1250, 690), (1236, 690), (1236, 692), (1030, 692)))
HT = {'101': 110, '102': 110, '103': 110, '104': 109, '105': 108, '106': 114}      # 동 꼭대기(아랫길 기준 실제 m, 사진에서 잰 값)
TALL = unary_union([t['G'] for t in TW.values()] + [T106['G']])
GATE_S = [(1022, 23), (1518, 30)]                        # 윗길에서 상가로 들어가는 문루(px x, 반폭)
if __name__ == '__main__':
    for q in ROADS: print(q.name, round(q.L), [round(dist(a, b)) for a, b, _ in q.segs], [round(float(q.f(v)), 1) for v in np.linspace(0, q.L, 9)])
    print('블록', [round(g.area) for g in BLOCKS], '상가', round(POD.area), '상가가 부지 밖', round(POD.difference(MAIN).area, 1)); print('마디', JT, JS, JU, J23)
    from PIL import Image, ImageDraw
    a = np.array(Image.open('/home/claude/venezia/B.png').convert('RGB')) / 255.; im = Image.fromarray((a ** .6 * 255).astype(np.uint8)); g = ImageDraw.Draw(im, 'RGBA'); f = lambda c: [P_(*q[:2]) for q in c]
    for q in ROADS:
        for l, h in q.parts: g.polygon(f(l.buffer(h, cap_style=2).exterior.coords), fill=(255, 220, 0, 60))
        for (l, h), (w, s) in zip(q.parts, q.W): g.polygon(f(l.buffer(w / 2, cap_style=2).exterior.coords), fill=(255, 60, 0, 60)); c = f(l.coords)[0]; g.ellipse([c[0] - 5, c[1] - 5, c[0] + 5, c[1] + 5], fill=(0, 255, 255))
    for q in BLOCKS: g.line(f(q.exterior.coords), fill=(0, 255, 80), width=3)
    g.line(f(POD.exterior.coords), fill=(255, 160, 0), width=4); g.polygon(f(lowoff(LW).exterior.coords), fill=(80, 160, 255, 90)); g.line(f(PASS.exterior.coords), fill=(255, 255, 0), width=3)
    for t in [*TW.values(), T106]:
        for q in t.values(): g.line(f(q.exterior.coords), fill=(255, 0, 255), width=3)
    im.crop((0, 300, 2448, 1600)).resize((1700, 903)).save('/home/claude/venezia/plan.png')
