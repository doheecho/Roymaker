# 바닥 구역과 높이. REG = [(이름, 다각형, 높이함수, 무늬)], 앞에 있는 것이 이긴다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
# ── 매끈한 바탕: 둘레 보도 높이와 건물 바닥을 잇는 막 ──
GATEF = Polygon([loc(GT, q) for q in ((-5.5, -16.5), (12, -16.5), (22, -14), (30, -6), (31, 4), (26, 13), (15, 17), (-5.5, 16.5))])
PADS = [(MKF.intersection(SITE_A.buffer(-5)), MK['y'] - .12), (GATEF.intersection(SITE_B.buffer(-3.5)), GT['y'] + .1)]
PIN = [(p, -39.55) for p in N((2100, 2700), (2085, 2715), (2110, 2745), (2075, 2760))] + [(p, -39.2) for p in N((2110, 2800), (2095, 2820))] + [(p, -38.95) for p in N((1945, 2870), (1960, 2840), (1905, 2905))] + [(p, -39.25) for p in N((1970, 2800), (1990, 2765), (1940, 2800))]
ST = 2.0; b0 = SITE.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST) + 8, int((b0[3] - GZ) / ST) + 8
gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); ins = shapely.contains(SITE, PT)
H = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins; H[k] = h; fix |= k
for (x, z), h in PIN: i, j = round((x - GX) / ST), round((z - GZ) / ST); H[j - 1:j + 2, i - 1:i + 2] = h; fix[j - 1:j + 2, i - 1:i + 2] = True
free = ins & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n0); dg = np.zeros(n0)
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
def gardn(dh, g, r=9., lo=.2): return lambda x, z: base_h(x, z) + lo + dh * sm(shapely.distance(g.exterior, shapely.points(A1(x), A1(z))) / r)
cu = lambda dh: (lambda x, z: base_h(x, z) + dh)
REG0 = []; add = lambda n, g, f, m: REG0.append((n, g, f, m)); IA, IB = SITE_A.buffer(-.4), SITE_B.buffer(-.4)
for c, d, l, w in (EX9, EX8, EXS, EX6, EX7, VENT, EXD): u = np.array(d) / hypot(*d); add('pad', LineString([np.array(c) - u * (l + 1), np.array(c) + u * (l + 1)]).buffer(w + .8, cap_style=2).intersection(SITE), cu(.18), 'gran')
add('garden', CIR, gardn(3.2, CIR, 11), 'grass')
for g, h in zip(GA + [GS], (1.6, .8, 1.2, 2.4, .5)):
    g = big(smooth(g, 1.5).intersection(IA))
    if g.area > 20: add('garden', g, gardn(h, g), 'grass')
g = big(smooth(GR, 2).intersection(IB)); ISG = g; add('garden', g, cu(.35), 'grass')
for g0_, h in zip(GB, (.7, .8, .8, .1)):
    for g in geoms(g0_.intersection(IB), 15): add('garden', g, gardn(h, g, 14, .3), 'grass')
add('bldg', BLD.buffer(.6).intersection(SITE_B), None, 'gran')
add('market', MKF.intersection(SITE_A), C(MK['y'] - .12), 'pvg'); add('alley', unary_union([PG((2020, 2796), (1930, 2888), (1900, 2935), (1850, 2935), (1850, 2660), (2010, 2660), (1995, 2760))]).difference(PG((2010, 2790), (1968, 2843), (1940, 2875), (1880, 2945), (2080, 2990), (2080, 2700))), None, 'pvg')
add('plaza', SITE_A, None, 'pvw'); add('plaza', SITE_B, None, 'pvw')
REG = []; used = None
for n, p, f, m in REG0:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f if f else base_h, m))
[shapely.prepare(r[1]) for r in REG]
def gha(x, z):                                          # 걷는 바닥 높이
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
if __name__ == '__main__': print(len(REG), '바탕 범위', H[ins].min(), H[ins].max(), '종합시장 둘레', [round(gh(*p), 2) for p in N((2300, 2853), (2200, 2850), (2380, 2655), (2200, 2670), (2399, 2750))])
