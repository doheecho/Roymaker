# 바닥: 단·경사로·계단·주차장 길을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다. 나누고 잇는 부분은 1단지 ground.py를 그대로 쓴다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
exec(cut('ground.py', 'c_ = lambda', '# ── 높이 ──'))      # OUT, ho, L_, prof, add, stairs
# ── 높이 ── 상가 1층 바닥은 토막마다 난계로 보도에 맞추고, 상가 지붕(201~205동 마당)은 그 위 8.4m(남쪽 토막 8.0m)
FL = {k: round(float(np.mean([ho(WX(y) - 3, y) for y in np.linspace(a, b, 7)])) + .1, 2) for k, (a, b) in SEG.items()}
YN = round(FL['B'] + 8.5 * S, 2); YS = round(FL['E'] + 8.0 * S, 2); FL['R'] = FL['A']
RG = lambda y: float(OUT(GR.line.interpolate(GR.line.project(Point(D(690, y)))).x, GR.line.interpolate(GR.line.project(Point(D(690, y)))).y)[0])      # 정문길 옆 보도 높이
BASE0 = {**{k: FL[g] for k, g in (('201', 'A'), ('202', 'B'), ('203', 'C'), ('204', 'E'), ('205', 'E'))}, '206': round(RG(1100) + .15, 2), '207': -32.6, '208': -31.5, '209': -32.98, '210': -31.6, '211': round(ho(760, 402) - .1, 2), '212': round(ho(890, 560) + .1, 2), '213': round(ho(850, 700) + .1, 2), '214': round(ho(822, 950) + .1, 2)}
DK = -32.6; BRT = -34.0                                 # 가운데 단지 바닥(단지 길보다 5.6m쯤 위: 거리뷰의 P4 옆 옹벽·다리 옆 계단벽), 녹지 다리
def around(k, m, w='base'): return foot(k, w).buffer(m, join_style=2)
GE = GR.w / 2 + GR.sw
STRIP = GR.line.buffer(GE + 14)                           # 정문길 옆 길 높이의 화단
LOW = {k: unary_union([foot(k, 'base')]).buffer(-.35) for k in PL}
# 211동 1층 굴(후문 안쪽 찻길이 지나간다)
DRV = L_((806, 420), (780, 412), (762, 407), (740, 398), (715, 385), (690, 374), (660, 367), (632, 368), (605, 380), (580, 392), (556, 400)); fDR = prof(DRV, [(0, ho(800, 424)), (3, BASE0['211']), (6, -42.4), (10, -42.2)])
PK = L_((556, 294), (541, 318), (525, 338), (505, 350), (484, 357)); fPK = prof(PK, [(0, ho(554, 296)), (2, -43.4), (4, -43.4)])      # 상가 주차장 길
P13 = L_((674, 978), (656, 980), (640, 984)); fP = prof(P13, [(0, RG(978)), (2, RG(978))])
P4 = L_((774, 522), (762, 517), (752, 513)); fP4 = prof(P4, [(0, RG(520)), (2, RG(520))])
for n, L, f, w in (('drive', DRV, fDR, 5.4), ('drive', PK, fPK, 5.6), ('drive', P13, fP, 5.6), ('drive', P4, fP4, 6.2)): add(n, L.buffer(w, cap_style=2, join_style=1).intersection(BLK['w']), f, 'asphalt')
for k in ('201', '202', '203', '204', '205'): add('base', LOW[k], YN if k < '204' else YS, 'conc')
for k in ('206', '207', '208', '209', '210', '211', '212', '213', '214'): add('base', LOW[k], BASE0[k] - .3, 'conc')
# ── 상가 앞 보도, 모서리 광장, GS 앞 광장, 텐즈힐몰 입구 위 테라스 ──
WL = [(WX(y), y) for y in np.linspace(262, 1022, 12)]; MALLG = Polygon(D_(*CORN[:-1], *WL, (440, 1022), (440, 700), (440, 380), (428, 363), NE_))
RYs = {k: v for k, v in SEG.items()}
def ffront(x, z):                                        # 상가 벽 앞은 토막 바닥 높이, 길 쪽은 보도 높이
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = OUT(x, z); py = (z + 2977.224) / .5569; f = np.select([py < 411, py < 575, py < 705, py < 775], [FL['A'], FL['B'], FL['C'], FL['D']], FL['E']); d = shapely.distance(LineString(D_(*CORN[::-1][1:][::-1], *WL)), shapely.points(x, z)); return f + (o - f) * sm(d / 5.2)
add('front', BLK['w'].intersection(Polygon(D_((250, 180), (330, 180), NW, *CORN[1:], *WL, (WX(1022), 1030), (200, 1030)))), ffront, 'paver')
add('front', Polygon(D_((330, 239), (314, 240), (304, 246), (298, 255), (WX(262), 262), (WX(262) + 12, 262), (326, 251))), FL['R'], 'paver')      # 둥근 기둥 자리 바닥
PLZ = Polygon(D_((WX(705), 705), (346, 705), (346, 775), (WX(775), 775))); add('plaza', PLZ, FL['D'], 'paver')
stairs((346, 734), (392, 734), 9.5, FL['D'], YS, 'conc', .27)
for i in range(4): h = FL['D'] + (YS - FL['D']) * (i + .75) / 4.4; [add('bed', BX(346 + i * 12, 358 + i * 12, a, b), h, 'grass') for a, b in ((705, 726), (742, 775))]
SHOPIN = {k: Polygon(D_((WX(a), a), (WX(a) + d, a), (WX(b) + d, b), (WX(b), b))) for k, (a, b) in SEG.items() if k in 'A B C E E1 E2'.split() for d in ((10 if k[-1] in '12' else 7.4),)}      # 1층 가게가 들어가는 자리(걷는 높이는 apply_map에서 지붕으로)
for k, v in SHOPIN.items(): add('pod', v, FL[k], 'conc')
for k, h in (('E1', 5.0), ('E2', 5.0)): a, b = SEG[k]; add('terr', Polygon(D_((WX(a), a), (WX(a) + 17, a), (WX(b) + 17, b), (WX(b), b))), FL[k] + h * S, 'paver')
# ── 녹지 다리(정문길 위)와 동쪽 내리막, 계단 ──
BRG2 = [(655, 763), (737, 763), (737, 791), (655, 791)]; BRGG = Polygon(D_(*BRG2)); add('deckend', BRGG.intersection(SITE), BRT, 'grass')
ER = L_((735, 777), (752, 782), (770, 790), (790, 795), (812, 797), (834, 793)); add('path', ER.buffer(3.4, cap_style=2), prof(ER, [(0, BRT), (1, BRT - 1.4), (4, ho(818, 797)), (5, ho(836, 793))]), 'paver')
stairs((692, 712), (676, 750), 5.6, RG(716), BRT, 'conc', .27)
stairs((775, 507), (749, 498), 5.2, RG(494), DK - .4, 'conc', .27)
RB = L_((668, 812), (640, 814), (600, 816), (560, 818), (528, 822), (503, 828)); fRB = prof(RB, [(0, RG(810)), (1, RG(810) + 1.1), (3, -34.7), (4, -32.37), (5, -32.02)]); add('path', RB.buffer(5.2, cap_style=2, join_style=1), fRB, 'brick')
# ── 길가 화단(정문길 높이): 209·207·206동 동쪽, 211동 남쪽 끝, 24길 쪽 언덕 ──
EDGE = unary_union([STRIP.intersection(BX(600, 860, 440, 700)), STRIP.intersection(BX(640, 700, 800, 1260)), G_((628, 330), (800, 392), (806, 470), (780, 474), (770, 440), (740, 400), (700, 384), (640, 374), (612, 380))])
# 211동 북쪽은 24길 높이까지 동 아랫벽이 드러난다(카카오 로드뷰 1212778497·1212778505). 다리 옆 계단 뒤는 곧은 옹벽
_f211 = foot('211'); _hl = _f211.convex_hull.buffer(5).difference(_f211.buffer(.05)); _ax = LineString(D_((600, 408), (640, 436), (770, 486), (800, 505)))
N211 = unary_union([g for g in geoms(_hl.difference(_ax.buffer(.4))) if D(0, 0)[1] < g.representative_point().y < _ax.interpolate(_ax.project(g.representative_point())).y]).intersection(BLK['w']); add('bed', N211, lambda x, z: np.minimum(OUT(x, z) + 1.2, -42.2), 'grass')
add('lawn', G_((652, 668), (690, 668), (692, 704), (685, 712), (669, 752), (640, 752)), -32.0, 'grass')
_drb = unary_union([DRV.buffer(9), P4.buffer(8), P13.buffer(7)])
add('bed', EDGE.intersection(BLK['w']).difference(unary_union([around(k, 0) for k in ('206', '207', '209', '211')])), lambda x, z: OUT(x, z) + .25, 'grass')
add('bed', around('211', 2.2).intersection(BX(620, 800, 380, 428)), lambda x, z: np.full(np.shape(x), BASE0['211'] + .1), 'grass')
# ── 산책로: (마디 x, y, 높이), 폭 ──
hP = lambda *q: (lambda L: (L, prof(L, [(i, p[2]) for i, p in enumerate(q) if p[2] is not None])))(L_(*[p[:2] for p in q]))
YW = -29.6; PATHS = [
 (hP((592, 312, ho(592, 310)), (590, 340, -43.0), (578, 356, -41.6), (548, 362, -38.56), (514, 373, -33.94), (478, 392, -31.86), (452, 414, -30.84), (444, 471, -30.0), (452, 505, YW), (470, 554, YW), (476, 584, YW - .1)), 8.5),
 (hP((476, 584, YW - .1), (462, 622, YW), (455, 671, YW), (454, 738, YW), (453, 798, -30.12), (452, 826, -30.24)), 7),
 (hP((476, 584, YW - .1), (514, 601, -30.36), (564, 614, -31.08), (614, 604, -31.7), (648, 578, -32.1), (671, 531, -32.43), (664, 491, -32.79), (640, 484, -32.57)), 7.5),
 (hP((664, 491, -32.79), (698, 487, -33.36), (722, 490, DK - .4), (748, 498, DK - .4)), 6), (hP((640, 484, -32.57), (618, 478, -32.17), (560, 512, -31.7), (505, 502, -30.84), (452, 505, YW)), 3.6),
 (hP((452, 826, -30.24), (478, 828, -31.4), (503, 828, -32.02), (504, 880, -32.17), (507, 930, -32.37), (506, 972, -32.43), (497, 1012, -32.5), (492, 1060, -32.57), (492, 1112, -32.6), (502, 1128, -32.6), (540, 1134, -32.6)), 6),
 (hP((506, 836, -32.06), (560, 838, -32.3), (610, 838, -32.5), (642, 842, -32.6)), 3.4), (hP((655, 777, BRT), (610, 786, -31.94), (556, 790, -31.7), (503, 800, -31.4), (454, 790, -30.12)), 4.4),
 (hP((604, 780, -31.9), (580, 742, -31.7), (572, 735, -31.65)), 4), (hP((454, 720, YW), (470, 730, -30.24), (486, 738, -30.96)), 4), (hP((450, 404, -31.14), (420, 398, YN), (388, 398, YN)), 8), (hP((392, 734, YS), (420, 734, YS + .1), (454, 732, YW)), 6.5),
 (hP((507, 976, -32.43), (560, 976, -32.57), (622, 975, -32.6), (630, 930, -32.6)), 4), (hP((497, 1012, -32.5), (520, 1072, -32.6), (590, 1066, -32.6), (622, 1100, -32.6), (618, 1132, -32.6)), 4),
 (hP((288, 1036, ho(286, 1036)), (320, 1036, ho(306, 1036) + .2), (360, 1036, -39.4), (396, 1037, -36.97), (424, 1040, -34.7), (448, 1026, -32.57), (463, 1010, -32.4), (504, 990, -32.47)), 5),
 (hP((486, 1206, ho(486, 1210)), (480, 1186, ho(482, 1200) + .5), (470, 1150, -38), (466, 1110, -35.6), (467, 1060, -33.55), (463, 1010, -32.4)), 4),
 (hP((655, 1206, ho(660, 1208)), (640, 1204, ho(640, 1206) + .4), (616, 1192, -38), (592, 1184, -35.94), (560, 1185, -35.3)), 4)]
# 동쪽 덩이(212~214동·주민센터): 거의 평지라 둘레 길 높이를 그대로 쓴다
PE = [L_((740, 680), (775, 690), (800, 660), (800, 600), (786, 566), (770, 556)), L_((735, 690), (760, 700), (800, 680), (850, 668)), L_((694, 896), (770, 900), (776, 940), (770, 990), (694, 992)), L_((800, 500), (850, 498), (900, 505), (930, 498)), L_((700, 1180), (722, 1150), (722, 1115))]
LOT = {'church': BX(828, 900, 484, 500), '214': BX(700, 762, 1052, 1080), 'gu': BX(708, 728, 1168, 1226)}
LGD = G_((476, 303), (548, 330), (536, 356), (512, 372), (490, 382), (452, 362), (436, 362))
PLAY = {'c': (G_((470, 720), (500, 714), (528, 722), (560, 744), (570, 764), (520, 768), (488, 750)), 'rubber', -31.5), '207': (BX(530, 590, 914, 962), 'rubberb', -32.57), '211': (G_((698, 494), (742, 492), (746, 506), (730, 516), (700, 512)), 'rubberb', -33.17), 'rock': (Point(D(653, 700)).buffer(11), 'clay', -31.86)}
PLAYE = {'212': (G_((780, 578), (802, 576), (812, 600), (796, 662), (776, 660)), 'rubberb'), '214': (BX(710, 764, 916, 976), 'rubberb'), '213': (G_((740, 742), (764, 746), (756, 760), (736, 756)), 'clay'), 'gu': (BX(706, 722, 1112, 1160), 'rubber')}
COURT = {'206': (BX(507, 561, 1070, 1124), -32.58), '203': (BX(416, 450, 556, 579), YN)}
for k, (g, m, h) in PLAY.items(): add('play', g, h, m)
add('bed', LGD.intersection(BLK['w']).difference(PK.buffer(5.7)), lambda x, z: np.minimum(OUT(x, z), -43.0) + .3, 'grass')
for k, (g, h) in COURT.items(): add('court', g, h, 'court')
for k, (g, m) in PLAYE.items(): add('play', g, lambda x, z: OUT(x, z) + .06, m)
for (L, f), w in PATHS: add('path', L.buffer(w / 2 * 1.3, cap_style=1, join_style=1).intersection(SITE), f, 'paver')
# ── 건물 자리: 커뮤니티 시설(긴 갈색 지붕), 이암요양원, 주민센터, 왕십리중앙교회 ──
COM = [(460, 848), (498, 848), (500, 963), (464, 963)]; COMG = Polygon(D_(*COM)); HC = -32.9
NUR = [(322, 1090), (458, 1086), (459, 1136), (340, 1140), (340, 1118), (322, 1118)]; NURG = Polygon(D_(*NUR)); HN = round(ho(330, 1160) + .15, 2)
GUM = [(736, 1113), (811, 1111), (811, 1217), (793, 1217), (793, 1199), (736, 1199)]; GUG = Polygon(D_(*GUM)); HG = round(ho(770, 1228) + .15, 2)
CHU = [(862, 429), (932, 455), (921, 492), (851, 466)]; CHG = Polygon(D_(*CHU)); HCH = round(ho(890, 446) + .12, 2)
for g, h in ((COMG, HC), (NURG, HN), (GUG, HG), (CHG, HCH)): add('base', g.buffer(-.3), h - .1, 'conc')
add('walk', NURG.buffer(4, join_style=2).union(BX(322, 470, 1130, 1175)), lambda x, z: np.minimum(OUT(x, z), HN + .4), 'paver'); add('walk', COMG.buffer(4, join_style=2), HC, 'paver')
# ── 201~205동 마당(상가 지붕), 동 둘레 ──
YARDN = Polygon(D_(*CORN[:-1], *[p for p in WL if p[1] < 700], (WX(705), 705), (438, 705), (438, 400), (428, 363), NE_)); YARDS = Polygon(D_((WX(775), 775), *[p for p in WL if p[1] > 780], (440, 1022), (438, 775)))
RED = unary_union([around(k, 3.2, 'p') for k in ('201', '202', '203', '204', '205')])
for g, h in ((YARDN, YN), (YARDS, YS)): add('walk', g.intersection(RED), h, 'paver'); add('lawn', g.buffer(-.2), h + .1, 'grass')
for k in ('207', '208', '209', '210'): add('walk', around(k, 3.4), BASE0[k], 'paver')
for k, h in (('206', -32.6), ('211', DK - .6)): add('walk', around(k, 3.2), h, 'paver')
add('lawn', G_((520, 1000), (625, 1004), (628, 1150), (500, 1150), (496, 1060)), -32.6, 'grass'); add('lawn', BX(520, 628, 905, 966), -32.58, 'grass')
add('mid', Point(D(568, 550)).buffer(34), lambda x, z: np.full(np.shape(x), -32.6), 'grass')
# ── 동쪽 덩이: 보도 높이 그대로 ──
E_ = BLK['e']; OE = lambda x, z: OUT(x, z) + .03
for k, g in LOT.items(): add('lot', g.intersection(E_), OE, 'asphalt')
for L in PE: add('walk', L.buffer(3.2, join_style=1).intersection(E_), OE, 'brick')
EAST = lambda m: G_((860, 640), (846, 690), (826, 800), (826, 1210), (840, 1210), (870, 800), (930, 480), (900, 480)).buffer(m)
add('front', unary_union([around(k, 9) for k in ('212', '213', '214')]).intersection(EAST(4)).intersection(E_), OE, 'paver'); add('walk', unary_union([around(k, 3) for k in ('212', '213', '214')] + [GUG.buffer(5, join_style=2), CHG.buffer(4.5, join_style=2), BX(726, 830, 1196, 1240)]).intersection(E_), OE, 'paver')
BERM = G_((728, 758), (768, 764), (800, 780), (800, 804), (760, 806), (728, 796)); fB = prof(ER, [(0, BRT), (1, BRT - 1.4), (4, ho(818, 797)), (5, ho(836, 793))]); add('berm', BERM.intersection(E_), lambda x, z: OUT(x, z) + (fB(x, z) + .1 - OUT(x, z)) * sm((13 - shapely.distance(ER, shapely.points(x, z))) / 9), 'grass')
add('lawn', E_.buffer(-.1), lambda x, z: OUT(x, z) + .16, 'grass')
exec(cut('ground.py', 'used = None; REG = []', "if __name__ == '__main__':"))
if __name__ == '__main__': print('상가 바닥', FL, '마당', YN, YS, '동', BASE0, '요양원', HN, '주민센터', HG, '교회', HCH); exec('if 1:\n' + cut('ground.py', '    import matplotlib').replace("print('상가 바닥', FL1, '뒷마당', YARD, '파리바게뜨 상가', MF, '117 상가', SW)", 'pass').replace('grd.jpg', 'grd2.jpg'))
