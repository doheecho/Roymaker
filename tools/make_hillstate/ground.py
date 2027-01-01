# 바닥 구역과 높이: 힐스테이트 단지(단차·옹벽·경사로)·공공시설·응봉산(산길·정상 마당)
import layout
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt as edt
from shapely import prepared
P_ = lambda *q: Polygon(q).buffer(0)
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도 윗면
ALLP = SITE
def along_f(line, f): return lambda x, z: f(shapely.line_locate_point(line, shapely.points(x, z)))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f, m))      # f = 높이 함수 또는 None(매끈한 땅). 먼저 적은 것이 이긴다
PADS = []; LINES = []                                   # 높이를 못 박는 자리: (다각형, 높이), (선, 폭, 높이 함수)
# ── 길 ──
GR = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(404, 1142), (411, 1165), (416, 1190), (415, 1215), (407, 1236), (394, 1248), (380, 1250), (366, 1244)]))])); _g0 = float(OUT(404, 1142)[0]); GRF = pw([(0, _g0), (14, _g0 + .7), (98, GH - .5), (114, GH), (GR.length, GH)])      # 정문길
GRMP = LineString([(366, 1244), (346, 1236.5), (322, 1231)]); GRMF = lambda d: GH - 5.8 * np.clip(d / (GRMP.length - 2), 0, 1)                          # 103동 옆 지하주차장 내려가는 길
NR = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(181, 1224), (204, 1231), (240, 1231), (270, 1224), (305, 1214), (344, 1211)]))])); _n0 = float(OUT(181, 1224)[0]); NRF = pw([(0, _n0), (30, _n0 + .3), (80, _n0 + .9), (130, _n0 + 1.6), (NR.length, _n0 + 2.2)])      # 북쪽 골목(금호로 옆)
SR = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(137, 1381), (152, 1397), (172, 1420), (186, 1438), (203, 1447), (212, 1448)]))])); _s0 = float(OUT(137, 1381)[0]); SRF = pw([(0, _s0), (30, _s0 + .3), (70, _s0 + .8), (SR.length, _s0 + 1.1)])      # 남쪽 정문길(시계탑 앞)
IN1 = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(400, 1243), (404, 1262), (398, 1286), (376, 1303), (356, 1316), (345, 1340), (336, 1362), (322, 1392), (302, 1410), (284, 1430), (284, 1452), (262, 1466), (246, 1480), (240, 1500), (232, 1512)]))]))      # 단지 안 큰길
IN2 = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(356, 1316), (330, 1318), (300, 1310), (270, 1305), (246, 1304)]))])); IN3 = LineString([(284, 1430), (268, 1422), (240, 1420), (232, 1428)]); IN4 = LineString([(345, 1340), (362, 1350), (366, 1356)]); IN5 = LineString([(302, 1410), (322, 1424), (330, 1438)])
# ── 건물 터 ──
for k, g in AF.items(): add('base', g, c_(TH[k]), 'conc'); PADS.append((g.buffer(2.2, join_style=2), TH[k]))
PH_ = dict(academy=-44.3, sports=-43.9, sportsw=-43.9, sportss=-43.9, pump=-43.2, pumpg=-43.2, pumps=-43.1)
for k, g in PUB.items(): add('base', g.intersection(HS), c_(PH_[k]), 'conc'); PADS.append((g.buffer(1.5, join_style=2), PH_[k]))
for k, g in NB.items(): add('base', g.intersection(HS), c_(NH[k]), 'conc'); PADS.append((g.buffer(.8, join_style=2), NH[k]))
# ── 상가 데크(서쪽 단): 금호로·북쪽 골목·남쪽 정문길을 따라 선 벽 위 ──
POD = P_((213.5, 1245), (234, 1240.5), (237, 1247), (252, 1246.5), (262, 1238), (300, 1228), (318, 1226.5), (322, 1238.5), (346, 1244), (364, 1251.5), (372, 1258), (386, 1262), (392, 1276), (378, 1295), (360, 1308), (350, 1318), (341, 1340), (331, 1362), (316, 1390), (298, 1406), (280, 1428), (279, 1450), (262, 1461), (252, 1480), (262, 1496), (284, 1502), (291, 1514), (286, 1536), (262, 1539), (240, 1534), (226, 1516), (206, 1510), (200.5, 1488), (205, 1466), (218.5, 1457), (222, 1450), (213.5, 1443.5), (207, 1432), (194, 1424), (181, 1409), (168, 1397), (157, 1389), (153, 1380), (156, 1368), (163, 1350), (172, 1325), (182, 1297), (193, 1268), (204, 1247))
EST = P_((392, 1276), (404, 1270), (424, 1281), (444, 1276), (452, 1290), (443, 1322), (436, 1362), (420, 1392), (392, 1412), (362, 1424), (340, 1440), (334, 1462), (334, 1490), (322, 1506), (300, 1506), (284, 1500), (262, 1496), (252, 1480), (262, 1461), (279, 1450), (280, 1428), (298, 1406), (316, 1390), (331, 1362), (341, 1340), (350, 1318), (360, 1308), (378, 1295))
NCT = P_((386, 1262), (372, 1258), (376, 1252), (396, 1256), (412, 1244), (424, 1216), (424, 1186), (420, 1160), (436, 1161), (452, 1158), (474, 1162), (492, 1172), (502, 1194), (503, 1222), (494, 1244), (478, 1262), (458, 1282), (444, 1276), (424, 1281), (404, 1270), (392, 1276))      # 112·113동 마당
# 지하주차장 입구(북쪽 골목·시계탑 앞)는 상가 벽 안으로 들어간다
add('ramp', GRMP.buffer(5.6, cap_style=2), along_f(GRMP, GRMF), 'rampf')
add('gate', GR.buffer(7.2, cap_style=2), along_f(GR, GRF), 'asphalt'); add('gatew', GR.buffer(10.2, cap_style=2).intersection(HS).difference(unary_union([NB['church'], NB['churchb'], NB['vet']]).buffer(.5)), lambda x, z: along_f(GR, GRF)(x, z) + .22, 'paver')
SQF = lambda x, z: along_f(SR, SRF)(x, z)
SPL = P_((140, 1374), (157, 1390), (168, 1398), (181, 1410), (194, 1425), (207, 1433), (213, 1444), (221, 1450), (218, 1456), (206, 1463), (197, 1462), (176, 1450), (172, 1440), (137, 1422), (131, 1407), (128, 1395))      # 남쪽 정문 앞마당
_isl = affinity.rotate(affinity.scale(Point(201, 1450).buffer(1), 9, 4.2), 20)
add('isl', affinity.translate(_isl, 0, 8).intersection(SPL), lambda x, z: SQF(x, z) + .3, 'grass'); add('sr', unary_union([SR.buffer(6.6, cap_style=2), Point(207, 1446).buffer(8)]).intersection(HS), SQF, 'asphalt'); add('srw', SPL.intersection(HS), lambda x, z: SQF(x, z) + .22, 'paver')
add('nr', unary_union([NR.buffer(5, cap_style=2), P_((236, 1232), (254, 1231), (252, 1247), (238, 1247.5))]).intersection(HS), along_f(NR, NRF), 'asphalt'); add('nrw', P_((196, 1236), (236, 1236), (234, 1241), (213, 1245.5), (203, 1248), (190, 1256)).intersection(HS), lambda x, z: along_f(NR, NRF)(x, z) + .22, 'walkg'); add('nrg', P_((254, 1237), (300, 1222), (345, 1217), (350, 1222), (322, 1227), (300, 1228), (262, 1238), (254, 1243)), lambda x, z: along_f(NR, NRF)(x, z) + .5, 'forest')
# 상가 앞 보도(데크 벽과 금호로 사이)
_fr = P_((204, 1247), (193, 1268), (182, 1297), (172, 1325), (163, 1350), (156, 1368), (153, 1380), (157, 1389), (130, 1392), (170, 1240))
add('shopw', _fr.intersection(HS), lambda x, z: OUT(*_proj(x, z)) + .0, 'walkg')
_Wl = LineString(np.c_[Fi(*np.array([max((layout._frame(KNL, d, o) for o in (-20.55, 20.55)), key=lambda p: p[0]) for d in np.arange(20, KNL.length - 60, 5)]).T)])
def _proj(x, z): d = shapely.line_locate_point(_Wl, shapely.points(x, z)); p = shapely.line_interpolate_point(_Wl, d); return shapely.get_x(p), shapely.get_y(p)
# ── 단지 안: 길·놀이터·연못·산책로·잔디 ──
DRV = unary_union([IN1.buffer(3.7), IN2.buffer(3.2), IN3.buffer(3), IN4.buffer(3), IN5.buffer(3)]).intersection(POD.union(EST).union(NCT))
WLK = unary_union([LineString(q).buffer(1.7) for q in ([(246, 1304), (236, 1314), (222, 1312), (214, 1326), (206, 1340), (204, 1362), (196, 1378)], [(285, 1306), (276, 1290), (262, 1282), (246, 1284)], [(206, 1340), (222, 1346), (238, 1362), (262, 1370), (282, 1368)], [(238, 1362), (232, 1380), (250, 1394), (252, 1412)], [(222, 1268), (236, 1258), (262, 1256), (280, 1262), (288, 1284)], [(330, 1318), (334, 1340), (330, 1356)], [(232, 1428), (226, 1444), (232, 1462), (240, 1478)], [(240, 1478), (212, 1474)], [(364, 1368), (350, 1372), (346, 1388)], [(366, 1356), (368, 1330), (372, 1322)], [(330, 1438), (326, 1456), (330, 1480), (318, 1500)], [(398, 1286), (408, 1290), (404, 1310)])]).intersection(POD.union(EST))
add('drive', DRV, None, 'paver'); PLAY = {'a': (268, 1277, 9), 'b': (226, 1372, 9), 'c': (497, 1216, 9)}
for k, (x, z, r) in PLAY.items(): add('play', affinity.scale(Point(x, z).buffer(r, 20), 1.15, .9), None, 'rubberb' if k != 'b' else 'rubber')
CRT = rect(262, 1262, 22, 13, -28); add('court', CRT, None, 'court')
POND = unary_union([affinity.rotate(affinity.scale(Point(234, 1352).buffer(1), 11, 4.5), 25), affinity.scale(Point(246, 1360).buffer(1), 6, 4.5)]); add('pond', POND, lambda x, z: np.full(np.shape(x), DA - .25), 'water'); add('pondr', POND.buffer(1.3), None, 'nstone')
PLZ = [P_((222, 1448), (238, 1446), (242, 1460), (232, 1470), (221, 1464)), P_((236, 1300), (252, 1294), (262, 1306), (250, 1316), (238, 1313)), P_((392, 1254), (410, 1262), (404, 1272), (390, 1266)), P_((200, 1376), (214, 1374), (228, 1384), (216, 1390))]
for g in PLZ: add('plaza', g.intersection(POD.union(NCT)), None, 'walkg')
add('walk', WLK, None, 'rbrickp')
add('deckA', POD, None, 'grass'); add('deckC', EST, None, 'grass'); add('deckN', NCT.intersection(HS), None, 'grass')
# ── 공공시설 마당·주차장 ──
LOT = P_((118, 1476), (140, 1484), (158, 1490), (174, 1443), (197, 1463), (190, 1478), (184, 1502), (178, 1522), (128, 1506), (106, 1496), (108, 1478)); add('lot', LOT, None, 'asphalt')
add('pubw', P_((117, 1408), (131, 1407), (137, 1422), (172, 1440), (160, 1490), (100, 1480), (80, 1556), (62, 1606), (60, 1626), (20, 1640), (40, 1560), (100, 1400)).intersection(HS), None, 'paver'); add('pumpy', P_((50, 1604), (76, 1582), (152, 1602), (146, 1622), (118, 1640), (76, 1652), (40, 1660)).intersection(HS), None, 'conc')
add('lot', P_((184, 1502), (178, 1522), (176, 1528), (156, 1594), (162, 1596), (186, 1524), (190, 1504)), None, 'asphalt')
# 금호로 쪽 북동 모퉁이(건물 네 채)
add('lot', P_((206, 1206), (240, 1208), (262, 1208), (262, 1222), (240, 1226), (205, 1226), (200, 1218)).intersection(HS), None, 'asphalt'); add('nbw', P_((190, 1140), (446, 1116), (440, 1160), (350, 1236), (345, 1217), (262, 1224), (205, 1226), (190, 1236)).intersection(HS), None, 'walkg')
# ── 스포츠센터 뒤 둥근 쉼터 ──
OV = affinity.rotate(affinity.scale(Point(206, 1546).buffer(1, 24), 15, 22), -14); add('oval', OV.difference(affinity.scale(OV, .74, .74)), c_(-34), 'walkg'); add('ovalp', unary_union([LineString([(196, 1530), (215, 1562)]).buffer(1.5)]).intersection(OV), c_(-34), 'walkg'); add('ovalg', OV, c_(-34), 'grass'); PADS.append((OV.buffer(2), -34))
OVP = LineString([(194, 1528), (187, 1516), (189, 1500), (192, 1480), (197, 1464)]); OVF = pw([(0, -34), (20, -36.6), (45, -40.8), (OVP.length, -43)]); add('ovw', OVP.buffer(1.7, cap_style=2), along_f(OVP, OVF), 'walkg'); LINES.append((OVP, 2.6, OVF))
# ══ 응봉산 ══
PEAK = 42.0
TR = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(1052, 1022), (1046, 1048), (1050, 1074), (1052, 1097), (1036, 1117), (1014, 1116), (996, 1098), (978, 1082), (958, 1086), (938, 1108), (916, 1130), (892, 1142), (868, 1134), (850, 1104), (834, 1068), (812, 1054), (790, 1050), (776, 1030), (770, 1002), (765, 976), (746, 960), (724, 968), (708, 990), (705, 1014), (716, 1040), (722, 1058), (716, 1082), (720, 1108), (732, 1136), (742, 1152)]))]))
TL = TR.length; TRF = pw([(0, float(OUT(1052, 1022)[0])), (60, -18), (150, -10), (260, 2), (400, 14), (TL - 190, 27), (TL, PEAK)])
TD = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([(566, 1055), (566, 1072), (568, 1094), (584, 1118), (600, 1142), (622, 1156), (648, 1164), (672, 1176), (692, 1184), (716, 1180), (742, 1170)]))])); DL = TD.length; _t0 = float(OUT(566, 1055)[0]); TDF = pw([(0, _t0), (9, max(-21.2, _t0 + .4)), (45, -20.5), (75, -6.5), (110, 10), (170, 27), (210, 36.5), (DL - 20, 41), (DL, PEAK)])      # 독서당로에서 오르는 나무 계단길
TV = LineString([(794, 1172), (806, 1180), (822, 1176), (836, 1182), (850, 1190), (872, 1186), (890, 1188)]); TVF = pw([(0, PEAK), (30, 38), (60, 34), (TV.length, 31)])      # 전망 데크길
TP = LineString([(798, 926), (815, 944), (822, 968), (812, 992), (794, 1012), (778, 1030)]); TPF = pw([(0, -6), (40, -1), (90, 6), (TP.length, float(TRF(TR.project(Point(778, 1030)))))])      # 북쪽 산책로
TS = LineString([(516, 1222), (536, 1216), (560, 1196), (580, 1172), (606, 1150)]); TSF = pw([(0, -19), (40, -6), (80, 6), (TS.length, float(TDF(TD.project(Point(606, 1150)))))])      # 단지 뒤에서 오르는 길
TOP1 = P_((742, 1156), (752, 1146), (770, 1143), (788, 1148), (798, 1160), (794, 1174), (778, 1182), (760, 1186), (744, 1190), (740, 1174)); TOP2 = P_((700, 1152), (712, 1158), (719, 1176), (714, 1194), (700, 1198), (690, 1192), (696, 1170)); CLR = P_((556, 1076), (572, 1062), (576, 1074), (566, 1092), (564, 1104), (552, 1100), (548, 1088))
ROCK = P_((860, 1028), (884, 1030), (884, 1060), (915, 1062), (915, 1084), (886, 1084), (878, 1056), (862, 1048)); CLM = P_((864, 1008), (905, 1004), (946, 1010), (942, 1052), (918, 1058), (886, 1058), (868, 1046)); PG3 = P_((1060, 1036), (1078, 1034), (1086, 1046), (1076, 1060), (1056, 1060), (1052, 1046)); BAD = P_((782, 962), (812, 966), (818, 980), (798, 994), (790, 986))
add('top', TOP1.union(TOP2), None, 'sand'); add('top', CLR, None, 'sand'); add('ebpad', CLM, c_(-13.6), 'conc'); add('ebpad', BAD, c_(3), 'court'); add('play3', PG3, c_(-17.5), 'rubber')
add('trail', TR.buffer(4, cap_style=2), along_f(TR, TRF), 'asphalt'); add('view', Point(890, 1188).buffer(5), c_(31), 'wood')
for L, f in ((TD, TDF), (TV, TVF)): add('deck', L.buffer(1.9, cap_style=2), along_f(L, f), 'wood')
for L, f in ((TP, TPF), (TS, TSF)): add('dirt', L.buffer(1.8, cap_style=2), along_f(L, f), 'path')
LINES += [(TR, 6.5, TRF), (TD, 3.2, TDF), (TV, 3, TVF), (TP, 3, TPF), (TS, 3, TSF)]; PADS += [(TOP1.buffer(2), PEAK), (TOP2.buffer(1.5), 36.5), (CLR, -20.9), (CLM.buffer(1), -13.6), (BAD.buffer(1), 3), (PG3.buffer(1.5), -17.5), (Point(890, 1188).buffer(6), 31)]
RKS = [P_((874, 1222), (886, 1218), (898, 1236), (920, 1252), (918, 1262), (900, 1262), (878, 1246)), P_((740, 1266), (756, 1264), (770, 1286), (766, 1294), (752, 1286)), P_((754, 1310), (764, 1308), (774, 1322), (766, 1330), (756, 1322)), P_((744, 1326), (758, 1332), (760, 1356), (776, 1374), (758, 1384), (742, 1366)), P_((912, 1234), (936, 1222), (934, 1236), (922, 1246)), P_((676, 1408), (690, 1400), (700, 1408), (690, 1412)), P_((786, 1204), (800, 1200), (798, 1236), (790, 1246)), P_((1076, 1140), (1098, 1136), (1090, 1148), (1076, 1150))]
for g in RKS: add('rock', g.intersection(EB), None, 'rocks')
_rb = ROADO.buffer(1.5); _edge = lambda g: shapely.segmentize(g.simplify(.02), 2.5) if g.intersects(_rb) else g.simplify(.05)      # 길에 닿는 가장자리는 촘촘히(새 길 모양을 따라 굽게)
REG = []; used = None
for n, p, f, m in reg:
    p = p.intersection(ALLP).buffer(0)
    if p.is_empty: continue
    r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .5): REG.append((n, _edge(g), f, m))
for A, nm in ((HS, 'wood'), (EB, 'hill')):
    left = A.difference(used).buffer(-.02).buffer(.02); rim = ROADO.buffer(16) if nm == 'wood' else Polygon()
    for g in geoms(left.intersection(rim).buffer(0), .3): REG.append(('pubw', _edge(g), None, 'paver'))      # 길가 자투리는 보도처럼
    for g in geoms(left.difference(rim), .3): REG.append((nm, g, None, 'forest'))
# ══ 높이판 ══
# 응봉산 큰 모양: 잰 점들을 지나는 매끈한 면
HP = np.array([(770, 1165, PEAK), (705, 1176, 36.5), (850, 1200, 33), (900, 1210, 24), (770, 1215, 33), (770, 1280, 11), (760, 1340, -14), (880, 1245, 12), (930, 1235, 2), (980, 1180, 0), (1000, 1140, -6), (600, 1180, 14), (560, 1120, -4), (640, 1100, 16), (640, 1040, 2), (690, 980, -2), (740, 920, -8), (800, 900, -12), (760, 1010, 14), (760, 1090, 30), (830, 1110, 24), (880, 1090, 8), (860, 980, -11), (960, 1050, -9), (1010, 1070, -14), (1100, 1090, -19), (1160, 1085, -26), (1210, 1065, -35), (540, 1200, -8), (540, 1280, -4), (500, 1330, -10), (470, 1400, -14), (420, 1460, -18), (370, 1500, -24), (560, 1340, 4), (640, 1260, 26), (640, 1340, 12), (700, 1350, 2), (560, 1400, -12), (480, 1450, -26), (640, 1390, -12), (700, 1390, -22), (1060, 1150, -24), (850, 1300, -14), (920, 1260, -12)], float)
_hf = RBFInterpolator(HP[:, :2] / 100, HP[:, 2], kernel='thin_plate_spline', smoothing=.02)
ST_ = 2.0; b0 = ALLP.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST_) + 8, int((b0[3] - GZ) / ST_) + 8
gx_, gz_ = np.meshgrid(GX + ST_ * np.arange(NX), GZ + ST_ * np.arange(NZ)); PT = shapely.points(gx_, gz_); shapely.prepare(ALLP); inside = shapely.contains(ALLP, PT); inEB = shapely.contains(EB, PT)
EH = OUT(gx_.ravel(), gz_.ravel()).reshape(NZ, NX); NAT_ = natF(gx_.ravel(), gz_.ravel()).reshape(NZ, NX) + .45; BASE = NAT_.copy(); BASE[inEB] = _hf(np.c_[gx_[inEB], gz_[inEB]] / 100)
H = np.where(inside, BASE, EH); fix = ~inside; done = np.zeros_like(fix)
def setk(k, h):
    k = k & inside & ~done; H[k] = h[k] if isinstance(h, np.ndarray) else h; fix[k] = True; done[k] = True
def dist_to(g): return shapely.distance(g, PT)
SB = HS.exterior.union(EB.exterior); 
for g, h in PADS: setk(shapely.contains(g, PT), h)
for L, w, f in LINES: k = dist_to(L) < w; h = np.zeros(H.shape); h[k] = f(shapely.line_locate_point(L, PT[k])); setk(k, h)
for n, g, f, m in REG:
    if f is not None and n not in ('base',): k = shapely.contains(g, PT); h = np.zeros(H.shape); k.any() and h.__setitem__(k, f(gx_[k], gz_[k])); setk(k, h)
# 두 단의 평평한 바탕: 서쪽 데크와 동쪽 단. 사이 길은 비탈, 길 밖은 옹벽
DK_ = DRV.union(WLK); setk(shapely.contains(POD, PT) & ~shapely.contains(DK_.buffer(1), PT), DA); setk(shapely.contains(EST.buffer(-1), PT) & ~shapely.contains(DK_.buffer(1), PT) & (gx_ < 446), DC)
WALLS = unary_union([POD.exterior.difference(EST.buffer(1)), POD.exterior.intersection(EST.buffer(1)).difference(DK_.buffer(1.5))])      # 이 선을 사이에 두고는 높이를 섞지 않는다
def lap(H, fix, inside, wt, tgt, cutm):
    free = inside & ~fix; ids = -np.ones(H.shape, int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); r_, c, v = [], [], []; b = wt * tgt[fj, fi]; dg = np.full(n0, wt)
    for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        q = ids[fj + dj, fi + di]; F = q < 0; hh = H[fj + dj, fi + di]; same = cutm[fj, fi] == cutm[fj + dj, fi + di]; m = (q >= 0) & same; r_.append(np.nonzero(m)[0]); c.append(q[m]); v.append(-np.ones(m.sum())); dg = dg + m; g = F & same; b = b + np.where(g, hh, 0); dg = dg + g
    A = sp.csr_matrix((np.concatenate(v + [dg]), (np.concatenate(r_ + [np.arange(n0)]), np.concatenate(c + [np.arange(n0)]))), shape=(n0, n0)); H = H.copy(); H[fj, fi] = sla.spsolve(A, b); return H
zone = np.zeros(H.shape, int); zone[shapely.contains(POD, PT)] = 1; zone[shapely.contains(EST, PT)] = 2; zone[(zone > 0) & shapely.contains(DK_.buffer(1.5), PT)] = 3
# 길(3)은 양쪽 단과 이어지고, 단끼리·단과 바깥은 끊는다
zs = zone.copy(); zs[zone == 3] = 3
def solve():
    global H, fix
    k3 = (zone == 3) & inside & ~fix; z1 = np.where(shapely.contains(POD, PT), DA, DC).astype(float); DD1, DD2 = shapely.distance(POD, PT), shapely.distance(EST, PT); dP = shapely.distance(POD.exterior, PT); t = np.clip(.5 + np.where(DD1 < .01, -dP, dP) / 34, 0, 1); t = t * t * (3 - 2 * t); nearE = shapely.distance(EST, PT) < 20; ramp_ = np.where(nearE, DA + (DC - DA) * t, DA)
    nc = shapely.distance(NCT, PT); u = np.clip(nc / 26, 0, 1); ramp_ = np.where(nc < 26, GH + .8 + (ramp_ - GH - .8) * u, ramp_); H[k3] = ramp_[k3]; fix |= k3
    cm = np.where(zone == 0, 0, 1); R_ = np.where(fix, H - BASE, 0); tgt = np.zeros(H.shape); hs = inside & ~inEB
    Hh = lap(H, fix, inside & ~inEB, 1e-5, BASE, cm)                       # 단지 쪽: 바로 잇기
    Q = lap(H - BASE, fix | ~inEB & inside, inEB, 2e-3, tgt, np.zeros(H.shape, int)) if 0 else None
    H2 = np.where(inEB, H, Hh); f2 = fix | hs; Rr = np.where(f2, H2 - BASE, 0); Rr = lap(Rr, f2, inEB, 3e-3, tgt, np.zeros(H.shape, int)); H = np.where(inEB & ~fix, BASE + Rr, H2)
solve()
_i = edt(~inside, return_distances=False, return_indices=True); HX = np.where(inside, H, H[_i[0], _i[1]])
Hz = {}
for z in (0, 1): m = inside & ((zone > 0) == bool(z)); j = edt(~m, return_distances=False, return_indices=True); Hz[z] = H[j[0], j[1]]      # 단 안·밖을 따로 읽어 옹벽이 비탈로 번지지 않게 한다
_pe = POD.union(EST).buffer(-.06); shapely.prepare(_pe)
def base_h(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); c = [np.clip((z - GZ) / ST_, 0, NZ - 1), np.clip((x - GX) / ST_, 0, NX - 1)]; k = shapely.intersects_xy(_pe, x, z); return np.where(k, map_coordinates(Hz[1], c, order=1), map_coordinates(Hz[0], c, order=1))
# 단의 평평한 잔디: 서쪽 단·동쪽 단 경계는 옹벽(값이 바로 바뀐다)
_dk = DK_.buffer(1.4); shapely.prepare(_dk)
def deck_h(v): return lambda x, z: np.where(shapely.intersects_xy(_dk, x, z), base_h(x, z), v)
REG = [(n, g, (deck_h(DA) if n == 'deckA' else deck_h(DC) if n == 'deckC' and g.centroid.x < 460 else f), m) for n, g, f, m in REG]
FX = [r for r in REG if r[2] is not None]; [shapely.prepare(r[1]) for r in FX]
def gha(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = base_h(x, z); d = np.zeros(o.shape, bool)
    for _, g, f, _m in FX:
        k = ~d & shapely.intersects_xy(g, x, z)
        if k.any(): o[k] = np.ravel(f(x[k], z[k])); d |= k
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
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, a = plt.subplots(1, 2, figsize=(34, 20), width_ratios=(1, 1.25)); gg = gha(gx_.ravel(), gz_.ravel()).reshape(H.shape); gg = np.where(inside, gg, np.nan)
    for ax, lv, (x0, x1, z0, z1) in ((a[0], .0, (50, 525, 1115, 1655)), (a[1], 0, (420, 1240, 860, 1560))):
        ax.imshow(gg, extent=[GX, GX + NX * ST_, GZ + NZ * ST_, GZ], cmap='terrain', vmin=-46, vmax=-10 if x0 < 100 else 44); c = ax.contour(gx_, gz_, gg, levels=np.arange(-46, 44, 1 if x0 < 100 else 4), colors='k', linewidths=.4); ax.clabel(c, fontsize=7)
        for n, g, _, m in REG: ax.plot(*g.exterior.xy, lw=.8, color='r' if n in ('drive', 'trail', 'gate', 'sr', 'nr') else 'b')
        ax.set_xlim(x0, x1); ax.set_ylim(z1, z0); ax.set_aspect('equal')
    plt.tight_layout(); plt.savefig('/home/claude/w/grd.jpg', dpi=58); print(len(REG))
