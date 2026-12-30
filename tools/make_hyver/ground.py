# 바닥: 단·경사로·계단·옹벽 화단을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(텐즈힐 ground.py와 같은 방식)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
ho = lambda px, py: float(OUT(*D(px, py))[0])
def prof(L, H):                                         # 길을 따라 높이: H = [(마디 번호, 높이)] — 마디 사이는 매끈하게
    c = list(L.coords); d = [L.project(Point(c[i])) for i, _ in H]; f = PchipInterpolator(d, [h for _, h in H]); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(x, z)), d[0], d[-1]))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1, m='conc', rise=.27, n='stair'):   # a(아래, px) → b(위): 디딤판을 한 칸씩 평평하게
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
# ── 높이(raw) ──
PZ = -12.9                                              # 가운데 마당(터널 지붕) = 104~111동 1층
SHF = -30.2; YA = -18.2; Y102 = -17.5; GD = -24.0; PD = -17.6      # 상가 1층, 상가 지붕 마당(101동), 102동, 구슬 조형물 마당, 주차장(P3) 지붕
TE = -6.6; Y114 = -12.3; Y115 = -13.5; Y103 = -20.6; SG = -12.7; Y201 = -24.3
BASE0 = {'101': YA, '102': Y102, '103': Y103, **{k: PZ for k in ('104', '105', '106', '107', '108', '109', '110', '111')}, '112': TE, '113': TE, '114': Y114, '115': Y115, '201': Y201}      # 동 GLB의 y = 0
SK = {k: (0 if k == '101' else 6.5 if k == '103' else 3.2) * S * SC[k] for k in BB}      # GLB가 가진 기단 깊이
TUN = BX(1013, 1427, 1040, 1240).intersection(MR.buf(.4))   # 터널 지붕(부지 밖: 큰길 위)
# ── 동 밑: 1층 바닥까지 올린 돌 기단(둘레가 낮으면 저절로 외벽이 된다) ──
for k in BB: add('bld', foot(k, 'base').buffer(-.35), BASE0[k] - .3, 'conc')
# ── 북쪽 옹벽: 골목 보도 뒤 화단(berm)과 벽선 ──
R36, R90, R88 = RD['다산로36가길'], RD['퇴계로90길'], RD['퇴계로88가길 끝']
OFF = [(R36.line.intersection(BX(560, 900, 500, 900)), 14.5), (R90.line.intersection(BX(880, 1400, 500, 800)), 13.0), (R90.line.intersection(BX(1380, 1700, 60, 700)), 18.0)]
STW = 5.0; DEAD = R88.line.buffer(4.25 + 2.6 + STW, cap_style=2).union(L_((1530, 78), (1800, 90)).buffer(4.25 + 2.6 + STW, cap_style=2))
NOOK = G_((848, 600), (975, 600), (965, 690), (940, 703), (868, 712), (850, 690))
BERM = unary_union([l.buffer(o) for l, o in OFF] + [NOOK]).intersection(BLK['n']); STR = DEAD.intersection(BLK['n']); LOW = BERM.union(STR)
# 88가길 끝 옹벽에 붙은 계단: 골목 → 난계로
_sy = 117; stairs((1592, 116.5), (1846, 121), 3.4, -25.9, -17.0); add('front', G_((1540, 90), (1594, 100), (1594, 140), (1540, 140)).intersection(STR), OUT, 'paver'); add('front', G_((1844, 60), (1900, 60), (1900, 135), (1844, 135)).intersection(BLK['n']), lambda x, z: np.maximum(OUT(x, z), -17.0), 'paver')
# 골목 엘리베이터와 계단(90길 삼거리 → 102·104동 뒷마당)
ELV = G_((905, 668), (927, 664), (931, 684), (909, 688)); EY = -15.6; add('bld', ELV, EY, 'paver'); stairs((862, 672), (862, 700), 4.6, ho(862, 668), ho(862, 668) + 4.2); add('land', G_((848, 700), (876, 700), (876, 714), (848, 714)), ho(862, 668) + 4.2, 'paver'); stairs((876, 707), (936, 699), 3.8, ho(862, 668) + 4.2, EY)
add('nook', NOOK.intersection(BLK['n']), OUT, 'paver'); add('berm', BERM.intersection(BX(1380, 1700, 60, 700)).difference(R90.buf(1.3)), lambda x, z: OUT(x, z) + 2.3, 'grass'); add('berm', LOW, lambda x, z: OUT(x, z) + .25, 'grass')
# ── 상가: 36가길 쪽 벽선(서쪽 끝 GS25 모퉁이 → 주차장 입구 → 102동 뒤) ──
SHL = L_((398, 985), (330, 962), (306, 940), (304, 916), (318, 896), (345, 878), (470, 822), (600, 768), (612, 763), (640, 752), (700, 727), (770, 700), (850, 697)); SHOPS = Polygon([*SHL.coords, *D_((850, 760), (640, 790), (398, 960))]).buffer(0)
FRT = G_((150, 700), (900, 560), (850, 697), *[tuple((np.array(p) - M[0]) / .2786) for p in list(SHL.coords)[::-1]], (398, 1100), (150, 1100)).intersection(BLK['n']); PARK0 = np.array(D(626, 757.5))
add('drive', L_((612, 716), (629, 756)).buffer(4.8, cap_style=2).intersection(FRT), OUT, 'asphalt'); add('front', FRT.intersection(BX(200, 602, 700, 1100)).difference(G_((345, 985), (420, 1100), (300, 1100), (300, 985))), lambda x, z: np.minimum(OUT(x, z), np.maximum(SHF, OUT(x, z) - 1.9)), 'tpave'); add('front', FRT, OUT, 'paver')
# ── 큰길가: 구슬 마당, 주차장 지붕과 앞면 ──
P3F = [(700, 1021), (790, 1021), (880, 1023), (935, 1034), (985, 1052), (1012, 1062)]; add('garden', G_((645, 893), (694, 893), (694, 1018), (632, 1018), (632, 940)), GD, 'grass'); add('pw', G_((612, 890), (646, 880), (646, 1018), (618, 1018)), prof(L_((630, 1018), (632, 940), (630, 885)), [(0, -24.2), (1, -23.4), (2, -20.2)]), 'paver')
DECK = G_((698, 896), (760, 884), (900, 868), (960, 872), (982, 950), (1000, 1000), (1012, 1062), (985, 1052), (935, 1034), (880, 1023), (790, 1021), (698, 1021))
PLAY = {'w': (Point(D(908, 952)).buffer(15.2), 'rubberb', PD + .06), 'mid': (G_((1226, 952), (1290, 1020), (1217, 1090), (1150, 1018)), 'rubber', PZ + .06), 'n': (Point(D(1790, 128)).buffer(7.5), 'rubberb', Y115 + .06), 's1': (G_((1092, 1296), (1180, 1296), (1180, 1342), (1100, 1342)), 'rubber', SG + .06), 'sw': (G_((470, 1112), (555, 1150), (545, 1192), (490, 1170)), 'rubberb', -25.4)}
TEN = {'s': (G_((1192, 1293), (1316, 1293), (1316, 1346), (1192, 1346)), SG + .05), 'n': (G_((1640, 352), (1712, 330), (1724, 384), (1652, 432)), -12.9)}
for g, m, h in PLAY.values(): add('play', g, h, m)
for g, h in TEN.values(): add('court', g, h, 'court')
add('walk', LineString(DECK.exterior.coords).buffer(3.2).intersection(DECK), PD, 'paver'); add('lawn', DECK, PD + .02, 'grass')
# ── 가운데 마당: 둥근 산책로와 잔디 섬 ──
PLZ = G_((1088, 925), (1140, 898), (1185, 912), (1392, 914), (1412, 950), (1416, 1090), (1442, 1108), (1500, 1165), (1440, 1190), (1340, 1168), (1140, 1168), (1040, 1172), (985, 1150), (1040, 1108), (1086, 1085)); ISL = [G_((1118, 978), (1160, 942), (1204, 940), (1210, 956), (1150, 1006), (1118, 1000)), G_((1248, 962), (1262, 944), (1340, 944), (1380, 966), (1384, 1000), (1312, 1036)), G_((1116, 1012), (1140, 1024), (1200, 1090), (1150, 1100), (1118, 1080)), G_((1236, 1090), (1304, 1048), (1380, 1078), (1376, 1100), (1240, 1100))]
for g in ISL: add('lawn', g.buffer(-1).buffer(1), PZ + .25, 'grass')
add('walk', PLZ, PZ, 'paver')
# ── 동쪽 마당(112·113동 밑: 커뮤니티센터·어린이집 지붕)과 큰길가 앞마당 ──
CWL = [(1745, 660), (1746, 760), (1744, 826), (1714, 862), (1702, 900), (1700, 1000), (1706, 1056), (1738, 1090)]; TERR = Polygon([*D_(*CWL), *D_((1880, 1120), (2100, 900), (2100, 640), (1745, 640))]).intersection(BLK['s']); add('terr', TERR.intersection(BLK['s'].buffer(-2.4).union(BX(1740, 1960, 640, 700))), TE, 'grass')
fM = lambda x, z: OUT(x, z); add('cfront', G_((1650, 640), (1746, 640), (1746, 826), (1714, 862), (1702, 900), (1700, 1000), (1706, 1056), (1660, 1080), (1640, 1010)).intersection(BLK['s']), lambda x, z: np.maximum(OUT(x, z), -14.6), 'paver')
# ── 114·115동 마당 ──
add('walk', L_((1732, 588), (1700, 560), (1682, 500), (1684, 440), (1716, 398), (1766, 384), (1850, 386)).buffer(5.2, cap_style=2, join_style=1).intersection(BLK['n']), prof(L_((1732, 588), (1700, 560), (1682, 500), (1684, 440), (1716, 398), (1766, 384), (1850, 386)), [(0, ho(1732, 590)), (2, -12.6), (6, -13.0)]), 'paver')
add('walk', G_((1700, 104), (1840, 108), (1850, 170), (1800, 215), (1740, 200), (1716, 160)).intersection(BLK['n']), Y115, 'paver')
# ── 옹벽 위 마당: 벽선을 따라 높이가 이어지는 띠 ──
WTOP = L_((640, 752), (770, 712), (850, 712), (950, 712), (1060, 742), (1160, 756), (1270, 726), (1400, 676), (1500, 648), (1600, 640), (1652, 580), (1664, 500), (1640, 420), (1612, 330), (1598, 220), (1598, 142), (1700, 136), (1850, 136)); fW = prof(WTOP, [(0, Y102), (1, -17.0), (3, EY), (4, -14.4), (5, -13.8), (8, -13.2), (10, -12.8), (12, -13.0), (15, Y115), (17, Y115 - .4)])
add('yard', SHOPS.intersection(BLK['n']).difference(FRT), lambda x, z: np.maximum(YA, np.minimum(fW(x, z), Y102)) if False else np.full(np.shape(x), YA) + np.clip((np.asarray(x) - D(600, 0)[0]) / (D(760, 0)[0] - D(600, 0)[0]), 0, 1) * (Y102 - YA), 'grass')
add('yard', LOW.buffer(5.5).intersection(BLK['n']).intersection(BX(760, 1960, 0, 1000)).difference(LOW), fW, 'grass')
NW_ = L_((632, 884), (632, 812), (700, 772), (850, 744), (950, 738), (1010, 764), (1170, 790), (1380, 772), (1470, 712), (1560, 668), (1650, 640), (1716, 606)); add('path', NW_.buffer(3.6, join_style=1).intersection(BLK['n']), prof(NW_, [(0, -20.4), (1, Y102 - .2), (3, -16.6), (5, -14.4), (6, -13.6), (8, -13.0), (10, -12.9), (11, ho(1716, 612))]), 'paver')
# ── 201동: 서쪽 주차장, 북쪽 앞마당, 남쪽 태양광 지붕 마당 ──
PK2 = G_((170, 1186), (212, 1150), (252, 1205), (344, 1318), (392, 1390), (346, 1412), (286, 1343), (214, 1240)).intersection(BLK['s']); _pk = L_((212, 1194), (315, 1330), (370, 1402)); fPK = prof(_pk, [(0, ho(212, 1194)), (1, Y201 - .5), (2, Y201 - .2)]); add('lot', PK2, fPK, 'asphalt')
UR, LR, KR = RD['현대아파트 앞길'], RD['꿈누리공원 아랫길'], RD['다산로36길 동']; uh = lambda x, z: UR.h(x, z) + .45; PXY = lambda p: ((p[0] - D(0, 0)[0]) / .2786, (p[1] - D(0, 0)[1]) / .2786)
SOL = [(368, 1420), (400, 1390), (428, 1421), (457, 1432), (490, 1424), (521, 1402), (532, 1424), (500, 1456), (457, 1472), (408, 1460)]; RMP = L_((380, 1402), (424, 1442), (457, 1452), (490, 1443), (526, 1413)); add('ramp', G_(*SOL).difference(G_((350, 1400), (400, 1375), (406, 1394), (372, 1426))), prof(RMP, [(0, Y201 - .2), (1, Y201 - 1.6), (2, Y201 - 3.2), (3, Y201 - 4.8), (4, Y201 - 5.8)]), 'asphalt')      # 지하주차장 내려가는 길
add('lot', G_(*SOL).union(G_((336, 1400), (392, 1364), (412, 1392), (374, 1432))), Y201 - .2, 'asphalt'); add('walk', G_(*SOL).buffer(1.3), Y201, 'conc')
# 36길 끝 → 현대아파트 앞길 계단, 앞길 북쪽 주차 칸, 아랫길 옆 옹벽 위
_pt = lambda L, *p: np.array(L.interpolate(L.project(Point(D(*p)))).coords[0]); _a, _q = _pt(LR.line, 442, 1587), _pt(UR.line, 531, 1596); _w = (_q - _a) / np.hypot(*(_q - _a)); STA, STB = _a + _w * (LR.w / 2 + LR.sw + .8), _q - _w * (UR.w / 2 + UR.sw); STAIR = LineString([STA, STB]).buffer(5.6, cap_style=2)
stairs(PXY(STA), PXY(STB), 11.3, float(LR.h(*STA)) + .45, float(uh(*STB)), 'conc'); add('front', LineString([_a, _q]).buffer(5.65, cap_style=2).difference(STAIR.buffer(.03)).intersection(BLK['s']), OUT, 'paver')
UL = UR.line.buffer(UR.w / 2 + UR.sw + 7.4).intersection(BLK['s']).intersection(BX(480, 1390, 1380, 1620)).difference(STAIR.buffer(8)); add('yard', UL, uh, 'asphalt')
UPW = BLK['s'].intersection(BX(-100, 620, 1600, 1840)).difference(LineString([_a, _q]).buffer(5.66, cap_style=2)); add('yard', UPW, uh, 'conc')
ACA = G_((663, 1337), (743, 1337), (743, 1417), (663, 1417)); YAC = float(uh(*D(703, 1440))); add('bld', ACA.buffer(-.3), YAC - .2, 'conc'); add('walk', ACA.buffer(3).union(BX(748, 770, 1337, 1440)), YAC, 'paver')
# 꿈누리어린이공원: 길보다 낮은 잔디 마당, 한 단 높은 놀이터, 길에서 내려가는 계단
YPK = -26.4; YPL = -25.0; _r = KR.line.interpolate(KR.line.project(Point(D(290, 1420)))); _r = np.array((_r.x, _r.y)); _n = np.array(D(200, 1500)) - np.array(D(290, 1420)); _n = _n / np.hypot(*_n); _b = _r + _n * 7.4; stairs(PXY(_b + _n * 6), PXY(_b), 5, YPK, float(OUT(*_b)[0]), 'conc'); add('front', LineString([_r, _b]).buffer(2.6, cap_style=2).intersection(BLK['p']), OUT, 'paver')
PPL = G_((330, 1545), (395, 1600), (404, 1640), (372, 1672), (300, 1690), (262, 1640), (280, 1580)).intersection(BLK['p'].buffer(-2)); add('play', PPL, YPL, 'rubber'); stairs(PXY(np.array(D(262, 1590))), PXY(np.array(D(276, 1598))), 6, YPK, YPL, 'conc')
STU = _w; PKS = LineString([_r, _b])
add('path', L_((235, 1470), (225, 1540), (190, 1590), (188, 1650)).buffer(2.4, join_style=1).union(L_((225, 1540), (120, 1520), (20, 1462)).buffer(2.4, join_style=1)).intersection(BLK['p']), YPK, 'paver'); add('lawn', BLK['p'].buffer(-3.4), YPK, 'grass')
_yd = L_((306, 1124), (362, 1172), (420, 1215)); add('path', G_((264, 1126), (306, 1086), (384, 1138), (402, 1180), (457, 1200), (536, 1209), (534, 1232), (493, 1236), (440, 1290), (360, 1200)).intersection(BLK['s']).difference(PLAY['sw'][0]), prof(_yd, [(0, ho(306, 1124)), (1, -24.9), (2, Y201)]), 'paver')
add('walk', foot('201', 'base').buffer(5.2, join_style=2).intersection(BLK['s'].buffer(-1)), Y201, 'paver')
# ── 남쪽 숲길 ──
SP = L_((450, 1066), (560, 1120), (606, 1180), (700, 1216), (840, 1232), (930, 1266), (1010, 1336), (1090, 1364), (1250, 1384), (1470, 1362), (1560, 1310), (1660, 1286)); add('path', SP.buffer(3.4, join_style=1).intersection(BLK['s']), prof(SP, [(0, ho(450, 1064)), (1, -25.4), (2, -22.4), (3, Y103), (4, -19.0), (6, SG), (9, SG), (11, -11.4)]), 'paver')
for q, h in (((1130, 1290, 1140, 1172), PZ),): pass
add('path', L_((1140, 1168), (1138, 1296)).buffer(2.6).intersection(BLK['s']), PZ, 'paver'); add('path', L_((1500, 1160), (1610, 1150), (1690, 1120), (1690, 1050)).buffer(3.2, join_style=1).intersection(BLK['s']), prof(L_((1500, 1160), (1610, 1150), (1690, 1120), (1690, 1050)), [(0, PZ), (1, -12.9), (2, -13.6), (3, -14.4)]), 'paver')
for k in BB:                                            # 동 둘레 보도
    if k in ('112', '113'): continue
    b = {'101': 'n', '103': 's', '106': 's', '108': 's', '111': 's', '201': 's'}.get(k, 'n'); g = foot(k, 'base').buffer(3.6, join_style=2).intersection(BLK[b].buffer(-1.0 if k != '101' else -.5)); g = g.difference(BX(400, 1010, 1000, 1080)) if k in ('101', '102') else g.intersection(BX(600, 940, 1104, 1300)) if k == '103' else g; add('walk', g, BASE0[k], 'paver')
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
            if abs(H[a, e] - NP[j, i]) < 4: b[k] += H[a, e]; n += 1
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
