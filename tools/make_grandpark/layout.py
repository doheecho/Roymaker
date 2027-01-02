# 서울어린이대공원 일대 배치. 좌표는 지도 px(카카오맵, 1px = 0.5m)로 적고 L()로 모델 m(x 동, z 남)로 바꾼다.
# 모델 원점 = raw (7930.5, 951.7), 1m = raw 1.56. 높이는 raw(우리집 = 0)로 적는다.
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union, polygonize
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 7930.5, 951.7; CX, CY = 1500, 1300
L = lambda x, y: ((x - CX) * .5, (y - CY) * .5)
RAW = lambda p: (p[0] * S + OX, p[1] * S + OZ)
# 지도 조각마다 왼쪽 위 px (캡처를 보고 바로 적기 위한 도우미)
_f = lambda ox, oy: (lambda *q: [(x + ox, y + oy) for x, y in q])
A, B, C, D, E_, F_, G, H_ = _f(0, 760), _f(1200, 760), _f(0, 1520), _f(1200, 1520), _f(1200, 0), _f(2400, 0), _f(2400, 760), _f(2400, 1520)   # 일반지도
Z1, Z2, Z3, Z4 = _f(350, 500), _f(1350, 480), _f(250, 1380), _f(1250, 1380)                                                            # 스카이뷰
PM = lambda q: Polygon([L(*p) for p in q]).buffer(0)
LM = lambda q: LineString([L(*p) for p in q])
M1 = lambda q: L(*q[0])
A1 = lambda v: np.atleast_1d(np.asarray(v, float))
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
geoms = lambda g, a=.01: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
big = lambda g: max(geoms(g, 0), key=lambda q: q.area)
def rect(c, w, d, deg): a = radians(deg); u, v = np.array((cos(a), sin(a))), np.array((-sin(a), cos(a))); c = np.array(c); return Polygon([c + u * w / 2 * i + v * d / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = gaussian_filter(np.array(_n['s']).reshape(_n['nz'], _n['nx']), 3.)     # 만들기 전 게임 지형(다시 뽑지 않는다)
def nat(x, z):                                          # 모델 m → raw 높이
    return map_coordinates(_G, [(A1(z) * S + OZ - _n['z0']) / _n['c'], (A1(x) * S + OX - _n['x0']) / _n['c']], order=1, mode='nearest')

# ── 둘레 큰길 ── 마디 px. 마지막 값은 차도 폭·보도·차로(raw)
def curve(nodes):                                       # 마디 → 2차 곡선 토막 [(a, b, 꺾임점|None)] (raw)
    P = [np.array(RAW(p)) for p in nodes]
    if len(P) == 2: return [(P[0], P[1], None)]
    m = [P[0]] + [(P[i] + P[i + 1]) / 2 for i in range(1, len(P) - 2)] + [P[-1]]; return [(m[i], m[i + 1], P[i + 1]) for i in range(len(m) - 1)]
bz = lambda a, b, c, t: (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
unraw = lambda x, z: ((x - OX) / S, (z - OZ) / S)
X1 = unraw(6883.1, 1258.7)                              # 어린이대공원역 교차로(이미 있는 마디)
X2 = L(2122, 2174)                                      # 구의사거리
X3 = L(3104, 1071)                                      # 아차산역사거리
X0 = unraw(8811.5, 138.8)                               # 아차산역삼거리 서쪽, 천호대로의 마지막으로 그대로 두는 마디
NR, KR = unraw(7611.3, -448.4), unraw(10950, 1480)      # 군자역 교차로 · 광나루역(이미 있는 마디)
class Road:
    def __init__(s, name, nodes, w, sw, lanes):
        s.name, s.w, s.sw, s.lanes = name, w, sw, lanes; s.segs = curve(nodes)
        q = [np.array([bz(a, b, (c if c is not None else (a + b) / 2), t) for t in np.linspace(0, 1, 14)]) for a, b, c in s.segs]
        s.line = LineString([unraw(*p) for p in np.vstack([k[(0 if i == 0 else 1):] for i, k in enumerate(q)])]); s.L = s.line.length; s.half = (w / 2 + sw) / S
        d = np.linspace(0, s.L, max(4, int(s.L / 60))); p = np.array([s.line.interpolate(v).coords[0] for v in d]); h = nat(p[:, 0], p[:, 1]); s.f = PchipInterpolator(d, h)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
ND = Road('능동로', [X1] + [L(*p) for p in ((232, 1560), (300, 1428), (372, 1266), (432, 1136), (482, 1002), (517, 905), (556, 795), (620, 622), (692, 448), (742, 330), (800, 180), (872, 8), (950, -180))] + [NR], 34, 6, 6)
GN = Road('광나루로', [X1] + [L(*p) for p in ((262, 1740), (402, 1812), (556, 1900), (700, 1985), (802, 2026), (952, 2066), (1100, 2096), (1240, 2117), (1420, 2131), (1620, 2142), (1820, 2155), (1990, 2166))] + [X2], 34, 6, 8)
JY = Road('자양로', [X2] + [L(*p) for p in ((2232, 2040), (2402, 1856), (2522, 1712), (2670, 1532), (2800, 1400), (2902, 1282), (3002, 1170))] + [X3], 27, 5, 6)
XJ = L(2708, 334)                                        # 아차산역삼거리(용마산로가 닿는 곳)
CH0 = Road('천호대로', [X0, L(2684, 304), XJ], 44, 6, 10)
CH = Road('천호대로', [XJ] + [L(*p) for p in ((2752, 390), (2804, 468), (2852, 560), (2900, 660), (2938, 758), (2972, 842), (3014, 930), (3060, 1004))] + [X3], 46, 7, 10)
CE = Road('천호대로 동쪽', [X3] + [L(*p) for p in ((3168, 1128), (3262, 1196), (3402, 1272), (3522, 1326), (3680, 1394), (4000, 1520), (4600, 1760))] + [KR], 42, 7, 8)
ROADS = [ND, GN, JY, CH0, CH, CE]

# ── 부지 둘레선(px, 능동로 북쪽부터 시계방향) ──
RING = [(650, 672), (720, 698), (790, 685), (935, 633), (1020, 628), (1090, 612), (1150, 575), (1195, 545), (1215, 522), (1250, 508), (1310, 500), (1385, 506), (1430, 520), (1462, 555), (1490, 588), (1540, 602), (1600, 600), (1640, 584), (1790, 492), (2032, 610), (2042, 638), (2272, 764), (2340, 735), (2480, 660), (2600, 606), (2690, 585), (2850, 578), (2920, 700), (2945, 742),
         (2650, 742), (2692, 860), (2620, 985), (2600, 1000), (2560, 1040), (2528, 1100), (2512, 1140), (2512, 1196), (2490, 1272), (2445, 1322), (2400, 1330), (2330, 1300), (2290, 1330), (2230, 1290), (2140, 1385), (2155, 1470), (2175, 1540), (2205, 1650), (2190, 1690), (2178, 1755), (2230, 1830), (2215, 1860), (2165, 1895), (2145, 1935), (2110, 2000), (2100, 2040), (2070, 2200), (1500, 2200), (600, 2000), (100, 1750), (250, 1400), (480, 850), (560, 640)]
PARKLINE = PM(RING)
LANE_N = LM(RING[1:27]).buffer(8.4, cap_style=2); LANE_E = LM(RING[43:50]).buffer(6.4, cap_style=2)        # 공원 담 밖 뒷길(북쪽·동쪽)
RB = unary_union([r.line.buffer(r.half + .1, cap_style=2) for r in ROADS] + [Point(X1).buffer(24), Point(X2).buffer(23)])
SITE = big(unary_union([PARKLINE, LANE_N, LANE_E]).difference(RB).buffer(-1).buffer(1)); SITE = Polygon(big(SITE).exterior.simplify(.25))

# ── 건물 자리 ── 윤곽 px. 높이·모양은 build 쪽
DEG = lambda a, b: degrees(atan2(b[1] - a[1], b[0] - a[0]))
def BR(c, w, d, deg): x, z = L(*c); return rect((x, z), w, d, deg)
BL = dict(
    gate=BR((522, 1228), 33, 14, 112), info=BR((566, 1297), 41, 9, 1.5), mart=BR(Z1((330, 812))[0], 10, 7, 0), open=BR(Z1((434, 822))[0], 21, 15, 8),
    sang=PM(Z1((385, 362), (478, 388), (432, 520), (318, 500), (352, 440))), safe=PM(Z1((330, 232), (374, 238), (332, 375), (280, 360))), fire=PM(Z1((318, 206), (350, 190), (372, 214), (372, 234), (326, 228))), ari=PM(Z1((380, 256), (408, 262), (442, 300), (462, 338), (472, 368), (430, 338), (392, 300))),
    kids1=BR(Z1((515, 212))[0], 16, 14, 20), kids2=BR(Z1((563, 226))[0], 19, 30, -8), kkum=PM(Z1((660, 690), (785, 797), (757, 830), (634, 718))), stage=PM(Z1((838, 797), (880, 836), (868, 886), (829, 902), (775, 856), (786, 812))),
    bot=PM(B((122, 608), (172, 565), (212, 612), (160, 672))), bot2=PM(B((172, 565), (200, 560), (236, 618), (212, 634))), botf=PM(B((70, 675), (90, 664), (112, 704), (95, 714))), botc=PM(B((84, 664), (140, 634), (158, 668), (104, 688))),
    pal=Point(L(1615, 1112)).buffer(15.5, 2), palx=PM(B((441, 335), (490, 322), (497, 347), (450, 360))), trop=PM(B((250, 480), (262, 455), (290, 440), (312, 447), (310, 470), (290, 485), (285, 508), (272, 513), (262, 500))), bird=PM(B((360, 455), (385, 430), (431, 480), (405, 500))),
    monk=big(LineString([L(*p) for p in B((376, 639), (408, 615))]).buffer(9.5)), carn1=PM(B((495, 522), (523, 515), (531, 545), (500, 560))), carn2=PM(B((502, 562), (531, 552), (573, 672), (541, 683))), sea=PM(D((450, 215), (455, 185), (480, 150), (520, 128), (540, 140), (510, 180), (492, 230))),
    artc=PM(D((258, 235), (318, 215), (372, 235), (352, 290), (292, 292))), hall=PM(C((810, 133), (957, 232), (908, 312), (752, 222))), th75=PM(C((558, 198), (665, 262), (632, 346), (510, 270))), dav=PM(A((465, 692), (565, 752), (520, 812), (420, 755))), klc=PM(C((1038, 422), (1097, 440), (1066, 530), (1000, 510))),
    geun=BR(C((1212, 285))[0], 30, 16, -14), geun2=BR(C((1172, 325))[0], 8, 24, -18), uni1=BR(G((232, 92))[0], 44, 52, -18), uni2=BR(G((160, 168))[0], 62, 46, -18), uni3=BR(G((88, 246))[0], 74, 17, -18), sch1=PM(G((-78, 352), (26, 322), (42, 370), (-60, 404))), sch2=PM(G((28, 321), (188, 272), (204, 318), (44, 369))), sch3=PM(G((96, 440), (150, 380), (192, 402), (140, 470))), inuri=PM(B((1083, 565), (1130, 505), (1168, 535), (1120, 590))),
    tennis=PM(B((950, 480), (978, 451), (1040, 510), (1010, 538))), guim=PM(Z4((780, 562), (836, 528), (876, 626), (822, 650))), cu=BR(Z1((995, 466))[0], 30, 13, 4), sev=BR(B((888, 226))[0], 40, 10, -18), sev2=BR(Z4((712, 402))[0], 32, 12, 65), sea7=BR(Z4((200, 92))[0], 30, 12, 20), sprout=BR(Z4((127, 218))[0], 19, 10, 5), heema=BR(A((690, 364))[0], 11, 11, 0),
    bump=Point(L(*Z2((594, 148))[0])).buffer(10.5, 8), ridea=BR(Z2((568, 118))[0], 17, 11, 10), rideb=BR(Z2((510, 152))[0], 18, 14, 10), dino=PM(Z2((432, 380), (452, 376), (470, 436), (446, 444))), rest=BR(Z2((600, 342))[0], 42, 14, -62), tent=BR(Z2((572, 346))[0], 30, 12, -62), ridec=BR(Z2((516, 430))[0], 16, 12, -18), ridestn=BR(Z2((492, 312))[0], 18, 11, -25), dome=Point(L(*Z2((455, 358))[0])).buffer(7.2, 10),
    n1=PM(E_((78, 540), (118, 530), (128, 575), (90, 586))), n2=PM(E_((146, 540), (195, 528), (203, 566), (156, 580))))
# 지하철 출구: 이름, 번호, 호선, 지도 자리, 방향(°), 모델, 길(있으면 그 길 보도 위). 나무는 EXIT_PTS 둘레를 비운다
EXITS = [('어린이대공원', 1, '7호선', (378, 1302), -114, 'place_왕십리역3', ND), ('아차산', 4, '5호선', (2756, 657), -160, 'place_신금호역5'), ('아차산', 5, '5호선', (2826, 596), 116, 'place_신금호역5', CH)]
def kerb(r, p, out):   # 길 r에서 지도점 p와 같은 자리·같은 쪽, 차도 끝에서 out(raw)만큼 밖
    q = Point(L(*p)); d = r.line.project(q); a, e = [np.array(r.line.interpolate(d + v).coords[0]) for v in (-.5, .5)]; g = (a + e) / 2; n = np.array((e[1] - a[1], a[0] - e[0])); n /= np.hypot(*n); n = n if n @ (np.array(q.coords[0]) - g) > 0 else -n; return RAW(g + n * (r.w / 2 + out) / S)
EXIT_PTS = [unraw(*(kerb(q[6], q[3], 4.6) if len(q) > 6 else RAW(L(*q[3])))) for q in EXITS]
