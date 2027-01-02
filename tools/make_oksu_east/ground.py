# 바닥: 구역을 겹치지 않게 나눈다(먼저 넣은 것이 우선). 높이가 다른 구역이 맞닿으면 build.py가 옹벽을 세운다
from layout import *
import layout as LY, shapely.ops
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도와 같은 높이
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
# ── 부지 전체의 바탕 높이 T ── 동 바닥 + 길 + 원래 산 모양을 지나는 매끈한 면
for T_ in (HOUSE, HANOK):
    for d in T_.values(): d['h'] = d['n'] + .5
HANOK['m2']['h'] += .3
_P = [(DONG[k]['c'], DONG[k]['h']) for k in DONG] + [(d['c'], d['h']) for T_ in (HOUSE, HANOK) for d in T_.values()] + [(r.line.interpolate(d).coords[0], float(r.f(d)) + .45) for r in ROADS for d in np.arange(8, r.L - 4, 13)]
_far = unary_union([ALLF, HF] + [r.line for r in ROADS]); b0 = BIG.bounds
_P += [((x, z), float(nat(x, z)[0]) + .45) for x in np.arange(b0[0], b0[2], 15) for z in np.arange(b0[1], b0[3], 15) if BIG.contains(Point(x, z)) and _far.distance(Point(x, z)) > 17 and P_(x, z)[1] < 940]
_P += [(E(*p[:2]), p[2]) for p in ((990, 1290, -36.9), (1040, 1180, -36.9), (1035, 1100, -36.9), (905, 1180, -37.4), (900, 1080, -38.0), (960, 975, -38.0), (1100, 965, -35.2), (1060, 1280, -36.9), (1240, 1040, -31.5), (1180, 1060, -35.0), (1300, 1020, -28.5), (1420, 1010, -24.0), (1400, 1150, -31.4), (1340, 1260, -36.0), (1450, 1250, -36.0), (1230, 1180, -37.2), (1530, 1130, -28.5), (1540, 1190, -31.0), (880, 1230, -38.5), (870, 1000, -40.0), (850, 1040, -41.0))]
_rbf = RBFInterpolator(np.array([p for p, _ in _P], float) / 40, np.array([v for _, v in _P], float), kernel='linear', smoothing=.04, neighbors=60)
_FL = [(d['ft'], d['h']) for d in DONG.values()] + [(d['g'], d['h']) for T_ in (HOUSE, HANOK) for d in T_.values()]; [shapely.prepare(g) for g, _ in _FL]
def T(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); h = _rbf(np.c_[x, z] / 40); s = 0; a = 0
    for i, (g, v) in enumerate(_FL): w = 1 - sm((shapely.distance(g, P) - (2.4 if i < len(DONG) else 1.0)) / (8 if i < len(DONG) else 4)); s = s + w; a = a + w * (v - h)
    return h + a / np.maximum(1, s)
ROADL = unary_union([r.line for r in ROADS]); KL = unary_union([LY._K, LY._D])
def wallh(x, z): P = shapely.points(x, z); return np.where(shapely.distance(KL, P) < 20, 4.6, np.where(shapely.distance(ROADL, P) < 7.6, 1.5, 3.2))
def LAWN(B, slope=.55):                                  # 가장자리에서 담 높이만큼 차이를 두고 비탈로 안쪽 높이에 닿는다
    ring = B.exterior; shapely.prepare(ring)
    def f(x, z):
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); q = shapely.line_interpolate_point(ring, shapely.line_locate_point(ring, P)); qx, qz = shapely.get_x(q), shapely.get_y(q); o = OUT(qx, qz); d = shapely.distance(ring, P); t = T(x, z); w = wallh(qx, qz)
        return np.where(t > o, np.minimum(t, o + w + slope * d), np.maximum(t, o - w * 1.4 - slope * d))
    return f
_lw = [(g, LAWN(g)) for g in BLOCKS]
def G0(x, z):                                            # 바탕면(블록마다)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = _lw[0][1](x, z)
    for g, f in _lw[1:]: k = shapely.contains_xy(g.buffer(.2), x, z); o = np.where(k, f(x, z), o)
    return o
def walk(w, *q): return LN(*q).buffer(w / 2, join_style=1)
STL = []
def stairs(a, b, w, h0, h1_, m='gran', rise=.3):          # a(아래) → b(위) px
    a, b = np.array(E(*a)), np.array(E(*b)); k = max(2, ceil(abs(h1_ - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2; STL.append((tuple(a), tuple(b), w, h0, h1_))
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add('stair', Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1_ - h0) * (i + 1) / k, m)
AF3 = ALLF.buffer(3.2, join_style=2)
# ════ 어울림 상가 앞(한림말길 보도)과 지붕 마당 ════
SF = [(922, 1324), (950, 1332), (1000, 1338), (1046, 1334), (1092, 1325), (1110, 1319)]; PODH = -36.9      # 상가 앞선
SFP = [E(*p) for p in SF]
def FRONT_H(x, z): d = shapely.distance(R_P.line, shapely.points(x, z)); w = sm(1 - (d - 6.8) / 12); return -46.55 + (np.maximum(OUT(x, z), -46.6) + 46.55) * w
add('plaza', PLAZA, lambda x, z: outer(x, z) + .14, 'pave2'); add('plaza', CORNER, lambda x, z: outer(x, z) + .14, 'pave2');  add('front', PL(*SF, (1118, 1322), (1122, 1375), (880, 1375), (884, 1312)), FRONT_H, 'pave2')
GTL = LineString([E(1122, 1262), E(1086, 1246), E(1040, 1214), E(1022, 1180)])      # 어울림 정문길
def gateh(x, z): t = shapely.line_locate_point(GTL, shapely.points(x, z)) / GTL.length; return -44.0 + (PODH + 44.0) * sm(np.clip((t - .04) / .82, 0, 1))
add('drive', GTL.buffer(4.6, cap_style=2).difference(AF3), lambda x, z: np.minimum(gateh(x, z), np.where(shapely.distance(R_P.line, shapely.points(x, z)) < 9, OUT(x, z), 99)), 'asphalt')
UB = PL(*SF, (1112, 1290), (1100, 1268), (1066, 1242), (1030, 1216), (1012, 1180), (1052, 1196), (1086, 1216), (1118, 1226), (1126, 1196), (1135, 1165), (1146, 1140), (1160, 1118), (1120, 1060), (1080, 1092), (1050, 1060), (1035, 1000), (1010, 985), (905, 992), (890, 1050), (888, 1150), (893, 1230), (900, 1290)).buffer(0).difference(R_40.buf(2.4))
RC = E(1035, 1102); C2 = Point(RC); PW, PE = Point(E(922, 1086)), Point(E(1146, 1106))
add('ring', C2.buffer(13).difference(C2.buffer(3.4)), PODH, 'paver'); add('pond', C2.buffer(3.4), PODH + .5, 'gran'); add('ring', C2.buffer(23).difference(C2.buffer(13)).intersection(UB).difference(AF3), PODH, 'pave2')
add('play', PW.buffer(11).difference(AF3), PODH, 'rubber'); add('play', PL((1118, 1100), (1146, 1076), (1166, 1084), (1164, 1120), (1146, 1140), (1122, 1122)).buffer(1), -36.4, 'rubberb')
_uw = [walk(5, (1035, 1102), (985, 1105), (940, 1092)), walk(5, (1035, 1125), (1032, 1180), (1018, 1190), (960, 1215), (905, 1205)), walk(5, (1032, 1085), (1028, 1040), (1030, 990)), walk(5, (1050, 1115), (1095, 1085), (1130, 1045), (1180, 1034), (1255, 1030)), walk(4, (905, 1205), (900, 1290), (945, 1328)), walk(4, (945, 1326), (1000, 1300), (1020, 1270))]
add('walk', unary_union(_uw + [DONG[k]['ft'].buffer(3.2, join_style=2) for k in ('U101', 'U102', 'U103', 'U105', 'U106')]).intersection(UB), PODH, 'paver'); add('pod', UB, PODH, 'grass')
stairs((1287, 498), (1299, 466), 4.6, -17.05, -9.4); stairs((1356, 612), (1372, 590), 4.2, -17.05, -11.4)      # 옥수현대 안마당 ↔ 101·102동
# ════ 풍림 ════
add('lot', PL((1196, 1126), (1214, 1122), (1238, 1130), (1236, 1234), (1186, 1226), (1190, 1160)).difference(AF3), -37.2, 'asphalt')
PC = PL((1326, 1116), (1456, 1126), (1450, 1196), (1326, 1172)).difference(AF3); add('play', Point(E(1376, 1150)).buffer(13).intersection(PC), -31.4, 'rubberb'); add('pcourt', PC, -31.4, 'paver')
add('lot', R_P.line.buffer(12.5).intersection(PL((1330, 1095), (1480, 1112), (1478, 1140), (1330, 1122))).difference(AF3), lambda x, z: R_P.h(x, z) + .45, 'asphalt')
# ════ 옥수현대 ════
LOT1 = PL((1204, 484), (1222, 470), (1300, 500), (1384, 536), (1346, 640), (1300, 622), (1215, 590), (1200, 560)).difference(AF3); add('lot', LOT1, -17.05, 'asphalt')
C2P = PL((1240, 676), (1335, 706), (1310, 766), (1222, 734)).difference(AF3); add('play', C2P, -25.6, 'rubberd'); LOT2 = PL((1222, 672), (1335, 706), (1285, 833), (1262, 838), (1164, 794), (1174, 758), (1202, 738)).difference(AF3); add('lot', LOT2, -25.8, 'asphalt')
def l106(x, z): px = (np.asarray(x) - TX) / KP; return -29.2 - 3.0 * sm((px - 1062) / 44)
LOT6 = PL((962, 748), (985, 732), (1103, 777), (1108, 790), (1097, 813), (978, 768)).difference(AF3); add('lot', LOT6, l106, 'asphalt')
def l107(x, z): px = (np.asarray(x) - TX) / KP; return np.maximum(-38.4, -36.0 - 2.4 * sm((px - 905) / 50))
LOT7 = PL((904, 880), (926, 860), (1068, 912), (1060, 934), (900, 892)).difference(ALLF.buffer(5)); add('lot', LOT7, l107, 'asphalt')
_h2 = lambda x, z: R_H2.h(x, z) + .45
_s = shapely.ops.substring(R_H2.line, 46, R_H2.L)
add('lot', unary_union([_s.buffer(15), PL((1136, 872), (1296, 912), (1262, 946), (1196, 938), (1122, 902))]).difference(ALLF.buffer(3.6)), _h2, 'asphalt')
FH_ = unary_union([DONG[k]['ft'].buffer(2.6, join_style=2) for k in DONG if k[0] == 'H']); 
add('walk', FH_.intersection(SITE.buffer(-.6)), T, 'paver')
# 상가동: 106동 앞 주차장 밑, 정문길 쪽으로 가게가 늘어선다(벽은 건물이 가린다)
MALL = [(980, 769), (1096, 814)]
# ════ 동인샤인빌 ════
add('walk', DONG['S101']['ft'].buffer(3, join_style=2), DONG['S101']['h'], 'paver'); SLOT = PL((782, 212), (790, 210), (944, 274), (915, 316), (886, 318), (838, 282), (806, 262), (776, 244)); add('lot', SLOT.difference(AF3), T, 'asphalt')
add('play', Point(E(905, 306)).buffer(5), h1(T, E(905, 306)), 'clay')
# ════ 주택가·미타사 ════
HB = HF.buffer(.9, join_style=2); CT = PL((806, 690), (860, 656), (868, 700), (842, 742), (826, 800), (800, 880), (790, 930), (778, 926), (792, 842), (796, 765))
add('yard', CT.difference(HB), G0, 'sand'); add('yard', walk(5.2, (866, 660), (902, 604), (914, 565), (914, 520), (892, 498)).difference(HB), G0, 'conc'); add('yard', PL((862, 750), (898, 744), (892, 784), (858, 784)).difference(HB), G0, 'sand'); add('yard', PL((890, 400), (910, 395), (922, 446), (893, 470)).difference(HB), G0, 'conc'); add('yard', PL((864, 876), (900, 830), (880, 870)).difference(HB), G0, 'sand')
add('yard', PL((700, 336), (717, 332), (713, 420), (716, 520), (724, 560), (706, 620)).difference(HB), G0, 'asphalt'); add('yard', PL((790, 272), (838, 296), (884, 334), (842, 338), (832, 322), (812, 302)).difference(HB), G0, 'asphalt'); add('yard', PL((818, 388), (868, 372), (878, 404), (826, 420)).difference(HB), G0, 'conc')
add('yard', walk(6, (786, 966), (830, 964), (868, 990), (925, 992)).difference(unary_union([HB, ALLF.buffer(1)])), G0, 'asphalt'); ELOT = PL((846, 984), (900, 996), (898, 1045), (846, 1056)).difference(ALLF.buffer(1)); add('lot', ELOT, h1(G0, E(868, 1015)), 'asphalt'); add('yard', unary_union([HB, DONG['E101']['ft'].buffer(2.5)]).intersection(SITE.buffer(-.4)), G0, 'conc')
for g, f in _lw: add('lawn', g, f, 'grass')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
def zone(p): return 1 if ZN1.contains(Point(p)) else 3 if ZN3.contains(Point(p)) else 2
if __name__ == '__main__':
    import cv2
    K_ = 2.4; x0, z0, x1, z1 = BIG.bounds; im = np.full((int((z1 - z0) * K_), int((x1 - x0) * K_), 3), 40, np.uint8); C = dict(grass=(90, 150, 110), asphalt=(90, 90, 90), conc=(170, 170, 170), paver=(150, 180, 200), gran=(210, 215, 215), rubber=(60, 110, 200), rubberb=(190, 150, 90), rubberd=(80, 60, 50), sand=(150, 190, 215), pave2=(190, 190, 195), clay=(80, 120, 190))
    t = lambda p: ((np.array(p) - (x0, z0)) * K_).round().astype(int)
    for n, g, f, m in REG: cv2.fillPoly(im, [t(list(g.exterior.coords))] + [t(list(i.coords)) for i in g.interiors], C.get(m, (255, 0, 255))); cv2.polylines(im, [t(list(g.exterior.coords))], True, (30, 30, 30), 1)
    for g, _ in _FL: [cv2.polylines(im, [t(list(q.exterior.coords))], True, (255, 60, 0), 2) for q in geoms(g)]
    xs, zs = np.meshgrid(np.arange(x0 + 5, x1, 13), np.arange(z0 + 5, z1, 9)); xs, zs = xs.ravel(), zs.ravel(); ins = shapely.contains_xy(SITE, xs, zs); v = np.where(ins, gha(xs, zs), outer(xs, zs))
    for a, b, h, i in zip(xs, zs, v, ins): cv2.putText(im, f'{h:.0f}', tuple(int(q) for q in t((a, b))), 0, .33, (0, 0, 0) if i else (150, 150, 255), 1, cv2.LINE_AA)
    cv2.imwrite('/home/claude/w/zones.jpg', im); print(im.shape, len(REG), len(FREE), 'STL', STL)
