# 행당1동 블록(KT 행당지사 · 성동구립도서관 · 소월아트홀 · 어린이꿈공원 · 나래타워 · 왕십리로 서쪽 상가) 배치
# 좌표는 게임 raw(가로 1m = 1.56), 높이도 raw. 카카오 스카이뷰 캡처(폭 2419로 본 px) → raw: E(px, py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.ndimage import map_coordinates, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 1540.0, -900.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
PXK = .27561
def E(x, y): return (1203.7 + PXK * x, -1122.8 + PXK * y)
PP = lambda *q: Polygon([E(*p) for p in q]).buffer(0)
PL = lambda *q: LineString([E(*p) for p in q])
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = gaussian_filter(np.array(_n['n']).reshape(_n['nz'], _n['nx']), 1.0)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
n1 = lambda x, z: float(nat(x, z)[0]); outer = nat      # 새 지형(TERRAIN_SHAPES)은 넣지 않는다: 둘레 땅이 그대로다
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
R1 = lambda p: tuple(float(v) for v in np.round(p, 1))
def bez(a, b, c=None, n=14):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
def chain(P):
    N = [np.array(p, float) for p in P]
    if len(N) == 2: return [(R1(N[0]), R1(N[1]), None)]
    m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)]
curve = lambda *q: LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([E(*p) for p in q]))]))
class Road:
    def __init__(s, name, segs, w, sw, lanes): s.name, s.segs, s.w, s.sw, s.lanes = name, segs, w, sw, lanes; s.line = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(segs)]))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=2, join_style=1)
J = (1544.8, -1147.2); KN = (1773.0, -815.5); SWJ = (1349.6, -695.9)
# ── 이미 있는 큰길(자리·폭 그대로, 고산자로는 보도 폭만 15 → 9) ──
GS = Road('고산자로', [(SWJ, (1338.7, -825.5), None), ((1338.7, -825.5), (1349.1, -876.2), (1342.7, -852.1)), ((1349.1, -876.2), (1413.7, -1006.5), (1369.4, -953.8))], 30, 9, 0)
GSX = Road('고산자로 옆길', [((1413.7, -1006.5), (1435, -1008.5), None), ((1435, -1008.5), (1495, -1072.9), None), ((1495, -1072.9), (1498.2, -1097.2), None)], 10, .6, 2)
GM = Road('고산자로 오거리 앞', [((1498.2, -1097.2), J, None)], 38, 8, 8)
WR = Road('왕십리로', chain([J, (1570, -1106), (1601, -1060), (1641, -1001), (1682, -949), (1722, -891), (1752.0, -846.0)]) + [((1752, -846), KN, None)], 36, 4.6, 8)
# ── 새로 고치는 길: 고산자로10길(폭 20·보도 10 → 13·5, 실제 굽은 모양) ──
R10 = Road('고산자로10길', chain([SWJ, E(700, 1494), E(1105, 1362), E(1420, 1472), E(1700, 1372), E(1900, 1262), KN]), 13, 5, 2)
WLK = LineString([(1442.1, -1004.7), (1498, -1064.7)]).buffer(2.6, cap_style=2)
_hull = Polygon([*GS.line.coords, *list(GSX.line.coords)[1:], *list(GM.line.coords)[1:], *list(WR.line.coords)[1:], *list(R10.line.coords)[::-1][1:]]).buffer(0)
_cut = unary_union([r.buf() for r in (GS, GSX, GM, R10)] + [WR.line.buffer(22.6, join_style=1), WLK])
SITE = max(geoms(_hull.difference(_cut)), key=lambda g: g.area); SITE = max(geoms(Polygon(SITE.exterior).simplify(.15).buffer(-1).buffer(1)), key=lambda g: g.area); ALLP = SITE
# ── 중요한 건물 자리(px) ──
KT = PP((607, 1184), (650, 1179), (786, 1172), (787, 1198), (858, 1198), (859, 1236), (892, 1233), (902, 1372), (620, 1392))
KTA = PP((598, 1064), (612, 1061), (613, 1068), (656, 1067), (651, 1088), (600, 1090))
LIB = PP((914, 1056), (959, 1046), (1062, 1022), (1070, 1066), (1078, 1150), (948, 1186), (924, 1103))
LIBN = PP((986, 990), (1040, 986), (1062, 997), (1066, 1021), (990, 1040))
LIBW = PP((1028, 1163), (1078, 1150), (1094, 1236), (1048, 1248))
ROT = Point(E(1051, 1256)).buffer(37 * PXK, 20)
HALL = PP((1455, 1012), (1580, 984), (1621, 1144), (1498, 1176))          # 소월아트홀 큰 덩어리
FLY = PP((1476, 961), (1547, 942), (1563, 989), (1486, 1008))               # 무대 탑(짙은 회색)
HALN = PP((1450, 950), (1566, 920), (1622, 934), (1626, 972), (1582, 984), (1455, 1012))      # 뒤(북)쪽
GLS = PP((1586, 984), (1650, 966), (1684, 1106), (1620, 1127))              # 동쪽 유리 앞면
NARE = [E(*p) for p in ((1050, 325), (1092, 278), (1128, 239), (1146, 227), (1172, 223), (1290, 222), (1190, 324), (1143, 358), (1108, 384), (1078, 351), (1094, 336))]
NAR = Polygon(NARE)
KAM = PP((1400, 288), (1459, 374), (1434, 392), (1400, 374), (1366, 370), (1339, 334))
WAT = PP((1148, 1043), (1290, 1008), (1326, 1000), (1346, 1042), (1351, 1095), (1168, 1143))
WATB = PP((1086, 1060), (1147, 1044), (1167, 1152), (1112, 1168)); WATG = PP((1106, 1184), (1171, 1174), (1189, 1268), (1129, 1282))
KEY = {'KT': KT, 'KTA': KTA, 'LIB': LIB, 'LIBN': LIBN, 'LIBW': LIBW, 'ROT': ROT, 'HALL': HALL, 'FLY': FLY, 'HALN': HALN, 'GLS': GLS, 'NAR': NAR, 'KAM': KAM, 'WAT': WAT, 'WATB': WATB, 'WATG': WATG}
# ── 왕십리로·고산자로 가게(길 쪽 왼 → 길 쪽 오른 → 뒤 오른 → 뒤 왼. 바깥에서 보아 왼→오른) ──
_e = lambda *q: tuple(E(*p) for p in q)
ST = {'song': _e((1394, 266), (1340, 186), (1306, 200), (1352, 291)), 'songn': None,
      'ava': _e((1504, 463), (1450, 388), (1398, 422), (1450, 499)), 'draw': _e((1552, 508), (1519, 467), (1458, 504), (1488, 549)),
      'cofe': _e((1590, 588), (1564, 552), (1506, 580), (1526, 606)), 'sono': _e((1620, 638), (1584, 590), (1545, 610), (1568, 652)),
      'yuk': _e((1668, 676), (1627, 622), (1606, 646), (1614, 698)), 'shabo': _e((1676, 727), (1644, 700), (1597, 712), (1594, 806), (1644, 808), (1650, 740)),
      'rdm': _e((1757, 804), (1706, 733), (1656, 736), (1656, 776), (1683, 778), (1702, 824)),
      'phone': _e((1033, 312), (955, 391), (985, 402), (1043, 353)), 'gray': _e((845, 541), (740, 676), (955, 806), (985, 760), (942, 694), (891, 610), (910, 588)),
      'joke': _e((905, 468), (866, 508), (890, 534), (930, 494))}
ST = {k: v for k, v in ST.items() if v}
def _in(P):                                            # 게임 보도에 걸치는 가게는 길과 직각으로 안쪽으로 물린다
    g = Polygon(P)
    for _ in range(60):
        if SITE.buffer(-.25).contains(g): break
        c = g.centroid; q = WR.line.interpolate(WR.line.project(c)); d = np.array((c.x - q.x, c.y - q.y)); d /= np.hypot(*d); P = tuple((float(p[0] + d[0] * .2), float(p[1] + d[1] * .2)) for p in P); g = Polygon(P)
    return P
for _k in ('song', 'draw', 'yuk', 'rdm', 'shabo', 'cofe', 'sono', 'ava'): ST[_k] = _in(ST[_k])
KAM = KEY['KAM'] = Polygon(_in(list(KAM.exterior.coords)[:-1])); STF = {k: Polygon(v).buffer(0) for k, v in ST.items()}
# ── 골목 집: (윤곽, 층, 벽, 지붕) ──
H_ = [(((913, 530), (950, 498), (985, 530), (968, 577), (930, 560)), 2, 'beigew', 'groofc'), (((925, 622), (962, 600), (1010, 640), (975, 680)), 2, 'redb', 'white'), (((990, 672), (1012, 640), (1068, 655), (1040, 705)), 1, 'brnb', 'tile'), (((998, 590), (1015, 548), (1048, 565), (1035, 602)), 2, 'tilew', 'groofc'),
      (((1035, 612), (1080, 540), (1138, 580), (1094, 652)), 2, 'redb', 'tile'), (((1140, 602), (1192, 533), (1230, 575), (1185, 632)), 3, 'cpanel', 'groofc'), (((1200, 528), (1232, 494), (1280, 540), (1248, 567)), 2, 'tilew', 'groof'), (((1090, 668), (1140, 612), (1186, 645), (1135, 700)), 3, 'redb', 'groof'), (((1212, 635), (1240, 605), (1275, 618), (1262, 658)), 2, 'greyb', 'groof'),
      (((1175, 710), (1204, 646), (1250, 672), (1230, 733)), 3, 'brnb', 'groofc'), (((1243, 740), (1262, 708), (1310, 730), (1290, 768)), 2, 'tilew', 'groof'), (((1003, 728), (1025, 712), (1072, 755), (1045, 788)), 1, 'beigew', 'blroof'), (((1038, 712), (1068, 685), (1094, 722), (1070, 748)), 3, 'redb', 'groofc'), (((1093, 738), (1116, 710), (1160, 740), (1142, 775)), 2, 'tilew', 'groof'), (((1142, 768), (1160, 735), (1204, 762), (1184, 798)), 3, 'greyb', 'groof'),
      (((1040, 815), (1070, 772), (1102, 802), (1062, 848)), 2, 'tilew', 'groofc'), (((1117, 800), (1136, 781), (1180, 805), (1165, 835)), 2, 'beigew', 'groof'), (((1100, 825), (1118, 808), (1158, 838), (1140, 860)), 2, 'redb', 'groof'), (((1066, 865), (1090, 838), (1140, 872), (1125, 900)), 2, 'brnb', 'brroof'), (((1052, 905), (1080, 880), (1116, 905), (1092, 938)), 2, 'redb', 'white'), (((1016, 948), (1042, 914), (1095, 945), (1062, 996)), 1, 'greyb', 'slate'),
      (((1121, 965), (1152, 922), (1193, 953), (1160, 994)), 1, 'greyb', 'slate'), (((1152, 902), (1170, 882), (1210, 900), (1190, 940)), 2, 'beigew', 'groofc'), (((1200, 940), (1222, 903), (1254, 918), (1245, 985), (1205, 972)), 3, 'brnb', 'groofc'), (((1252, 968), (1262, 912), (1304, 932), (1300, 965)), 3, 'redb', 'groof'), (((1238, 885), (1262, 843), (1318, 868), (1294, 915)), 3, 'greyb', 'groof'), (((1190, 860), (1210, 828), (1255, 850), (1232, 890)), 2, 'brnb', 'groofc'),
      (((1208, 805), (1232, 770), (1294, 798), (1275, 838)), 3, 'greyb', 'groofc'), (((1276, 838), (1298, 802), (1334, 815), (1318, 862)), 3, 'redb', 'groof'), (((1072, 1010), (1078, 975), (1105, 962), (1142, 992), (1130, 1004)), 1, 'beigew', 'blroof'),
      (((1312, 765), (1348, 705), (1382, 716), (1374, 798)), 4, 'cpanel', 'groofc'), (((1380, 790), (1398, 695), (1440, 685), (1445, 715), (1436, 800)), 4, 'alu', 'groofc'), (((1350, 698), (1355, 640), (1422, 638), (1405, 678)), 3, 'redb', 'groof'), (((1290, 650), (1298, 602), (1350, 615), (1348, 655)), 2, 'greyb', 'groofc'), (((1432, 612), (1450, 604), (1550, 605), (1555, 655), (1470, 682)), 2, 'greyb', 'hip'), (((1526, 672), (1575, 650), (1605, 662), (1600, 695), (1555, 712)), 3, 'redb', 'groofc'),
      (((1450, 778), (1452, 745), (1512, 740), (1512, 772)), 2, 'tilew', 'groof'), (((1516, 772), (1518, 730), (1590, 732), (1588, 772)), 2, 'beigew', 'blroof'), (((1496, 834), (1498, 785), (1537, 790), (1532, 838)), 2, 'cpanel', 'brroof'), (((1452, 826), (1454, 782), (1493, 784), (1491, 830)), 1, 'seam', 'groofc'), (((1316, 955), (1314, 890), (1346, 880), (1352, 948)), 2, 'cpanel', 'slate')]
HOUSES = [(PP(*p), f, m, r) for p, f, m, r in H_]
HANOK = [(PP((966, 440), (1052, 380), (1078, 408), (995, 468)), 1.5), (PP((1052, 382), (1132, 440), (1112, 475), (1032, 412)), 1.5), (PP((995, 470), (1020, 455), (1108, 500), (1075, 545), (1055, 540)), 1.5)]
BARN = [('church', PP((1070, 552), (1150, 432), (1222, 470), (1138, 576)), 6.4, 'cpanel', 'slate', 1), ('church2', PP((1330, 512), (1376, 455), (1418, 506), (1376, 556)), 5.0, 'redb', 'slate', 0), ('annex', PP((1100, 412), (1165, 358), (1212, 398), (1142, 436)), 3.6, 'greyb', 'slate', 1), ('shedN', PP((912, 438), (950, 394), (972, 412), (940, 452)), 2.8, 'corr', 'blroof', 0), ('store', PP((1364, 938), (1435, 914), (1446, 956), (1372, 978)), 4.2, 'greyb', 'slate', 0),
        ('bh1', PP((745, 706), (960, 826), (940, 856), (712, 762)), 6.0, 'corrg', 'blroof', 1), ('bh2', PP((975, 816), (1033, 868), (1006, 908), (936, 856)), 6.0, 'corrg', 'blroof', 1), ('kia1', PP((664, 811), (798, 850), (786, 904), (652, 864)), 6.0, 'corrg', 'blroof2', 1), ('kia2', PP((800, 872), (910, 934), (868, 1012), (778, 930)), 5.6, 'corrg', 'blroof', 1), ('bay', PP((712, 676), (744, 698), (724, 738), (688, 718)), 5.0, 'corrg', 'brroof', 1)]
MAJOR = unary_union([*KEY.values(), *STF.values()]); BLD = unary_union([MAJOR] + [h[0] for h in HOUSES] + [h[0] for h in HANOK] + [b[1] for b in BARN])
if __name__ == '__main__':
    import cv2; im = cv2.resize(cv2.imread('/mnt/user-data/uploads/d63376c3-image.png'), (2419, 1512)); im = cv2.convertScaleAbs(im, alpha=1.3, beta=8); q = lambda p: (int((p[0] - 1203.7) / PXK), int((p[1] + 1122.8) / PXK)); pl = lambda g, c, w=2: [cv2.polylines(im, [np.array([q(p) for p in h.exterior.coords])], True, c, w) for h in geoms(g, 0)]
    pl(SITE, (0, 0, 255), 4); [pl(r.line.buffer(r.w / 2, cap_style=2), (0, 255, 0)) for r in (GS, GSX, GM, WR, R10)]; [pl(g, (0, 255, 255)) for g in KEY.values()]; [pl(g, (255, 0, 255)) for g in STF.values()]; [pl(h[0], (255, 160, 0)) for h in HOUSES + HANOK]; [pl(b[1], (255, 255, 0)) for b in BARN]; cv2.imwrite('/home/claude/work/lay.jpg', im[150:1512, 400:2150]); print(SITE.area / S / S, SITE.bounds, [ (k) for k, g in {**KEY, **STF}.items() if not SITE.contains(g)])
