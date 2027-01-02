# 땅 높이(길·둑·지하차도·무지개터널 언덕)와 블록(길로 나뉜 부지), 바닥 종류 다각형
from layout import *
import cv2, pickle
from scipy import ndimage as nd
# ── 만드는 범위 ──
_exp = [LineString([g(*p) for p in [(935.2, 1876.2), (971.6, 1844.4), (1007.7, 1813.4), (1044.0, 1782.3), (1079.5, 1750.6), (1114.2, 1717.8), (1148.6, 1684.5), (1183.8, 1651.8), (1219.8, 1619.6), (1255.0, 1586.8), (1289.7, 1553.4), (1325.1, 1520.9), (1360.7, 1488.7), (1395.4, 1456.1), (1429.9, 1423.5), (1464.7, 1391.0), (1499.5, 1358.1), (1533.3, 1324.0), (1566.3, 1289.0), (1598.7, 1253.0), (1629.9, 1215.9), (1660.2, 1178.2), (1690.3, 1140.6), (1720.1, 1102.9), (1749.2, 1064.7), (1778.3, 1026.7), (1807.2, 988.7), (1835.8, 950.4), (1865.0, 912.3), (1894.5, 874.3), (1924.3, 836.7), (1955.3, 800.2), (1987.8, 765.1), (2021.7, 731.3), (2056.7, 698.5), (2092.7, 666.9), (2130.2, 637.3), (2169.7, 610.5), (2211.0, 586.3), (2253.0, 562.9), (2295.8, 541.1), (2339.9, 522.0), (2385.0, 505.4), (2431.1, 491.5), (2477.4, 479.6), (2523.8, 468.8), (2570.6, 460.4), (2618.2, 453.9), (2665.7, 447.0)]])]      # 동부간선도로 북행 차로(tools/warp_jungnang이 놓는다)
BIG = Polygon([(1290, 1560), (1430, 1412), (1540, 1305), (1640, 1207), (1700, 1130), (1800, 1010), (1900, 870), (1980, 770), (2100, 660), (2250, 570), (2400, 505), (2560, 490), (2640, 487), (2700, 487), (2752, 490), (2768, 700), (2784, 900), (2800, 1100), (2815, 1120), (2828, 1300), (2850, 1540), (2862, 1700), (2850, 1860), (2800, 2080), (2780, 2200), (2760, 2260), (2740, 2400), (2722, 2476), (2800, 2530), (2900, 2580), (2996, 2606), (3040, 2618), (3068, 2634), (3065, 2652), (3051, 2682), (3025, 2733), (3004, 2778), (2983, 2815), (2975, 2833), (2967, 2851), (2958, 2867), (2946, 2880), (2930, 2888), (2890, 2892), (2860, 2946), (2820, 2972), (2600, 2916), (2500, 2899), (2440, 2885), (2380, 2862), (2330, 2838), (2290, 2806), (2200, 2766), (2000, 2664), (1800, 2576), (1600, 2490), (1400, 2402), (1240, 2322), (1120, 2262), (1100, 2168), (1000, 2120), (985, 2050), (1000, 1940), (1060, 1850), (1290, 1640)]).difference(_exp[0].buffer(12)).difference(LineString([g(2994.9, 2629.4), g(3154, 2689.8)]).buffer(14.9, cap_style=2)).difference(Polygon([g(*p) for p in [(2710, 430), (2870, 430), (2870, 550), (2748, 550), (2744, 538), (2710, 496)]])).buffer(0)      # 뒤: 그대로 두는 성덕정길 동쪽
BIG = max(geoms(BIG), key=lambda g: g.area)
DIST = Polygon([(1740, 1210), (1800, 1130), (1870, 1060), (1905, 1010), (1960, 950), (2060, 850), (2200, 715), (2330, 650), (2440, 610), (2780, 590), (2800, 1100), (2860, 1700), (2800, 2080), (2760, 2170), (2560, 2110), (2380, 2060), (2200, 2000), (2000, 1930), (1830, 1880), (1760, 1840), (1750, 1700), (1755, 1500)])      # 평평한 동네(-48)
GRADED = [r for r in R if r.mode == '' and r.f is not None]; DECKS = [r for r in R if r.mode == 'deck']; TUN = [r for r in R if r.mode == 'tunnel']
T4r = T4; NHILL = -40.4
class Cover:                                              # 굴 위를 덮는 땅: 길처럼 높이를 가진 띠
    def __init__(s, name, line, w, h): s.name, s.line, s.w, s.sw = name, line, w, 0; s.f = (lambda d: np.full(np.shape(d), float(h))) if np.isscalar(h) else h
def rn(r, d0, d1): return substring(r.line, d0, d1)
COV = [Cover('무지개터널 언덕', T4.line, 52, NHILL), Cover('지하차도 덮개 1', RNc.line, 24, -39.2), Cover('지하차도 덮개 1b', RSb.line, 24, -39.2), Cover('지하차도 덮개 2', substring(RNe.line, 0, RNe.d((1500, 1768))), 22, -39.9), Cover('응봉교교차로 굴 덮개', UB.line, 22, lambda d: np.interp(d, [0, 90, 260, 360, UB.L], [-38.6, -38.2, -38.8, -40.3, -40.7])),
       Cover('서울숲다리 밑길', LineString([(1812, 1828), (1772, 1886), (1744, 1925), (1700, 1965)]), 13, lambda d: np.interp(d, [0, 40, 70, 125, 180], [-48, -47.4, -47.2, -45, -41])), Cover('강변북로 밑 굴 어귀', substring(RSd.line, RSd.d((2178, 2655)), RSd.d((2200, 2688))), 14, -44.6)]
TUBES = [(T4, 0, T4.L, 7.6), (RNc, 0, RNc.L, 7.2), (RSb, 0, RSb.L, 7.2), (RNe, 0, RNe.d((1500, 1768)), 7.2), (UB, 0, UB.L, 6.9), (RSd, RSd.d((2178, 2655)), RSd.d((2310, 2809)), 7.0)]      # (길, 시작, 끝, 안쪽 높이 raw)
TRENCH = [(UA2, 0, UA2.L), (RNe, RNe.d((1500, 1768)), RNe.L), (RSd, 0, RSd.d((2178, 2655))), (RSd, RSd.d((2310, 2809)), RSd.L)]      # 지붕 없이 파인 자리
def extl(l, e): c = np.array(l.coords); a = c[0] - (c[1] - c[0]) / np.linalg.norm(c[1] - c[0]) * e; b = c[-1] + (c[-1] - c[-2]) / np.linalg.norm(c[-1] - c[-2]) * e; return LineString(np.vstack([a[None], c, b[None]]))
COVO = [c if c.name.startswith(('서울숲다리', '강변북로')) else Cover(c.name, substring(c.line, 6, c.line.length - 6), c.w, (lambda f: lambda d: f(np.asarray(d) + 6))(c.f)) for c in COV]      # 바깥 땅용: 입구에서 6 raw 들어간 데부터 덮는다(길 끝이 덮개를 따라 들리지 않게)
COVX = [Cover(c.name, extl(c.line, 7), c.w, (lambda f: lambda d: f(np.asarray(d) - 7))(c.f)) for c in COV]
RB = {id(r): r.line.buffer(r.w / 2 + r.sw + .6, cap_style=2, join_style=1) for r in GRADED + DECKS + TUN}
def base(x, z):                                           # 길이 없을 때의 땅
    p = shapely.points(x, z); b = nats(x, z); dd = shapely.distance(DIST, p); w = np.clip(1 - dd / 45, 0, 1); w = w * w * (3 - 2 * w); b = b * (1 - w) + D0 * w
    hw = unary_union([Road.buf(r, 9) for r in (W1, W2, E1, E2, E3, N1)]); q = np.clip(1 - shapely.distance(hw, p) / 26, 0, 1); return b * (1 - q) + np.where(x > 2420, -44.0, -45.0) * q
def H(x, z, inner=False):                                 # inner: 부지 바닥용(굴 입구 바로 앞까지 덮개 높이를 지킨다)
    x, z = np.asarray(x, float).ravel(), np.asarray(z, float).ravel(); p = shapely.points(x, z); b = base(x, z); n = len(x); best = np.full(n, 1e9); sw = np.zeros(n); sh = np.zeros(n); mx = np.zeros(n); ins = np.zeros(n, bool); hin = np.zeros(n); din = np.full(n, 9.)
    for r in (COVX if inner else COVO) + GRADED:
        bx = r.line.bounds; m = (x > bx[0] - 75) & (x < bx[2] + 75) & (z > bx[1] - 75) & (z < bx[3] + 75)
        if not m.any(): continue
        i = np.where(m)[0]; q = p[i]; d = shapely.distance(r.line, q); hw = r.w / 2 + r.sw + (2.2 if r in GRADED else 0); cov = isinstance(r, Cover); k = d < hw + 72; i, q, d = i[k], q[k], d[k]
        if not len(i): continue
        s = shapely.line_locate_point(r.line, q); hr = np.asarray(r.f(s), float); e = np.maximum(0, d - hw)
        if cov:                                           # 덮개는 끝에서 잘린다(굴 입구)
            a = (s > .01) & (s < r.line.length - .01); i, q, d, hr, e = i[a], q[a], d[a], hr[a], e[a]
            if not len(i): continue
        fall = np.maximum(7, (3.0 if cov else 2.3) * np.abs(hr - b[i])); w = np.clip(1 - e / fall, 0, 1); hit = e <= 0
        j = i[hit & (d < din[i])] if not cov else i[hit]; jj = hit & (d < din[i]) if not cov else hit
        if cov: ins[j] = True; hin[j] = hr[jj]; din[j] = -1 if inner else 8.9
        else: ins[j] = True; hin[j] = hr[jj]; din[j] = d[jj]
        v = w / (e + .8) ** 2; sw[i] += v; sh[i] += v * hr; mx[i] = np.maximum(mx[i], w)
    o = np.where(sw > 0, b + (sh / np.maximum(sw, 1e-9) - b) * mx, b); o = np.where(ins, hin, o)
    if inner:                                             # 다리 밑: 바닥이 상판보다 높아지지 않게 누른다
        for r in DECKS: d = shapely.distance(r.line, p); m = d < r.w / 2 + r.sw + 9; o[m] = np.minimum(o[m], r.f(shapely.line_locate_point(r.line, p[m])) - 3.3 + np.maximum(0, d[m] - r.w / 2 - r.sw - 1) * 1.1)
    return o
# ── 블록 ──
_cut = unary_union([r.line.buffer(r.w / 2 + r.sw + .35, cap_style=2, join_style=1) for r in GRADED] + [substring(r.line, a, b).buffer(r.w / 2 + 1.2, cap_style=2, join_style=1) for r, a, b in TRENCH] + [Point(j).buffer(4) for j in (JS, JE, JG, JD, JT, JX, JP)])
PIECES = sorted([g.buffer(-.4, join_style=2).buffer(.4, join_style=2) for g in geoms(BIG.difference(_cut), 30)], key=lambda g: -g.area); PIECES = [q for g in PIECES for q in geoms(g, 30)]
def piece(x, z): return next((g for g in PIECES if g.contains(Point(x, z))), None)
SITE = unary_union(PIECES); ALLB = BIG
CLS = cv2.imread(os.path.join(HERE, 'cls.png'), 0); CLS = np.zeros((6000, 5400), np.uint8) if CLS is None else CLS      # 지도 그림은 저장소에 두지 않는다 — 거기서 딴 윤곽만 polys.json에 남긴다
_PJ = os.path.join(HERE, 'polys.json'); _PC = json.load(open(_PJ)) if os.path.exists(_PJ) else {}
CX, CZ, CQ = 700, 250, .5
# 지도 글자가 길처럼 뽑힌 자리를 숲으로 되돌린다: (x0, x1, z0, z1)
for _b in [(1958, 2007, 1488, 1510), (1918, 1968, 1523, 1547), (1903, 1937, 1486, 1502), (1923, 1957, 1571, 1585), (2176, 2224, 1556, 1580), (2282, 2340, 1590, 1616), (2224, 2270, 1634, 1648), (2043, 2082, 1608, 1622), (2298, 2336, 1738, 1754), (1738, 1788, 1584, 1600), (1913, 1957, 1838, 1854), (1978, 2017, 1806, 1830), (1843, 1887, 1853, 1868), (2158, 2202, 1840, 1864), (2138, 2197, 1903, 1927), (2033, 2082, 1434, 1450), (1923, 1968, 1413, 1428), (1940, 1985, 1336, 1352), (2100, 2140, 930, 946), (2193, 2242, 938, 958), (2160, 2217, 886, 917), (2090, 2137, 1006, 1022), (1953, 1982, 1008, 1024), (1976, 2028, 1033, 1054), (1973, 2030, 905, 926), (2105, 2137, 1000, 1020)]:
    if _b == (2100, 2140, 930, 946): CLS[int((z0 := _b[2]) - CZ) * 2:int(_b[3] - CZ) * 2, int(_b[0] - CX) * 2:int(_b[1] - CX) * 2] = 3; continue
    for x0, x1, z0, z1 in (_b, ((_b[0] + _b[1]) / 2 - 8, (_b[0] + _b[1]) / 2 + 8, _b[2] - 17, _b[2])): CLS[int((z0 - CZ) / CQ):int((z1 - CZ) / CQ), int((x0 - CX) / CQ):int((x1 - CX) / CQ)] = 1
def cls_poly(k, within, smooth=1.2, amin=14, grow=0., hole=14):       # 그 종류의 바닥을 다각형으로
    import hashlib; key = hashlib.md5(repr((k, [round(v, 1) for v in within.bounds], round(within.area), smooth, amin, grow, hole)).encode()).hexdigest()[:12]
    if key in _PC: return shapely.from_wkt(_PC[key]).intersection(within)
    b = within.bounds; i0, i1, j0, j1 = int((b[1] - CZ) / CQ) - 4, int((b[3] - CZ) / CQ) + 5, int((b[0] - CX) / CQ) - 4, int((b[2] - CX) / CQ) + 5; i0, j0 = max(0, i0), max(0, j0); m = np.isin(CLS[i0:i1, j0:j1], k).astype(np.uint8); m = cv2.medianBlur(m * 255, 7); cs, hi = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hi is None: return Polygon()
    O, Hh = {}, {}; W_ = lambda c: [(CX + (j0 + q[0][0]) * CQ + .25, CZ + (i0 + q[0][1]) * CQ + .25) for q in c]
    for n, (c, h) in enumerate(zip(cs, hi[0])):
        if len(c) < 6: continue
        g = Polygon(W_(c)).buffer(0)
        if h[3] < 0: O[n] = g
        elif g.area > hole: Hh.setdefault(h[3], []).append(g)
    L = [g.difference(unary_union(Hh.get(n, []))) for n, g in O.items() if g.area > amin]; u = unary_union(L).simplify(.55).buffer(smooth, join_style=1).buffer(-2 * smooth, join_style=1).buffer(smooth + grow, join_style=1).simplify(.3).buffer(0)
    o = u.intersection(within); _PC[key] = shapely.to_wkt(shapely.set_precision(o, .1), rounding_precision=1); json.dump(_PC, open(_PJ, 'w')); return o
if __name__ == '__main__':
    print(len(PIECES), [round(g.area) for g in PIECES[:40]]); import time; t = time.time()
    gx, gz = np.meshgrid(np.arange(980, 3060, 5), np.arange(480, 2990, 5)); h = H(gx, gz).reshape(gx.shape); m = shapely.contains_xy(BIG, gx, gz); h[~m] = np.nan; print('초', time.time() - t, np.nanmin(h), np.nanmax(h))
    v = np.nan_to_num((h + 56) / 22 * 255, nan=0).clip(0, 255).astype(np.uint8); c = cv2.applyColorMap(v, cv2.COLORMAP_TURBO); c[~m] = 255; gy, gx_ = np.gradient(np.nan_to_num(h, nan=-48), 5); sh = np.clip(.8 + gx_ * .8 + gy * .8, .4, 1.3)[..., None]; c = np.clip(c * sh, 0, 255).astype(np.uint8); cv2.imwrite('/home/claude/w/H.png', cv2.resize(c, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
    w = np.zeros((int(2500 * .6), int(2100 * .6), 3), np.uint8) + 255; T_ = lambda p: (int((p[0] - 980) * .6), int((p[1] - 480) * .6)); rr = np.random.RandomState(3)
    for n, g in enumerate(PIECES): cv2.fillPoly(w, [np.array([T_(p) for p in g.exterior.coords])], tuple(int(q) for q in rr.randint(90, 250, 3))); q = g.representative_point(); cv2.putText(w, str(n), T_((q.x, q.y)), 0, .5, (0, 0, 0), 1)
    cv2.imwrite('/home/claude/w/P.png', w)
