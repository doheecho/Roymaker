# 바닥 구역과 높이. REG = [(이름, 다각형, 높이함수(None = 매끈한 바탕), 무늬)], 앞에 있는 것이 이긴다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
# ── 매끈한 바탕: 둘레 보도 높이와 고정 자리(PIN)를 잇는 막 ──
PIN = [(p, -37.7) for p in N((1930, 2330), (1928, 2300), (1926, 2260), (1926, 2220), (1926, 2180), (1930, 2140), (1944, 2115), (1975, 2095), (2020, 2073), (1900, 2160), (1870, 2175), (1845, 2210), (1870, 2220), (1900, 2262), (1915, 2300), (1925, 2333), (1905, 2072), (1880, 2076), (1820, 2150), (1790, 2150))]
PIN += [(p, -39.6) for p in N((1945, 2385), (1938, 2360))] + [(p, -38.1) for p in N((1815, 2230), (1815, 2270), (1720, 2230), (1735, 2170), (1712, 2120))] + [(p, -38.5) for p in N((1815, 2300), (1790, 2310), (1700, 2160))]
PADS = [(MALL.buffer(1), -38.5), (FIRE.buffer(1).intersection(SITE), -38.2)]
ST = 2.0; b0 = SITE.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST) + 8, int((b0[3] - GZ) / ST) + 8
gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); ins = shapely.contains(SITE, PT)
EH = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX); H = EH.copy(); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins; H[k] = h; fix |= k
for (x, z), h in PIN: i, j = round((x - GX) / ST), round((z - GZ) / ST); H[j - 1:j + 2, i - 1:i + 2] = h; fix[j - 1:j + 2, i - 1:i + 2] = True
free = ins & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n0); dg = np.zeros(n0)
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
along = lambda L, h0, h1, a=0, b=1: (lambda x, z: h0 + (h1 - h0) * np.clip((shapely.line_locate_point(L, shapely.points(A1(x), A1(z))) / L.length - a) / (b - a), 0, 1))
def steps(L, h0, h1, n): return lambda x, z: h0 + (h1 - h0) * np.minimum(n, np.floor(np.clip(shapely.line_locate_point(L, shapely.points(A1(x), A1(z))) / L.length, 0, 1) * n + 1)) / n
hp = lambda f, *p: float(f(*p)[0])
rt = hp(base_h, *N((2050, 2256))[0]); FL_R = along(RAX, rt, SK, .04, .97)
LOWF = lambda x, z: np.interp(A1(z), [-2300, -2212], [-43.6, -37.9])
def lstf(): h0, h1 = hp(LOWF, *N((1842, 2295))[0]), hp(base_h, *N((1812, 2320))[0]); return steps(LSX, h0, h1, 14)
stt = hp(base_h, *N((2122, 1981))[0]); TOPT = -37.85
hr0, hr1 = hp(base_h, *N((1826, 2036))[0]), -40.4; PKF = along(PKX, hr0, hr1, .06, .8)
def bump(x, z): return base_h(x, z) + .25 + 6.6 * np.exp(-(((A1(x) + 1838) / 27) ** 2 + ((A1(z) + 2090) / 24) ** 2) * .9)
def gardn(dh, g, r=9.): return lambda x, z: base_h(x, z) + .2 + dh * sm(shapely.distance(g.exterior, shapely.points(A1(x), A1(z))) / r)
def tstep(k): return lambda x, z: (lambda g: np.maximum(g, g + (TOPT - g) * (1 - k / 5)))(base_h(x, z))
REG0 = []; add = lambda n, g, f, m: REG0.append((n, g, f, m))
SI = SITE
add('bridge', BRID, None, 'pvw')
add('stair', STAIR, steps(STX, SK, stt, 26), 'gran'); add('sunk', SUNK2, C(SK), 'pvw')
add('ramp', RAMP, FL_R, 'pvw'); add('sunk', SUNK1, C(SK), 'pvw'); add('gard', GARD, C(SK + 1.6), 'grass')
add('mnd', unary_union([MND1, MND2]), None, 'conc')
add('ramp', PG((2093, 2153), (2136, 2122), (2168, 2060), (2162, 2000), (2126, 1986), (2085, 1985), (2070, 2050), (2060, 2130)).intersection(SHELL), FL_R, 'pvw'); add('gard', PG((2060, 2222), (2093, 2151), (2072, 2130), (2005, 2150), (1995, 2200), (2030, 2230)).intersection(SHELL), C(SK + 1.6), 'grass')      # 처마 밑: 본관 밑둥까지 바닥을 잇는다
add('terr', TERR, C(TOPT), 'pvw')
for k in range(1, 5): add('tstep', TERR.buffer(k * 1.1, join_style=2).intersection(PG((2070, 2262), (2070, 2420), (1984, 2420), (1984, 2262))), tstep(k), 'gran')
add('lstair', LST, lstf(), 'gran'); add('stonefl', CWT, lambda x, z: LOWF(x, z) + .9, 'dirt'); add('lpath', LPATH, lambda x, z: LOWF(x, z) + .12, 'pvg'); add('low', LOW, LOWF, 'grass')
add('yg', YG, None, 'conc'); add('mem', MEM, None, 'conc')
for E_ in (EX1, EX2):
    hh = hp(base_h, *E_.representative_point().coords[0]) - 2.0
    for l in DIG:
        if E_.contains(l.centroid): add('dig', l.buffer(1.9 if l.length > 30 else 3.4, cap_style=3).intersection(E_.buffer(-3)), C(hh + .35), 'dirt')
    add('exg', E_.buffer(-3.6), C(hh), 'grass'); add('exw', E_, C(hh + .12), 'dirt')
add('sky', SKY, lambda x, z: base_h(x, z) + 2.0, 'skyl')
for l in BPATH: add('bpath', l.buffer(2.3, cap_style=2).intersection(SI), lambda x, z: base_h(x, z) + .1, 'dirt'); add('bedge', l.parallel_offset(3.0, 'left').buffer(.8, cap_style=2), lambda x, z: base_h(x, z) + .45, 'gran')
add('park', PARK, PKF, 'asph')
add('garden', G_D, bump, 'grass')
for g, h in ((G_A, 1.6), (G_B, 1.5), (G_C, 1.2), (G_E, .6), (G_F, .5), (GRV1, .9), (GRV2, .9)): add('garden', g, gardn(h, g.intersection(SI)), 'grass')
for g in (NP1, NP2): add('plant', g, lambda x, z: base_h(x, z) + .9, 'grass')
add('mall', MALL, C(-38.5), 'pvg')
WHITE = PG((2300, 2262), (2070, 2262), (2010, 2392), (1975, 2394), (1935, 2330), (1930, 2150), (1900, 2100), (1845, 2084), (1835, 2000), (1950, 1900), (2300, 1900))      # 흰 화강석 바닥: 서·남쪽 광장과 본관 둘레. 나머지는 회색이 섞인 바닥
add('plaza', WHITE, None, 'pvw'); add('plaza', SITE, None, 'pvg')
REG = []; used = None
for n, p, f, m in REG0:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f if f else base_h, m))
[shapely.prepare(r[1]) for r in REG]
def gha(x, z, only=None):                               # 걷는 바닥 높이
    x, z = A1(x), A1(z); o = OUT(x, z); d = np.zeros(o.shape, bool)
    for n, g, f, m in REG:
        k = ~d & shapely.intersects_xy(g, x, z)
        if k.any(): o[k] = f(x[k], z[k]); d |= k
    r = ~d & shapely.contains_xy(SITE, x, z)
    if r.any(): o[r] = base_h(x[r], z[r])
    return o
gh = lambda x, z: float(gha(x, z)[0])
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__':
    print(len(REG), 'ramp', rt, SK, 'stair', stt, 'park', hr0); print({n: [round(float(f(*g.representative_point().coords[0])[0]), 1)] for n, g, f, m in REG}); print('바탕 범위', H[ins].min(), H[ins].max())
