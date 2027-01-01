# 땅 높이(raw)와 바닥 구역. natural.json = 새 길까지 놓은 게임의 땅 높이(4 raw 격자)
from layout import *
from layout import _i
_n = json.load(open(HERE + '/natural.json')); _G = np.array(_n['r']).reshape(_n['nz'], _n['nx'])
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
outer = nat; LIFT = .45
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# ── 기념관 좌표 (u 동쪽, v 남쪽, 미터). 원점 = 평화의광장 한가운데, 2.6° 기울어 있다 ──
AL = radians(2.6); CX, CY = 2891., 1178.
def UP(u, v): return CX + 4 * (u * cos(AL) + v * sin(AL)), CY + 4 * (-u * sin(AL) + v * cos(AL))
def UR(u, v): return D(*UP(u, v))
def U_(*q): return [UR(*p) for p in q]
UG = lambda *q: Polygon(U_(*q)).buffer(0)
UB = lambda u0, v0, u1, v1: UG((u0, v0), (u1, v0), (u1, v1), (u0, v1))
def UC(u, v, r, n=48, rv=None): rv = rv or r; return UG(*[(u + r * cos(i * 2 * pi / n), v + rv * sin(i * 2 * pi / n)) for i in range(n)])
def R2UV(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); q = np.stack([x - F_[0][2], z - F_[1][2]], -1) @ _i.T; a, b = (q[..., 0] - CX) / 4, (q[..., 1] - CY) / 4; return a * cos(AL) - b * sin(AL), a * sin(AL) + b * cos(AL)
PL, WL, TW = -39.5, -41.9, -40.7                          # 광장, 연못 물, 상징탑 마당 높이(LIFT 빼고)
_PAD = UB(-95, -152, 158, 74).intersection(MEM.buffer(-2)); _sb = unary_union([g.exterior for g in SITE])
def base(x, z):                                          # 언덕·연못을 빼고 본 땅
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); t = nat(x, z); P = shapely.points(x, z); inm = shapely.contains(MEM.buffer(1), P); h = t.copy()
    if inm.any():
        xi, zi = x[inm], z[inm]; ti = t[inm]; u, v = R2UV(xi, zi); L = np.interp(u, [-95, 93, 158], [PL, PL, -41.]); w = 1 - sm(shapely.distance(_PAD, P[inm]) / 46); w = np.where(v > 74, 1 - sm((v - 74) / 62), w); a = ti + (L - ti) * np.clip(w, 0, 1)
        ax = np.interp(v, [74, 79.9, 83.1, 117.9, 121, 124, 127, 130, 133, 150], [PL, PL, TW, TW, TW - .55, TW - .55, TW - 1.1, TW - 1.1, -42.4, -42.7]); k = 1 - sm((np.abs(u) - 27) / 9); k = np.where(v > 74, k, 0); k = k * (1 - sm((v - 133) / 8)); a = a + (ax - a) * k
        e = sm(shapely.distance(_sb, P[inm]) / 6); h[inm] = ti + (a - ti) * e
    return h
# ── 삼각지성당 언덕: 언덕길보다 높은 옹벽 위 땅(로드뷰로 본 옹벽 약 5m) ──
HT = -37.9
PLT = G_((1896, 2286), (1936, 2274), (2030, 2252), (2062, 2243), (2100, 2238), (2146, 2231), (2150, 2290), (2102, 2302), (2096, 2350), (2054, 2372), (2018, 2420), (1990, 2428), (1950, 2418), (1926, 2436), (1880, 2402), (1850, 2370), (1862, 2340), (1890, 2325)).difference(RB.buffer(.6))
PLT = max(geoms(PLT), key=lambda g: g.area)
RAMP = [D(*p) for p in ((1890, 2560), (1952, 2516), (1984, 2474), (1972, 2424))]; RL = LineString(RAMP); RP = RL.buffer(3.2, cap_style=2, join_style=1).difference(PLT).difference(RB.buffer(.2)); RP = max(geoms(RP), key=lambda g: g.area)
_r0 = float(nat(*RAMP[0])[0])
def rampf(x, z): t = shapely.line_locate_point(RL, shapely.points(x, z)) / RL.length; return _r0 + (HT - _r0) * np.clip((t - .04) / .94, 0, 1)
# 계단: (위 두 점, 아래 두 점, 위 높이, 아래 높이)
def _st(a, b, w, ht, hb): a, b = np.array(D(*a)), np.array(D(*b)); d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0])) * w / 2; return (tuple(a + n), tuple(a - n), tuple(b - n), tuple(b + n), ht, hb)
_h = lambda *p: float(nat(*D(*p))[0])
STAIR = [_st((2048, 2292), (2038, 2251), 4.2, HT, _h(2038, 2251)), _st((1908, 2310), (1896, 2274), 4.4, HT, _h(1896, 2274))]
ax = lambda u, v0, v1, h0, h1: (UR(-u, v0), UR(u, v0), UR(u, v1), UR(-u, v1), h0, h1)
AST = [ax(18, 80, 83, PL, TW), ax(20, 118, 121, TW, TW - .55), ax(23, 124, 127, TW - .55, TW - 1.1), ax(27, 130, 133, TW - 1.1, -42.4)]
STP = [Polygon(s[:4]).buffer(.05) for s in STAIR + AST]; STU = unary_union(STP)
# ── 연못 ──
CIRC = UC(0, 0, 42.4); AMP = UC(0, 0, 48.6)
PW = UG((-88.8, 6), (-62.2, 6), (-62.2, 24), (-42, 24), (-36, 18), (-12.6, 40), (-12.6, 70), (-88.8, 70)).difference(CIRC); PE = UG((89.5, 2), (72.5, 2), (72.5, 20), (72, 24), (42, 24), (36, 18), (12.6, 40), (12.6, 70), (89.5, 70)).difference(CIRC)
PN = UG((-88.8, -33), (-84, -34), (-80, -24), (-73.5, -14), (-73.5, 2.4), (-88.8, 2.4)); PNE = UG((89.5, -38), (86, -38), (84, -26), (73.5, -14), (73.5, -1.6), (89.5, -1.6)); POOL = UB(-10, -56, 10.6, -46)
PONDS = unary_union([PW, PE, PN, PNE])
# ── 종합 ──
def ghv(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); h = base(x, z); m = shapely.contains(PLT, P); h[m] = HT; m = shapely.contains(RP, P); h[m] = rampf(x[m], z[m]) if m.any() else 0; m = shapely.contains(PONDS, P); h[m] = WL; return h + LIFT
gh = lambda x, z: float(ghv(x, z)[0])
gha = ghv
# ── 바닥 구역: (재질, 모양). 먼저 넣은 것이 위 ──
ZN = []
def zone(m, g): ZN.append((m, g if g.is_valid else g.buffer(0)))
HS = json.load(open(HERE + '/houses.json'))
for h in HS:
    g = Polygon(D_(*h['p'])).buffer(0); g = g.difference(RB.buffer(.35)); q = geoms(g, 6); h['g'] = max(q, key=lambda t: t.area) if q else None
HS = [h for h in HS if h['g'] is not None and h['g'].area > 9]
TOWN = unary_union([g for g in SITE if g is not MEM])
ring = lambda g, r: g.buffer(r).difference(g)
zone('water', PONDS)
zone('grass', UB(-61, -52, -15, -3.6).difference(UC(0, 0, 44)).difference(UB(-12, -60, 12, -30))); zone('grass', UB(15, -52, 61, -5).difference(UC(0, 0, 44)))
zone('grass', UG((-61, 5), (-44, 5), (-40, 20), (-43, 23), (-61, 23))); zone('grass', UG((61, 3), (44, 3), (40, 20), (43, 23), (61, 23)))
# 앞뜰: 잔디와 굽은 길
LENS = UC(0, 101, 50, 64, 16.5); RINGE = UC(0, 102, 21.5, 48, 11)
arc = lambda P, w: LineString(U_(*P)).buffer(w, cap_style=2)
def qb(a, b, c, n=24): return [tuple(p) for p in bez(a, b, c, n)]
ARCS = [arc(qb((-92, 86), (-12, 121), (-62, 116)), 2.6), arc(qb((-92, 143), (-18, 82), (-62, 92)), 2.8), arc(qb((12, 121), (88, 82), (60, 116)), 2.6), arc(qb((18, 82), (92, 138), (64, 94)), 2.8)]
AXIS = UG((-18, 72), (18, 72), (18, 84), (16, 112), (16, 118), (20, 118), (20, 124), (23, 124), (23, 130), (27, 130), (27, 134), (36, 136), (40, 150), (-42, 150), (-38, 136), (-27, 134), (-27, 130), (-23, 130), (-23, 124), (-20, 124), (-20, 118), (-16, 118), (-16, 112), (-18, 84))
zone('gran', RINGE); zone('plaza', AXIS); [zone('gran', a) for a in ARCS]
zone('slate', LENS)
zone('gran', UC(-93, 101, 10)); zone('gran', UC(85, 104, 4.4)); zone('gran', UC(76, 104, 4.2))
zone('redb', UG((-106, 76), (-18, 76), (-18, 79.5), (-106, 79.5))); zone('redb', UG((18, 76), (100, 76), (100, 79.5), (18, 79.5))); zone('redb', ring(UC(-93, 101, 10), 5)); zone('redb', UG((92, 76), (96, 76), (100, 140), (96, 140)))
zone('grass', UG((-112, 80), (100, 78), (105, 146), (-112, 146)))
# 야외전시장
for q in ((95, -58, 118.5, -32), (95, -5, 103, 30), (106, -5, 118, 30), (96, 30.5, 117.5, 47), (97, 47, 117.5, 67)): zone('grass', UB(*q).difference(unary_union([UC(104.6, 12.4, 6.6), UC(103.6, 38.4, 6.4), UC(102.8, 61.4, 6.2)])))
for c in ((104.6, 12.4, 6.6), (103.6, 38.4, 6.4), (102.8, 61.4, 6.2)): zone('beig', UC(*c).difference(UC(c[0], c[1], c[2] - 2.2))); zone('grass', UC(c[0], c[1], c[2] - 2.1))
for v0, v1 in ((-61, -34.5), (-31, -7.5), (-3.5, 41), (45, 92), (92, 132)): zone('grass', UB(122.5, v0, 157, v1))
zone('grass', UC(122, -143, 11, 8, 7.5).difference(UC(122, -143, 3, 8, 2.2))); zone('gran', UC(122, -143, 12.4, 8, 8.8))
# 어린이박물관 앞 놀이마당
KID = UG((99.5, -120), (110, -131.5), (132, -131.5), (143, -121), (151, -120), (151, -84), (112, -84), (99.5, -97)); zone('tealp', UC(122, -107, 13, 10)); zone('bluep', UC(122, -107, 16, 10).difference(UC(122, -107, 13, 10))); zone('orang', KID)
zone('beig', UB(83, -141, 97, -113)); zone('redb', UB(84, -87, 94, -77))
# 주차장·차 마당
LOT1 = G_((2175, 505), (2500, 492), (2512, 660), (2506, 690), (2172, 700)); LOT2 = G_((2176, 960), (2300, 958), (2292, 1060), (2186, 975)); LOT3 = G_((2178, 1000), (2285, 1082), (2292, 1160), (2300, 1330), (2322, 1380), (2330, 1462), (2182, 1470)); LOT4 = G_((2312, 1000), (2346, 1000), (2350, 1150), (2318, 1160))
CAR = unary_union([LOT1, LOT2, LOT3]); zone('asph', CAR)
zone('redb', G_((2506, 690), (2610, 700), (2612, 820), (2512, 830)))
zone('dirt', G_((2146, 490), (2174, 490), (2174, 965), (2164, 900)).union(G_((2120, 470), (2146, 470), (2166, 1000), (2176, 1480), (2130, 1480), (2112, 1060))))
zone('soil', UG((-88, -190), (160, -190), (160, -152), (100, -152), (96, -144), (20, -144), (20, -182), (-20, -182), (-20, -144), (-88, -144))); zone('soil', G_((2470, 560), (2590, 500), (2800, 470), (2800, 590), (2560, 600), (2530, 690), (2520, 660)))
zone('soil', UG((-112, -42), (-91, -42), (-91, -20), (-112, -20))); zone('soil', UB(99, -88, 113, -62)); zone('soil', UB(132, -86, 156, -66)); zone('soil', UB(-91, -60, -74, -34)); zone('soil', UB(74, -60, 90, -40))
zone('conc', G_((2176, 1478), (2390, 1478), (2432, 1560), (2440, 1745), (2350, 1745), (2176, 1560)))
# ── 동네 ──
ALLEY = [([(1902, 490), (1946, 755)], 2.2), ([(1962, 790), (1990, 910), (2010, 1000), (2030, 1138)], 2.2), ([(1918, 612), (1995, 600)], 2.0), ([(1995, 600), (2022, 742)], 2.0), ([(1972, 1137), (2030, 1138), (2050, 1152), (2062, 1194)], 2.0), ([(1998, 1262), (2102, 1264)], 2.0), ([(1055, 1232), (1110, 1252), (1300, 1318), (1495, 1390)], 2.6), ([(1012, 1122), (998, 1196), (1055, 1234)], 2.4), ([(1835, 1890), (1846, 1940)], 1.7), ([(1912, 1800), (1938, 1905)], 1.9), ([(1902, 1950), (1925, 2010), (1955, 2056)], 1.7), ([(1997, 1920), (2022, 1985), (2040, 2030), (2018, 2062)], 1.7), ([(2022, 1985), (2110, 1955)], 1.6), ([(2085, 1880), (2130, 1985), (2200, 2050), (2262, 2110)], 1.9), ([(2262, 2110), (2340, 2105)], 1.8), ([(1980, 2130), (1968, 2150), (1985, 2235)], 1.7), ([(2042, 2130), (2056, 2212)], 1.7), ([(1895, 2198), (1904, 2260)], 1.7), ([(1660, 2175), (1732, 2186), (1728, 2214)], 1.8), ([(1642, 2462), (1706, 2466)], 1.7), ([(2150, 2222), (2158, 2286)], 1.6), ([(1645, 2280), (1700, 2300), (1745, 2260)], 1.8), ([(1855, 2510), (1912, 2462)], 1.7)]
AL_ = unary_union([LineString(D_(*p)).buffer(w, cap_style=2, join_style=1) for p, w in ALLEY])
PARKLOT = G_((1290, 2250), (1400, 2140), (1432, 2105), (1428, 2255), (1375, 2302), (1478, 2395), (1470, 2505), (1452, 2510), (1440, 2625), (1180, 2640), (1000, 2640), (1160, 2410)).difference(unary_union([h['g'].buffer(1) for h in HS]))
GREENP = G_((2166, 1772), (2200, 1740), (2330, 1822), (2392, 1852), (2352, 1988), (2308, 1988), (2232, 1905), (2176, 1842)).intersection(TOWN)      # 삼각지어린이공원
ISL_N = G_((1540, 1345), (1660, 1240), (1745, 1120), (1772, 1180), (1745, 1262), (1640, 1300)).intersection(unary_union(SITE)); ISL_E = G_((1885, 1180), (1960, 1230), (1990, 1400), (2060, 1540), (1900, 1400), (1850, 1290)).intersection(unary_union(SITE)); ISL_S = G_((1680, 1590), (1800, 1420), (1990, 1570), (1800, 1575)).intersection(unary_union(SITE)); ISL_W = G_((1560, 1330), (1660, 1360), (1680, 1440), (1600, 1560), (1606, 1420)).intersection(unary_union(SITE))
ZT = []
zone('grass', WBANK)
zone('tealp', G_((2228, 1850), (2290, 1858), (2296, 1920), (2262, 1950), (2222, 1900)).buffer(-1)); zone('soil', GREENP)
for g in (ISL_N, ISL_S, ISL_W, ISL_E): zone('grass', g.buffer(-1.2))
zone('asph', AL_); zone('asph', PARKLOT); zone('asph', G_((1800, 1735), (1940, 1738), (1990, 1690), (2040, 1690), (2030, 1740), (1940, 1745)).union(G_((1936, 1665), (2020, 1660), (2020, 1740), (1910, 1740)))); zone('asph', G_((1540, 1985), (1640, 1990), (1640, 2085), (1440, 2080), (1480, 2030))); zone('conc', G_((1430, 2260), (1620, 2262), (1612, 2310), (1540, 2322)))
YARD = G_((1148, 1352), (1282, 1468), (1172, 1612), (1034, 1492)); zone('sand', YARD)
zone('asph', G_((1100, 1540), (1175, 1620), (1082, 1680), (1040, 1700), (1000, 1660))); zone('asph', G_((1352, 1362), (1470, 1420), (1440, 1470), (1390, 1440)))
zone('grass', G_((1120, 1265), (1160, 1255), (1480, 1400), (1465, 1420), (1350, 1362), (1240, 1310))); zone('soil', G_((1016, 1400), (1060, 1500), (1020, 1560), (960, 1640), (925, 1620), (1000, 1470)))
APT1 = G_((1280, 560), (1560, 530), (1620, 740), (1560, 830), (1480, 838), (1330, 812), (1240, 720), (1240, 640)); zone('soil', G_((1595, 560), (1700, 560), (1720, 850), (1750, 1000), (1700, 1100), (1600, 1170), (1560, 1170), (1640, 1000), (1660, 830)).intersection(unary_union(SITE))); zone('redb', G_((1240, 540), (1700, 500), (1700, 560), (1240, 590))); zone('soil', G_((1290, 700), (1430, 740), (1480, 820), (1400, 830), (1270, 760)))
zone('asph', G_((1012, 880), (1060, 720), (1160, 690), (1230, 780), (1400, 870), (1480, 870), (1440, 905), (1330, 880), (1180, 800), (1110, 860), (1050, 890)))
zone('redb', G_((900, 950), (1480, 1140), (1600, 1180), (1560, 1100), (1380, 1020), (940, 900))); zone('grass', G_((900, 690), (1000, 620), (1060, 620), (940, 760), (920, 900), (905, 900)))
zone('soil', PLT.intersection(G_((1995, 2380), (2110, 2300), (2110, 2440), (1990, 2440)))); zone('soil', G_((1985, 2420), (2060, 2370), (2110, 2300), (2170, 2290), (2240, 2420), (2240, 2560), (2160, 2640), (2100, 2640), (2060, 2580), (2010, 2510)).difference(PLT).difference(RP)); zone('redb', PLT.intersection(G_((1900, 2390), (1985, 2395), (1990, 2430), (1900, 2440))))
for g in SITE: zone('plaza' if g is MEM else 'paver' if g.area > 60000 else 'conc', g)
DOM = [(PONDS, lambda x, z: np.full(np.shape(x), WL + LIFT)), (PLT, lambda x, z: np.full(np.shape(x), HT + LIFT)), (RP, lambda x, z: rampf(x, z) + LIFT), (None, lambda x, z: base(x, z) + LIFT)]
def tiles(cell=9):
    up = Polygon(); O = unary_union(SITE).difference(STU).difference(UC(0, 0, 41.8, 72)); oth = unary_union([d[0] for d in DOM[:3]])
    for m, g in ZN:
        v = g.intersection(O).difference(up).buffer(-.02).buffer(.02); up = unary_union([up, g.buffer(.001)])
        for dg, f in DOM:
            w = v.intersection(dg) if dg is not None else v.difference(oth)
            if w.is_empty or w.area < .3: continue
            b = w.bounds; q = shapely.prepared.prep(w); T = []; flatd = dg is not None and dg is not RP; c_ = 60 if flatd else cell
            for i in range(floor(b[0] / c_), floor(b[2] / c_) + 1):
                for j in range(floor(b[1] / c_), floor(b[3] / c_) + 1):
                    c = box(i * c_, j * c_, (i + 1) * c_, (j + 1) * c_)
                    if not q.intersects(c): continue
                    for p in geoms(c if q.contains(c) else w.intersection(c), .02): T += [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]
            if T: yield m, np.array(T, float)[:, :, :2], f
