# 바닥: 산책로·광장·운동장·계단을 겹치지 않게 나누고 남은 땅은 비탈로 매끈하게 잇는다(왕십리자이 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
def curvy(q, n=6, r0=9):                                 # (x, y, 높이 또는 없음) 마디 → 둥글린 선과 높이 함수
    p = [np.array(D(*t[:2]), float) for t in q]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): r = min(r0, dist(a, b) / 2.05, dist(b, c) / 2.05); u = b + (a - b) / dist(a, b) * r; v = b + (c - b) / dist(b, c) * r; o += list(bez(u, v, b, n))
    L = LineString([tuple(t) for t in o + [p[-1]]]); H = sorted({round(L.project(Point(p[i])), 3): t[2] for i, t in enumerate(q) if len(t) > 2}.items()); f = PchipInterpolator([h[0] for h in H], [h[1] for h in H]) if len(H) > 1 else (lambda s, v=H[0][1]: np.full(np.shape(s), float(v))); return L, (lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), H[0][0], H[-1][0])))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m)); STAIRS = []
def rstairs(a, b, w, h0, h1, m='conc', rise=.27):        # raw 좌표 계단 a(아래) → b(위)
    STAIRS.append((a, b, w, h0, h1)); a, b = np.array(a, float), np.array(b, float); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add('stair', Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
EL = lambda x, y, a, b, r=0: affinity.rotate(affinity.scale(Point(D(x, y)).buffer(1, 24), a, b), r)
# ── 금북초 북문길에서 올라오는 계단과 경사로 ──
NG0 = (-190.0, -555.5); nh = float(OUT(-186, -555)[0]) - .1
rstairs(NG0, (-201, -561.5), 5.2, nh, PK, 'conc'); add('ramp', LineString([(-189, -549.8), (-197, -549.4), (-206, -550.5), (-213, -553)]).buffer(2.3, cap_style=2, join_style=1), lambda x, z: nh + (PK - nh) * np.clip((-190 - np.asarray(x)) / 19, 0, 1), 'paver')
add('path', LineString([(-200.4, -561.2), (-207, -566), (-216, -571)]).buffer(2.6, cap_style=2, join_style=1), PK, 'paver')
# ── 둘레 조깅로(붉은 길 + 초록 길) ──
E0 = U(-572, -327)
LP1 = curvy([(*E0, float(OUT(-570, -327)[0]) - .1), (480, 919, 18.4), (512, 918, 18.4), (552, 944, 18.9), (592, 975), (633, 1007, 19.7), (660, 1030, 19.9), (682, 1052, PK), (690, 1085, PK), (690, 1265), (700, 1290), (712, 1312), (714, 1448), (714, 1500), (722, 1545), (750, 1566), (800, 1572), (940, 1570), (966, 1560), (980, 1535), (980, 1480), (990, 1420), (1004, 1350), (1007, 1300), (1007, 1060), (996, 1030, PK), (961, 1003, PK), (911, 977, 19.8), (860, 956), (829, 945, 19.4), (806, 922, 19.2), (798, 880, 18.8), (801, 828, 18.4), (810, 773, 18.2), (820, 717, 18.2), (829, 661, 18.5), (838, 610, 19.0), (849, 580, float(OUT(-309, -108)[0]) - .1)], 8, 14)
LP2 = curvy([(515, 912, 18.4), (506, 885, 18.1), (508, 860, 17.6), (518, 838, 17.2), (531, 798, 16.2), (551, 711, 13.4), (555, 654, 11.8), (564, 609, 11.2), (576, 560, 11.6), (602, 522, 12.4), (640, 503, 13.4), (696, 512, 15.0), (735, 545, 16.4), (775, 572, 17.6), (838, 598, 19.0)], 8, 14)
LW = 4.1
def bands(L, f, w=LW):                                   # 진행 방향 왼쪽·오른쪽 두 줄
    b = L.buffer(w, cap_style=2, join_style=1); l = L.buffer(w + .01, single_sided=True, join_style=1); return b.intersection(l), b.difference(l), f
_a, _b, _f = bands(*LP1); LOOP1 = unary_union([_a, _b]); add('loop', _a, _f, 'red'); add('loop', _b, _f, 'jgreen'); _a, _b, _f = bands(*LP2); LOOP2 = unary_union([_a, _b]); add('loop', _a, _f, 'red'); add('loop', _b, _f, 'jgreen')
# ── 잔디운동장: 초록 트랙, 잔디, 가운데 화단 ──
rr = lambda x0, x1, y0, y1, r: affinity.scale(G_((x0 + r, y0 + r), (x1 - r, y0 + r), (x1 - r, y1 - r), (x0 + r, y1 - r)).buffer(r * .6338, 24), 1, 1)
TRO, TRI_ = rr(714, 986, 1073, 1256, 82), rr(727, 973, 1086, 1243, 72); BED0 = G_((816, 1148), (881, 1148), (881, 1177), (816, 1177))
add('bed', BED0, PK + .35, 'clay'); add('field', TRI_, PK, 'grass'); add('track', TRO, PK, 'tgreen')
add('walk', G_((706, 1160), (716, 1160), (716, 1174), (706, 1174)).buffer(1.5), PK, 'paver')
# ── 동서 산책로, 원형광장과 부채꼴 줄무늬 바닥, 대각선 길, 놀이터, 정원, 게이트볼장 ──
PC = D(877.6, 1344); PR_ = 31.0; PLZ = Point(PC).buffer(PR_, 48)
FAN = G_((865, 1390), (918, 1377), (947, 1401), (970, 1372), (974, 1343), (968, 1299), (862, 1299), (897, 1328)).buffer(0)
add('plaza', PLZ, PK, 'vpave'); add('fan', FAN.difference(PLZ), PK, 'lgran'); add('walk', G_((712, 1288), (1004, 1288), (1004, 1306), (712, 1306)), PK, 'paver')
add('play', EL(842, 1428, 16, 19).union(EL(852, 1412, 12, 11)), PK, 'clay'); DIAG = L_((752, 1505), (779, 1478), (806, 1446), (838, 1406), (858, 1385)); add('walk', DIAG.buffer(4.6, cap_style=2, join_style=1), PK, 'paver'); add('walk', L_((718, 1512), (752, 1505)).buffer(3.6, cap_style=1), PK, 'paver')
GX0, GX1, GY0, GY1 = 768, 860, 1469, 1530; GDN = BX(GX0, GX1, GY0, GY1); GP = [BX(GX0, GX1, GY1 - 6, GY1), BX(GX0, GX1, GY0, GY0 + 6), BX(791, 797, GY0, GY1), BX(816, 822, GY0, GY1), BX(841, 847, GY0, GY1), BX(797, 816, 1498, 1503)]; add('walk', unary_union(GP), PK, 'path'); add('gbed', GDN.difference(unary_union(GP)), PK + .3, 'grass')
CTS = [BX(739, 790, a, b) for a, b in ((1393, 1433), (1351, 1388), (1308, 1346))]; [add('court', c, PK + .04, 'courtg') for c in CTS]; add('walk', BX(735, 813, 1306, 1437).difference(BX(794, 813, 1392, 1437)), PK, 'clay')
add('walk', BX(879, 900, 1400, 1424), PK, 'paver')
# 숲길: 광장 북동쪽 → 북쪽 산책로
WD = [curvy([(947, 1398, PK), (958, 1424), (946, 1460), (905, 1490), (900, 1530), (906, 1562, PK)], 6)[0], curvy([(860, 1500, PK), (905, 1490, PK)], 4)[0], curvy([(970, 1372, PK), (998, 1376, PK)], 3)[0], curvy([(716, 1168, PK), (696, 1168, PK)], 3)[0], curvy([(984, 1165, PK), (1004, 1165, PK)], 3)[0], curvy([(850, 1306, PK), (850, 1256, PK)], 3)[0]]
for l in WD: add('path', l.buffer(2.3, cap_style=1, join_style=1), PK, 'paver')
# ── 잔디운동장 남쪽: 스탠드 뒤 산책로 ──
S1 = curvy([(690, 1064, PK), (735, 1058, PK), (748, 1044), (770, 1034, PK), (815, 1036), (850, 1044, PK), (886, 1036), (925, 1042), (950, 1062), (1004, 1085, PK)], 6)[0]; add('path', S1.buffer(2.9, cap_style=1, join_style=1), PK, 'paver'); add('path', L_((850, 1044), (850, 1076)).buffer(2.4, cap_style=2), PK, 'paver')
# ── 대현산체육관과 테니스장(서쪽) ──
GYMB = BX(637, 680, 1111, 1160); add('base', GYMB, PK - .1, 'conc'); add('court', BX(641, 678, 1056, 1106), PK + .04, 'courtg'); add('walk', BX(628, 688, 1052, 1172).intersection(SITE), PK, 'paver')
# ── 중부수도사업소: 건물 둘과 마당 ──
WB1, WB2 = BX(752, 850, 966, 1000), BX(700, 744, 957, 993); add('base', WB1, YD - .1, 'conc'); add('base', WB2, YD - .1, 'conc')
RP = curvy([(756, 992, YD), (756, 928, YD), (735, 918), (690, 913, YD), (652, 908, YD - .1), (628, 926), (600, 966, 19.2)], 5); add('path', RP[0].buffer(3.4, cap_style=2, join_style=1), RP[1], 'red')
add('lot', G_((652, 914), (700, 912), (873, 926), (877, 960), (877, 1003), (690, 1003), (688, 958), (660, 940)), YD, 'asphalt')
# ── 남쪽 공원 ──
RC2 = Point(D(674, 849)).buffer(19.5, 32); add('plaza', RC2, SP, 'vpave')
TEN = G_((685, 841), (778, 851), (786, 772), (697, 756)); add('court', TEN, SP + .04, 'clay')
BSK = G_((561, 820), (626, 829), (633, 783), (566, 772)); add('court', BSK, SP + .04, 'courtg'); GYMO = G_((565, 771), (633, 782), (631, 764), (566, 757)); add('play', GYMO, SP, 'clay')
FUT = G_((573, 746), (625, 752), (640, 656), (589, 650)); add('court', FUT, SP + .04, 'fgreen'); add('walk', G_((566, 756), (631, 763), (646, 650), (583, 643)), SP, 'conc')
SND = EL(712, 676, 21, 17, -8); add('play', SND, SP, 'clay')
OVL = EL(712, 578, 23, 15); add('plaza', OVL, SP, 'gran'); LOWP = G_((630, 634), (662, 626), (700, 616), (752, 614), (810, 616), (812, 604), (770, 598), (750, 585), (745, 560), (700, 545), (660, 560), (626, 575), (622, 600)); add('walk', LOWP, SP, 'path')
add('walk', L_((806, 612), (838, 612)).buffer(5, cap_style=2), lambda x, z: SP + 1.3 * np.clip((np.asarray(x) - D(808, 0)[0]) / 17, 0, 1), 'paver')
SPATH = [[(516, 842), (567, 836), (607, 843), (640, 850)], [(700, 860), (728, 863), (768, 870), (798, 880)], [(555, 836), (555, 796), (559, 765), (566, 721), (573, 676), (590, 638), (628, 622)], [(645, 852), (651, 811), (645, 754), (640, 700), (640, 660), (652, 626)], [(677, 830), (680, 800), (686, 768), (690, 745), (682, 721), (679, 687), (690, 652), (727, 648), (752, 650), (760, 685), (761, 715), (738, 740), (713, 730), (690, 745)], [(752, 650), (752, 618)], [(620, 868), (607, 843)], [(815, 925), (807, 902), (802, 888)]]
for i, q in enumerate(SPATH):
    q = [(*p, SP) for p in q]
    if i == 0: q[0] = (516, 842, 17.2)
    if i == 1: q[-1] = (798, 880, 18.8)
    if i == 7: q = [(815, 925, YD), (807, 902, 19.0)]
    l, f = curvy(q, 5); add('path', l.buffer(2.5 if i not in (0, 1) else 4.2, cap_style=1, join_style=1), f, 'paver' if i in (0, 1, 7) else 'path')
WC = BX(836, 862, 640, 682).intersection(SITE.buffer(-1)); add('base', BX(812, 824, 632, 652) if WC.is_empty else BX(806, 820, 634, 655), SP + .3, 'conc')
# ── 모노레일: 시점 승강장 마당, 레일 밑 홈, 옆 계단, 중간 승강장, 위 승강장 ──
fML = lambda x, z: fRF(shapely.line_locate_point(ML, shapely.points(x, z)))
YL = float(MF[0]) - .15
def pt(s, d):                                            # 레일 자리 s에서 진행 방향 옆으로 d
    t = min(max(s, 0), ML.length - .06); p, q = [np.array(ML.interpolate(v).coords[0]) for v in (t, t + .05)]; u = (q - p) / np.hypot(*(q - p)); p = p + u * (s - t); return (p[0] - u[1] * d, p[1] + u[0] * d)
_q = pt(20, 4); SG = 1 if Point(_q).distance(Point(-491, -804)) < Point(pt(20, -4)).distance(Point(-491, -804)) else -1; sd = lambda s, d: pt(s, SG * d)      # sd(s, d): 레일에서 계단 쪽으로 d
quadp = lambda s0, s1, d0, d1: Polygon([sd(s, d0) for s in np.linspace(s0, s1, 7)] + [sd(s, d1) for s in np.linspace(s1, s0, 7)]).buffer(0)
add('station', quadp(-0, 15, 1.9, 9.6).union(quadp(0, 3, -3, 9.6)), YL, 'paver')
add('station', quadp(MS[1] - 6.5, MS[1] + 6.5, 1.9, 9.2), MF[1] - .05, 'paver'); _sl = quadp(MS[1] - 3.2, MS[1] + 3.2, -9.5, -5.0); add('station', _sl, lambda x, z: MF[1] - .05 - .95 * np.clip((shapely.distance(ML, shapely.points(x, z)) - 5) / 4.5, 0, 1), 'paver'); add('station', quadp(MS[1] - 6.5, MS[1] + 4, -9.5, -1.9), MF[1] - .05, 'paver')      # 다리로 이어지는 가운데는 비탈
add('station', quadp(MS[2] - 6, ML.length - .3, 1.9, 10.5), PK, 'paver'); add('station', quadp(ML.length - 1.2, ML.length + 0, -5, 10.5), PK, 'paver'); TOPJ = ML.interpolate(ML.length); add('path', LineString([sd(ML.length - 3, 6.2), D(728, 1546)]).buffer(5, cap_style=1), PK, 'paver')
_s = np.arange(15.0, MS[2] - 6, .92); _hs = [YL]
def shs(s): return float(np.interp(s, [15.4, 22, 30, MS[1] - 6.6, MS[1] + 6.6, 70, 90, 110, 130, MS[2] - 6.2], [YL, float(fRF(22)) - 1.2, float(fRF(30)) - .8, MF[1] - .05, MF[1] - .05, float(fRF(70)) - .5, float(fRF(90)) - .4, float(fRF(110)) - .3, float(fRF(130)) - .2, PK]))
for s in _s: add('stair', quadp(s, s + .94, 3.0, 6.3), shs(s + .92), 'conc')
add('mono', ML.buffer(2.6, cap_style=2, join_style=1), lambda x, z: fML(x, z) - RAILD - 1.5, 'conc')
# 시점 승강장에서 앞길 보도까지, 도로보다 낮은 비탈의 도로 쪽 턱(도로 높이로 두고 안쪽에 옹벽을 세운다)
_c0 = Point(sd(5, 9)); _rd = min((q for q in RDL if q[0].distance(Point(sd(5, 30))) < 40), key=lambda q: q[0].distance(Point(sd(5, 30)))); _e = _rd[0].interpolate(_rd[0].project(Point(sd(4, 16)))); _p1 = np.array((_e.x, _e.y)); _he = float(OUT(*(np.array(sd(5, 9)) + (_p1 - sd(5, 9)) * max(0, 1 - _rd[1] / dist(_p1, sd(5, 9)))))[0])
APR = LineString([sd(5, 8), tuple(_p1)]); _al = max(1, APR.length - _rd[1]); add('path', APR.buffer(4.6, cap_style=2).intersection(SITE), lambda x, z: YL + (_he - .1 - YL) * np.clip((shapely.line_locate_point(APR, shapely.points(x, z)) - 1.6) / (_al - 1.8), 0, 1), 'paver')
_UR = min((q for q in RDL if q[0].distance(Point(sd(24, -30))) < 40), key=lambda q: q[0].distance(Point(sd(24, -14)))); _URS = [q for q in RDL if q[0].distance(_UR[0]) < 60 and q[0].distance(Point(sd(30, -14))) + 6 < q[0].distance(Point(sd(30, 14)))]; _URL = unary_union([q[0] for q in _URS])
def edgeh(x, z):                                         # 위쪽 길 보도 끝 높이(길 안쪽 1.6 자리에서 잰다)
    P = shapely.points(np.atleast_1d(x), np.atleast_1d(z)); q = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(_URL, P), 0)); p = np.c_[np.atleast_1d(x), np.atleast_1d(z)]; u = p - q; l = np.hypot(*u.T)[:, None] + 1e-9; c = q + u / l * (_UR[1] - 1.6); return np.ravel(nat(*c.T)) + .55
_eb = unary_union([l.buffer(h + 3.4) for l, h in _URS]).intersection(SITE).intersection(box(-507, -880, -430, -770)); add('edge', _eb, edgeh, 'grass')
print('승강장 앞길', [round(float(v), 1) for v in (*_p1, _he, _al)])
# ── 윗공원·남쪽 공원 잔디(길보다 한 뼘 높게) ──
UPL = [LP1[0].interpolate(s).coords[0] for s in np.arange(LP1[0].project(Point(D(660, 1030))), LP1[0].project(Point(D(911, 977))), 3)]; UP = Polygon(UPL + D_((886, 1010), (690, 1010))).buffer(0); add('lawn', UP, PK + .12, 'grass')
add('yardg', G_((668, 1006), (690, 1004), (877, 1004), (884, 962), (878, 922), (700, 905), (648, 902)), YD + .1, 'grass')
SPG = Polygon(D_((548, 848), (590, 868), (640, 880), (700, 880), (780, 884), (788, 860), (791, 828), (800, 770), (810, 715), (818, 660), (822, 626), (812, 590), (770, 584), (752, 555), (705, 536), (655, 550), (615, 566), (606, 610), (572, 650), (560, 720), (548, 770), (546, 800))).buffer(0); add('lawn', SPG, SP + .12, 'grass')
used = reg0 = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.03), f, m))
FREE = geoms(SITE.difference(used).buffer(-.03).buffer(.03), .8)
def fixed(x, z):                                        # 배열: 정해진 구역 높이(없으면 nan)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = np.full(x.shape, np.nan)
    for _, g, f, _m in REG_FIX:
        k = np.isnan(o) & shapely.intersects_xy(g, x, z)
        if k.any(): o[k] = f(x[k], z[k])
    return o
REG_FIX = list(REG); [shapely.prepare(r[1]) for r in REG_FIX]; shapely.prepare(SITE)
ST = 2; b0 = SITE.bounds; GX, GZ = floor(b0[0] / ST) * ST - 8, floor(b0[1] / ST) * ST - 8; NX, NZ = int((b0[2] - GX) / ST) + 6, int((b0[3] - GZ) / ST) + 6
gx_, gz_ = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); inside = shapely.contains_xy(SITE, gx_, gz_)
EH = outer(gx_.ravel(), gz_.ravel()).reshape(NZ, NX) + .45; H = EH.copy(); fx = fixed(gx_[inside], gz_[inside]); free = np.zeros((NZ, NX), bool); t = H[inside]; t[~np.isnan(fx)] = fx[~np.isnan(fx)]; H[inside] = t; free[inside] = np.isnan(fx)
fixm = inside & ~free; NP = np.zeros(H.shape); DN = distance_transform_edt(~fixm) * ST            # 같은 블록 안에서 가장 가까운 단의 높이
for g in geoms(SITE):
    k = inside & shapely.contains_xy(g, gx_, gz_); q = k & fixm; _i = distance_transform_edt(~q, return_distances=False, return_indices=True); NP[k] = H[_i[0], _i[1]][k]
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):                  # 둘레 길보다 1.6 넘게 높으면 끌려 내려가지 않고 돌쌓기·옹벽이 된다
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e]:
            if abs(H[a, e] - NP[j, i]) < 30: b[k] += H[a, e]; n += 1
        elif abs(H[a, e] - NP[j, i]) < 1.6 + .8 * DN[j, i]: b[k] += H[a, e]; n += 1      # 가까운 단에서 비탈로 내려갈 만한 거리면 바깥 땅까지 그대로 잇는다
        else: b[k] += .12 * (H[a, e] + 1.8 * np.sign(NP[j, i] - H[a, e])); n += .12      # 비탈 끝을 길 쪽으로 조금 누른다
    r_.append(k); cc.append(k); v_.append(n)
H[fj, fi] = sla.spsolve(sp.csr_matrix((v_, (r_, cc))), b)
def lap(x, z):                                          # 빈 땅: 격자 안쪽 값만으로 보간
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); u, w = np.clip((x - GX) / ST, 0, NX - 1.001), np.clip((z - GZ) / ST, 0, NZ - 1.001); i, j = u.astype(int), w.astype(int); p, q = u - i, w - j; V = W = 0
    for a, e, t in ((j, i, (1 - p) * (1 - q)), (j, i + 1, p * (1 - q)), (j + 1, i, (1 - p) * q), (j + 1, i + 1, p * q)): k = np.where(free[a, e], t + 1e-6, np.where(inside[a, e], 1e-7, 1e-12)); V = V + H[a, e] * k; W = W + k
    return V / W
for g in FREE: REG.append(('free', g, lap, 'grass'))
def gha(x, z):                                          # 걷는 바닥 높이(배열)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = fixed(x, z); k = np.isnan(o)
    if k.any(): s = shapely.distance(SITE, shapely.points(x[k], z[k])) < .3; o[k] = np.where(s, lap(x[k], z[k]), outer(x[k], z[k]) + .45)
    return o
gh = lambda x, z: float(gha(x, z)[0])
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(20, 34)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX - 1, GX + NX * ST - 1, GZ + NZ * ST - 1, GZ - 1], cmap='terrain', vmin=-24, vmax=28); a.contour(gx_, gz_, Dd, levels=np.arange(-24, 28, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(loop='m', free='c', stair='r', path='w', lot='b').get(n, 'y'))
        if g.area > 60 and n not in ('stair',): p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=8)
    for p in list(SITE.exterior.coords)[::4]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=7, color='r')
    plt.tight_layout(); plt.savefig('/home/claude/work/dh/grd.jpg', dpi=58); print(len(REG), 'REG', sorted({r[0] for r in REG}))
