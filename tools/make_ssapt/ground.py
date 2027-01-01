# 바닥: 안길·마당·동 자리·놀이터를 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y)); eo = lambda x, y: hp(OUT, x, y)
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1_, m='gran', rise=.27, n='stair'):    # a(아래, px) → b(위)
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1_ - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1_ - h0) * (i + 1) / k, m)
# ── 안길 높이 ── 마디 (px x, y, 높이) 사이를 잇는 길망. 마당 바닥도 이 마디들에서 부드럽게 보간한다
GW, GE, GN = eo(-88, 1432), eo(1600, 1490), eo(1560, 760)      # 서쪽 정문, 동쪽 후문, 북동쪽(임대동) 입구에서 만나는 바깥 길 높이
LANES = {                                              # 이름: (마디, 폭 raw)
 '정문길': ([(-100, 1426, GW), (0, 1470, -24.4), (120, 1533, -23.2), (250, 1600, -21.0), (380, 1664, -18.8), (530, 1712, -16.6)], 19),
 '가운데길': ([(530, 1712, -16.6), (612, 1560, -15.6), (690, 1410, -14.4), (770, 1262, -13.6)], 13),
 '윗길': ([(770, 1262, -13.6), (880, 1292, -12.4), (1000, 1357, -10.4), (1100, 1410, -8.8), (1190, 1470, -7.6), (1275, 1535, -6.8)], 13.5),
 '후문길': ([(1275, 1535, -6.8), (1360, 1530, -6.6), (1450, 1508, -6.3), (1540, 1492, GE), (1612, 1484, GE)], 20),
 '동쪽길': ([(1245, 1540, -6.9), (1150, 1772, -6.0), (1075, 1935, -5.2), (1010, 2080, -4.2), (950, 2190, -3.4)], 11),
 '남쪽길': ([(950, 2190, -3.4), (1050, 2220, -2.9), (1180, 2285, -2.0), (1300, 2355, -1.5), (1420, 2382, -1.4), (1510, 2355, -1.5), (1560, 2280, -1.7), (1625, 2215, -1.8), (1740, 2255, -1.5), (1825, 2320, -1.1), (1845, 2365, -.9), (1800, 2450, -.4), (1755, 2530, 0)], 9.6),
 '남쪽고리': ([(840, 2330, -3.6), (950, 2395, -2.9), (1080, 2465, -2.0), (1190, 2520, -1.4), (1240, 2490, -1.3), (1290, 2370, -1.5)], 10),
 '110동앞길': ([(725, 1462, -14.4), (752, 1560, -13.0), (880, 1625, -11.6), (1020, 1692, -10.4)], 9),
 '101동앞길': ([(805, 1625, -12.6), (740, 1760, -12.0), (670, 1900, -11.4), (600, 2040, -10.8), (545, 2070, -10.6)], 15),
 '112동둘레': ([(470, 1110, -18.9), (330, 1120, -20.6), (200, 1090, -21.6), (152, 1040, -21.9), (210, 905, -22.2), (290, 770, -22.6), (380, 775, -22.2), (470, 850, -21.2), (530, 945, -19.6), (560, 1000, -18.6)], 7.6),
 '임대동길': ([(1575, 757, GN), (1500, 748, -10.6), (1430, 690, -11.9), (1340, 585, -13.6), (1220, 500, -15.6), (1090, 440, -17.4), (960, 372, -18.8), (860, 340, -19.6)], 11),
}
LN = {}
for k, (q, w) in LANES.items():
    l = L_(*[p[:2] for p in q]); d = [l.project(Point(D(*p[:2]))) for p in q]; f = PchipInterpolator(d, [p[2] for p in q]); l2 = l.buffer(0) if 0 else l
    c = np.array(l.coords)                              # 꺾인 곳을 둥글게
    for _ in range(3): c = np.vstack([c[:1], *[[a * .75 + b * .25, a * .25 + b * .75] for a, b in zip(c, c[1:])], c[-1:]])
    LN[k] = (LineString(c), w, f, l)
def lane_h(k, x, z): l, w, f, l0 = LN[k]; return f(np.clip(shapely.line_locate_point(l0, shapely.points(x, z)), 0, l0.length))
_n = []                                                # 마당 보간점: 길 마디를 촘촘히 + 마당 안쪽 높이
for k, (l, w, f, l0) in LN.items():
    for d in np.linspace(0, l.length, max(3, int(l.length / 4))): p = l.interpolate(d); _n.append((p.x, p.y, float(lane_h(k, np.array([p.x]), np.array([p.y]))[0])))
COURT = {                                              # 아스팔트 마당(px)과 안쪽 높이 점
 'A': ([(540, 930), (830, 1075), (765, 1190), (890, 1262), (700, 1300), (640, 1292), (415, 1132), (440, 1085), (490, 990)], [(600, 1000, -18.2), (780, 1090, -16.0), (470, 1120, -18.8), (620, 1250, -16.2), (720, 1240, -14.6)]),
 'B': ([(1045, 1030), (1262, 1140), (1180, 1345), (1150, 1420), (1085, 1390), (1170, 1180), (985, 1095)], [(1060, 1070, -9.0), (1210, 1150, -8.4), (1160, 1330, -8.2)]),
 'C': ([(195, 1318), (300, 1372), (420, 1428), (560, 1502), (520, 1590), (480, 1640), (330, 1572), (222, 1500), (262, 1400), (190, 1350)], [(240, 1340, -22.0), (400, 1450, -19.6), (470, 1600, -17.6), (270, 1520, -21.2), (530, 1510, -17.0)]),
 'D': ([(1118, 1990), (1150, 1905), (1345, 1965), (1330, 2040), (1190, 1985), (1120, 2030)], [(1330, 1990, -5.0), (1200, 1940, -5.2)]),
 'E': ([(690, 2205), (760, 2170), (850, 2262), (905, 2240), (960, 2170), (1000, 2175), (930, 2330), (1000, 2395), (985, 2470), (830, 2395), (700, 2320)], [(720, 2250, -4.6), (800, 2350, -4.0)]),
 'F': ([(1540, 2190), (1610, 2215), (1560, 2400), (1490, 2380)], [(1550, 2300, -1.7)]),
 'G': ([(1010, 2230), (1040, 2165), (1180, 2245), (1310, 2330), (1300, 2375), (1120, 2290)], []),
 'H': ([(1060, 2425), (1190, 2490), (1260, 2420), (1310, 2440), (1260, 2560), (1190, 2590), (1040, 2500)], []),
 'J': ([(845, 245), (925, 275), (1235, 425), (1200, 505), (1030, 430), (930, 385), (840, 385)], [(880, 300, -19.4), (1000, 340, -18.4), (1180, 440, -16.2)]),
 'K': ([(1395, 755), (1480, 660), (1540, 680), (1560, 800), (1400, 805)], [(1420, 780, -11.2)]),
 'L': ([(300, 685), (440, 752), (420, 800), (270, 770)], [(330, 710, -22.6), (420, 760, -22.0)]),
 'M': ([(742, 1725), (790, 1750), (745, 1880), (850, 1940), (800, 1985), (640, 1990), (560, 2110), (470, 2075), (560, 1960), (700, 1650), (760, 1610), (830, 1640)], []),
}
for k, (q, p) in COURT.items(): _n += [(*D(x, y), h) for x, y, h in p]
_n = np.array(_n); _li, _ln = LinearNDInterpolator(_n[:, :2], _n[:, 2]), NearestNDInterpolator(_n[:, :2], _n[:, 2])
def _idw(x, z):                                        # 가까운 마디들의 거리 가중 평균(계단 없이 이어지게)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); d2 = (x[:, None] - _n[:, 0]) ** 2 + (z[:, None] - _n[:, 1]) ** 2 + 3; w = 1 / d2 ** 1.7; return (w * _n[:, 2]).sum(1) / w.sum(1)
def drive(x, z):                                       # 아스팔트 바닥: 마디 보간, 부지 가장자리에서는 바깥 길 높이로
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); h = _idw(x, z); e = np.min([np.hypot(x - a, z - b) for a, b in (D(-88, 1432), D(1600, 1490), D(1560, 760))], axis=0); d = shapely.distance(SITE.exterior, shapely.points(x, z)); k = sm(1 - d / 9) * sm((30 - e) / 8); return h + (OUT(x, z) - h) * k
ASPH = unary_union([l.buffer(w / 2, cap_style=2) for l, w, *_ in LN.values()] + [G_(*q) for q, _ in COURT.values()]).buffer(1.6).buffer(-1.6).buffer(-1.0).buffer(1.0)
FPU = unary_union(list(FP.values()))
# ── 상가 두 동 ──
MW = G_((40, 1120), (205, 1180), (85, 1410), (-45, 1350)); ME = G_((1425, 828), (1518, 870), (1522, 1056), (1452, 1056)); HW, HE = eo(-60, 1330) + .15, -10.2
for g, h in ((MW, HW), (ME, HE)): add('bld', g.buffer(-.4, join_style=2), h - .1, 'conc')
SHOPP = G_((1400, 760), (1545, 770), (1545, 1060), (1522, 1056), (1518, 870), (1425, 828)); add('shopf', SHOPP.difference(ASPH.buffer(.2)), lambda x, z: np.where(np.asarray(z) < D(0, 850)[1], drive(x, z), OUT(x, z)), 'paver')
add('shopf', G_((-60, 1340), (-45, 1350), (85, 1410), (70, 1440), (-90, 1370)).difference(ASPH.buffer(.2)), lambda x, z: HW + (OUT(x, z) - HW) * sm(1 - shapely.distance(SITE.exterior, shapely.points(x, z)) / 6), 'paver')
# ── 문 앞 돌 바닥 ──
add('gate', ASPH.intersection(G_((1425, 1380), (1640, 1380), (1640, 1600), (1470, 1600))), drive, 'pavg'); add('gate', ASPH.intersection(G_((-140, 1300), (-20, 1380), (-60, 1560), (-160, 1500))), drive, 'pavg')
# ── 동 바닥과 현관 ── 판상 동은 덩어리 가운데 계단실 앞, 타워 동은 안쪽 모서리. DOOR = (이름, 벽 위 점, 바깥 방향)
DOOR = []
def core(r, t, side):                                  # 덩어리 r의 길이 t 비율 자리에서 side(+1 깊이 끝 쪽, -1 시작 쪽) 벽 점과 바깥 방향(px)
    q = [np.array(p) for p in blds.rect(r)]; u = q[1] - q[0]; v = q[3] - q[0]; n = v / np.hypot(*v) * side; p = q[0] + u * t + (v if side > 0 else 0); return p, n
FRONT = {'101': -1, '102': -1, '104': -1, '105': 1, '107': 1, '108': 1, '110': 1, '111': 1, '113': 1, '114': 1, '115': 1, '116': 1, '117': -1}      # 현관(마당) 쪽
CORE_T = {'113': (.5, .68), '104': (.5, .5), '101': (.5, .5)}
TD = {'112': ((345, 912), (-.46, -.89)), '109': ((1290, 1255), (-.89, -.46)), '103': ((835, 2000), (.46, -.89)), '106': ((1612, 2420), (-.89, -.46))}
for k, (t, n, L) in blds.B.items():
    if t == 'P': continue
    for i, r in enumerate(L):
        if k == '115' and i == 2: continue
        p, n_ = core(r, CORE_T.get(k, (.5, .5))[min(i, 1)], FRONT[k]); DOOR.append((k, i, p, n_))
for k, (r0, r1_, r2) in {k: v[2] for k, v in blds.B.items() if v[0] == 'P'}.items():      # 타워: 계단실은 두 날개 사이, 긴 덩어리 반대쪽으로 열린다
    q = [np.array(p) for p in blds.rect(r0)]; u = (q[1] - q[0]) / np.hypot(*(q[1] - q[0])); v = (q[3] - q[0]) / np.hypot(*(q[3] - q[0])); c = np.mean([np.mean(blds.rect(r), axis=0) for r in (r1_, r2)], axis=0); o = np.mean(q, axis=0); s = 1 if (c - o) @ v > 0 else -1; a = np.mean(q, axis=0); m = (np.mean(blds.rect(r1_), axis=0) + np.mean(blds.rect(r2), axis=0)) / 2; e = max((np.array(p) - a) @ v * s for r in (r1_, r2) for p in blds.rect(r)); pu = (m - a) @ u; p = a + u * pu + v * s * (e - 14); DOOR.append((k, 0, p, v * s))
_dg = []
for k, i, p, n in DOOR:
    h = BASE[k]; a = p + n * 6; t = np.array((-n[1], n[0])); add('bld', Polygon(D_(a - t * 15 - n * 20, a + t * 15 - n * 20, a + t * 15 + n * 12, a - t * 15 + n * 12)).difference(FPU), h + .02, 'gran')
    s = a + n * 12; best = None                         # 가장 가까운 아스팔트까지 이어 준다(경사 1/5를 넘으면 계단)
    for g in np.radians(np.arange(-70, 71, 10)):
        d = np.array((n[0] * cos(g) - n[1] * sin(g), n[0] * sin(g) + n[1] * cos(g))); l = LineString(D_(s, s + d * 420)); x = l.intersection(ASPH.buffer(-.8).difference(FPU))
        if x.is_empty: continue
        L = l.project(Point(x.coords[0] if x.geom_type == 'LineString' else min((Point(q.coords[0]) for q in getattr(x, 'geoms', []) if q.geom_type == 'LineString'), key=lambda q: l.project(q)).coords[0]))
        if LineString(D_(s, s + d * 420)).interpolate(L * .5).buffer(1.2).intersects(FPU): continue
        if best is None or L * (1 + abs(g) * .5) < best[0]: best = (L * (1 + abs(g) * .5), L, d)
    if best is None: print('현관 길 없음', k, i); continue
    _, L, d = best; e = s + d * (L / KP); he = hp(drive, *e); _dg.append((k, i, round(L / S, 1), round(he - h, 1)))
    if L < 1: continue
    if abs(he - h) / L > .2:
        m = s + d * (L / KP) * .5; r = abs(he - h) / .27 * .5; q0 = s; q1 = s + d * min(L, max(L * .6, r)) / KP
        (stairs(tuple(e), tuple(q0), 4.6, he, h) if he < h else stairs(tuple(q0), tuple(e), 4.6, h, he)); add('path', LineString(D_(tuple(e), tuple(e + d * 6))).buffer(2.3, cap_style=2).difference(FPU), drive, 'paver')
    else: l = LineString(D_(tuple(s - d * 2), tuple(e + d * 4))); add('path', l.buffer(2.3, cap_style=2).difference(FPU), (lambda l, h, he: lambda x, z: h + (he - h) * np.clip(shapely.line_locate_point(l, shapely.points(x, z)) / l.length, 0, 1))(l, h, he), 'paver')
for k, g in FP.items(): add('bld', g.buffer(-.5, join_style=2), BASE[k] - .12, 'conc')
add('drive', ASPH.difference(FPU.buffer(1.0)), drive, 'asphalt')
# ── 지하주차장 입구 지붕 밑, 놀이터·운동장·마당 ──
YTN, YBG, YPL, YPZ = -23.6, -20.4, -19.6, -15.4
add('court', G_((452, 402), (560, 458), (440, 700), (327, 642)), YTN, 'courtv'); add('deck', G_((575, 212), (632, 236), (560, 388), (468, 366)), eo(470, 330) + .2, 'conc')
add('court', G_((600, 497), (725, 556), (680, 655), (548, 615)), YBG, 'courtg'); add('play', G_((729, 560), (858, 632), (795, 722), (668, 668)), YPL, 'rubber')
HALL, KID = G_((1000, 520), (1118, 575), (1068, 660), (942, 600)), G_((1335, 108), (1430, 148), (1382, 232), (1284, 190)); YH, YK = -16.2, -17.4
add('bld', HALL.buffer(-.3), YH - .1, 'conc'); add('bld', KID.buffer(-.3), YK - .1, 'conc')
add('play', Polygon([(D(950, 665)[0] + 7 * cos(t), D(950, 665)[1] + 5.4 * sin(t)) for t in np.linspace(0, 2 * pi, 20)[:-1]]), YH - .3, 'sand')
add('plaza', G_((1122, 645), (1250, 690), (1378, 752), (1330, 850), (1200, 800), (1035, 715), (1075, 668)), YPZ, 'clay')
add('play', G_((870, 1092), (935, 1125), (900, 1210), (835, 1180)), -12.6, 'rubberb'); add('play', G_((870, 1755), (980, 1800), (945, 1900), (800, 1845), (790, 1790)), -9.2, 'paver'); add('play', G_((820, 2395), (900, 2430), (860, 2490), (780, 2450)), -3.0, 'rubber')
add('hall', G_((945, 2275), (1085, 2340), (1055, 2410), (920, 2345)), -2.6, 'conc')
add('park', G_((880, 110), (905, 90), (960, 120), (940, 165), (890, 150)), eo(900, 80) - .3, 'paver')
_sec = ''
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    print('현관→마당(m, 높이차 raw)', _dg)
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran=(225, 225, 225), rubber=(200, 110, 80), rubberb=(90, 190, 190), pavg=(150, 150, 150), clay=(190, 150, 100), courtv=(90, 110, 100), courtg=(60, 120, 80), sand=(220, 200, 150), concp=(150, 150, 150)); k = .8; im = Image.new('RGB', (int(2300 * k), int(3050 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] + 200) * k, (P_(*p)[1] + 100) * k)
    for l, h, s, *_ in ROADS: [d.polygon([T(p) for p in q.exterior.coords], fill=(60, 60, 66)) for q in geoms(l.buffer(h + s, cap_style=2))]
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for n, g in FP.items(): d.polygon([T(p) for p in g.exterior.coords], fill=(190, 90, 70)); c = g.centroid; d.text(T((c.x, c.y)), f'{n} {BASE[n]}', fill=(255, 255, 255))
    for x in range(-100, 2050, 62):
        for y in range(-60, 2900, 44):
            if SITE.contains(Point(D(x, y))): d.text(T(D(x, y)), f'{hp(gha, x, y):.0f}', fill=(0, 0, 0))
            else: d.text(T(D(x, y)), f'{hp(outer, x, y):.0f}', fill=(190, 190, 120))
    im.save('/home/claude/w/zones.png')
