# 바닥: 단·길·계단을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y))
eo = lambda x, y: hp(OUT, x, y)                         # 그 자리의 길(보도) 높이
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
STAIR = []
def stairs(a, b, w, h0, h1_, m='gran', rise=.28):       # a(아래, px) → b(위)
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1_ - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2; STAIR.append((a, b, w, h0, h1_))
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add('stair', Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1_ - h0) * (i + 1) / k, m)
def along_(L, H): d = [L.project(Point(p)) for p in L.coords]; f = PchipInterpolator(d, H); return lambda x, z: f(shapely.line_locate_point(L, shapely.points(x, z)))
def ramp(pts, w, H, m, n='path', cap=2): L = L_(*pts); add(n, L.buffer(w / 2, cap_style=cap, join_style=1), along_(L, H), m)
def toroad(line, h, d=5): return lambda x, z: OUT(x, z) + (h - OUT(x, z)) * sm(shapely.distance(line, shapely.points(x, z)) / d)
disc = lambda x, y, r: Point(D(x, y)).buffer(r * KP, quad_segs=12)
PF = -33.0                                              # 상가 1층 바닥(왕십리로)
for q in geoms(CORN.intersection(SITE), .5): add('corner', q, lambda x, z: OUT(x, z) + .03, 'paver')
# ══ A ══ ── 동 바닥 ──
TW = {k: F_(k, .0) for k in FPR}
PD = G_((163, 320), (555, 333), (552, 412), (537, 412), (470, 405), (396, 400), (363, 397), (300, 372), (216, 382))      # 상가 덩어리
POD = PD.difference(unary_union([TW['HN101'], TW['HN102']]).buffer(.1)); PIL = G_((163, 320), (222, 322), (222, 382), (216, 382))      # 서쪽 끝 필로티(1층이 뚫려 있다)
for k in FPR: add('bld', F_(k, -.5), BASE[k] - .12, 'conc')
add('pod', PD.difference(unary_union([TW['HN101'], TW['HN102']]).buffer(-.4)), PF, 'rbrickp2')
# ── 난계로변 주택 ── 난계로보다 2m쯤 낮은 안길과 마당
LANE = L_((-44, 288), (-33, 312), (-8, 352), (25, 405), (52, 455), (78, 503), (101, 545), (122, 585), (138, 617), (152, 650)); LH = [-32.5, -32.8, -33.0, -33.1, -33.1, -33.1, -33.0, -32.9, -32.8, -32.6]
hL = along_(LANE, LH); YD = G_((-26, 285), (143, 285), (158, 320), (212, 400), (227, 490), (182, 520), (196, 570), (207, 614), (173, 636), (213, 672), (210, 741), (168, 741), (157, 690), (152, 655), (100, 540), (25, 400))
stairs((151, 646), (141, 672), 4.6, -32.6, eo(146, 672))
add('lane', LANE.buffer(3.1, cap_style=2), hL, 'asphalt')
for q in (((25, 428), (112, 388)), ((78, 508), (160, 462)), ((118, 578), (150, 600))): add('alley', L_(*q).buffer(1.5, cap_style=2), hL, 'conc')
STR = A_.intersection(G_((-90, 250), (-44, 288), (-8, 352), (52, 455), (101, 545), (138, 617), (152, 650), (152, 680), (160, 730), (160, 745), (60, 745))).difference(LANE.buffer(3.1, cap_style=2)).difference(YD)
add('strip', STR, OUT, 'grass'); add('yard', YD, lambda x, z: hL(x, z) + .08, 'conc')
# ── 상가 앞마당과 서쪽 옆길 ──
add('front', A_.intersection(G_((143, 280), (570, 280), (570, 420), (550, 420), (550, 345), (170, 330), (158, 320))), lambda x, z: np.where(shapely.distance(PD, shapely.points(x, z)) < 2.2, PF, OUT(x, z)), 'paver')
add('front', G_((158, 318), (163, 320), (216, 382), (222, 400), (206, 400)), PF, 'paver')
# ── 정문 길·회차로 ──
GT = L_((166, 786), (290, 788)); hG = eo(168, 786); fG = lambda x, z: OUT(x, z) + (HP - OUT(x, z)) * sm((shapely.line_locate_point(GT, shapely.points(x, z)) + .1) / 30); FC = (367, 788)
add('island', disc(*FC, 21), HP + .5, 'grass'); add('ring', disc(*FC, 27), HP + .22, 'paver'); add('drive', disc(*FC, 51), HP, 'redroad')
add('drive', G_((150, 745), (176, 751), (216, 757), (300, 757), (350, 752), (350, 824), (290, 818), (216, 813), (176, 819), (150, 826)), fG, 'asphalt')
add('walk', G_((150, 828), (176, 819), (216, 813), (290, 818), (338, 826), (330, 838), (170, 838)), fG, 'paver'); add('walk', G_((150, 745), (176, 751), (216, 757), (300, 757), (338, 748), (330, 736), (214, 739), (168, 735)), fG, 'paver')
# ── 안마당(101~104동) ── 가운데 산책길, 놀이터, 정원
add('walk', G_((356, 738), (352, 640), (346, 592), (353, 548), (353, 458), (397, 458), (397, 592), (392, 640), (386, 740)), HP, 'paver'); add('walk', G_((300, 456), (356, 458), (356, 470), (336, 490), (300, 470)), HP, 'paver')
add('play', G_((402, 505), (408, 498), (506, 500), (516, 512), (514, 556), (400, 556)), HP + .04, 'rubberb'); add('play', disc(452, 530, 13), HP + .06, 'rubber')
ramp([(232, 470), (300, 466), (350, 466), (450, 478), (540, 478)], 4.6, [HP] * 5, 'paver'); ramp([(232, 588), (300, 592), (350, 594), (396, 594), (470, 584), (540, 590)], 4.6, [HP] * 6, 'paver'); ramp([(222, 470), (222, 596), (221, 706)], 3.4, [HP] * 3, 'paver'); ramp([(540, 478), (541, 590)], 3.4, [HP] * 2, 'paver')
ramp([(418, 788), (470, 790), (544, 790)], 5.6, [HP] * 3, 'paver'); ramp([(221, 706), (300, 726), (350, 736)], 3.4, [HP] * 3, 'paver'); ramp([(392, 720), (452, 738), (530, 722)], 3.4, [HP] * 3, 'paver')
# ── 105·106동 단과 가운데 오름길, 남쪽 산책로·놀이터 ──
PSG = [(370, 836), (371, 860), (372, 895), (371, 925), (370, 946)]; ramp(PSG, 13, [HP, HP + .6, HP + 2.1, HS_ - .25, HS_], 'paver', 'walk')
PL = -23.2; add('play', G_((262, 1002), (282, 988), (330, 980), (392, 980), (424, 992), (428, 1006), (400, 1030), (362, 1040), (318, 1034), (284, 1020)), PL, 'rubberb')
add('walk', G_((196, 990), (232, 978), (272, 962), (330, 950), (372, 944), (420, 946), (470, 962), (543, 972), (543, 986), (466, 980), (420, 968), (392, 962), (330, 966), (280, 980), (244, 998), (206, 1004)), HS_, 'paver')
ramp([(330, 972), (330, 984)], 4, [HS_, PL], 'paver'); ramp([(428, 972), (430, 1000), (424, 1012)], 3.4, [HS_, PL + .2, PL], 'paver')
stairs((176, 1000), (199, 994), 6.2, eo(176, 1000), HS_); add('walk', G_((150, 975), (176, 985), (180, 1012), (150, 1020)), OUT, 'paver'); ramp([(214, 850), (214, 940), (224, 980)], 3.2, [HS_] * 3, 'paver')
# ── 단(잔디) ──
CRT = G_((145, 300), (212, 400), (227, 490), (182, 520), (196, 570), (207, 614), (173, 636), (213, 672), (210, 741), (165, 741), (165, 842), (560, 842), (560, 300))
add('court', CRT.difference(YD.buffer(.05)).intersection(A_.buffer(-.9)), HP, 'grass')
add('court', G_((181, 842), (560, 842), (560, 972), (470, 962), (420, 948), (330, 950), (262, 966), (190, 972)).intersection(A_.buffer(-1.6)), HS_, 'grass')
# ══ B ══ KCC스위첸 ──
GK = -20.6; add('gate', G_((60, 1196), (112, 1204), (114, 1298), (60, 1304)), lambda x, z: OUT(x, z), 'kband')
stairs((112, 1228), (172, 1204), 6.0, eo(108, 1230), KD); stairs((114, 1268), (182, 1240), 8.4, eo(106, 1266), KD, 'kband')
# 지하주차장 입구: 10길에서 남쪽으로 들어가는 진입로
EP_ = ((296, 1110), (333, 1110)); YE = eo(316, 1094) - .5
add('garage', G_((299, 1110), (330, 1110), (330, 1136), (299, 1136)), YE, 'asphalt'); add('drive', G_((262, 1050), (340, 1076), (338, 1110), (294, 1110), (280, 1092), (255, 1076)), toroad(LineString(D_((240, 1036), (298, 1066), (345, 1084))).buffer(R10.half), YE, 5), 'asphalt')
# 윗마당
add('drive', G_((470, 1078), (518, 1056), (536, 1066), (548, 1088), (553, 1102), (440, 1152), (404, 1120)), KD, 'asphalt')
ramp([(600, 1124), (585, 1121), (562, 1122)], 8.2, [eo(588, 1112), KD - .2, KD], 'asphalt', 'drive')
ramp([(566, 1120), (520, 1136), (440, 1168), (392, 1180), (340, 1176), (290, 1190), (212, 1228)], 7.6, [KD] * 7, 'kpave', 'drive')
add('play', G_((252, 1262), (292, 1246), (330, 1262), (352, 1300), (344, 1322), (300, 1330), (268, 1318), (254, 1290)), KD + .04, 'rubberd'); add('play', disc(304, 1296, 20), KD + .07, 'rubberb')
add('plaza', G_((170, 1196), (212, 1216), (292, 1180), (312, 1186), (322, 1214), (346, 1262), (362, 1300), (350, 1330), (300, 1342), (262, 1326), (236, 1318), (206, 1332), (192, 1290), (176, 1246)), KD, 'kpave')
DECK = G_((118, 1086), (200, 1066), (210, 1108), (262, 1130), (292, 1112), (337, 1112), (406, 1094), (446, 1068), (500, 1046), (530, 1052), (548, 1078), (560, 1110), (606, 1142), (606, 1200), (560, 1216), (410, 1306), (340, 1344), (262, 1380), (172, 1424), (140, 1408), (88, 1300), (112, 1262), (170, 1236), (170, 1204), (112, 1226), (118, 1150))
add('court', unary_union([F_(k, 2.6) for k in ('KCC101', 'KCC102', 'KCC103')] + [G_((190, 1200), (262, 1130), (292, 1114), (337, 1112), (404, 1108), (446, 1082), (500, 1060), (530, 1062), (546, 1080), (560, 1110), (580, 1150), (566, 1206), (400, 1290), (350, 1326), (262, 1352), (200, 1330), (176, 1250))]).intersection(B_.buffer(-1.5)), KD, 'grass')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran=(225, 225, 225), rubber=(200, 110, 80), rubberb=(90, 190, 190), rbrickp2=(180, 100, 80), redroad=(170, 80, 70), kpave=(150, 150, 160), kband=(190, 190, 200), rubberd=(140, 100, 80)); k = 1.9; im = Image.new('RGB', (int(700 * k), int(1200 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] + 80) * k, (P_(*p)[1] - 265) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for q in FPR.values(): d.line([T(p) for p in q.exterior.coords], fill=(255, 0, 255))
    for x in range(-60, 620, 26):
        for y in range(275, 1460, 18): d.text(T(D(x, y)), f'{hp(gha if SITE.contains(Point(D(x, y))) else outer, x, y):.1f}', fill=(0, 0, 0) if SITE.contains(Point(D(x, y))) else (150, 150, 160))
    im.save('/home/claude/work/zones.png'); print(len(REG), 'YE', YE, 'hG', hG)
