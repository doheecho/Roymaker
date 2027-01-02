# 바닥: 구역을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y))
# ── 길보다 얼마나 높은가(raw) ── 둘레 점마다: 62길은 대림1차 옹벽(약 3m), 단지 입구 세 곳은 0
W62 = [((1620, 751), 3.5), ((1535, 756), 2.2), ((1438, 776), 2.0), ((1400, 790), .1), ((1368, 828), .1), ((1335, 882), 3.0), ((1290, 963), 5), ((1213, 1100), 5), ((1191, 1162), 4), ((1182, 1205), .1), ((1174, 1250), .1), ((1150, 1291), 3.5), ((1104, 1356), 5.2), ((1008, 1456), 5.6), ((905, 1479), 5.6), ((806, 1553), 4.4), ((738, 1574), .1), ((700, 1567), .1), ((650, 1559), 0), ((497, 1508), 0)]
WW = [((1571, 277), 2), ((1524, 385), 5), ((1578, 590), 5.5), ((1612, 690), 5), ((1655, 752), 3.5)]
def _wt(R, T): s = np.array([R.line.project(Point(D(*p))) for p, _ in T]); v = np.array([t for _, t in T], float); o = np.argsort(s); return lambda p: float(np.interp(R.line.project(Point(p)), s[o], v[o]))
w62, wW = _wt(R_62, W62), _wt(R_W, WW)
def _rim(g, f, st=12):                                  # 둘레 점들의 목표 높이
    L = g.exterior; o = []
    for i in range(int(L.length / st)): p = L.interpolate(i * st).coords[0]; h = f(p); h is not None and o.append((p, h))
    return o
def _ra(p):
    d = {q.name: q.line.distance(Point(p)) - q.w / 2 - q.sw for q in (R_D, R_62, R_W)}; k = min(d, key=d.get); b = h1(OUT, p)
    if d[k] > 14: return b                               # 길에서 먼 둘레(고산자로 쪽)
    return b + (-.1 if k == '독서당로' else w62(p) if k == '독서당로62길' else wW(p))
TPA = [((1380, 320), -17.5), ((1380, 420), -19), ((1300, 440), -17), ((1400, 530), -22), ((1330, 600), -25), ((1450, 610), -26.5), ((1520, 600), -28), ((1340, 700), -29), ((1490, 690), -30.5), ((1280, 700), -24), ((1205, 560), -14.5), ((1240, 600), -17), ((1110, 720), -14), ((1190, 740), -17), ((1150, 840), -16.5), ((1250, 780), -20.5), ((1190, 880), -19), ((1270, 850), -22.5), ((1120, 930), -17), ((1060, 900), -14.5), ((1100, 990), -18.5), ((1170, 1040), -22.5), ((1130, 1070), -21), ((1010, 980), -15), ((980, 1060), -15), ((1040, 1140), -19), ((1100, 1180), -23), ((985, 1180), -16), ((1050, 1250), -22), ((1110, 1225), -26.5), ((930, 1270), -17.5), ((870, 1290), -15.5), ((900, 1370), -18), ((1000, 1300), -20.5), ((1040, 1350), -22.5), ((850, 1440), -19.5), ((990, 1400), -21.5), ((760, 1480), -18.5), ((1260, 300), -14), ((1250, 450), -13), ((1400, 190), -21)]
TPB = [((1280, 1200), -30.8), ((1380, 1210), -34.5), ((1290, 1130), -30.8), ((1360, 1000), -35), ((1300, 1000), -32.5), ((1420, 1150), -36.6), ((1400, 830), -34.2), ((1420, 930), -36.8), ((1440, 1030), -38.2), ((1480, 900), -39.5), ((1620, 840), -39.5), ((1640, 1050), -39.5), ((1510, 1090), -39.5), ((1505, 1200), -39.6), ((1405, 1235), -37.6), ((1465, 1285), -40), ((1560, 1110), -39.8), ((1560, 790), -38.6),
       ((1290, 1268), -32), ((1350, 1315), -34.5), ((1300, 1350), -33.6), ((1260, 1300), -32.2), ((1395, 1400), -37.2), ((1320, 1430), -36), ((1240, 1455), -36), ((1290, 1400), -35.2), ((1330, 1530), -38), ((1300, 1600), -39.5), ((1200, 1560), -39), ((1440, 1380), -39),
       ((1030, 1440), -27.3), ((1100, 1400), -29), ((1160, 1330), -30.5), ((1230, 1360), -33.5), ((1110, 1470), -31.5), ((1110, 1560), -35), ((1190, 1440), -35), ((1160, 1540), -37), ((1010, 1540), -30.5), ((1050, 1520), -31.5)]
# 독서당로 높이는 응봉네단지가 놓은 것을 따른다 — 처음 잡았던 높이(_OD)와의 차이를 길에서 90 raw에 걸쳐 풀어 단지 안 높이점에 더한다
_OD = [((1224, 238), -9.5), ((1201, 301), -10.4), ((1174, 343), -10.8), ((1148, 410), -11.4), ((1122, 493), -12), ((1105, 545), -12.4), ((1090, 592), -12.8), ((1071, 634), -13.2), ((1046, 673), -13.8), ((1011, 708), -14.4), ((963, 741), -15), ((924, 769), -15.4), ((880, 805), -15.8)]; _os = [R_D.line.project(Point(q)) for q, _ in _OD]
def _od(p): d = R_D.line.project(Point(p)); return (float(R_D.f(d)) - float(np.interp(d, _os, [v for _, v in _OD]))) * float(sm(1 - (R_D.line.distance(Point(p)) - 18) / 90))
TPA = [(p, v + _od(D(*p))) for p, v in TPA]
def _rb_(p):
    d = {q.name: q.line.distance(Point(p)) - q.w / 2 - q.sw for q in (R_62, R_LO, R_AL)}; k = min(d, key=d.get)
    if d[k] < 4: return h1(OUT, p) - .1
    return None
def field(g, T, rim, sm_=.05):
    P = [D(*p) for p, _ in T] + [p for p, _ in rim]; V = [v for _, v in T] + [v for _, v in rim]; f = RBFInterpolator(np.array(P) / 100, np.array(V, float), kernel='linear', smoothing=sm_); return lambda x, z: f(np.c_[np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))] / 100)
FA0, FB0 = field(RA, TPA, _rim(RA, _ra)), field(RB_, TPB, _rim(RB_, _rb_))
_fa = FA0
def FA0(x, z):                                          # 독서당로 보도 뒤 몇 m는 보도 높이로 평평하게 두고 그 안쪽부터 비탈(보도 가장자리가 들쭉날쭉 꺼지지 않게)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); h = _fa(x, z); w = sm(1 - (np.maximum(0, R_D.edge(shapely.points(x, z))) - 3.5) / 8) * sm((z - 215) / 20); return h + (R_D.h(x, z) + .32 - h) * w
BH = {}                                                 # 건물 바닥 높이(raw)
for k, g in BLD.items():
    if k in ('aion', 'nosun', 'paris', 'jumin'): continue
    f = FA0 if k[0] == 'D' else FB0; BH[k] = float(np.mean(f(*np.array(g.exterior.coords).T)))
BH['D9a'] = BH['D9b'] = (BH['D9a'] + BH['D9b']) / 2
for a, v in (('gwest', -35.2), ('glink', -35.4), ('geast', -36.4), ('ggym', -31.2), ('gann', -39.4), ('gan1', -37.8), ('gan2', -40), ('enb', -34.4), ('ehall', -32.4), ('ene', -37), ('emid', -36.2), ('eso', -38.4), ('egym', -36.2)): BH[a] = v
def pads(F, K):                                         # 건물 둘레는 평평하게, 11 raw에 걸쳐 둘레 높이로 잇는다
    K = [(BLD[k], BH[k]) for k in K]
    def f(x, z):
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); h = F(x, z); P = shapely.points(x, z); W = [1 - sm((shapely.distance(g, P) - 1.2) / 11) for g, _ in K]; s = np.maximum(1, np.sum(W, 0)); return h + sum(w * (v - h) for w, (_, v) in zip(W, K)) / s
    return f
TFA, TFB = pads(FA0, [k for k in BH if k[0] == 'D']), pads(FB0, [k for k in BH if k[0] != 'D'])
reg = []; FOOT = unary_union([BLD[k] for k in BLD]); FT1 = FOOT.buffer(1.0, join_style=2)
add = lambda n, g, f, m: reg.append((n, (lambda g: g.difference(FT1) if n in ('drive', 'walk', 'lot', 'play', 'plaza', 'isle', 'court', 'sand') else g)(g if g.is_valid else g.buffer(0)), f if callable(f) else c_(f), m))
def RD(w, *q): return L_(*q).buffer(w / 2, cap_style=2, join_style=1)
def drv(g, F, w, *q, m='asphalt', n='drive'): add(n, RD(w, *q).intersection(g), F, m)
# 큰길과 같은 높이로 이어지는 앞마당: 아이온(서울대림 상가)·주민센터·노선상가·파리바게뜨 상가
PLOT = {'aion': G_((1420, 20), (1500, 20), (1540, 265), (1400, 266), (1335, 262), (1305, 300), (1262, 330), (1240, 360), (1180, 370), (1300, 180)), 'jumin': G_((1190, 372), (1262, 395), (1236, 482), (1160, 470)), 'nosun': G_((905, 1120), (945, 1118), (972, 1166), (905, 1286), (860, 1310), (800, 1300), (850, 1180)), 'paris': G_((497, 1480), (600, 1440), (648, 1478), (668, 1522), (655, 1575), (497, 1575))}
PLOT = {k: max(geoms(g.intersection(RA)), key=lambda q: q.area) for k, g in PLOT.items()}
def plotf(k):                                           # 길 쪽은 길 높이, 안쪽 끝도 길 높이를 그대로 끌고 들어간다(가장 가까운 길가 점의 높이)
    R = R_D; g = PLOT[k]
    def f(x, z):
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))
        if k == 'aion':                                 # 독서당로와 고산자로 사이를 비스듬히 잇는다
            p = RA.exterior; P = shapely.points(x, z); w = D(1330, 200); e = D(1485, 180); a, b = np.array(w), np.array(e); t = np.clip(((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / ((b - a) @ (b - a)), 0, 1); q = shapely.line_interpolate_point(p, shapely.line_locate_point(p, P)); d = shapely.distance(p, P); o = OUT(shapely.get_x(q), shapely.get_y(q)); hw, he = h1(OUT, a), h1(OUT, b); base = hw + (he - hw) * sm(t) + (z - D(0, 190)[1]) * .03; return o + (base - o) * sm(d / 16)
        s = np.clip(shapely.line_locate_point(R.line, shapely.points(x, z)), 0, R.L); q = shapely.line_interpolate_point(R.line, s); v = np.c_[x - shapely.get_x(q), z - shapely.get_y(q)]; l = np.maximum(1e-6, np.hypot(*v.T)); k_ = np.minimum(l, R.w / 2 + R.sw - 1) / l; h = OUT(shapely.get_x(q) + v[:, 0] * k_, shapely.get_y(q) + v[:, 1] * k_)
        if k == 'paris': P = shapely.points(x, z); d2 = np.maximum(0, R_62.edge(P)); d1 = np.maximum(0, R_D.edge(P)); h = np.where(d1 + d2 < 1e-6, OUT(x, z), (h / (d1 + .3) + OUT(*(lambda q: (shapely.get_x(q), shapely.get_y(q)))(shapely.line_interpolate_point(R_62.line, shapely.line_locate_point(R_62.line, P)))) / (d2 + .3)) / (1 / (d1 + .3) + 1 / (d2 + .3)))
        return h + .12
    return f
PF = {k: plotf(k) for k in PLOT}
for k in PLOT: BH[k] = float(np.max(PF[k](*np.array(BLD[k].exterior.coords).T)))
BH['nosun'] += .9 * S                                    # 노선상가는 계단 대여섯 단 위
add('plaza', PLOT['paris'], PF['paris'], 'paver')
_sh = BLD['nosun'].buffer(6.5, join_style=2).intersection(PLOT['nosun']); _dk = BLD['nosun'].buffer(3.4, join_style=2).intersection(PLOT['nosun']); add('deck', _dk, BH['nosun'] - .1, 'gran1')
for n_, (b0, b1) in enumerate(((3.4, 4.3), (4.3, 5.2), (5.2, 6.1), (6.1, 7))): add('stair', BLD['nosun'].buffer(b1, join_style=2).intersection(PLOT['nosun']), (lambda t: lambda x, z: PF['nosun'](x, z) + (BH['nosun'] - .1 - PF['nosun'](x, z)) * (1 - t))((n_ + 1) / 5), 'gran1')
add('lot', PLOT['nosun'], PF['nosun'], 'asphalt'); add('plaza', PLOT['jumin'], PF['jumin'], 'paver'); add('lot', PLOT['aion'], PF['aion'], 'asphalt')
# ── 대림1차 단지 ──
TA = TFA; A = lambda *q: G_(*q).intersection(RA)
add('play', A((1443, 552), (1494, 545), (1505, 598), (1457, 606)), TA, 'rubberb'); add('play', Point(D(1033, 940)).buffer(13).intersection(RA), TA, 'rubberb'); add('play', Point(D(1118, 1278)).buffer(8.5).intersection(RA), TA, 'rubberb')
add('isle', RD(3.2, (1262, 655), (1185, 785), (1112, 900)).intersection(RA), TA, 'grass')
for q in (((1330, 389), (1420, 360), (1434, 470), (1349, 481)), ((1380, 558), (1438, 548), (1448, 606), (1388, 626)), ((1215, 600), (1275, 640), (1330, 690), (1300, 735), (1180, 935), (1120, 930), (1080, 905), (1075, 870), (1105, 840), (1205, 665)), ((1050, 1063), (1207, 1013), (1199, 1053), (1160, 1110), (1081, 1105)), ((1081, 1121), (1139, 1105), (1139, 1210), (1092, 1205)), ((834, 1363), (897, 1347), (907, 1374), (823, 1405)), ((952, 1368), (1065, 1332), (1028, 1376), (960, 1407))): add('lot', A(*q), TA, 'asphalt')
for w, q in ((12, ((1375, 790), (1352, 748), (1340, 700), (1338, 660))), (20, ((1338, 665), (1400, 650), (1480, 632), (1565, 612))), (9, ((1338, 670), (1322, 600), (1304, 540), (1293, 470), (1305, 400), (1345, 385))), (10, ((1340, 690), (1300, 690), (1262, 660))), (8, ((1130, 918), (1060, 952), (1002, 985), (985, 1040), (978, 1100), (986, 1170), (1012, 1222), (1050, 1240), (1110, 1226), (1185, 1210))), (7.4, ((1358, 772), (1343, 796), (1325, 838), (1304, 895), (1284, 926), (1260, 952), (1238, 986), (1221, 1020), (1204, 1055), (1187, 1091), (1175, 1124), (1166, 1164), (1156, 1200), (1140, 1226))), (9, ((1050, 1240), (960, 1268), (905, 1286), (880, 1312), (888, 1350), (905, 1375), (960, 1400))), (9, ((905, 1284), (870, 1284), (835, 1282)))): drv(RA, TA, w, *q)
add('lot', A((700, 1508), (757, 1500), (752, 1570), (700, 1570)), TA, 'asphalt')
add('yard', RA, TA, 'grass')
# ── 광희중학교 ──
TB = TFB; B_ = lambda g, *q: G_(*q).intersection(g); fl = -39.5
_tr = B_(GHS, (1458, 854), (1626, 832), (1661, 1066), (1500, 1097)); _pi = B_(GHS, (1469, 862), (1617, 843), (1649, 1056), (1504, 1085))
add('court', _pi, fl, 'turf'); add('court', _tr, fl, 'tred'); add('court', B_(GHS, (1500, 1099), (1645, 1079), (1564, 1168), (1495, 1123)), fl - .2, 'bcourt')
add('isle', Polygon([(lambda a: D(1437 + 27 * cos(a) * (1 + .25 * sin(a)), 1040 + 72 * sin(a)))(t) for t in np.linspace(0, 2 * pi, 28)[:-1]]).intersection(GHS), TB, 'grass')
add('lot', B_(GHS, (1452, 797), (1622, 781), (1632, 815), (1462, 836)), TB, 'asphalt'); drv(GHS, TB, 13, (1405, 786), (1412, 850), (1424, 930), m='paver')
add('plaza', B_(GHS, (1388, 957), (1410, 935), (1456, 925), (1476, 1000), (1500, 1112), (1560, 1172), (1540, 1182), (1515, 1160), (1475, 1142), (1386, 1094)), TB, 'paver'); add('plaza', B_(GHS, (1196, 1196), (1240, 1196), (1271, 1190), (1349, 1142), (1456, 1200), (1470, 1223), (1447, 1216), (1404, 1192), (1365, 1264), (1262, 1246), (1170, 1240)), TB, 'paver')
add('yard', GHS, TB, 'grass')
# ── 응봉초등학교 ──
_u = radians(16); PC = np.array(D(1258, 1583)); _pt = lambda a, b: tuple(PC + np.array((cos(_u) * a - sin(_u) * b, sin(_u) * a + cos(_u) * b)))
def stad(hl, r_): return LineString([_pt(-hl, 0), _pt(hl, 0)]).buffer(r_)
add('court', stad(21, 25.5).intersection(EBS), fl, 'turf'); add('court', stad(21, 29.5).intersection(EBS), fl, 'tred'); add('sand', stad(23, 37).intersection(EBS).difference(G_((1140, 1380), (1290, 1380), (1290, 1508), (1140, 1508))), fl, 'clay')
add('play', Point(D(1432, 1362)).buffer(11).intersection(EBS), TB, 'rubberb')
add('plaza', B_(EBS, (1150, 1222), (1212, 1228), (1262, 1236), (1262, 1286), (1324, 1320), (1318, 1336), (1366, 1360), (1335, 1378), (1278, 1495), (1250, 1500), (1283, 1428), (1240, 1400), (1262, 1352), (1276, 1326), (1234, 1306), (1196, 1288), (1140, 1290)), TB, 'paver')
add('yard', EBS, TB, 'grass')
# ── 주택가 ──
NH = lambda x, z: TFB(x, z)
for w, q in ((5.4, ((1108, 1350), (1109, 1400), (1110, 1480), (1108, 1612))), (5, ((1262, 1350), (1226, 1396), (1204, 1440), (1194, 1488), (1164, 1512), (1154, 1562), (1118, 1612))), (4.6, ((1140, 1305), (1190, 1335), (1236, 1368))), (4, ((1060, 1390), (1068, 1480), (1046, 1500), (1046, 1560)))): drv(HOU, NH, w, *q)
add('yard', HOU, NH, 'conc'); add('yard', RC, OUT, 'conc')
EH_ = RE; drv(RE, OUT, 6.4, (1822, 760), (1828, 870), (1834, 985)); drv(RE, OUT, 5, (1898, 750), (1908, 840), (1916, 910)); drv(RE, OUT, 4.4, (1966, 725), (1986, 775), (2012, 850)); drv(RE, OUT, 5, (1738, 805), (1770, 806), (1820, 800), m='asphalt')
add('lot', G_((1745, 952), (1834, 936), (1842, 965), (1780, 1000)).intersection(RE), OUT, 'asphalt'); add('park', G_((1836, 850), (1868, 846), (1880, 893), (1914, 884), (1922, 900), (1846, 950), (1838, 930)).intersection(RE), OUT, 'grass'); add('yard', RE, OUT, 'conc')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran1=(215, 215, 210), rubberb=(70, 90, 150), clay=(200, 170, 120), turf=(70, 130, 70), tred=(170, 80, 70)); k = 1.5; im = Image.new('RGB', (int(1700 * k), int(1750 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] - 480) * k, (P_(*p)[1]) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for g in BLD.values(): d.polygon([T(p) for p in g.exterior.coords], outline=(255, 60, 60))
    for h in HS: d.polygon([T(p) for p in h['p'].exterior.coords], outline=(255, 200, 60))
    xs = np.array([(x, y) for x in range(500, 2180, 42) for y in range(20, 1740, 26)], float); q = np.array([D(*p) for p in xs]); s_ = shapely.contains_xy(SITE, *q.T); hv = np.where(s_, gha(*q.T), outer(*q.T))
    for p, v, i in zip(q, hv, s_): d.text(T(p), f'{v:.1f}', fill=(0, 0, 0) if i else (150, 150, 160))
    im.save('/home/claude/w/zones.png'); print(len(REG), {k: round(v, 1) for k, v in BH.items()})
