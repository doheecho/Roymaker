# 바닥: 상가 지붕 마당·산책로·계단·주차장 길을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(나누고 잇는 부분은 텐즈힐 1단지 ground.py를 그대로 쓴다)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
exec(cut('ground.py', 'c_ = lambda', '# ── 높이 ──'))      # OUT, ho, L_, prof, add, stairs
avg = lambda P, dx=0, dy=0: round(float(np.mean([ho(*q) for q in (IV((p.x, p.y)) + (dx, dy) for p in (LineString(D_(*P)).interpolate(t, normalized=True) for t in np.linspace(.03, .97, 12)))])) + .1, 2)
N_, S_ = BLK['n'], BLK['s']
# ── 높이 ── 마당(101~103동)은 난계로 상가 지붕. 왕십리로길 쪽 상가는 토막마다 1층 바닥이 다르다. 남서 상가는 왕십리로(남) 쪽이 북쪽 연결도로보다 한 층 높다
YW = -30.9
FL = {'W1': avg(WF[:3], -6), 'W2': avg(WF[2:], -6), 'N': avg(NF, 0, -6), **{k: avg([(EX, a), (EX, b)], 12) for k, (a, b) in EB.items()}}
FN = {'127': avg(NF127[:2], 0, -4), '128': avg(NF128[2:7], 0, -6), '131': avg(NF131, 2, -6)}; FS = -33.2; FS131 = round(avg(SF131, 0, 8) + .25, 2)
BASE0 = {'101': YW, '102': YW, '103': YW, '104': -36.4, '105': -34.9, '106': -35.5, '107': -34.6, '108': -35.6, '109': -36.4, '110': -37.2, '127': -32.3, '128': -32.3, '131': round(FS131 - .1, 2)}
HCHR = -38.8; YT = -34.6; TP = BASE0['127'] + 8.4 * S; TP131 = BASE0['131'] + 8.6 * S      # 교회 앞마당, 북쪽 옥상 높이
WT = {'107': BASE0['107'] + 8.6 * S, '108': BASE0['108'] + 7.8 * S, '109': BASE0['109'] + 9.1 * S, '110': BASE0['110'] + 14.0 * S}      # 왕십리로길 쪽 날개에서 집이 시작되는 높이 = 상가 지붕
WK = {'D': '110', 'C': '109', 'B': '108', 'A': '107'}
def around(k, m, w='base'): return foot(k, w).buffer(m, join_style=2)
# ── 상가가 앉는 자리 ──
EG = {k: BX(EW, EX, a, b) for k, (a, b) in EB.items()}; EG['D'] = EG['D'].union(G_((1200, 743), *DP[1:], (1290, 800), (1200, 800)))
PODS = {'127': Polygon(D_(*NF127, *WF127[1:], *SF127[1:], (630, 2072), (630, 1836), (592, 1836))), '128': Polygon(D_(*NF128[::-1], *SF128[::-1])), '131': Polygon(D_(*NF131, *SF131))}; PODS['128'] = PODS['128'].union(BX(628, 640, 1850, 2096)).buffer(0)
for k, g in EG.items(): add('pod', g, FL[k] - .1, 'conc')
for k, g in PODS.items(): add('pod', g, FN[k] - .1, 'conc')
YARDG = Polygon(D_((294, 1449), (297, 1130), (287, 1080), (276, 1008), (271, 800), (270, 562), (296, 528), (430, 557), (576, 590), (583, 592), (584, 1050), (586, 1110), (604, 1180), (606, 1300), (640, 1420), (640, 1455)))
# ── 동 밑 ──
for k in BB:
    if k in TOWER: continue
    g = foot(k, 'base').buffer(-.35)
    if k in WING: g = g.difference(unary_union(list(EG.values())).buffer(.2))
    add('base', g, BASE0[k] - .3, 'conc')
# ── 주차장 입구: 마장로(106·110동 사이), 104동 서쪽(남쪽길) ──
RN = L_((1027, 600), (1026, 625), (1024, 700), (1023, 735)); fRN = prof(RN, [(0, ho(1027, 604)), (1, ho(1027, 604) - .2), (2, -45.2), (3, -46)])
RS = L_((905, 1800), (903, 1770), (900, 1660), (899, 1560)); fRS = prof(RS, [(0, ho(912, 1792)), (1, ho(912, 1792) - .1), (2, -42.6), (3, -44.6)])
for L, f, w in ((RN, fRN, 5.4), (RS, fRS, 4.9)): add('drive', L.buffer(w, cap_style=2, join_style=1).intersection(N_), f, 'ramp')
# ── 계단 ──
STN = [((1262, 1005), (1232, 1005), 8.5, ho(1262, 1005), -36.5), ((1262, 1279), (1236, 1279), 8, ho(1262, 1279), -35.7), ((913, 1905), (913, 1972), 11.5, ho(913, 1902), FS), ((1179, 1985), (1179, 2052), 5.6, ho(1179, 1983), FS131), ((985, 1792), (985, 1762), 7, ho(985, 1792), -37.2)]
for a, b, w, h0, h1 in STN[:2] + STN[2:]:
    if abs(h1 - h0) > .3: stairs(a, b, w, h0, h1, 'conc', .27)
# ── 남서 상가 앞: 왕십리로 보도에서 계단으로 오르는 1층 바닥(FS)과 128·131 사이 통로 ──
add('terr', BX(885, 940, 1970, 2098).intersection(S_), FS, 'paver'); add('terr', BX(1166, 1192, 2050, 2098).intersection(S_), FS131, 'paver')
sl = LineString(D_((304, 2021), *SF127, *SF128[:3], (888, 2101), (934, 2100)))
sw = LineString(D_((298, 1850), (298, 1996), (299, 2010), (304, 2021)))
WSR = KEEP[6][0]; OS_ = lambda x, z: OUT(x, z) + .08 * (shapely.distance(WSR, shapely.points(x, z)) < 28.5)      # 왕십리로 보도와 겹치는 자리는 살짝 위에
def terrace(L, h, w, n):
    side = Polygon(D_((280, 1990), (296, 2030), (420, 2030), (600, 2070), (640, 2080), (940, 2080), (940, 2140), (280, 2140)))
    for i in range(n + 1): add('front' if i == 0 else 'step', L.buffer(w + i * .5, cap_style=2, join_style=2).intersection(S_).intersection(side), (lambda v: lambda x, z: np.maximum(v, OS_(x, z)))(h - i * .3), 'gran2' if i else 'paver')
terrace(sl, FS, 2.0, 5)
s1 = LineString(D_(*SF131))
for i in range(2): add('front' if i == 0 else 'step', s1.buffer(2.2 + i * .6, cap_style=2).intersection(S_), (lambda v: lambda x, z: np.maximum(v, OUT(x, z)))(FS131 - i * .22), 'gran2' if i else 'paver')
add('front', S_.intersection(unary_union([BX(200, 316, 1700, 2200), Polygon(D_((280, 1980), (1400, 1980), (1400, 2200), (280, 2200))).difference(BX(1192, 1330, 1960, 2085)), LineString(D_(*NF131)).buffer(9), Polygon(D_((280, 1700), (700, 1700), (900, 1860), (900, 1912), (280, 1912)))])), lambda x, z: OS_(x, z), 'paver')
add('path', L_((1200, 2000), (1250, 2030), (1300, 2060), (1330, 2075)).buffer(2.6).intersection(S_), lambda x, z: OUT(x, z) + .02, 'brick'); add('bed', S_, lambda x, z: OUT(x, z) + .18, 'grass')
# ── 북쪽 블록 둘레 보도: 난계로·마장로·왕십리로길(보도 + 은하수가로공원 화단)·교회 앞 ──
wl = LineString(D_((294, 1452), *WF[::-1][:-1], WF[0], *NF[::-1][:-1], (576, 584)))
add('front', Polygon(D_((150, 300), (292, 521), (430, 551), (576, 584), (600, 590), (600, 300))).union(Polygon(D_((150, 300), (292, 521), *WF, (291, 1500), (100, 1500)))).buffer(1.8).intersection(N_).difference(YARDG), OUT, 'paver')
GB = [BX(1322, 1349, a, b) for a, b in ((800, 850), (865, 960), (1055, 1130), (1145, 1240), (1315, 1400), (1415, 1505), (1660, 1740), (1755, 1845))]      # 은하수가로공원 화단
for g in GB: add('bed', g, lambda x, z: OUT(x, z) + .3, 'grass')
add('front', unary_union([BX(1286, 1420, 640, 1900), G_((1196, 600), (1420, 600), (1420, 800), (1286, 800), (1242, 743), (1196, 743)), BX(1256, 1300, 968, 1042), BX(1256, 1300, 1255, 1303)]).intersection(N_), OUT, 'paver')
# ── 왕십리교회 둘레 ──
CHG = G_((330, 1494), (640, 1494), (650, 1478), (740, 1478), (800, 1520), (792, 1592), (740, 1625), (660, 1660), (560, 1692), (500, 1690), (420, 1650), (360, 1590), (334, 1540)); add('base', CHG.buffer(-1.4), HCHR - .1, 'conc')
def fch(x, z): o = OUT(x, z); d = shapely.distance(CHG, shapely.points(x, z)); return HCHR + (o - HCHR) * sm((d - 5) / 14)
CHY = Polygon(D_((283, 1457), (640, 1457), (806, 1470), (872, 1482), (880, 1560), (884, 1820), (200, 1820), (200, 1457))).intersection(N_)
for g in (G_((292, 1462), (328, 1462), (326, 1520), (300, 1560), (290, 1540)), G_((612, 1720), (640, 1695), (700, 1690), (726, 1722), (700, 1755), (640, 1752)), G_((818, 1500), (846, 1500), (850, 1590), (826, 1590)), BX(340, 640, 1462, 1482)): add('bed', g.intersection(CHY), lambda x, z: fch(x, z) + .3, 'grass')
add('front', CHY, fch, 'paver')
add('bed', RN.buffer(9.5, cap_style=2).intersection(N_), lambda x, z: np.minimum(OUT(x, z) + 1.2, -37.0), 'grass'); add('bed', RN.buffer(9.5).intersection(N_), -37.0, 'grass')
_rs = L_((912, 1810), (908, 1740), (906, 1640), (905, 1520)); add('bed', RS.buffer(9).difference(CHY).difference(foot('104', 'base').buffer(3)).intersection(N_), prof(_rs, [(0, ho(912, 1795)), (1, -37.4), (2, -36.6), (3, -36.2)]), 'grass')
# ── 산책로: (마디 x, y, 높이), 폭 ──
hP = lambda *q: (lambda L: (L, prof(L, [(i, p[2]) for i, p in enumerate(q) if p[2] is not None])))(L_(*[p[:2] for p in q]))
A5 = -34.9; PATHS = [
 (hP((610, 588, ho(610, 586)), (609, 700, -38.4), (608, 860, -36.0), (607, 1000, -33.4), (607, 1100, -31.9), (606, 1180, -31.2)), 7.6),
 (hP((609, 818, -36.6), (680, 814, -36.2), (725, 826, -35.9), (790, 806, -35.7), (850, 790, -35.6)), 5.4),
 (hP((725, 826, -35.9), (716, 900, -35.4), (712, 975, -34.8), (730, 992, A5), (880, 998, A5), (1024, 994, -35.6), (1130, 985, -36.1), (1190, 1000, -36.5), (1236, 1005, -36.5)), 6),
 (hP((1026, 768, -36.9), (1030, 840, -36.6), (1026, 910, -36.2), (1024, 994, -35.6)), 5.4),
 (hP((606, 1180, -31.2), (735, 1190, -32.4), (880, 1205, -33.9), (985, 1212, -35.0), (1012, 1250, -35.2), (1018, 1310, -35.4), (1032, 1350, -35.5)), 8),
 (hP((712, 975, -34.8), (716, 1060, -33.6), (724, 1130, -32.8), (735, 1190, -32.4)), 4.6),
 (hP((985, 1212, -35.0), (1022, 1160, -35.2), (1100, 1150, -35.7), (1180, 1160, -36.2)), 5.4),
 (hP((1012, 1250, -35.2), (1110, 1296, -35.7), (1190, 1284, -35.7), (1238, 1279, -35.7)), 5),
 (hP((1032, 1350, -35.5), (1034, 1440, -35.8), (1020, 1520, -36.0), (1100, 1588, -36.1), (1190, 1575, -36.2), (1262, 1585, -36.2), (1300, 1592, ho(1300, 1592))), 7),
 (hP((604, 1250, -31.2), (612, 1330, -31.4), (634, 1410, -32.0), (720, 1442, -33.0), (830, 1456, -34.2), (950, 1484, -35.4), (1020, 1520, -36.0)), 5.6),
 (hP((1020, 1520, -36.0), (1000, 1570, -36.3), (1010, 1690, -36.8), (985, 1764, -37.2)), 4.6),
 (hP((400, 1078, YW), (480, 1088, YW), (540, 1104, YW), (580, 1160, -31.0), (606, 1210, -31.2)), 6.4), (hP((606, 1210, -31.2), (596, 1300, -31.1), (560, 1356, YW), (450, 1392, YW), (340, 1350, YW)), 6),
 (hP((330, 822, YW), (430, 834, YW), (570, 826, YW), (572, 1000, YW), (548, 1104, YW)), 4.4), (hP((318, 600, YW), (322, 820, YW), (318, 1060, YW), (330, 1200, YW), (336, 1350, YW)), 4)]
PLAY = {'big': (Polygon(D_(*[(830 + 122 * cos(t), 1336 + 53 * sin(t)) for t in np.linspace(0, 2 * pi, 40)[:-1]])), 'rubber', -33.9), 'e1': (G_((1056, 868), (1100, 862), (1130, 900), (1120, 945), (1070, 950), (1050, 910)), 'rubberb', -36.8), 'e2': (BX(1040, 1150, 1206, 1272), 'rubber', -35.5)}
COURT = {'101': (BX(650, 700, 1066, 1152), -32.7)}
for k, (g, m, h) in PLAY.items(): add('play', g, h, m)
for k, (g, h) in COURT.items(): add('court', g, h, 'court')
for (L, f), w in PATHS: add('path', L.buffer(w / 2 * 1.3, cap_style=1, join_style=1).intersection(N_).difference(unary_union([CHY, YARDG]) if L.coords[0][0] > D(600, 0)[0] else CHY), f, 'paver')
add('walk', PLAY['big'][0].buffer(4), -33.8, 'brick')
# ── 101~103동 마당, 동 둘레 ──
add('walk', YARDG.intersection(unary_union([around(k, 3.2, 'p') for k in ('101', '102', '103')])), YW, 'paver'); add('lawn', YARDG, lambda x, z: YW + .1 + .0 * np.asarray(x), 'grass')
for k in ('104', '105', '106', '107', '108', '109', '110'): add('walk', around(k, 2.8).intersection(N_), BASE0[k], 'paver')
add('walk', BX(930, 1040, 1700, 1762), -37.2, 'paver')
# 마장로·남쪽길 쪽 비탈: 아래는 화강석 벽, 위는 심은 비탈
_nb = LineString(D_((620, 560), (1200, 700))).buffer(20).intersection(N_); add('bank', _nb.difference(unary_union([around(k, 1) for k in ('106', '110')])), lambda x, z: np.minimum(OUT(x, z) + 1.6, -36.6), 'grass')
_sb = Polygon(D_((925, 1770), (1290, 1853), (1420, 1853), (1420, 2000), (925, 2000))).intersection(N_); add('bank', _sb, lambda x, z: OUT(x, z) + .25, 'grass')
exec(cut('ground.py', 'used = None; REG = []', "if __name__ == '__main__':"))
if __name__ == '__main__': print('상가 바닥', FL, 'FN', FN, 'FS', FS, FS131, '동', BASE0, 'WT', WT, TP, TP131); print([(k, round(ho(*p), 1)) for k, p in dict(ne=(1300, 700), e1=(1300, 1005), e2=(1300, 1279), rt=(1340, 1600), se=(1300, 1880), s1=(340, 2080), s2=(700, 2110), s3=(1100, 2110), n1=(300, 500), n2=(1025, 612)).items()]); exec('if 1:\n' + cut('ground.py', '    import matplotlib').replace("print('상가 바닥', FL1, '뒷마당', YARD, '파리바게뜨 상가', MF, '117 상가', SW)", 'pass').replace('grd.jpg', 'grd3.jpg'))
