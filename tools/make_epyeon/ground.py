# 바닥: 단·길·계단을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import LinearNDInterpolator
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y))
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1_, m='gran', rise=.27, n='stair'):    # a(아래, px) → b(위)
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1_ - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1_ - h0) * (i + 1) / k, m)
def ramp(pts, w, H, m, n='path', cap=2):                # 꺾인 선을 따라가는 비탈길. H = 마디 높이
    L = L_(*pts); d = [L.project(Point(p)) for p in L.coords]; f = PchipInterpolator(d, H); add(n, L.buffer(w / 2, cap_style=cap, join_style=1), lambda x, z: f(shapely.line_locate_point(L, shapely.points(x, z))), m)
eo = lambda x, y: hp(OUT, x, y)                         # 그 자리의 길(보도) 높이
def toroad(line, h, d=5): return lambda x, z: OUT(x, z) + (h - OUT(x, z)) * sm(shapely.distance(line, shapely.points(x, z)) / d)      # 길가에서 h로 d만큼 이어지는 바닥
def F_(k, m=0): return FPR[k].buffer(m, join_style=2)
u26 = (cos(radians(26)), sin(radians(26)))
PS = lambda k, s, o=0: P_(*dl(k, 10.07 + u26[0] * s - u26[1] * o, -16.72 + u26[1] * s + u26[0] * o))      # Y자 동의 필로티 통로: 통로 가운데에서 동쪽 s(m), 남쪽 o(m)
# ── 지하주차장 입구 세 곳(px, 바깥에서 보아 왼→오른) ──
PT1, PT2, PT3 = [((1086, 1112), (1065, 1154)), ((1279, 953), (1237, 935)), ((1188, 721), (1163, 710))]; YP2, YP3 = -30.9, eo(1172, 676) - .15
def behind(P, dp=8.4, k0=0, k1=1):                      # 입구 뒤 구멍 바닥
    a, b = [np.array(D(*p)) for p in P]; u = b - a; n = np.array((u[1], -u[0])) / np.hypot(*u); return a + u * k0, a + u * k1, n
def hole(P, y, k0, k1, dp=8.4):
    a, b, n = behind(P, dp, k0, k1); s = 1 if Polygon([a, b, b + n * dp, a + n * dp]).centroid.distance(Point(D(1270, 880) if P is PT2 else D(1012, 1108) if P is PT1 else D(1172, 640))) > Point((a + b) / 2).distance(Point(D(1270, 880) if P is PT2 else D(1012, 1108) if P is PT1 else D(1172, 640))) else -1; add('garage', Polygon([a, b, b + n * dp * s, a + n * dp * s]), y, 'asphalt')
hole(PT1, T1, .2, .8); hole(PT2, YP2, .3, .7); hole(PT3, YP3, .1, .9)
# ── 106동 필로티 비탈길(큰마당 → 놀이마당 단), 105·108·109동 통로 ──
RPS, RPH = (-10, -7.5, 6, 16.5), (T1, T1 + .1, T1 + 2.5, T2); RP = [PS('106', v) for v in RPS]; ramp(RP, 7.4, list(RPH), 'paver')      # 통로 안 머리 위가 낮아지지 않게 건물 밖에서 더 가파르게
ramp([PS('105', v) for v in (-14, 0, 13)], 6.4, [T1, T1, T1], 'paver'); ramp([PS('108', v) for v in (-9, 0, 13)], 6.4, [T1] * 3, 'paver'); ramp([PS('109', v) for v in (-13, 0, 10)], 6.4, [T1, BASE['109'], BASE['109']], 'paver')
# ── 정문 길·단지 안 길 ──
GT = LineString(D_((757, 974), (905, 1040))); hG = eo(757, 974); fGT = lambda x, z: OUT(x, z) + (T1 - OUT(x, z)) * sm((shapely.line_locate_point(GT, shapely.points(x, z)) - 8) / 64)
add('drive', G_((764, 940), (810, 959), (900, 1014), (884, 1044), (786, 1015), (735, 996)), lambda x, z: np.where(shapely.line_locate_point(GT, shapely.points(x, z)) < 8, OUT(x, z), fGT(x, z)), 'paver')
add('drive', G_((900, 1013), (922, 1040), (948, 1062), (976, 1074), (1000, 1074), (1020, 1066), (1036, 1080), (1050, 1104), (1086, 1110), (1064, 1156), (1040, 1146), (1012, 1140), (1000, 1124), (966, 1103), (926, 1090), (893, 1074), (884, 1045)), T1, 'asphalt')
for q, w, H, m in (([(1012, 1104), (1040, 1052), (1064, 992), (1084, 948), (1100, 914), (1124, 868), (1146, 818)], 10, [T1] * 7, 'asphalt'), ([(1140, 830), (1156, 802), (1180, 797), (1220, 814), (1252, 831), (1292, 846)], 8, [T1, T1, T1 + .1, T1 + .4, T3 - .3, T3], 'asphalt'), ([(1290, 846), (1304, 800), (1328, 752), (1350, 718)], 8, [T3] * 4, 'asphalt'), ([(1290, 848), (1278, 878), (1264, 916), (1258, 946)], 8, [T3, T3 - .1, YP2 + .1, YP2], 'asphalt')): ramp(q, w, H, m, 'drive', 1 if len(q) == 4 else 2)
add('drive', L_((1012, 1130), (994, 1172)).buffer(5.2, cap_style=2), T1, 'asphalt'); add('drive', G_((1322, 692), (1345, 670), (1396, 722), (1378, 744), (1346, 732)), T3, 'asphalt'); add('drive', G_((1290, 870), (1326, 886), (1316, 907), (1282, 894)), T3 - .1, 'asphalt'); add('drive', G_((790, 1022), (884, 1049), (880, 1063), (786, 1036)), lambda x, z: np.maximum(fGT(x, z), T1 - 1.2), 'asphalt')
ramp([(1184, 664), (1172, 712)], 9.5, [eo(1178, 677), YP3], 'asphalt', 'drive')
stairs((1160, 688), (1149, 716), 3.6, eo(1161, 680), T1)
for q, w, h in (([(1012, 1104), (1040, 1052), (1064, 992), (1084, 948), (1100, 914), (1124, 868), (1146, 818)], 15, T1),): add('walk', L_(*q).buffer(w / 2, cap_style=2), h, 'rbrickp2')
ramp([(1140, 830), (1156, 802), (1180, 797), (1220, 814), (1252, 831), (1292, 846)], 11.6, [T1, T1, T1 + .1, T1 + .4, T3 - .3, T3], 'rbrickp2', 'walk'); add('walk', L_((1290, 846), (1304, 800), (1328, 752), (1350, 718)).buffer(5.6), T3, 'rbrickp2')
# 광장(105·106·109동 사이, 111·112동 사이)
add('plaza', G_((1032, 940), (1062, 926), (1090, 936), (1112, 950), (1130, 962), (1122, 985), (1100, 992), (1070, 1000), (1046, 1005), (1034, 975)), T1, 'paver'); add('plaza', G_((1112, 772), (1150, 770), (1176, 786), (1160, 815), (1140, 828), (1120, 812)), T1, 'paver')
# ── 놀이마당 단(107·109·110동 사이) ──
RC1 = D(1236, 1028); disc = lambda r: Point(RC1).buffer(r * KP)
add('play', disc(24), T2 + .04, 'rubber'); add('lawn', disc(31), T2 + .1, 'grass'); add('path', disc(45), T2, 'paver')
WK = [(1262, 1052), (1310, 1060), (1350, 1052), (1374, 1036), (1383, 1012), (1390, 982), (1406, 950), (1436, 926), (1456, 896), (1472, 862), (1486, 834), (1500, 812), (1510, 798)]; ramp(WK, 5.6, [T2, T2, T2, T2 - .2, T2 - .5, T2 - 1.0, T2 - 1.9, T2 - 3.2, T2 - 4.4, T2 - 5.8, T2 - 6.8, eo(1500, 812), eo(1510, 798)], 'paver')
ramp([(1404, 954), (1424, 968)], 4, [T2 - 1.8, eo(1424, 968)], 'paver'); add('path', L_(RP[-1], (1206, 1012)).buffer(3.2), T2, 'paver')
add('court', G_((1122, 1176), (1152, 1160), (1178, 1186), (1144, 1208)), T2 + .04, 'rubberb'); add('path', L_((1202, 1052), (1172, 1100), (1166, 1132), (1150, 1152), (1088, 1150)).buffer(1.7, join_style=1), T2, 'rbrickp2'); add('path', L_((1236, 1070), (1226, 1100)).buffer(2.2, cap_style=2), T2, 'paver')
# ── 후문·북서 놀이터·보행로 ──
HB1 = -33.2; PL1 = Polygon([(D(877, 880)[0] + 25 * KP * cos(t), D(877, 880)[1] + 14 * KP * sin(t)) for t in np.linspace(0, 2 * pi, 40)[:-1]])
hR = eo(944, 856); ramp([(934, 834), (941, 849), (952, 868), (966, 890), (980, 912)], 7.6, [eo(934, 834), hR, hR + .5, T1 - 1.0, T1], 'gran'); ramp([(975, 900), (1000, 908), (1034, 926), (1062, 944)], 3.8, [T1 - .4, T1, T1, T1], 'rbrickp2')
add('play', PL1, HB1 + .04, 'sand'); ramp([(900, 886), (930, 906), (960, 922), (980, 926)], 3.4, [HB1, T1 - 1.4, T1 - .1, T1], 'rbrickp2'); ramp([(980, 912), (972, 940), PS('105', -13)], 4.2, [T1] * 3, 'rbrickp2'); ramp([(972, 940), (930, 940), (902, 952)], 3.2, [T1, T1, T1], 'rbrickp2')
add('path', L_((1146, 808), (1106, 780), (1050, 764)).buffer(2.0, cap_style=2, join_style=1), T1, 'rbrickp2'); add('path', L_((960, 1090), (940, 1106)).buffer(2.4, cap_style=2), T1, 'rbrickp2'); add('path', L_((1010, 1140), (1036, 1160)).buffer(2.4, cap_style=2), T1, 'rbrickp2')
# ── 다산로36길 상가: 앞선 두 토막(px, 길에서 보아 오른쪽 끝이 서쪽) ──
SA0, SA1, SB0, SB1 = [np.array(p, float) for p in ((1262, 566), (1336, 636), (1351, 651), (1419, 716))]; _un = np.array((-.67, .742)); DP = 10.4 / KP; YSA, YSB = eo(1300, 590) + .1, eo(1390, 672) + .15
add('shop', G_(SA0, SA1, SA1 + _un * DP, SA0 + _un * DP), YSA, 'conc'); add('shop', G_(SB0, SB1, SB1 + _un * DP, SB0 + _un * DP), YSB, 'conc')
SC = (SA1 + SB0) / 2; stairs(tuple(SC - _un * 1), tuple(SC + _un * 26), 7.4, eo(*SC), T3); add('front', G_(*[tuple(p) for p in (SA0 - _un * 20 - (12, 11), SB1 - _un * 20 + (4, 4), SB1 + (4, 4), SA0 - (12, 11))]), lambda x, z: np.maximum(OUT(x, z), 0 * x + OUT(x, z)), 'rbrickp2')
add('front', G_((1419, 708), (1428, 698), (1500, 772), (1524, 800), (1500, 812), (1480, 784), (1440, 744)), OUT, 'rbrickp2')
add('play', Point(D(1249, 628)).buffer(17 * KP), T3 - .06 - 1.2, 'rubber'); add('path', Point(D(1249, 628)).buffer(23 * KP).union(L_((1246, 640), (1226, 700)).buffer(2.2)), T3 - 1.3, 'paver')
# ── 114·115동 앞마당(길가 주차장)·동쪽 작은 놀이터 ──
Y4, Y5 = BASE['114'], BASE['115']; _e = L_((1524, 806), (1700, 978)); YDA = G_((1506, 836), (1530, 812), (1546, 826), (1560, 846), (1612, 896), (1622, 918), (1596, 940), (1570, 916)); add('drive', YDA, toroad(LineString(D_((1516, 796), (1560, 838))), Y4 - .05, 9), 'asphalt')
add('drive', G_((1622, 918), (1640, 924), (1672, 956), (1700, 985), (1690, 996), (1598, 938)), lambda x, z: np.interp(P_(x, z)[0], [1605, 1640], [Y4 - .05, Y5 - .3]), 'rbrickp2')
add('play', Point(D(1722, 1016)).buffer(4.6), Y5 + .3, 'rubberb'); add('path', Point(D(1722, 1016)).buffer(6.6).intersection(SITE.buffer(-1)), Y5 + .26, 'paver')
# ── 동 바닥 ──
for k in FPR: add('bld', F_(k, -.45), BASE[k] - .12, 'conc')
# ── 단 ──
add('court', G_((1064, 1156), (1086, 1112), (1120, 1080), (1156, 988), (1172, 962), (1205, 950), (1237, 935), (1279, 953), (1310, 1000), (1372, 1026), (1350, 1062), (1322, 1078), (1290, 1115), (1264, 1156), (1215, 1196), (1150, 1222), (1108, 1232), (1096, 1200)).intersection(SITE.buffer(-1.4)), T2, 'grass')
add('court', G_((1200, 795), (1200, 720), (1232, 650), (1262, 588), (1262, 566), (1420, 720), (1440, 745), (1436, 800), (1424, 850), (1340, 870), (1330, 915), (1284, 905), (1300, 850)).intersection(SITE.buffer(-1.4)), T3, 'grass')
add('court', G_((826, 962), (850, 928), (930, 930), (985, 905), (1006, 845), (1040, 775), (1110, 772), (1155, 735), (1192, 735), (1200, 795), (1235, 822), (1210, 840), (1240, 930), (1172, 962), (1156, 988), (1120, 1080), (1086, 1112), (1064, 1156), (1080, 1185), (1030, 1210), (960, 1196), (880, 1165), (780, 1112), (790, 1060), (790, 1040), (890, 1066), (884, 1044), (900, 1012)).intersection(SITE.buffer(-1.6)), T1, 'grass')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran=(225, 225, 225), rubber=(200, 110, 80), rubberb=(90, 190, 190), rbrickp2=(180, 100, 80), clay=(190, 150, 100), sand=(230, 210, 150)); k = 1.7; im = Image.new('RGB', (int(1140 * k), int(800 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] - 660) * k, (P_(*p)[1] - 505) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for q in FPR.values(): d.line([T(p) for p in q.exterior.coords], fill=(255, 0, 255))
    for x in range(670, 1790, 30):
        for y in range(515, 1300, 20):
            if SITE.contains(Point(D(x, y))): d.text(T(D(x, y)), f'{hp(gha, x, y):.1f}', fill=(0, 0, 0))
            elif 1: d.text(T(D(x, y)), f'{hp(outer, x, y):.1f}', fill=(150, 150, 160))
    im.save('/home/claude/ep/zones.png'); print({k: round(v, 1) for k, v in dict(YP3=YP3, YSA=YSA, YSB=YSB, hG=hG, hR=hR).items()}, len(REG))
