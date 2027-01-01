# 옥수역 동쪽 블록 배치 — 옥수현대 · 옥수어울림 · 옥수강변풍림아이원 · 동인샤인빌 · 이테크빌 · 미타사 · 독서당로40·42길 주택가
# 점은 스카이뷰 px(px.py의 E), 높이는 raw(우리집 = 0)
import json, os, re, numpy as np, shapely, shapely.affinity
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; SB = S; OX, OZ = -760.0, 1960.0               # 모든 GLB가 실제 크기(1 단위 = 1m). 땅·간판 GLB의 원점
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 만들기 전 게임 땅(다시 뽑지 않는다)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p)
PL = lambda *q: Polygon([E(*p) for p in q])              # px 다각형
LN = lambda *q: LineString([E(*p) for p in q])
class Road:
    def __init__(s, name, nodes, w, sw, lanes, ex=''):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; N_ = [np.array(r1_(n[0]), float) for n in nodes]; hs = [n[1] for n in nodes]; n = len(N_)
        if n == 2: s.segs = [(r1_(N_[0]), r1_(N_[1]), None)]
        else: m = [N_[0]] + [(N_[i] + N_[i + 1]) / 2 for i in range(1, n - 2)] + [N_[-1]]; s.segs = [(r1_(m[i]), r1_(m[i + 1]), r1_(N_[i + 1])) for i in range(len(m) - 1)]
        mid = lambda g: g[2] or tuple((np.array(g[0]) + g[1]) / 2); s.line = LineString(np.vstack([np.array([bz(g[0], g[1], mid(g), t) for t in np.linspace(0, 1, 14)])[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = np.array([s.line.project(Point(p)) for p in N_]); d[0], d[-1] = 0, s.L; h = np.array([float(nat(*p)[0]) if v is None else v for p, v in zip(N_, hs)]); s.f = PchipInterpolator(d, h); shapely.prepare(s.line)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
def R(*q): return [((E(*p[:2]) if len(p) == 3 else p[0]), p[-1]) for p in q]
TW = ', swStyle: "twotone"'
# ── 길 ── 마디 (px, 높이). 게임 도로로 놓는다
N0 = (-974.6, 1612.8); NK1 = (-855.5, 2258.2); NK2 = (-769.0, 2253.2)      # 독서당로, 한림말길(기존 마디)
J1 = r1_(E(771, 937)); J2 = r1_(E(1122, 841))
R_42 = Road('독서당로42길', R((N0, None), (757, 240, -8.6), (764, 270, -10.0), (768, 296, -11.4), (776, 322, -12.8), (793, 350, -14.8), (812, 380, -16.6), (814, 405, -18.0), (803, 435, -19.4), (790, 468, -20.8), (773, 500, -22.4), (752, 532, -24.2), (736, 562, -25.6), (729, 600, -27.0), (727, 645, -28.8), (729, 700, -31.0), (734, 760, -33.0), (743, 820, -35.0), (756, 880, -37.0), (J1, -38.8)), 6.4, 1.1, 2, TW)
R_40 = Road('독서당로40길', R((J1, -38.8), (783, 1000, -41.5), (797, 1060, -43.7), (813, 1120, -45.0), (835, 1180, -45.7), (861, 1240, -46.4), (890, 1300, -46.8), (915, 1352, -47.0), (NK1, None)), 7.2, 1.5, 2, TW)
R_H1 = Road('옥수현대 정문길', R((J1, -38.8), (806, 931, -38.6), (850, 919, -37.6), (882, 900, -36.6), (907, 870, -35.8), (935, 836, -35.2), (958, 808, -34.8), (984, 795, -34.7), (1030, 805, -34.6), (1080, 824, -34.4), (J2, -34.0)), 8.4, 1.5, 2)
R_H2 = Road('옥수현대 단지길', R((J2, -34.0), (1178, 866, -33.0), (1236, 890, -31.6), (1276, 899, -30.4), (1313, 886, -28.6), (1347, 853, -25.2), (1374, 810, -21.6), (1392, 760, -18.2), (1406, 700, -14.6), (1424, 640, -11.2), (1440, 580, -7.8), (1452, 522, -5.0), (1453, 470, -3.4), (1434, 430, -2.8), (1395, 399, -3.0), (1320, 369, -4.4), (1245, 342, -6.4), (1205, 330, -7.4)), 7.6, 1.3, 2)
R_H3 = Road('옥수현대 단지길', R((J2, -34.0), (1120, 806, -32.8), (1134, 768, -31.2), (1168, 738, -29.6), (1193, 704, -27.6), (1205, 662, -25.2), (1192, 622, -22.8), (1184, 585, -20.6), (1195, 545, -18.4), (1210, 512, -17.5)), 7.2, 1.2, 2)
R_P = Road('옥수강변풍림 진입로', R((NK2, -47.0), (1131, 1322, -46.0), (1128, 1264, -44.4), (1144, 1213, -42.6), (1158, 1166, -40.6), (1175, 1127, -39.0), (1206, 1102, -37.4), (1262, 1096, -35.8), (1320, 1086, -34.0), (1380, 1097, -32.2), (1440, 1108, -31.0), (1486, 1112, -30.5)), 9.4, 2.0, 2)
ROADS = [R_42, R_40, R_H1, R_H2, R_H3, R_P]
def _km(a, b, c=None): return LineString([bz(a, b, c or tuple((np.array(a) + b) / 2), t) for t in np.linspace(0, 1, 14)])
_u = lambda *q: LineString([p for s in q for p in _km(*s).coords])
_DS = _u(((-708.4, 1354.1), (-918.8, 1565.3), (-813.1, 1424.6)), ((-918.8, 1565.3), (-974.6, 1612.8)), ((-974.6, 1612.8), (-1038.1, 1666.8)))      # 독서당로
_DK = _u(((-1030.8, 1738), (-1006.4, 1837.1), (-993.4, 1787.5)), ((-1006.4, 1837.1), (-1002.4, 1912.3)), ((-1002.4, 1912.3), (-992.9, 1986.8), (-999.4, 1949.7)), ((-992.9, 1986.8), (-976.5, 2059.7), (-986.3, 2023.9)), ((-976.5, 2059.7), (-957.2, 2131), (-968.6, 2095.3)), ((-957.2, 2131), (-932.4, 2199.7), (-946.2, 2167.4)), ((-932.4, 2199.7), (-899.3, 2266.8)))      # 동호대교 동쪽 차도
_K = _u(((-995.6, 2289.5), (-924.6, 2278.1), (-959.8, 2285.4)), ((-924.6, 2278.1), (-855.5, 2258.2), (-890.4, 2266.9)), ((-855.5, 2258.2), (-783.8, 2253.5), (-819.8, 2253.9)), ((-783.8, 2253.5), (-640, 2250)))      # 한림말길
_D = _u(((-262, 1960), (-400, 2100)), ((-400, 2100), (-535.3, 2190.9)), ((-535.3, 2190.9), (-640, 2250), (-588.1, 2219.2)))
KEEP = [(_DS, 22.5), (_km((-1038.1, 1666.8), (-1030.8, 1738)), 26), (_DK, 10.5), (_K, 13.2), (_D, 17.2)]      # 그대로 두는 길(가운데 선, 반폭)
KEEPB = unary_union([l.buffer(h) for l, h in KEEP])
ENDS = (N0, NK1, NK2); FALL = 12
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for q in ROADS: e = shapely.distance(q.line, P); w_ = q.w / 2 + q.sw; d = np.maximum(0, e - w_); w = (1 / (np.minimum(1, e / w_) + d + .2)) ** 3; num = num + w * q.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP if l is not _DK], axis=0); w = w * sm((dk + 6) / 10)
    for p in ENDS: w = w * sm((np.hypot(x - p[0], z - p[1]) - 3) / 20)
    return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── 길을 뺀 나머지가 블록으로 나뉜다
BIG = unary_union([PL((742, 258), (722, 262), (700, 330), (698, 470), (700, 600), (712, 680), (720, 780), (738, 860), (752, 930), (770, 1000), (784, 1060), (800, 1120), (820, 1180), (842, 1236), (866, 1290), (894, 1345), (905, 1366), (1010, 1372), (1125, 1374), (1250, 1376), (1350, 1376), (1460, 1350), (1560, 1300), (1606, 1262), (1596, 1200), (1570, 1150), (1548, 1100), (1520, 1060), (1496, 1018), (1420, 985), (1414, 905), (1428, 850), (1442, 780), (1458, 690), (1476, 600), (1490, 520), (1488, 450), (1468, 398), (1390, 352), (1330, 328), (1212, 296), (1120, 330), (1060, 372), (1000, 292), (975, 226), (960, 214), (800, 156), (778, 176), (768, 214))])
CLEAR = [PL((640, 1000), (778, 1000), (792, 1060), (808, 1120), (828, 1180), (850, 1236), (872, 1290), (900, 1345), (640, 1400))]      # 옥수역 모델이 차지하는 자리
_cut = unary_union([q.buf() for q in ROADS] + [KEEPB] + CLEAR)
BLOCKS = [Polygon(q.exterior).simplify(.08) for q in geoms(BIG.difference(_cut).buffer(-.5).buffer(.5), 140)]
PLAZA = PL((604, 735), (727, 735), (737, 790), (750, 855), (762, 925), (778, 1000), (784, 1026), (664, 1026), (640, 930), (618, 830)).difference(unary_union([q.buf() for q in ROADS] + [LineString([(-1044.3, 1915.7), (-1017.6, 2112.3)]).buffer(10.8), BIG.buffer(.6)])); PLAZA = max(geoms(PLAZA.buffer(-.5).buffer(.5)), key=lambda g: g.area)      # 동호대교 고가 밑 광장
BLOCKS.append(Polygon(PLAZA.exterior).simplify(.08)); CORNER = PL((904.5, 1368.3), (916.8, 1362), (950, 1392), (872, 1402), (866, 1388)).difference(unary_union([R_40.buf(), KEEPB])); CORNER = max(geoms(CORNER.buffer(-.4).buffer(.4)), key=lambda g: g.area); BLOCKS.append(Polygon(CORNER.exterior).simplify(.08));      # 역 옆길 끝과 한림말길 사이 모퉁이
SITE = unary_union(BLOCKS)
# ── 동 ── p = 지붕 윤곽 px(단순 다각형 여러 개), h = 1층 바닥, F = 층수, k = 단지
DONG = {
 'H101': dict(p=[[(1212, 376), (1412, 459), (1397, 497), (1195, 416)]], h=-9.4, F=15, core='N', nu=3), 'H102': dict(p=[[(1400, 516), (1436, 529), (1389, 646), (1356, 632)]], h=-11.4, F=15, core='E', nu=2),
 'H103': dict(p=[[(1207, 589), (1348, 645), (1338, 680), (1200, 626)]], h=-21.4, F=13, core='N', corr=1, tw=[[(1279, 604), (1291, 609), (1278, 640), (1266, 635)]]), 'H104': dict(p=[[(1343, 703), (1376, 717), (1322, 846), (1290, 831)]], h=-22.6, F=15, core='E', nu=2),
 'H105': dict(p=[[(1154, 795), (1284, 848), (1270, 881), (1140, 827)]], h=-30.4, F=15, core='N', nu=2), 'H106': dict(p=[[(1003, 681), (1120, 727), (1105, 761), (990, 714)], [(1155, 645), (1187, 659), (1151, 742), (1118, 728)]], h=-28.8, F=13, core='N', corr=1, tw=[[(1112, 728), (1134, 737), (1127, 753), (1105, 745)]]),
 'H107': dict(p=[[(967, 818), (1072, 858), (1060, 894), (953, 851)], [(1087, 847), (1128, 864), (1116, 897), (1079, 882)]], h=-33.4, F=13, core='N', corr=1, tw=[[(1068, 858), (1089, 866), (1083, 882), (1062, 876)]]), 'H108': dict(p=[[(1375, 865), (1399, 891), (1316, 963), (1292, 937)]], h=-25.0, F=13, core='E', nu=2),
 'U101': dict(p=[[(929, 1235), (951, 1258), (956, 1253), (966, 1262), (994, 1238), (1013, 1259), (984, 1286), (974, 1299), (949, 1321), (925, 1298), (931, 1284), (906, 1257)]], h=-36.9, F=20), 'U102': dict(p=[[(935, 1117), (956, 1139), (963, 1137), (976, 1148), (1003, 1123), (1023, 1144), (996, 1169), (983, 1181), (959, 1202), (936, 1178), (942, 1166), (911, 1139)]], h=-36.9, F=20),
 'U103': dict(p=[[(929, 1005), (956, 1016), (967, 1015), (976, 1026), (1000, 1007), (1020, 1029), (994, 1053), (996, 1061), (981, 1079), (971, 1079), (949, 1059), (946, 1048), (914, 1034)]], h=-37.2, F=20), 'U105': dict(p=[[(1072, 1150), (1091, 1158), (1087, 1148), (1108, 1125), (1136, 1148), (1125, 1172), (1137, 1188), (1119, 1217), (1089, 1198), (1052, 1178)]], h=-37.0, F=20),
 'U106': dict(p=[[(1066, 999), (1087, 1018), (1084, 1030), (1095, 1031), (1113, 1014), (1137, 1037), (1109, 1063), (1081, 1088), (1058, 1064), (1075, 1050), (1041, 1021)]], h=-36.6, F=20), 'U107': dict(p=[[(1142, 997), (1166, 992), (1167, 979), (1184, 977), (1184, 986), (1244, 982), (1249, 1016), (1226, 1019), (1152, 1025), (1142, 1018)]], h=-34.0, F=17),
 'P101': dict(p=[[(1158, 1236), (1218, 1249), (1223, 1240), (1250, 1241), (1260, 1209), (1297, 1214), (1293, 1243), (1303, 1245), (1298, 1274), (1255, 1270), (1250, 1279), (1220, 1276), (1215, 1284), (1151, 1272)]], h=-37.6, F=15), 'P102': dict(p=[[(1286, 1109), (1320, 1116), (1312, 1163), (1307, 1182), (1273, 1174), (1281, 1140)]], h=-33.4, F=13),
 'P103': dict(p=[[(1317, 1183), (1351, 1190), (1400, 1198), (1443, 1208), (1435, 1244), (1397, 1239), (1310, 1216)]], h=-32.6, F=15), 'P104': dict(p=[[(1354, 1030), (1383, 1038), (1443, 1050), (1480, 1057), (1474, 1091), (1440, 1085), (1375, 1072), (1347, 1066)]], h=-28.0, F=14),
 'P105': dict(p=[[(1471, 1120), (1498, 1125), (1493, 1160), (1521, 1168), (1509, 1211), (1455, 1207), (1459, 1163), (1463, 1155)]], h=-29.6, F=15),
 'S101': dict(p=[[(800, 172), (960, 235), (948, 268), (790, 206)]], h=-8.2, F=12), 'E101': dict(p=[[(803, 976), (842, 978), (840, 1050), (802, 1046)]], h=-41.6, F=13)}
for k, d in DONG.items():
    d['pp'] = [Polygon([E(*p) for p in q]) for q in d['p']]; d['twp'] = [Polygon([E(*p) for p in q]) for q in d.get('tw', [])]; d['ft'] = unary_union([q.buffer(.05) for q in d['pp'] + d['twp']]).buffer(.5, join_style=2).buffer(-.5, join_style=2)
    c = d['ft'].envelope.centroid; d['c'] = (round(c.x, 1), round(c.y, 1))
ALLF = unary_union([d['ft'] for d in DONG.values()])
# ── 집 ── (px 윤곽, 층수, 꼴, 바닥 높이 보정). 꼴은 houses.py
HOUSE = {
 'h1': dict(p=[(733, 278), (758, 274), (762, 291), (752, 328), (724, 318)], F=3, k='white'), 'h2': dict(p=[(719, 318), (750, 329), (745, 340), (716, 331)], F=2, k='cream', roof='#3f78b4'),
 'h3': dict(p=[(726, 339), (757, 351), (749, 375), (720, 362)], F=4, k='salt'), 'h4': dict(p=[(720, 365), (747, 376), (742, 395), (717, 385)], F=2, k='gtile'),
 'h5': dict(p=[(762, 330), (783, 339), (785, 352), (776, 398), (752, 389)], F=2, k='terrace'), 'h6': dict(p=[(727, 391), (744, 398), (739, 418), (722, 411)], F=2, k='white'),
 'h7': dict(p=[(746, 410), (794, 424), (775, 474), (722, 455)], F=4, k='brown', roof='#4f7f66'), 'h8': dict(p=[(738, 469), (776, 481), (759, 508), (733, 498)], F=4, k='grayst', roof='#4f7f66'),
 'h9': dict(p=[(731, 503), (752, 510), (742, 528), (723, 522)], F=2, k='gtile'), 'h10': dict(p=[(742, 596), (764, 604), (756, 650), (740, 645)], F=1, k='shed'),
 'h11': dict(p=[(786, 283), (814, 301), (800, 321), (780, 309)], F=4, k='red'), 'h12': dict(p=[(812, 318), (834, 330), (821, 358), (802, 346)], F=3, k='white', solar=1), 'h13': dict(p=[(846, 341), (865, 347), (855, 383), (833, 376)], F=4, k='black'), 'h14': dict(p=[(868, 348), (886, 352), (880, 370), (859, 385)], F=1, k='shed'),
 'h15': dict(p=[(824, 426), (871, 414), (888, 472), (824, 486)], F=3, k='temple3', roof='#4f8a70'), 'h16': dict(p=[(868, 530), (906, 545), (888, 602), (846, 585)], F=3, k='cream'), 'h17': dict(p=[(791, 603), (828, 567), (850, 585), (872, 612), (858, 630), (824, 612), (806, 622)], F=2, k='gtile'),
 'h18': dict(p=[(852, 944), (880, 936), (888, 968), (856, 978)], F=3, k='red2'), 'h19': dict(p=[(884, 934), (912, 934), (910, 974), (892, 972)], F=3, k='red2', roof='#4f8a70'), 'h20': dict(p=[(951, 920), (978, 938), (937, 973), (915, 955)], F=2, k='gtile'),
 'h21': dict(p=[(822, 1072), (874, 1080), (870, 1138), (830, 1142)], F=4, k='church')}
# 절집·한옥: p = 네 귀(긴 변부터), k: hall(단청 법당) · brick(벽돌담 한옥) · cream(유치원) · small
HANOK = {
 'm1': dict(p=[(748, 680), (802, 689), (795, 757), (742, 750)], k='hall', H=5.4, front='E', tile='#3f5a66', up=1.3), 'm2': dict(p=[(808, 810), (868, 818), (852, 888), (798, 874)], k='kinder', H=7.2, front='W'), 'm3': dict(p=[(752, 796), (771, 799), (766, 838), (749, 836)], k='small', H=3.0, front='E'),
 'm4': dict(p=[(868, 654), (893, 660), (874, 712), (855, 704)], k='brick', H=3.4, front='W'), 'm5': dict(p=[(905, 672), (932, 680), (922, 712), (897, 705)], k='brick', H=3.4, front='S'), 'm6': dict(p=[(838, 744), (860, 748), (852, 800), (830, 794)], k='brick', H=3.6, front='W'), 'm7': dict(p=[(902, 738), (938, 746), (929, 792), (896, 784)], k='brick', H=3.8, front='W'), 'm8': dict(p=[(854, 786), (906, 792), (902, 812), (850, 805)], k='brick', H=3.2, front='N'),
 'm9': dict(p=[(911, 392), (955, 390), (967, 440), (924, 446)], k='hall', H=4.4, front='W', up=.8), 'm10': dict(p=[(946, 488), (981, 480), (998, 516), (968, 536)], k='hall', H=4.2, front='W', up=.7), 'm11': dict(p=[(918, 556), (941, 528), (979, 566), (954, 590)], k='hall', H=4.4, front='W', up=.9), 'm12': dict(p=[(950, 610), (985, 600), (1014, 630), (984, 664), (944, 644)][:4], k='hall', H=4.6, front='W', up=.8),
 'm13': dict(p=[(900, 476), (966, 450), (977, 466), (912, 502)], k='flat', H=3.6, front='S'), 'm14': dict(p=[(968, 594), (990, 566), (1030, 600), (1010, 622)], k='flat', H=3.4, front='W'), 'm15': dict(p=[(905, 624), (936, 606), (948, 618), (920, 640)], k='flat', H=3.0, front='W', roof='#4f8a70')}
_rb = unary_union([q.buf(.5) for q in ROADS] + [KEEPB] + CLEAR)
def push(g, m=0):                                             # 길과 겹치면 겹친 반대쪽으로 민다
    for _ in range(60):
        o = g.buffer(m).intersection(_rb)
        if o.area < .3: break
        c, q = g.centroid, o.centroid; v = np.array((c.x - q.x, c.y - q.y)); v = v / (np.hypot(*v) + 1e-6) * .3; g = shapely.affinity.translate(g, *v)
    return g
for T_ in (HOUSE, HANOK):
    for k, d in T_.items(): d['g'] = push(Polygon([E(*p) for p in d['p']]), {'hall': 3.4, 'kinder': 2.2, 'brick': 1.6, 'small': 1.8}.get(d['k'], .8 if T_ is HANOK else 0)); c = d['g'].centroid; P0 = np.array(d['g'].exterior.coords)[:-1]; d['c'] = (c.x, c.y); d['n'] = float(np.mean(nat(*P0.T)))
HF = unary_union([d['g'] for T_ in (HOUSE, HANOK) for d in T_.values()])
D1, D2, D3 = (-880.0, 1800.0), (-690.0, 1860.0), (-720.0, 2140.0)      # 땅 GLB 원점: 주택가·미타사 / 옥수현대 / 어울림·풍림
ZN1 = Polygon([(-1100, 1500), E(1010, 200), E(1010, 560), E(965, 690), E(945, 770), E(900, 850), E(850, 905), E(776, 930), (-1100, 2030)]); ZN3 = Polygon([(-1100, 2030), E(776, 930), E(850, 930), E(900, 915), E(1040, 935), E(1180, 950), E(1300, 975), E(1440, 975), (-400, 2040), (-400, 2400), (-1100, 2400)])      # GLB를 나누는 선
if __name__ == '__main__':
    import cv2, sys
    if '--r40' in sys.argv: L_ = R_40.line.offset_curve(R_40.w / 2 + R_40.sw + .05); c_ = np.array(L_.coords); c_ = c_[c_[:, 1].argsort()]; assert c_[0, 0] < J1[0]; print(json.dumps([list(p) for p in c_])); sys.exit()
    im = cv2.imread('/home/claude/w/sat.png'); im = cv2.convertScaleAbs(im, alpha=1.3, beta=10); T = lambda c: np.array([P_(*p) for p in c]).round().astype(int)
    for r in ROADS: cv2.polylines(im, [T(r.buf().exterior.coords)], True, (0, 220, 255), 1); cv2.polylines(im, [T(r.line.coords)], False, (0, 60, 255), 2)
    for l, h in KEEP: cv2.polylines(im, [T(l.coords)], False, (255, 0, 255), 2)
    for g in BLOCKS: cv2.polylines(im, [T(g.exterior.coords)], True, (0, 255, 80), 2)
    for k, d in {**DONG, **HOUSE, **HANOK}.items():
        for g in d.get('pp', [d.get('g')]): cv2.polylines(im, [T(g.exterior.coords)], True, (255, 120, 0), 2)
        cv2.putText(im, k, tuple(int(v) for v in P_(*d['c'])), 0, .5, (0, 0, 255), 2)
    for g in (ZN1, ZN3): cv2.polylines(im, [T(g.exterior.coords)], True, (255, 255, 255), 1)
    cv2.imwrite('/home/claude/w/plan.png', im); cv2.imwrite('/home/claude/w/plan.jpg', cv2.resize(im[150:1420, 640:1620], None, fx=1.45, fy=1.45))
    for r in ROADS: print(r.name, round(r.L), [round(dist(a, b)) for a, b, _ in r.segs], [round(float(r.f(v)), 1) for v in np.linspace(0, r.L, 8)], [round(float(nat(*r.line.interpolate(t, normalized=True).coords[0])[0]), 1) for t in np.linspace(0, 1, 8)])
    print('블록', [round(g.area) for g in BLOCKS]); print('동 밖', [(k, round(d['ft'].difference(SITE).area)) for k, d in DONG.items() if d['ft'].buffer(1).difference(SITE).area > .5], [(k, round(d['g'].difference(SITE).area)) for T_ in (HOUSE, HANOK) for k, d in T_.items() if d['g'].difference(SITE).area > .5])
