# 부지 바닥: 땅 삼각형 그물(TIN)과 바닥 종류별 다각형
from kit import *
UP = .25                                                  # 바닥은 길 높이보다 살짝 위(보도와 나란하게, raw)
class Tin:
    def __init__(s, zone, top=40, low=5, tol=.07, T=None):
        if T is not None: s.T = T; s.fin(); return
        b = zone.bounds; x0, z0 = floor(b[0] / top) * top, floor(b[1] / top) * top; L = [(x, z, top) for x in np.arange(x0, b[2] + top, top) for z in np.arange(z0, b[3] + top, top)]; out = []
        while L:
            A = np.array(L, float); k = shapely.intersects(zone, shapely.box(A[:, 0], A[:, 1], A[:, 0] + A[:, 2], A[:, 1] + A[:, 2])); A = A[k]
            if not len(A): break
            t = A[0, 2]; u = np.linspace(0, 1, 9); uu, vv = np.meshgrid(u, u); px = A[:, 0, None] + uu.ravel()[None] * t; pz = A[:, 1, None] + vv.ravel()[None] * t; h = H(px.ravel(), pz.ravel(), True).reshape(px.shape); a, b_, c, d = h[:, 0], h[:, 8], h[:, 72], h[:, 80]; U, V = uu.ravel()[None], vv.ravel()[None]; f = np.where(U >= V, a[:, None] + (b_ - a)[:, None] * U + (d - b_)[:, None] * V, a[:, None] + (d - c)[:, None] * U + (c - a)[:, None] * V); ok = (np.abs(f - h).max(1) < tol) | (t <= low + .01)
            for q, ha, hb, hc, hd in zip(A[ok], a[ok], b_[ok], c[ok], d[ok]): x, z = q[:2]; out += [((x, z, ha), (x + t, z, hb), (x + t, z + t, hd)), ((x, z, ha), (x + t, z + t, hd), (x, z + t, hc))]
            L = [(x + i * t / 2, z + j * t / 2, t / 2) for x, z, _ in A[~ok] for i in (0, 1) for j in (0, 1)]
        s.T = np.array(out); s.fin()
    def fin(s):
        s.P = shapely.polygons(s.T[:, :, :2]); s.tree = shapely.STRtree(s.P); x, z, h = s.T[..., 0], s.T[..., 1], s.T[..., 2]; D = (x[:, 1] - x[:, 0]) * (z[:, 2] - z[:, 0]) - (x[:, 2] - x[:, 0]) * (z[:, 1] - z[:, 0]); s.gx = ((h[:, 1] - h[:, 0]) * (z[:, 2] - z[:, 0]) - (h[:, 2] - h[:, 0]) * (z[:, 1] - z[:, 0])) / D; s.gz = ((h[:, 2] - h[:, 0]) * (x[:, 1] - x[:, 0]) - (h[:, 1] - h[:, 0]) * (x[:, 2] - x[:, 0])) / D; s.h0 = h[:, 0] - s.gx * x[:, 0] - s.gz * z[:, 0]
    def at(s, x, z):                                      # 바닥 높이(raw)
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); q, i = s.tree.query(shapely.points(x, z), predicate='intersects'); o = np.full(len(x), np.nan); o[q] = s.h0[i] + s.gx[i] * x[q] + s.gz[i] * z[q]; k = np.isnan(o)
        if k.any(): o[k] = H(x[k], z[k])
        return o
    def drape(s, M, mat, g, lift=UP, col=None, rot=0.):   # 다각형(raw)을 그물에 맞춰 깐다
        g = g.buffer(0); tw, th = TEX[mat][1]; V = []
        if g.is_empty: return
        for p in geoms(g, .3):
            shapely.prepare(p); i = s.tree.query(p, predicate='intersects'); inn = shapely.contains_properly(p, s.P[i]); V.append(np.c_[s.T[i[inn]].reshape(-1, 3)[:, :2], np.repeat(i[inn], 3)]); j = i[~inn]; C_ = shapely.intersection(s.P[j], p); parts, src = shapely.get_parts(C_, return_index=True); k = (shapely.get_type_id(parts) == 3) & (shapely.area(parts) > .02); col_ = [(q, j[w]) for q, w in zip(parts[~k], src[~k]) if shapely.get_type_id(q) == 7]
            for q, w in list(zip(parts[k], j[src[k]])) + [(r, w) for q, w in col_ for r in q.geoms if r.geom_type == 'Polygon' and r.area > .02]:
                rg = [np.array(q.exterior.coords)[:-1]] + [np.array(u.coords)[:-1] for u in q.interiors]; v = np.vstack(rg); ix = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rg]).astype(np.uint32)); V.append(np.c_[v[ix], np.full(len(ix), w)])
        V = np.vstack(V); i = V[:, 2].astype(int); y = s.h0[i] + s.gx[i] * V[:, 0] + s.gz[i] * V[:, 1] + lift; W = np.c_[X(V[:, 0]), Y(y), Z(V[:, 1])].reshape(-1, 3, 3); n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0])[:, 1]; W[n < 0] = W[n < 0][:, ::-1]; c, q = cos(rot), sin(rot); M.tris(mat, W, np.stack([(W[..., 0] * c - W[..., 2] * q) / tw, (W[..., 0] * q + W[..., 2] * c) / th], -1), col)
    def edge(s, M, mat, g, top=UP, down=1.6, col=None, inward=False):      # 부지 둘레 경계석
        for p in geoms(g, 1):
            p = shapely.geometry.polygon.orient(p, -1)
            for r in [p.exterior] + list(p.interiors):
                c = np.array(LineString(r.coords).segmentize(6).coords); h = s.at(c[:, 0], c[:, 1]); a = np.c_[X(c[:, 0]), Y(h + top), Z(c[:, 1])]; b = np.c_[X(c[:, 0]), Y(h - down), Z(c[:, 1])]; q = np.stack([b[:-1], b[1:], a[1:], a[:-1]], 1); M.quads(mat, q[:, ::-1] if inward else q, None, col)
_tf = os.path.join('/home/claude/w', 'tin.pkl')
if os.path.exists(_tf) and os.path.getmtime(_tf) > max(os.path.getmtime(os.path.join(HERE, f)) for f in ('ground.py', 'layout.py')): TIN = Tin(None, T=pickle.load(open(_tf, 'rb')))
else: TIN = Tin(SITE.buffer(3)); pickle.dump(TIN.T, open(_tf, 'wb'))
def gy(x, z): return float(Y(TIN.at(x, z)[0] + UP))       # 모델 높이(m)
def gys(P): P = np.asarray(P, float); return Y(TIN.at(P[:, 0], P[:, 1]) + UP)
# ── 바닥 나누기 ──
box_ = lambda *b: shapely.box(*b)
def sm_(g, r=3): return g.buffer(r, join_style=1).buffer(-2 * r, join_style=1).buffer(r, join_style=1)
PARK = Polygon([(1700, 1000), (1880, 1000), (1905, 1040), (1895, 1100), (1857, 1234), (2040, 1300), (2062, 1284), (2200, 1338), (2395, 1395), (2392, 1410), (2352, 1540), (2520, 1596), (2600, 1625), (2590, 1700), (2540, 1870), (2470, 2110), (2400, 2100), (2200, 2040), (2000, 1985), (1900, 1950), (1740, 1900), (1690, 1870)]).intersection(piece(2000, 1700))
ECO = piece(1400, 1900).buffer(0).intersection(Polygon([(980, 1600), (1300, 1540), (1720, 1700), (1700, 1870), (2000, 1985), (2470, 2130), (2725, 2210), (2660, 2560), (2660, 2850), (2400, 2850), (1600, 2480), (980, 2160)]).buffer(0)).difference(PARK)
WET = piece(2000, 900).intersection(Polygon([(1780, 1010), (1895, 1052), (2050, 1092), (2080, 1060), (2130, 1046), (2290, 1030), (2300, 1000), (2300, 700), (2235, 690), (2210, 660), (1900, 920)]))
POND = [max(geoms(cls_poly([3], q, 2.5)), key=lambda g: g.area) for q in (box_(1820, 1530, 2050, 1812), box_(2050, 735, 2275, 980))] + sorted(geoms(cls_poly([3], box_(1080, 1850, 1450, 2110), 1.6), 300), key=lambda g: -g.area)[:2]; MIRROR = Polygon([(2266, 1762), (2344, 1789), (2340, 1800), (2262, 1773)])
WHITE = cls_poly([4], PARK.union(ECO), .6, 25, .4)
def thin(g, w): t = g.buffer(-w, join_style=1).buffer(w * 1.08, join_style=1); return g.difference(t.buffer(.5)), t
_p = cls_poly([2], PARK, .8, 20); _pt, _pw = thin(_p, 11); _e = cls_poly([2], ECO.union(WET), .8, 20); _et, _ew = thin(_e, 8)
GIRTH = lambda g: unary_union([q for q in geoms(g, 14)])
PATH = GIRTH(_pt.union(_et)).buffer(.35, join_style=1)
LAWN = Polygon([(2020, 1560), (2110, 1572), (2180, 1610), (2170, 1690), (2155, 1715), (2110, 1722), (2050, 1712), (2030, 1650), (2012, 1630)]).buffer(6, join_style=1)      # 가족마당
FOUNT = Point(2390, 1789).buffer(33).union(Point(2362, 1790).buffer(26)).union(Polygon([(2405, 1770), (2480, 1790), (2476, 1806), (2398, 1808)]))      # 바닥분수 광장
STAGE = Polygon([(2286, 1842), (2322, 1858), (2308, 1908), (2270, 1896)]); SKATE = Polygon([(2448, 1617), (2465, 1612), (2517, 1632), (2525, 1648), (2512, 1672), (2498, 1676), (2446, 1656), (2438, 1640)])
COURT = dict(bad=Polygon([(2085, 1318), (2112, 1330), (2085, 1406), (2056, 1396)]), ten=Polygon([(2124, 1338), (2150, 1346), (2166, 1362), (2192, 1362), (2236, 1380), (2220, 1420), (2108, 1386)]), ten2=Polygon([(2106, 1390), (2160, 1404), (2148, 1432), (2094, 1412)]), gate=Polygon([(2160, 1404), (2196, 1416), (2190, 1444), (2148, 1432)]), multi=Polygon([(2242, 1380), (2288, 1396), (2262, 1464), (2222, 1446)]), jok=Polygon([(2304, 1414), (2342, 1426), (2334, 1458), (2300, 1446)]), bas=Polygon([(2296, 1456), (2336, 1470), (2312, 1532), (2278, 1516)]))
HORSE = Polygon([(1803, 1330), (1840, 1340), (1876, 1352), (1890, 1400), (1884, 1448), (1858, 1500), (1800, 1485)])      # 승마클럽 마당
PLAY = [Point(2070, 1912).buffer(26).union(Polygon([(2040, 1905), (2100, 1915), (2092, 1965), (2035, 1950)])), Point(2005, 1900).buffer(20), Point(2192, 1857).buffer(17), Point(2268, 1943).buffer(17)]
SUP = Polygon([(1690, 1925), (1740, 1915), (1880, 1955), (1960, 1985), (2380, 2115), (2460, 2145), (2720, 2205), (2668, 2400), (2660, 2560), (2655, 2810), (2560, 2860), (2450, 2800), (2380, 2700), (2290, 2580), (2230, 2500), (2160, 2440), (2050, 2420), (1960, 2350), (1850, 2340), (1690, 2230)])
PLANT = Polygon([(2225, 2115), (2460, 2190), (2452, 2240), (2530, 2290), (2570, 2330), (2570, 2380), (2670, 2425), (2664, 2560), (2660, 2780), (2560, 2835), (2460, 2790), (2395, 2690), (2330, 2590), (2290, 2530), (2200, 2420), (2210, 2320)]).intersection(piece(1400, 1900))      # 뚝도아리수정수센터(울타리 안은 단순하게만)
ECOB = unary_union([Polygon([(1700, 1935), (1735, 1925), (1865, 1965), (2130, 2085), (2210, 2125), (2195, 2280), (2150, 2300), (2030, 2305), (1955, 2295), (1775, 2208), (1790, 2110), (1720, 2100), (1690, 2070), (1692, 1990)])]).intersection(piece(1400, 1900))   # 곤충식물원·갤러리정원·옛 정수장 터
CAR = Polygon([(2464, 2182), (2620, 2212), (2600, 2290), (2574, 2340), (2560, 2322), (2525, 2292), (2455, 2246), (2450, 2215)]); BOT = Polygon([(2628, 2180), (2718, 2212), (2700, 2290), (2676, 2395), (2590, 2372), (2600, 2300)])
AVE = [(LineString([(2475, 2182), (2400, 2166)]), 5), (LineString([(2606, 2185), (2622, 2168)]), 8), (LineString([(2590, 2330), (2585, 2360), (2600, 2382), (2668, 2414)]), 8)]
CARD = unary_union([CAR] + [l.buffer(w) for l, w in AVE])
# 길 사이 좁은 땅(고속도로 중앙분리대·둑)
_rb = unary_union([r.line.buffer(r.w / 2 + r.sw) for r in (W1, W2, E1, E2, E3, N1, RWN, RWS, REN, REL, REE)]); _gapz = _rb.buffer(9).buffer(-9).difference(_rb)
P1 = piece(2000, 900); SCH = P1 and piece(1950, 1200); SCHOOL = Polygon([(1908, 1068), (1930, 1076), (2102, 1124), (2107, 1136), (2048, 1298), (2040, 1304), (1858, 1246), (1876, 1180), (1888, 1150)]).intersection(SITE); FIELD = Polygon([(1950, 1100), (2030, 1130), (2008, 1182), (1927, 1152)])
LOT = Polygon([(2318, 722), (2420, 716), (2436, 760), (2448, 900), (2334, 896)]); SPORT2 = Polygon([(2283, 690), (2395, 650), (2432, 640), (2436, 690), (2390, 700), (2286, 712)]); CULT = Polygon([(2306, 898), (2482, 898), (2492, 1004), (2310, 1010)]); SLOT = Polygon([(2130, 1034), (2330, 1012), (2492, 1004), (2494, 1020), (2330, 1040), (2140, 1052)]); SIDE = Polygon([(2262, 712), (2288, 712), (2296, 1000), (2280, 1010), (2272, 1008)]); CNG = Polygon([(2062, 812), (2110, 796), (2124, 830), (2118, 842), (2070, 872), (2042, 850)]); YARD = Polygon([(2136, 772), (2222, 692), (2254, 700), (2262, 738), (2216, 792), (2176, 806)])
HYUN = Polygon([(2130, 1062), (2145, 1050), (2290, 1044), (2372, 1090), (2386, 1112), (2380, 1128), (2130, 1142), (2122, 1120)]); HY3 = Polygon([(2240, 1150), (2352, 1146), (2352, 1180), (2330, 1220), (2250, 1205), (2234, 1190)])
GAL = Polygon([(2392, 1410), (2460, 1432), (2560, 1462), (2660, 1496), (2622, 1560), (2608, 1600), (2590, 1622), (2352, 1540)]).intersection(SITE)
if __name__ == '__main__':
    print('삼각형', len(TIN.T)); import time
    from PIL import ImageDraw
    im = Image.new('RGB', (1900, 2100), 'white'); d = ImageDraw.Draw(im); T_ = lambda c: [((x - 1000) * .92, (z - 560) * .87) for x, z in c]
    def dr(g, c):
        for p in geoms(g, .5): d.polygon(T_(p.exterior.coords), fill=c); [d.polygon(T_(i.coords), fill='#e8f0e0') for i in p.interiors]
    dr(SITE, '#ddd'); dr(ECO, '#8fb07a'); dr(PARK, '#7fa86a'); dr(WET, '#9ac080'); dr(_ew.union(_pw), '#b8d8a0'); dr(LAWN, '#a8d070'); dr(PATH, '#f0dcb0'); [dr(p, '#58a0d8') for p in POND + [MIRROR]]; dr(WHITE, '#ffffff'); dr(PLANT, '#c0c0e0'); dr(ECOB, '#d0c0a0'); dr(CARD, '#666'); dr(BOT, '#70c070'); dr(FOUNT, '#eee'); [dr(c, '#e09070') for c in COURT.values()]; dr(STAGE, '#a06040'); dr(SKATE, '#999'); dr(HORSE, '#caa070'); [dr(p, '#e8c080') for p in PLAY]
    for g, c in ((SCHOOL, '#9ab0d0'), (FIELD, '#30a040'), (LOT, '#888'), (SPORT2, '#c08060'), (CULT, '#ccc'), (SLOT, '#777'), (SIDE, '#dcc8a0'), (CNG, '#a0a0a0'), (YARD, '#b0b0a0'), (HYUN, '#a088a0'), (HY3, '#a088a0'), (GAL, '#d8c0b0')): dr(g.intersection(SITE), c)
    for x, z, w, h, r in []: pass
    im.save('/home/claude/w/site.png')
