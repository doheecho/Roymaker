# 동대문종합시장·흥인지문 블록 배치: 길·부지·구역·건물 윤곽. 좌표는 게임 raw(실제 1m = 1.56), 높이도 raw(우리집 = 0).
# 윤곽은 사용자 스카이뷰를 게임 좌표로 펴서 땄다(네이버 위성과 1 raw, 카카오 좌표와 3 raw 안쪽으로 일치).
# 읽기 편하게 N(...)은 부호를 뗀 값으로 적는다: N((2100, 2160)) = (-2100, -2160)
import json, os, re, sys, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); sys.path.append(os.path.join(HERE, '../make_ddp'))
S = 1.56; OX, OZ = -2080.0, -2780.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
N = lambda *q: [(-float(a), -float(b)) for a, b in q]
PG = lambda *q: Polygon(N(*q)).buffer(0)
LN = lambda *q: LineString(N(*q))
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
R1 = lambda p: tuple(float(round(float(v), 1)) for v in p)
geoms = lambda g, a=1.0: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
big = lambda g: max(geoms(g, 0), key=lambda q: q.area)
def smooth(p, r=3): return p.buffer(-r).buffer(2 * r).buffer(-r)
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['g']).reshape(_n['nz'], _n['nx'])      # 만들기 전 게임 땅(청계천 둘레 땅 포함)
A1 = lambda v: np.atleast_1d(np.asarray(v, float))
def nat(x, z): return map_coordinates(_G, [(A1(z) - _n['z0']) / _n['c'], (A1(x) - _n['x0']) / _n['c']], order=1, mode='nearest')
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
class Road:                                             # 마디를 매끈한 2차 곡선 토막으로. H = {마디 번호: 높이(None = 지금 땅)}
    def __init__(s, name, nodes, w, sw, lanes, H, ex='', out=True, segs=None):
        s.name, s.w, s.sw, s.lanes, s.ex, s.out = name, w, sw, lanes, ex, out; P = [np.array(p, float) for p in nodes]
        if segs: s.segs = segs
        elif len(P) == 2: s.segs = [(R1(P[0]), R1(P[1]), None)]
        else: m = [P[0]] + [(P[i] + P[i + 1]) / 2 for i in range(1, len(P) - 2)] + [P[-1]]; s.segs = [(R1(m[i]), R1(m[i + 1]), R1(P[i + 1])) for i in range(len(m) - 1)]
        pt = [np.array([bz(a, b, c if c else (np.array(a) + b) / 2, t) for t in np.linspace(0, 1, 16)]) for a, b, c in s.segs]
        s.line = LineString(np.vstack([q[(0 if i == 0 else 1):] for i, q in enumerate(pt)])); s.L = s.line.length
        s.f = PchipInterpolator([s.line.project(Point(P[k])) for k in H], [float(nat(*P[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0.): return s.line.buffer(s.w / 2 + s.sw + m)
    def car(s, m=0.): return s.line.buffer(s.w / 2 + m)
# ── 길 ──
J = (-2094.9, -2908.7)                                  # 흥인지문 교차로
JW0, JW1, JW2 = (-2540.8, -2865.0), (-2414.5, -2868.7), (-2273.3, -2872.7); JE1, JE2, JE3 = (-1928.3, -2959.8), (-1836.1, -2985.1), (-1605.4, -3048.3)
CG = (-2011.4, -2657.8); CGW = (-2405.2, -2641.5); C46 = (-1958.5, -2658.4)
hC = -38.7                                              # 교차로 높이(수치표고의 낙산 자락이 큰길까지 번져 7m 솟아 있던 것을 편다)
R_JW = Road('종로 서', [JW0, JW1, JW2], 36, 8, 8, {0: None, 1: None, 2: -39.2}, segs=[(JW0, JW1, None), (JW1, JW2, None)])
R_JB = Road('종로', [JW2, J], 38, 8, 8, {0: -39.2, 1: hC}, segs=[(JW2, J, (-2168.5, -2875.2))])
R_JE = Road('종로 동', [J, JE1, JE2], 36, 4, 8, {0: hC, 1: -38.8, 2: -39.0}, segs=[(J, JE1, (-2022, -2944)), (JE1, JE2, None)])
R_JF = Road('종로 창신', [JE2, JE3], 36, 8, 8, {0: -39.0, 1: None})
R_Y = Road('율곡로', [J, (-2064, -2832), (-2034, -2770), (-2016, -2715), CG], 48, 6, 10, {0: hC, 1: -39.2, 2: -39.8, 4: None})
R_YN = Road('율곡로 북', [J, (-2608.3, -3622.4)], 28, 6, 4, {0: hC, 1: None}, segs=[(J, (-2608.3, -3622.4), (-2369, -3255.4))])
_l = R_YN.line; _q = [float(nat(*_l.interpolate(d).coords[0])[0]) for d in (190, 240)]; R_YN.f = PchipInterpolator([0, 70, 190, 240, 2000], [hC, hC + 1.1, _q[0], _q[1], _q[1]])
R_40 = Road('종로40길', [JW1, (-2412.5, -2790), CGW], 10, 3, 2, {0: None, 1: None, 2: None}, 'oneway: 1, ')
R_46 = Road('종로46길', [JE2, (-1845.5, -2935), (-1850, -2895), (-1868, -2862), (-1894, -2814), (-1917, -2776), (-1943, -2731), C46], 9, 2.5, 2, {0: -39.0, 2: -39.1, 4: None, 6: None, 7: None}, 'oneway: 1, ')
P44 = R1(R_46.segs[2][1]); R_44 = Road('종로44길', [P44, (-1916.5, -2859.5)], 7, 1.5, 2, {0: None, 1: None})
R_CN = Road('청계천로', [CGW, (-2275.6, -2646.9), (-2144.4, -2655.7), CG, (-1888.4, -2659.3), (-1811.6, -2661.6)], 12, 5.6, 2, {0: None, 1: None, 2: None, 3: None, 4: None, 5: None}, out=False, segs=[(CGW, (-2275.6, -2646.9), None), ((-2275.6, -2646.9), (-2144.4, -2655.7), None), ((-2144.4, -2655.7), CG, (-2077.8, -2659.6)), (CG, C46, (-1984, -2657.2)), (C46, (-1888.4, -2659.3), (-1925, -2657.4)), ((-1888.4, -2659.3), (-1811.6, -2661.6), None)])
ROADS = [R_JW, R_JB, R_JE, R_JF, R_Y, R_YN, R_40, R_46, R_44, R_CN]
HR = [R_JW, R_JB, R_JE, R_JF, R_Y, R_YN, R_46]           # 높이를 새로 정하는 길
FALL = {'율곡로 북': 46, '종로 동': 40, '종로': 34}; ENDS = [(JW1, 60), (JE3, 150), (CG, 26), (C46, 30)]
def blend(x, z):
    x, z = A1(x), A1(z); P = shapely.points(x, z); n = nat(x, z); num = den = 0; W = np.zeros(x.shape)
    for r in HR:
        q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w
        k = sm(1 - (d - 1.5) / FALL.get(r.name, 14))
        if r is R_YN: k = k * sm(1 - (shapely.line_locate_point(r.line, P) - 120) / 110)
        W = np.maximum(W, k)
    for (a, b), r in ENDS: W = W * sm((np.hypot(x - a, z - b) - 6) / r)
    W = W * sm((-2672 - z) / 14) * (x > -2414)          # 청계천로 둘레는 청계천 땅 자료를 그대로 쓴다
    return n + (num / den - n) * W, W
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
outer = lambda x, z: blend(x, z)[0]
OUT = lambda x, z: outer(x, z) + .45                    # 보도 윗면
# ── 부지 = 길 보도 안쪽 전부 ──
def _c(r, a=None, b=None): L = np.array(r.line.coords); return L if a is None else L[::-1]
def ring(*L): return Polygon(np.vstack(L)).buffer(0)
_cut = unary_union([r.buf() for r in ROADS]).buffer(.02)
def cl(g): return Polygon(big(g.buffer(-1.5).buffer(1.5)).exterior.simplify(.12))
_cn = np.array(R_CN.line.coords); _i = int(np.argmin(np.hypot(*(_cn - CG).T))); _j = int(np.argmin(np.hypot(*(_cn - C46).T))); jw = np.array([JW1, JW2])
SITE_A = cl(ring(jw, _c(R_JB), _c(R_Y), _cn[:_i + 1][::-1], _c(R_40, 1)).difference(_cut))      # 종합시장·JW메리어트·앞 공원
SITE_B = cl(ring(_c(R_JE), _c(R_46), _cn[_i:_j + 1][::-1], _c(R_Y, 1)).difference(_cut))        # 흥인지문·상가
AREAS = [SITE_A, SITE_B]; SITE = unary_union(AREAS)
# ── 사용자 GLB 자리(장소 줄에 그대로 적는다) ──
MK = dict(id=545, x=-2258., z=-2757., rot=3.2, s=1.2, sy=1.6, y=-39.15)      # 종합시장: 가로 1.2배(그대로), 높이만 실제에 맞춤
GT = dict(id=526, x=-2028., z=-2878., rot=9., s=1.95, sz=2.5, sy=1.75, y=-38.45)
def loc(p, q):                                          # GLB 좌표 → raw
    t = radians(p['rot']); a, b = q[0] * p['s'], q[1] * p.get('sz', p['s']); return (p['x'] + a * cos(t) + b * sin(t), p['z'] - a * sin(t) + b * cos(t))
MKF = Polygon([loc(MK, q) for q in ((-118, -72), (66, -74), (91, -71), (101, -60), (106, -40), (109, -10), (109, 10), (105, 34), (102, 60), (95, 71), (8, 73), (-12, 73), (-114, 71), (-116, 28))])
# ── 호텔 앞 공원 ──
GA = [PG((2133, 2829), (2112, 2833), (2100, 2827), (2097, 2818), (2104, 2805), (2103, 2798), (2110, 2792), (2119, 2796), (2123, 2810), (2129, 2824)), PG((2100, 2812), (2094, 2812), (2088, 2796), (2080, 2782), (2083, 2778), (2093, 2784), (2102, 2795)),
      PG((2092, 2770), (2083, 2776), (2070, 2767), (2064, 2757), (2081, 2753), (2077, 2735), (2087, 2735), (2085, 2748), (2087, 2760)), PG((2107, 2733), (2090, 2736), (2080, 2737), (2072, 2723), (2068, 2714), (2073, 2712), (2068, 2703), (2068, 2695), (2085, 2690), (2103, 2690), (2110, 2700), (2110, 2712))]
CIR = Polygon([(-2097.5 + 11 * cos(t), -2751 + 14.5 * sin(t)) for t in np.linspace(0, 2 * pi, 28, endpoint=False)])
GS = PG((2068, 2770), (2060, 2763), (2054, 2750), (2049, 2735), (2047, 2715), (2047, 2700), (2053, 2700), (2055, 2722), (2058, 2742), (2063, 2756))      # 길가 화단
EX9 = ((-2134, -2849.5), (22, 8.5), 12, 4.6); EX8 = ((-2070.5, -2744.5), (6.5, 20), 12, 5.6); EXS = ((-2052, -2691.5), (14, -7.5), 7.5, 3.4)      # 출입구: 가운데, 방향, 반길이, 반폭(raw)
# ── 흥인지문 둘레 ──
GR = PG((2050, 2911), (2041, 2915), (2015, 2918), (2000, 2923), (1985, 2921), (1976, 2912), (1967, 2898), (1963, 2884), (1966, 2870), (1978, 2850), (1995, 2838), (2010, 2834), (2028, 2833), (2036, 2840), (2040, 2855), (2043, 2872), (2047, 2882), (2050, 2895))
GB = [PG((1968, 2931), (1903, 2948), (1894, 2932), (1885, 2927), (1891, 2917), (1905, 2900), (1914, 2892), (1924, 2887), (1925, 2898), (1928, 2905), (1940, 2910), (1950, 2906), (1955, 2912), (1960, 2920)), PG((1951, 2888), (1930, 2885), (1919, 2880), (1923, 2867), (1938, 2862), (1952, 2872)),
      PG((1962, 2850), (1955, 2857), (1946, 2855), (1944, 2847), (1953, 2833), (1969, 2812), (1976, 2800), (1990, 2783), (1996, 2783), (2003, 2800), (2006, 2815), (1995, 2820), (1985, 2830), (1978, 2843)), PG((2023, 2816), (2017, 2816), (2013, 2799), (2015, 2799))]
EX6 = ((-1898, -2909.5), (10, -13.5), 9.5, 3.4); EX7 = ((-1959.5, -2823), (9, -15), 9.5, 3.8); VENT = ((-1990, -2803.5), (8, -10), 7, 3); EXD = ((-1980.5, -2700.5), (12, .5), 6, 3)
# ── 상가 건물: 이름, 윤곽, 층수, 층 높이(m), 벽 색, 창 모양 ──
B = {'sinheung': (PG((1872, 2922), (1863, 2927), (1857.5, 2925), (1855.5, 2918), (1857, 2899), (1870.5, 2875), (1884, 2886), (1878, 2899), (1879, 2906), (1877, 2913)), 7, 3.7, '#5a6b76', 'curtain'),
     'ori': (PG((1885, 2876.5), (1873.5, 2870), (1876.5, 2863), (1892, 2857), (1897, 2866)), 4, 3.3, '#a09c98', 'small'),
     'shop1': (PG((1915, 2867), (1893, 2898), (1886, 2892), (1885, 2878), (1898, 2866.5)), 1, 4.6, '#d9d5cc', 'shop'), 'blue1': (PG((1885.5, 2906), (1879, 2902), (1881, 2898), (1887, 2900)), 1, 3.6, '#4d7fb0', 'shop'),
     'hotel': (PG((1924, 2855), (1896, 2836), (1896, 2831), (1906, 2814), (1935, 2818.5), (1936, 2823), (1942, 2829.5)), 9, 3.35, '#a9a49a', 'hotel'),
     'chicken': (PG((1941.5, 2829), (1937, 2822), (1939, 2812), (1950, 2805.5), (1957, 2805)), 2, 3.4, '#d8d4c8', 'shop'),
     'dstay': (PG((1937, 2814), (1911, 2811), (1911, 2802.5), (1936, 2802)), 6, 3.2, '#6a6d72', 'grid'), 'gold': (PG((1955, 2801), (1926, 2801), (1924, 2797), (1931, 2787.5), (1954, 2788)), 5, 3.3, '#b3a996', 'grid'),
     'hongs': (PG((1937, 2784), (1925.5, 2782), (1924, 2776), (1928.5, 2771), (1936, 2772)), 3, 3.3, '#5c5f63', 'grid'), 'mid': (PG((1952, 2786), (1939, 2785), (1941, 2772.5), (1953, 2771.5)), 2, 3.3, '#8d8a85', 'small'), 'mid2': (PG((1961, 2783), (1955.5, 2783), (1954.5, 2772), (1960, 2773)), 3, 3.2, '#b9b3a6', 'small'),
     'eastman': (PG((1984, 2771), (1966, 2792), (1963, 2784), (1964, 2777.5), (1976, 2776)), 2, 3.8, '#4e5155', 'shop'), 'daejung': (PG((1979, 2768), (1976, 2774), (1963.5, 2776.5), (1959, 2751), (1976, 2750), (1980, 2760)), 3, 3.7, '#d3cab8', 'grid'),
     'brick': (PG((1951, 2768), (1949, 2760), (1947, 2751), (1943.5, 2752.5), (1932.5, 2769)), 3, 3.5, '#9c4f38', 'grid'), 'smallb': (PG((1955, 2745), (1949, 2747.5), (1944.5, 2745), (1948, 2737), (1954.5, 2738)), 2, 3.2, '#5d88b4', 'shop'), 'red1': (PG((1955, 2735), (1949, 2733.5), (1953, 2726), (1956, 2726)), 1, 4, '#a4523f', 'shop'),
     'sc': (PG((1983.5, 2744), (1959, 2748.5), (1956, 2739), (1958, 2724), (1978, 2719)), 6, 3.8, '#eceae4', 'perf'), 'daiso': (PG((1978, 2718.8), (1965.5, 2721), (1964.5, 2707.5), (1975.5, 2706.5)), 8, 3.9, '#efede8', 'perf'), 'shoes': (PG((1963.5, 2714), (1957, 2719), (1960.5, 2707.5), (1963.5, 2707.5)), 1, 4.4, '#cfcac0', 'shop')}
B = {k: (big(v[0].intersection(SITE_B.buffer(-.3))), *v[1:]) for k, v in B.items()}
SHED = big(PG((1915, 2866.5), (1898, 2866), (1892, 2856.5), (1877, 2862), (1890, 2847.5)).intersection(SITE_B.buffer(-.3)))      # 종로44길 함석 주차장(1층은 비어 있다)
BLD = unary_union([v[0] for v in B.values()])
if __name__ == '__main__':
    for n, g in (('A', SITE_A), ('B', SITE_B)): print(n, round(g.area), [round(v) for v in g.bounds])
    for r in ROADS: print(r.name, round(r.L), [round(float(r.f(t * r.L)), 1) for t in (0, .25, .5, .75, 1)], [q[1] for q in r.segs])
    for k, v in B.items(): print(k, round(v[0].area), end=' ')
    import cv2; W = '/home/claude/jh/'; X0, Z0, K = -2620, -3080, 4; im = cv2.convertScaleAbs(cv2.imread(W + 'big_sat.png'), alpha=1.2, beta=10)
    def pl(g, c, w=2):
        for q in (g.geoms if hasattr(g, 'geoms') else [g]): cv2.polylines(im, [np.int32((np.array((q.exterior if q.geom_type == 'Polygon' else q).coords) - [X0, Z0]) * K)], q.geom_type == 'Polygon', c, w)
    for r in ROADS: pl(r.car(), (0, 255, 255)); pl(r.line, (0, 0, 255), 1)
    for g in AREAS: pl(g, (0, 140, 255), 4)
    pl(MKF, (255, 0, 255)); [pl(g, (0, 255, 0)) for g in GA + GB + [CIR, GS, GR]]; [pl(v[0], (255, 80, 255)) for v in B.values()]; pl(SHED, (255, 255, 0))
    for c, d, l, w in (EX9, EX8, EXS, EX6, EX7, VENT, EXD): u = np.array(d) / hypot(*d); pl(LineString([np.array(c) - u * l, np.array(c) + u * l]).buffer(w, cap_style=2), (255, 255, 255))
    gt = [Polygon([loc(GT, q) for q in ((-4.8, -15.6), (4.8, -15.6), (4.8, 15.6), (-4.8, 15.6))]), Polygon([loc(GT, (3.5 + 26 * cos(t), 1.25 + 13.8 * sin(t))) for t in np.linspace(-pi / 2, pi / 2, 20)])]; [pl(g, (255, 0, 0), 3) for g in gt]
    cv2.imwrite(W + 'lay.jpg', im[380:1760, 760:3300])
