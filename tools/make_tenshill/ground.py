# 바닥: 단·경사로·계단·주차장 길을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(벽산아파트·파크자이 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
ho = lambda px, py: float(OUT(*D(px, py))[0])
L_ = lambda *q: LineString(D_(*q))
def prof(L, H):                                         # 길을 따라 높이: H = [(마디 번호, 높이)] — 마디 사이는 매끈하게
    c = list(L.coords); d = [L.project(Point(c[i])) for i, _ in H]; f = PchipInterpolator(d, [h for _, h in H]); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), d[0], d[-1]))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1, m='conc', rise=.27, n='stair'):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
# ── 높이 ──
FL1 = {k: round(float(np.mean(OUT(*np.array(D_(q[0], q[3])).T))) + .12, 2) for k, q in POD.items()}      # 상가 1층 바닥
YARD = {k: round(FL1[k] + (.7 if k == '121' else FLOOR2) * S, 2) for k in POD}   # 118~121동 뒷마당(121동은 상가와 거의 같은 높이, 나머지는 상가 2층 높이)
T116 = -32.9; T114 = -26.0; T114B = -32.55; TSCH = -33.4; TCH = -41.4; TDK = -31.9; MF = round(ho(905, 1240) + .9, 2)
PADH = {'101': -31.6, '102': -32.1, '103': -32.8, '104': -33.4, '105': -33.6, '106': -33.6, '107': -33.7, '108': -34.4, '109': -34.8, '110': -34.2, '111': -33.4, '112': -34.0, '113': -32.6, '114': T114B, '115': -31.8}
BASE0 = {**PADH, '114': T114, '116+117': T116, '숭신초': TSCH, '청계열린교회': TCH, **{k: FL1[k] + LIFT[k] * S for k in POD}}      # 동 GLB의 y = 0이 놓이는 높이
# 단지 북쪽·북동쪽은 24길·무학로보다 6~7m 높은 단(거리뷰 118·301·302·5·26번). 처음에 낮게 잡았던 산책로·놀이터 높이를 새 단에 맞춰 올리는 표
_OLD = {'103': -33.9, '104': -36.6, '105': -37.0, '106': -37.2, '107': -36.8, '108': -37.0, '109': -37.2, '110': -35.4, '112': -36.6, '102': -32.3, '101': -31.6, '115': -31.8, '113': -32.6, '111': -33.4}
_AN = [((BB[k][0] + BB[k][1]) / 2, (BB[k][2] + BB[k][3]) / 2, PADH[k] - v) for k, v in _OLD.items()] + [(1114, 703, 1.6), (1230, 740, 1.9), (1340, 772, 2.1), (1549, 836, 3.1), (1660, 873, 3.3), (1719, 892, 3.4), (1717, 950, 2.9), (1712, 1020, 1.6), (1708, 1090, .6), (1880, 760, 3.4), (1880, 910, 3.4)] + [(x, y, 0) for x, y in ((950, 740), (930, 920), (910, 1090), (1060, 900), (1150, 1000), (1280, 1100), (1340, 1230), (1720, 1380), (1600, 1250), (1800, 1400), (1170, 960), (1440, 1095), (1880, 1170), (1060, 640))]
def dl(x, y, h): w = np.array([1 / (hypot(x - a, y - b) + 6) ** 2.4 for a, b, _ in _AN]); return round(h + float((w * [d for *_, d in _AN]).sum() / w.sum()), 2)
# ── 건물 밑(모델이 바닥을 가진 자리) ──
for k, g in PODG.items(): add('pod', g, FL1[k], 'paver')
add('pod', MALLG, MF, 'paver')
P116 = foot('116+117', 'base').buffer(.1).buffer(-.1); PSCH = foot('숭신초', 'base'); PCH = foot('청계열린교회', 'base')
P116_ = foot('116+117').buffer(-.6); P116 = P116.difference(G_((1000, 1262), (1043, 1254), (1210, 1289), (1300, 1310), (1300, 1400), (1000, 1400)).difference(P116_)); add('base', P116.buffer(-.2), T116 - .25, 'conc'); add('base', PSCH.buffer(-.2), TSCH - .25, 'conc'); add('base', PCH.buffer(-.2), TCH - .25, 'conc')
# ── 상가 주차장 경사로(서쪽길 → 상가 지하) ──
RY = ho(1006, 1186); RAMP = L_((1008, 1186), (985, 1186), (950, 1186), (925, 1189)); add('drive', RAMP.buffer(5.4, cap_style=2).intersection(PARKRG.union(BX(998, 1012, 1172, 1200))), prof(RAMP, [(0, RY), (1, RY - .3), (3, RY - 5)]), 'ramp')
add('base', PARKRG, RY - 5, 'conc')
# ── 117동 앞 상가 보도(마장로보다 낮게 꺼진 자리)와 동쪽 계단 ──
SW = T116 - 3.8 * S; SHOPW = BX(1024, 1262, 1200, 1400).intersection(BLK['c']).intersection(unary_union([P116, LineString(D_((1030, 1262), (1250, 1312))).buffer(14)])).difference(P116).difference(L_((1020, 1180), (1030, 1262)).buffer(4))
_s0 = BLK['c'].exterior; SHW2 = G_((1028, 1246), (1044, 1250), (1130, 1262), (1238, 1284), (1236, 1345), (1026, 1345)).intersection(BLK['c'])
add('shopw', SHW2.intersection(P116.buffer(4)).difference(P116_), SW + .02, 'paver'); stairs((1236, 1316), (1252, 1320), 7, SW, ho(1254, 1330)); add('shopw', SHW2, lambda x, z: np.minimum(OUT(x, z), SW + .02), 'paver')
# ── 116동 옆길(차량 통제 길): 서쪽길 → 학교 뒤 → 116·117동 마당 ──
RDD = L_((1060, 998), (1110, 1005), (1160, 1013), (1212, 1024), (1258, 1044), (1280, 1066), (1283, 1090), (1277, 1120), (1270, 1150), (1266, 1185)); HD = ho(1062, 999)
fD = prof(RDD, [(0, HD), (1, HD + .5), (4, -34.4), (6, -33.5), (9, T116)]); add('drive', RDD.buffer(4.6, cap_style=2, join_style=1), fD, 'asphalt'); add('side', L_((1062, 1009), (1112, 1016), (1160, 1024), (1208, 1035)).buffer(1.7), lambda x, z: fD(x, z) + .22, 'paver')
# ── 주차장 진입로: 109동 P2, 112동 P2 ──
W109 = L_((1090, 804), (1110, 806), (1128, 812)); add('drive', W109.buffer(6.4, cap_style=2), prof(W109, [(0, ho(1094, 805)), (2, PADH['109'])]), 'asphalt')
W112 = L_((1540, 848), (1532, 868), (1524, 892)); add('drive', W112.buffer(6.2, cap_style=2), prof(W112, [(0, ho(1538, 852)), (2, dl(1524, 892, -39.4))]), 'asphalt')
# ── 105·104동 사이 고리길, 101동 뒤 지하주차장 길(P1) ──
F1 = L_((1724, 890), (1752, 876), (1790, 871), (1838, 874), (1872, 886), (1884, 906), (1885, 930)); add('drive', F1.buffer(5.4, cap_style=2, join_style=1), prof(F1, [(0, ho(1728, 889)), (3, dl(1838, 874, -38.4)), (6, -39.4)]), 'asphalt')
E1 = L_((1694, 1296), (1720, 1297), (1790, 1298), (1840, 1301), (1862, 1312), (1870, 1340), (1870, 1385), (1860, 1420), (1842, 1436), (1822, 1441)); fE = prof(E1, [(0, ho(1706, 1296)), (3, -32.4), (5, -33.8), (7, -36.4), (9, -38.6)]); add('drive', E1.buffer(5.2, cap_style=2, join_style=1), fE, 'asphalt')
# ── 녹지 다리(서쪽길 위): 19길 → 연결다리 밑 → 다리 → 가운데 언덕 ──
WP = L_((884, 828), (912, 838), (945, 850), (985, 866), (1015, 880), (1046, 892)); add('path', WP.buffer(3.2, cap_style=2, join_style=1), prof(WP, [(0, ho(882, 827)), (1, ho(884, 828) + .3), (5, TDK)]), 'paver')
DKP = [(1038, 868), (1096, 872), (1090, 918), (1034, 914)]; DKG = Polygon(D_(*DKP)); add('deckend', DKG.intersection(SITE), TDK, 'grass')
# ── 상가 앞 보도와 화단(마장로19길 쪽) ──
FRONT = BLK['w'].intersection(G_((800, 830), (1010, 480), (1040, 500), (1003, 566), (966, 672), (960, 688), (924, 801), (908, 866), (901, 1016), (898, 1030), (897, 1204), (896, 1222), (917, 1234), (934, 1263), (992, 1275), (1000, 1330), (800, 1330)))
_w1 = unary_union([L_((1003, 566), (966, 672), (960, 688), (924, 801), (908, 866), (901, 1016), (898, 1030), (897, 1200)).buffer(8.6), G_((800, 1185), (900, 1185), (1010, 1290), (1010, 1340), (800, 1340)), L_((880, 790), (930, 806)).buffer(5), L_((938, 654), (985, 682)).buffer(4), L_((870, 1022), (900, 1024)).buffer(4), L_((985, 540), (1000, 560)).buffer(3)])
_cs = [(MF - .75, 5.8), (MF - .5, 4.6), (MF - .25, 3.4), (MF, 2.2)]      # 상가 앞 둥근 계단
_arc = L_((890, 1212), (896, 1222), (907, 1227), (917, 1234), (925, 1243), (931, 1253), (934, 1263), (992, 1275))
for h, b in reversed(_cs): add('stair', _arc.buffer(b).intersection(FRONT), h, 'conc')
add('front', FRONT.intersection(_w1), OUT, 'paver'); add('bed', FRONT, lambda x, z: OUT(x, z) + .28, 'grass')
# ── 문주 자리: 길 높이로 편다 ──
for k in ('정문', '후문'): add('gate', foot(k).convex_hull.buffer(1.5), OUT, 'paver')
# ── 땅에 묻힌 정원(피트니스센터 앞) ──
SUNK = G_((1642, 908), (1694, 902), (1695, 985), (1652, 992), (1640, 960)); TS = dl(1668, 940, -42.4); stairs((1688, 975), (1688, 1008), 5.5, TS, ho(1696, 1008) + .1, 'conc', .27); add('sunk', SUNK, TS, 'paver')
# ── 운동 마당·놀이터·코트 ──
GYM = G_((1074, 962), (1112, 962), (1160, 975), (1185, 1000), (1150, 1000), (1068, 990)); add('gym', GYM, lambda x, z: np.minimum(OUT(x, z), HD) + .25, 'clay')
PLAY = {'121': (G_((1031, 700), (1080, 712), (1070, 747), (1022, 735)), 'rubberb'), '110': (G_((1255, 795), (1300, 790), (1318, 830), (1290, 880), (1262, 872), (1250, 830)), 'rubberb'), 'e': (G_((1572, 1008), (1612, 1003), (1634, 1030), (1626, 1055), (1590, 1062), (1570, 1040)), 'rubber'), '116': (G_((1108, 1165), (1150, 1160), (1150, 1200), (1112, 1200)), 'rubber'), 'park': (G_((1467, 1222), (1492, 1228), (1508, 1256), (1504, 1274), (1462, 1268)), 'rubberb'), '114': (G_((1586, 1284), (1606, 1280), (1604, 1318), (1586, 1318)), 'rubberb')}
PLH = {'121': -36.9, '110': dl(1285, 835, -36.4), 'e': dl(1600, 1030, -33.6), 'park': -32.7, '114': -32.2}
for k, h in PLH.items(): add('play', PLAY[k][0], h, PLAY[k][1])
SANDC = G_((1443, 1270), (1497, 1283), (1486, 1350), (1432, 1346)); add('sand', SANDC, -32.9, 'clay')
TEN = {'118': (BX(964, 1011, 1031, 1075), YARD['118'] - .1), '107': (G_((1424, 636), (1505, 657), (1497, 683), (1416, 658)), dl(1460, 660, -38.6))}
for k, (g, h) in TEN.items(): add('court', g, h, 'court')
# ── 단 ──
def around(k, m): return foot(k, 'base').buffer(m, join_style=2)
CIRC = Point(D(1455, 885)).buffer(15.5)
PADS = {'y121': (G_((1036, 577), (1050, 594), (1112, 612), (1100, 690), (1001, 684)), YARD['121'], 'w'), 'y120': (G_((998, 700), (1016, 740), (1060, 772), (1056, 838), (962, 826), (962, 812)), YARD['120'], 'w'), 'y119': (G_((943, 868), (985, 884), (1030, 912), (1024, 1000), (936, 1010)), YARD['119'], 'w'), 'y118': (G_((935, 1024), (1022, 1020), (1012, 1110), (1006, 1159), (935, 1152)), YARD['118'], 'w'),
        **{f'p{k}': (around(k, 5.5), PADH[k], 'n' if k in ('107', '108') else 'e' if k in ('101', '102', '103', '104', '105', '106') else 'c') for k in PADH}, 'mid': (CIRC, dl(1455, 885, -36.0), 'c')}
CORE = {b: g.buffer(-3.4) for b, g in BLK.items()}; PADG = {}
for n, (g, h, b) in PADS.items(): PADG[n] = g.intersection(CORE[b] if n not in ('y121', 'y120', 'y119', 'y118') else BLK[b].buffer(-2.2))
hP = lambda *q: (lambda L: (L, prof(L, [(i, p[2]) for i, p in enumerate(q) if p[2] is not None])))(L_(*[p[:2] for p in q]))
C0 = ho(1694, 1106); PATHS = [  # (마디 x, y, 높이), 폭 — 단과 단을 잇는 산책로
 (hP((1040, 890, TDK), (1094, 906, TDK), (1130, 938, dl(1130, 938, -32.2)), (1172, 958, dl(1172, 958, -32.6)), (1205, 985, dl(1205, 985, -33.0)), (1222, 1006, dl(1222, 1006, -33.6)), (1262, 1034, dl(1262, 1034, -34.3))), 5), (hP((1272, 1052, dl(1272, 1052, -34.0)), (1330, 1072, dl(1330, 1072, -33.8)), (1400, 1096, dl(1400, 1096, -33.4)), (1462, 1094, dl(1462, 1094, -33.2)), (1512, 1074, dl(1512, 1074, -33.4)), (1580, 1078, dl(1580, 1078, -33.5)), (1640, 1090, dl(1640, 1090, -33.5)), (1690, 1106, C0)), 6), (hP((1512, 1074, dl(1512, 1074, -33.4)), (1536, 1040, dl(1536, 1040, -34.2)), (1566, 990, dl(1566, 990, -35.4)), (1592, 950, dl(1592, 950, -36.2)), (1610, 905, dl(1610, 905, -36.9)), (1640, 870, ho(1642, 872))), 5),
 (hP((1330, 1058, dl(1330, 1058, -33.8)), (1352, 1010, dl(1352, 1010, -33.9)), (1380, 968, dl(1380, 968, -34.6)), (1398, 935, dl(1398, 935, -35.6)), (1440, 920, dl(1440, 920, -36.0)), (1490, 890, dl(1490, 890, -36.4)), (1500, 850, ho(1502, 834))), 5), (hP((1398, 935, dl(1398, 935, -35.6)), (1390, 880, dl(1390, 880, -36.0)), (1402, 820, dl(1402, 820, -36.4)), (1408, 800, ho(1408, 797))), 5), (hP((1190, 905, dl(1190, 905, -36.8)), (1205, 850, dl(1205, 850, -36.9)), (1222, 790, dl(1222, 790, -36.9)), (1236, 752, ho(1236, 748))), 5), (hP((1190, 905, dl(1190, 905, -36.8)), (1230, 890, dl(1230, 890, -36.4)), (1290, 890, dl(1290, 890, -36.0))), 4), (hP((1172, 958, dl(1172, 958, -32.6)), (1186, 930, dl(1186, 930, -34.8)), (1190, 905, dl(1190, 905, -36.8))), 4),
 (hP((1498, 1392, ho(1498, 1394)), (1522, 1372, dl(1522, 1372, -33.0)), (1510, 1320, dl(1510, 1320, -32.7)), (1504, 1280, dl(1504, 1280, -32.6)), (1474, 1212, dl(1474, 1212, -32.6)), (1472, 1160, dl(1472, 1160, -33.0)), (1440, 1100, dl(1440, 1100, -33.3))), 5), (hP((1640, 1090, dl(1640, 1090, -33.5)), (1650, 1130, dl(1650, 1130, -33.0)), (1660, 1180, dl(1660, 1180, -32.6)), (1690, 1212, ho(1692, 1212))), 5), (hP((1660, 1180, dl(1660, 1180, -32.6)), (1664, 1240, T114B), (1655, 1300, dl(1655, 1300, -32.2)), (1662, 1350, dl(1662, 1350, -31.9)), (1680, 1376, ho(1684, 1376))), 4),
 (hP((1148, 700, ho(1150, 698)), (1172, 668, dl(1172, 668, -37.4)), (1150, 605, dl(1150, 605, -39.6)), (1200, 580, dl(1200, 580, -39.8)), (1290, 610, dl(1290, 610, -38.6)), (1330, 655, dl(1330, 655, -37.4)), (1328, 710, dl(1328, 710, -37.0)), (1290, 745, ho(1292, 742))), 4), (hP((1330, 655, dl(1330, 655, -37.4)), (1400, 652, dl(1400, 652, -37.6)), (1500, 680, dl(1500, 680, -37.8)), (1504, 740, dl(1504, 740, -37.2)), (1484, 790, ho(1484, 800))), 4),
 (hP((1616, 712, dl(1616, 712, -38.6)), (1690, 736, dl(1690, 736, -38.4)), (1728, 778, dl(1728, 778, -37.4)), (1728, 810, dl(1728, 810, -37.4)), (1690, 842, dl(1690, 842, -37.3)), (1676, 862, ho(1674, 864))), 4), (hP((1728, 778, dl(1728, 778, -37.4)), (1770, 742, dl(1770, 742, -38.6)), (1880, 762, dl(1880, 762, -39.0))), 3.4), (hP((1728, 810, dl(1728, 810, -37.4)), (1770, 842, dl(1770, 842, -37.4)), (1786, 862, dl(1786, 862, -38.0))), 4),
 (hP((1722, 1022, ho(1722, 1020)), (1770, 1032, dl(1770, 1032, -35.4)), (1840, 1012, dl(1840, 1012, -36.2)), (1862, 1020, dl(1862, 1020, -36.6))), 4.4), (hP((1716, 1122, ho(1716, 1122)), (1756, 1150, dl(1756, 1150, -33.6)), (1810, 1164, dl(1810, 1164, -34.2)), (1860, 1168, dl(1860, 1168, -35.2)), (1892, 1170, ho(1897, 1170))), 5.4)]
hw = lambda k: round(YARD[k] + .02, 2)
PATHS += [(hP((1094, 694, ho(1096, 694)), (1060, 688, -38.4), (1006, 688, -39.3), (985, 682, hw('121')), (952, 668, ho(948, 666))), 5), (hP((1078, 765, ho(1080, 765)), (1050, 752, -36.6), (1010, 748, hw('120'))), 4), (hP((1052, 922, ho(1054, 924)), (1026, 914, hw('119') - .4), (990, 912, hw('119'))), 5), (hP((1044, 996, ho(1046, 996)), (1016, 990, hw('119'))), 5), (hP((1032, 1090, ho(1034, 1090)), (1010, 1092, hw('118'))), 5)]
for (L, f), w in PATHS: add('path', L.buffer(w / 2 * 1.35, cap_style=1, join_style=1).intersection(SITE), f, 'paver')
# 24길·무학로 가: 아래는 자연석 쌓기(단차의 절반쯤), 위는 심은 비탈
_edN = LineString(D_((1150, 520), (1620, 655), (1888, 735))); _edE = LineString(D_((1905, 735), (1903, 1130))); _pk = np.array([(*PL[k], PADH[k]) for k in PADH])
def deckh(x, z): d = np.hypot(np.asarray(x)[..., None] - _pk[:, 0], np.asarray(z)[..., None] - _pk[:, 1]); w = 1 / (d + 8) ** 3; return (w * _pk[:, 2]).sum(-1) / w.sum(-1)
def bank(x, z): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); d = shapely.distance(LineString(SITE_B), shapely.points(x, z)); o = OUT(x, z); h = np.maximum(deckh(x, z) - o, 0); return o + h * (.46 + .54 * np.clip((d - 1.5) / 15, 0, 1))
SITE_B = list(unary_union([BLK['n'], BLK['e'], BLK['c'], BLK['w']]).convex_hull.exterior.coords)
_bk = unary_union([_edN.buffer(38), _edE.buffer(30)]).intersection(SITE.difference(unary_union([Polygon(SITE_B).buffer(-15.5), BLK['w']]))); add('bank', _bk, bank, 'grass')
add('bank', GR.line.buffer(30).difference(unary_union([GR.line.buffer(12.2), foot('정문').buffer(5)])).intersection(BLK['n']), lambda x, z: np.maximum(OUT(x, z), -34.4), 'grass')      # 정문길 서쪽 화강석 옹벽(거리뷰 118번): 위는 평평하고 길이 올라오며 벽이 낮아진다
# 정문 옆 조경: 문주 자리는 길 높이
for n, (g, h, b) in PADS.items():
    g = PADG[n]; w = {'mid': CIRC.difference(CIRC.buffer(-3))}.get(n)
    if n == 'mid': add('walk', w, h, 'paver'); add('lawn', g, h + .1, 'grass')
    elif n[0] == 'y': add('walk', g.intersection(unary_union([PODG[n[1:]].buffer(8), g.boundary.buffer(4)])), h, 'paver'); add('lawn', g, h + .1, 'grass')
    else: ff = foot(n[1:], 'base'); add('walk', g.intersection(unary_union([ff.buffer(3.4, join_style=2)])), h, 'paver'); add('lawn', g, h + .1, 'grass')
used = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.08), f, m))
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
fixm = inside & ~free; NP = np.zeros(H.shape)            # 같은 블록 안에서 가장 가까운 단의 높이
for g in geoms(SITE):
    k = inside & shapely.contains_xy(g, gx_, gz_); q = k & fixm; _i = distance_transform_edt(~q, return_distances=False, return_indices=True); NP[k] = H[_i[0], _i[1]][k]
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):                  # 둘레 길보다 1.6 넘게 높으면 끌려 내려가지 않고 돌쌓기·옹벽이 된다
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e]:
            if abs(H[a, e] - NP[j, i]) < 5: b[k] += H[a, e]; n += 1
        elif abs(H[a, e] - NP[j, i]) < 1.6: b[k] += H[a, e]; n += 1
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
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; print('상가 바닥', FL1, '뒷마당', YARD, '파리바게뜨 상가', MF, '117 상가', SW)
    f, a = plt.subplots(figsize=(24, 21)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=-46, vmax=-24); a.contour(gx_, gz_, Dd, levels=np.arange(-46, -24, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.6, color=dict(drive='m', free='c', stair='r', path='w').get(n, 'y'))
        if g.area > 40 and n not in ('stair',): p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=7)
    for k in PL:
        for g in geoms(foot(k)): a.plot(*g.exterior.xy, 'b-', lw=1)
    for g in geoms(SITE):
        for p in list(g.exterior.coords)[::3]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=7, color='r')
    plt.tight_layout(); plt.savefig('/home/claude/work/grd.jpg', dpi=82); print(len(REG))
