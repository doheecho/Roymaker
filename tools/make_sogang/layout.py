# 서강대학교: 자리(로컬 m)와 땅 높이. 로컬 x 동, z 남, 원점 = 37.5510, 126.9410. raw = 로컬 × 1.56 + (OX, OZ), 로컬 y 0 = raw OY
import sys, os, json; from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, HERE)
import numpy as np, shapely, outline as O
from basemap import latlon
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box as sbox
from shapely.ops import unary_union
from scipy.ndimage import gaussian_filter, map_coordinates
import scipy.sparse as sp, scipy.sparse.linalg as spl
S = 1.56; OY = -30.; OX, OZ = [round(v, 1) for v in latlon(37.5510, 126.9410)]
def ll(a, b): x, z = latlon(37.55 + b * 1e-6, 126.94 + a * 1e-6); return ((x - OX) / S, (z - OZ) / S)
pts = lambda s: [ll(*map(float, p.split(','))) for p in s.split()]
poly = lambda s: Polygon(pts(s)).buffer(0)
B = {k: poly(v) for k, v in O.B.items()}; Ar = {k: poly(v) for k, v in O.A.items()}
RD = [(n, w, LineString(pts(p))) for n, w, p in O.R]; FP = [LineString(pts(p)) for p in O.F]; PARK = poly(O.PARK); COURT = Point(ll(*map(float, O.CT.split(','))))
rd = {n: l for n, w, l in RD}; rw = {n: w for n, w, l in RD}
geoms = lambda g, a=.05: [] if g is None or g.is_empty else [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
# ── 둘레 큰길(게임 도로). 백범로는 가운데선을 map_data에서 그대로, 서강대길은 새로 놓는다 ──
SGD = pts('-788,-823 -654,-796 111,-643 546,-556 1283,-409 1443,-377 2650,-137 2832,-100 3435,20 3678,69 3870,107'); SGW, SGS = 17., 5.       # raw 폭·보도
rawl = lambda P: [((x - OX) / S, (z - OZ) / S) for x, z in P]
BB = rawl([(-11607.4, 997.5), (-11682.3, 949.9), (-11745.3, 898.3), (-11785.4, 846.3), (-11882.3, 642.2), (-11912.1, 558.5), (-11948.4, 426.7), (-11966.4, 339.7)]); BBW, BBS = 34., 6.
DH = rawl([(-10957.1, 495.1), (-10999, 563.4), (-11043.3, 734.8), (-11066.5, 772), (-11087.5, 804)])
cor = lambda P, w, s, e=.1: LineString(P).buffer((w / 2 + s) / S + e, cap_style=2, join_style=1)
U = poly(O.UNI); near = unary_union([cor(SGD, SGW, SGS, 7.5), cor(BB, BBW, BBS, 9), cor(DH, 19, 5, 9)])
SITE = unary_union([U, B['예수회센터'].buffer(4)]).union(U.buffer(22).intersection(near)).difference(unary_union([cor(SGD, SGW, SGS), cor(BB, BBW, BBS), cor(DH, 19, 5)]))
SITE = SITE.buffer(7, join_style=1).buffer(-7, join_style=1).difference(unary_union([cor(SGD, SGW, SGS), cor(BB, BBW, BBS), cor(DH, 19, 5)])); SITE = max(geoms(SITE.buffer(-5).buffer(5)), key=lambda g: g.area).simplify(.15); SITE = Polygon(SITE.exterior)
# ── 땅 높이 ──
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _H = (np.array(_n['h'], float).reshape(_n['nz'], _n['nx']) - OY) / S
def nat(x, z): return map_coordinates(_H, [((np.asarray(z, float) * S + OZ) - _n['z0']) / _n['s'], ((np.asarray(x, float) * S + OX) - _n['x0']) / _n['s']], order=1, mode='nearest')
G0 = 3.; bx = SITE.bounds; X0, Z0 = floor(bx[0]) - 8, floor(bx[1]) - 8; NX, NZ = int((bx[2] + 8 - X0) / G0) + 2, int((bx[3] + 8 - Z0) / G0) + 2
gx, gz = np.meshgrid(X0 + G0 * np.arange(NX), Z0 + G0 * np.arange(NZ)); NAT = nat(gx, gz)
# 평평한 바닥(높이 고정). 이름: (다각형, 로컬 y)
FIELD = Ar['대운동장'].buffer(1.5, join_style=2); COURTB = Ar['농구'].buffer(1.2, join_style=2)
nz = lambda x, z: float(nat([x], [z])[0])
c_ = lambda g: (g.centroid.x, g.centroid.y)
PADY = dict(대운동장=(-20.6 - OY) / S, 청년광장=nz(*c_(Ar['청년광장'])) - .2, 테니스=nz(*c_(Ar['테니스'])) + .3, 원형광장=nz(*c_(Ar['원형광장'])) + .9)
PADY['농구'] = PADY['대운동장']
def profile(l, sig=10.):                                     # 길 가운데선을 따라 자연 지형을 고르게 다듬은 높이
    n = max(8, int(l.length / 2)); s = np.linspace(0, l.length, n + 1); P = np.array([l.interpolate(v).coords[0] for v in s]); h = nat(P[:, 0], P[:, 1]); k = gaussian_filter(h, sig / (l.length / n), mode='nearest'); return s, k
PROF = {n: profile(l) for n, w, l in RD}
def solve():
    T = np.zeros_like(NAT); C = np.zeros_like(NAT)
    for n, w, l in RD:                                        # 길: 가로로 평평하게
        m = shapely.contains_xy(l.buffer(w / 2 + 2.2), gx, gz); q = shapely.points(gx[m], gz[m]); s = shapely.line_locate_point(l, q); d = shapely.distance(l, q); wt = np.exp(-(d / (w / 2 + 1)) ** 2) + 1e-3; T[m] += wt * np.interp(s, *PROF[n]); C[m] += wt
    T = np.where(C > 0, T / np.maximum(C, 1e-9), 0); fix = C > 0
    def flat(g, y, b=0): nonlocal T, fix; m = shapely.contains_xy(g.buffer(b), gx, gz); T[m] = y; fix |= m
    def plane(g, b=0):                                       # 넓은 마당: 고른 비탈 한 장
        nonlocal T, fix; m = shapely.contains_xy(g.buffer(b), gx, gz); A = np.c_[gx[m], gz[m], np.ones(m.sum())]; k, *_ = np.linalg.lstsq(A, np.where(fix, T, NAT)[m], rcond=None); m2 = m & ~fix; T[m2] = (np.c_[gx[m2], gz[m2], np.ones(m2.sum())] @ k); fix |= m2
    plane(PLAZA); plane(YARD_W)
    for g, h in LEVEL: flat(g, h)
    d = np.where(fix, T - NAT, 0.); out = ~shapely.contains_xy(SITE.buffer(-.5), gx, gz); d[out] = 0; fix2 = fix | out; idx = -np.ones(NAT.shape, int); f = ~fix2; idx[f] = np.arange(f.sum()); lam = (G0 / 16.) ** 2     # 나머지는 이동량을 매끈하게 퍼뜨린다
    r, c, v, b = [], [], [], np.zeros(f.sum()); J, I = np.nonzero(f); k0 = idx[J, I]; r.append(k0); c.append(k0); v.append(np.full(len(k0), 4 + lam))
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        j, i = np.clip(J + dj, 0, NZ - 1), np.clip(I + di, 0, NX - 1); kk = idx[j, i]; u = kk >= 0; r.append(k0[u]); c.append(kk[u]); v.append(np.full(u.sum(), -1.)); np.add.at(b, k0[~u], d[j, i][~u])
    d[f] = spl.spsolve(sp.csr_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c)))), b); return NAT + d
PLAZA = Ar['세모광장'].union(Ar['타원']).union(B['최양업'].buffer(5)).buffer(6).buffer(-3).difference(B['곤자가플라자'].buffer(3))
YARD_W = Polygon([(-95, -119), (-96, -88), (-103, -82), (-82, -76), (-77, -99), (-80, -112)])                 # 메리홀·성당 앞 마당
LEVEL = []
# ── 성이냐시오관·성당: 지도 윤곽이 한 덩어리라 지붕 모양대로 나눈다 ──
CH1 = poly("-263,2156 -314,2181 -356,2292 -346,2312 -377,2383 -316,2442 -156,2455 -53,2413 -31,2372 55,2294 69,2239 81,2193")
CH2 = poly("4,1858 -26,1955 45,2028 42,2044 119,2140 166,2118 204,2101 299,2040 299,1927 315,1886 245,1872 225,1836 170,1858 46,1833 24,1846")
TERR = B['성당'].difference(CH1).difference(CH2).buffer(-.05).buffer(.05); TERR = max(geoms(TERR), key=lambda q: q.area)
CHY = 12.4; YDY = 6.3                                         # 성당 앞마당 높이, 아래 마당 높이
CPLZ = poly("81,2193 69,2239 55,2294 235,2254 228,2118 204,2101 166,2118 119,2140").buffer(.3)
STA, STB = ll(-235, 2050), ll(100, 2170)                      # 큰 계단: 아래 → 위
STAIR = Polygon([ll(-290, 2150), ll(-262, 2154), ll(81, 2191), ll(119, 2141), ll(44, 2046), ll(-24, 1962), ll(-120, 1960)]).buffer(.2).difference(CH1).difference(CH2)
GATEST = poly("-1800,1465 -1740,1452 -1725,1556 -1790,1570").buffer(.1)          # 원형광장 서쪽 계단
DSST = poly("3215,1905 3290,1850 3370,1905 3290,1975")                          # 다산관 앞 계단(대략)
K1 = (486710., 1125628.); from basemap import kakao as _kk
def kk(x, y): q = _kk(x, y); return ((q[0] - OX) / S, (q[1] - OZ) / S)
_c = kk(*K1); BELL = (_c[0] + 19.5, _c[1] - 5.5)
LEVEL += [(CPLZ.union(TERR), CHY), (YARD_W, YDY)]
_RAMP = [(STAIR, STA, STB, YDY, CHY)]
LEVEL += [(FIELD.union(COURTB), PADY['대운동장']), (Ar['청년광장'].buffer(3.5, join_style=2), PADY['청년광장']), (Ar['테니스'].buffer(1), PADY['테니스']), (Ar['원형광장'].buffer(.6), PADY['원형광장'])]
DPLZ = poly("2560,1640 2640,1560 3010,1760 3275,1885 3170,2015 2990,1930 2780,1850 2600,1810").difference(B['다산'].buffer(.3)).difference(B['도서관2'].buffer(1)); LEVEL += [(DPLZ, 25.0)]        # 다산관 앞마당
_RAMP += [(GATEST, ll(-1795, 1513), ll(-1733, 1500), nz(*ll(-1830, 1520)) + .05, PADY['원형광장'])]
WOOD = poly("-915,2935 -222,2609 -291,2491 -144,2475 399,2324 461,2079 298,1782 324,1666 643,1671 764,1839 764,2126 816,2252 975,2299 1096,2193 1135,1932 1190,1914 1264,1917 1317,1919 1575,1756 1809,1738 1992,1854 2076,2265 2187,2301 2705,2208 3317,2497 3548,2446 3737,2606 3711,2781 3463,2916 3415,2923 2966,2994 2979,3095 3020,3407 3384,3960 3218,4585 2980,4529 2831,4461 2472,4298 2226,4229 2064,4171 1924,4105 1582,4101 1206,3971 987,3967 711,3847 889,3557 766,3426 513,3543 435,3685 142,3607 -151,3505 -792,3264 -877,3081")
H = None
def TF(x, z):                                                 # 땅 높이: 격자 칸을 늘 같은 대각선으로 나눈 평면(모델 바닥과 똑같다)
    u, v = (np.asarray(x, float) - X0) / G0, (np.asarray(z, float) - Z0) / G0; i, j = np.clip(u.astype(int), 0, NX - 2), np.clip(v.astype(int), 0, NZ - 2); p, q = u - i, v - j; a, b, c, d = H[j, i], H[j, i + 1], H[j + 1, i], H[j + 1, i + 1]
    return np.where(p >= q, a + p * (b - a) + q * (d - b), a + q * (c - a) + p * (d - c))
tf = lambda x, z: float(TF(np.array([x]), np.array([z]))[0])
H = solve()
def _rampfix():                                               # 계단 밑은 비탈로 눌러 둔다
    for g, a, b, y0, y1 in _RAMP:
        m = shapely.contains_xy(g.buffer(2), gx, gz); a, b = np.array(a), np.array(b); L2 = ((b - a) ** 2).sum(); t = np.clip(((gx[m] - a[0]) * (b - a)[0] + (gz[m] - a[1]) * (b - a)[1]) / L2, 0, 1); H[m] = y0 + (y1 - y0) * t
_rampfix()
