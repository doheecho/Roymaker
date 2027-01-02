# 바닥 구역과 높이. REG = [(이름, 다각형, 높이함수, 무늬)], 앞에 있는 것이 이긴다. 남는 땅은 매끈한 막(비탈)으로 잇고, 높이가 다른 구역 사이에는 옹벽이 선다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
loc = lambda L, x, z: shapely.line_locate_point(L, shapely.points(A1(x), A1(z)))
def along(L, H):                                         # [(px 점 | 거리, 높이)…] → 길을 따라 바뀌는 높이
    d = np.array([L.project(Point(c2(p))) if isinstance(p, tuple) else p * L.length for p, h in H], float); o = np.argsort(d); d = d[o]; v = np.array([h for p, h in H], float)[o]; k = np.r_[True, np.diff(d) > .5]; f = PchipInterpolator(d[k], v[k]); return lambda x, z: f(np.clip(loc(L, x, z), d[0], d[-1]))
hp = lambda f, p: float(f(*c2(p))[0])
fD1 = along(DR1, [(0, hp(OUT, (572, 1306))), ((612, 1262), -36.4), ((660, 1197), -33.5), ((753, 1139), -27.5), ((853, 1087), -21.5), ((950, 1038), -17), ((1030, 993), -12.2), ((1115, 963), -8.4), ((1187, 961), -7.5), ((1310, 980), -7.4), ((1396, 940), -7.0), ((1452, 866), -5.9), ((1458, 826), -4.6), ((1432, 754), -.6), (1, 1.8)])
fD2 = along(DR2, [(0, 2.2), ((1450, 593), 4), ((1540, 543), 7), ((1640, 491), 9.4), ((1757, 457), 10.2), ((1823, 446), 9.6), (1, hp(OUT, (1866, 440)))]); fD3 = along(DR3, [(0, -6.1), ((1563, 866), -7.6), (1, hp(OUT, (1690, 842)))])
fD4 = along(DR4, [(0, 2.1), ((1240, 698), 3.4), ((1140, 736), 5), ((1080, 783), 5.6), ((1030, 774), 6), ((935, 755), 6.4), ((872, 830), 2.4), ((880, 905), -3.4), ((1085, 910), -6.9)]); fRB = C(2.0)
fPA = [along(L, h) for L, h in zip(PA, [[(0, 2.3), ((1364, 590), 4.5), ((1348, 557), 8), ((1240, 550), 11.2), ((1205, 556), 12), ((1170, 536), 12.8), ((1136, 495), 14.5), ((1122, 462), 17), (1, 16.5)], [(0, 17), ((1168, 430), 18), ((1190, 483), 16), (1, 11.2)], [(0, 8), ((1340, 505), 11.5), ((1309, 446), 16), ((1271, 385), 19.8), ((1250, 350), 22), ((1262, 290), 24.6), ((1297, 277), 25), ((1340, 290), 24.6), ((1377, 318), 23.4), ((1388, 360), 22), (1, 21)], [(0, 11.5), ((1400, 548), 9.4), ((1450, 553), 8.0), (1, 6.3)], [(0, 23.4), ((1470, 306), 24), ((1489, 378), 22), (1, 21)],
      [(0, 8.6), ((1660, 602), 6.4), ((1720, 580), 6.4), (1, hp(OUT, (1779, 594)))], [(0, -2.2), (1, hp(OUT, (1696, 746)))], [(0, 1.2), (1, -3.6)], [(0, -9), ((1640, 960), -9.8), ((1535, 1075), -11), (1, -12)], [(0, -11.2), (1, -14.8)], [(0, -30.0), ((790, 1215), -25.4), (1, -25.2)], [(0, -11.3), ((1213, 1214), -15.4), (1, -15.6)]])]
fLA = along(LANE, [(0, hp(OUT, (1936, 414))), ((1898, 335), 11), ((1862, 240), 14.5), ((1846, 190), 16), ((1802, 84), 14.6), ((1782, 20), 10.4), (1, hp(OUT, (1764, -84)))]); fA3 = along(AL35, [(0, hp(OUT, (1932, 410))), ((1880, 411), 11), ((1820, 410), 15), ((1768, 411), 18), ((1727, 374), 19.2), (1, 19.8)]); fA4 = along(AL35B, [(0, 19.5), (1, 20.2)])
near2 = lambda L1, f1, L2, f2: (lambda x, z: np.where(shapely.distance(L1, shapely.points(A1(x), A1(z))) <= shapely.distance(L2, shapely.points(A1(x), A1(z))), f1(x, z), f2(x, z)))
W1, W2, W3, W4_ = 6.6, 6.2, 8.6, 4.4; D1, D2, D3, D4 = [L.buffer(w, cap_style=2) for L, w in ((DR1, W1), (DR2, W2), (DR3, W3), (DR4, W4_))]; RBD = CI(RB, 46); SIDE = 3.2
# 단지 둘레 축대: 길과 윗길 사이는 벽이 바로 선다
LN_ = LANE.buffer(5.8, cap_style=2).union(big(PG((1936, 420), (1905, 335), (1870, 240), (1846, 168), (1812, 84), (1786, 20), (1766, -40), (1766, -100), (1800, -40), (1870, 70), (1950, 300), (1990, 420)).difference(unary_union([r.buf(-.5) for r in ROADS])))).intersection(SA)
AW = AL35.buffer(6.6, cap_style=2).union(AL35B.buffer(5.6)); AWS = PG((1745, 413), (1770, 424), (1840, 424), (1925, 418), (1925, 405), (1760, 405)).union(AL35.buffer(8.6, cap_style=2)).difference(D2.buffer(3.4)); fAW = near2(AL35, fA3, AL35B, fA4)
FOOT = PG((1735, 424), (1745, 413), (1925, 418), (1920, 445), (1700, 490)).difference(AWS.buffer(.4)).difference(D2)
def strip(r, a, b_, w): L = substring(r.line, r.line.project(Point(c2(a))), r.line.project(Point(c2(b_)))); return L.buffer(r.w / 2 + r.sw + w, cap_style=2).difference(r.buf(.02)).intersection(SITE)
WS = [(strip(R_20, (1330, 1310), (1268, 1384), 2.6).difference(SENT), 4.4), (strip(R_20, (1168, 1372), (1085, 1310), 2.6).difference(SENT), 4.0), (strip(R_20, (1000, 1345), (822, 1460), 2.4), 2.6), (strip(R_E if 0 else R_D, (1800, 1034), (1738, 1186), 2.2), 2.0)]
STN = LN((1210, 1290), (1211, 1216)); NST = 42; Hs0, Hs1 = -28.0, -15.6
def steps(L, h0, h1, n): return lambda x, z: h0 + (h1 - h0) * np.minimum(n, np.floor(np.clip(loc(L, x, z) / L.length, 0, 1) * n + 1)) / n
fST = steps(STN, Hs0, Hs1, NST); fSL = along(STN, [(0, Hs0), (1, Hs1)])
PAU = unary_union([L.buffer(3, cap_style=2) for L in PA]); TERR = {n: big(d['ft'].buffer(5.2 if d['k'] in 'VR' else 2.6, join_style=1).difference(PAU)) for n, d in DONG.items()}
PADS = [(D1, fD1), (D2, fD2), (D3, fD3), (RBD, fRB), (D4, fD4), *[(L.buffer(3, cap_style=2), f) for L, f in zip(PA, fPA)], (LN_, fLA), (AWS, fAW), (AW, fAW), (FOOT, fD2), (PLZ, C(-7)), (INNER_P, C(-11.3)), (OVAL.buffer(4), C(-11.3)), (COURT, C(-25.2)), (TEN.buffer(2), C(-15.5)), (PLAY1.union(PLAY2).buffer(2), C(-11)), (PLAY3.buffer(2), lambda x, z: nat(x, z) * 0 + float(nat(*c2((600, 952)))[0])), (CI(RINGC, 42), C(20.5)), (CI(AMPH, 44), C(-8)), (STN.buffer(5, cap_style=2), fSL), (SENT, C(-28.2)), (ARTP.buffer(5), C(ARTH)),
        (APARK, C(16.8)), (CPARK, fLA), (DPARK, C(19.9)), (GTURF.buffer(1), C(25.3)), (YARD1, C(21.5)), (YARD2, C(21.4)), (MPARK, C(4.4)), (DYARD, C(-2.9)), (FRONT, OUT), (RFRONT, OUT), *[(NBP[k].buffer(2), C(v[2])) for k, v in NB.items()], *[(g, lambda x, z, e=e: OUT(x, z) + e) for g, e in WS]]
ST = 2.; b0 = SITE.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST) + 8, int((b0[3] - GZ) / ST) + 8; gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); ins = shapely.contains(SITE, PT); NA = nat(gx.ravel(), gz.ravel()).reshape(NZ, NX); EH = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX)
def solve(H, fix, lam):
    free = ins & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); n0 = len(fj); ids[fj, fi] = range(n0); Ar, Ac, Av = [], [], []; b = lam[fj, fi] * NA[fj, fi]; dg = lam[fj, fi].copy()
    for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
    H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b); return H
H = EH.copy(); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins & ~fix; H[k] = h(gx[k], gz[k]); fix |= k
_far = np.array([d['ft'].distance(Point(0, 0)) for d in ()]); _all = unary_union([d['ft'] for d in DONG.values()] + list(NBP.values()) + [ARTP]); _dd = shapely.distance(_all, PT); LAM = .0008 + .02 * sm((_dd - 26) / 60)      # 건물에서 먼 숲은 원래 산 모양을 따라간다
H = solve(H, fix, LAM)
for n, d in DONG.items():                                # 동 둘레: 막이 1층보다 높으면 1층 높이로 깎고, 낮으면 축대가 선다
    k = shapely.contains(TERR[n].buffer(4.5), PT) & ins & ~fix & (H > d['h'] - .4); H[k] = d['h'] - .1; fix |= k
    k = shapely.contains(TERR[n].buffer(3), PT) & ins & ~fix & (H < d['h'] - 9); H[k] = d['h'] - 9; fix |= k
H = solve(H, fix, LAM)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
up = lambda d, f=base_h: (lambda x, z: f(x, z) + d)
REG0 = []; add = lambda n, g, f, m: REG0.append((n, g, f, m))
for n, d in DONG.items(): add('bld', d['ft'], C(d['h']), 'conc')
add('bld', ARTP, C(ARTH), 'conc')
for k, v in NB.items(): add('bld', NBP[k], C(v[2]), 'conc')
add('wtop', unary_union([]), OUT, 'gran')
for g, e in WS: add('wtop', g, lambda x, z, e=e: OUT(x, z) + e, 'hedge')
add('isl', CI(RB, 22), C(2.5), 'cobd'); add('isl', CI(RB, 25), C(2.35), 'gran'); add('drive', RBD, fRB, 'cob')
add('drive', D1, fD1, 'cob'); add('drive', D2, fD2, 'cob'); add('drive', D3, fD3, 'cob'); add('path', D4, fD4, 'pave')
add('lane', LANE.buffer(4.9, cap_style=2), fLA, 'asph'); add('lane', AW.intersection(AL35.buffer(5.4, cap_style=2).union(AL35B.buffer(5.6))), fAW, 'asph'); add('lanew', AWS, lambda x, z: fAW(x, z) + .2, 'gran'); add('lanew', LN_, lambda x, z: fLA(x, z) + .2, 'hedge')
add('stn', STN.buffer(4.2, cap_style=2), fST, 'gran')
SB_ = unary_union([DR1.buffer(W1 + SIDE, cap_style=2), DR2.buffer(W2 + SIDE, cap_style=2), DR3.buffer(W3 + SIDE, cap_style=2), CI(RB, 53)]); _c1 = near2(DR1, fD1, DR2, fD2); _D = [DR1, DR2, DR3]; _F = [fD1, fD2, fD3]
def fSW(x, z): p = shapely.points(A1(x), A1(z)); D = np.array([shapely.distance(L, p) for L in _D]); k = np.argmin(D, 0); return np.choose(k, [f(x, z) for f in _F])
for i in (0, 1, 2): _L, _w = ((DR1, W1), (DR2, W2), (DR3, W3))[i]; add('walk', _L.buffer(_w + SIDE, cap_style=2), lambda x, z: fSW(x, z) + .22, 'pave')
add('walk', CI(RB, 53), C(2.22), 'pave')
for L, f in zip(PA, fPA): add('path', L.buffer(2.7, cap_style=1), f, 'pave')
add('lawnc', LAWNC, C(-6.7), 'turf'); add('deck', DECKB, C(-6.5), 'deck'); add('deck', DECKA, C(-6.5), 'deck'); add('plaza', PLZ, C(-7), 'stripe')
for r, h in ((11, -11.0), (18, -10.2), (25, -9.4), (32, -8.7), (39, -8.0)): add('amph', CI(AMPH, r), C(h), 'turf' if r > 11 else 'gran')
add('ovl', OVAL.buffer(-.6), C(-10.9), 'turf'); add('plaza', OVAL.buffer(4.6), C(-11.3), 'pave'); add('plaza', INNER_P, C(-11.3), 'stripe2')
for dx, dz, r in ((0, 0, 9), (-15, -14, 15), (20, -16, 22), (-22, 14, 21), (16, 14, 20)): add('ovl', CI((CLOV[0] + dx, CLOV[1] + dz), r), C(-24.9 if dx else -25.0), 'turf' if dx else 'gran')
add('plaza', COURT, C(-25.2), 'pave'); add('court', TENC, C(-15.5), 'court'); add('court', TEN, C(-15.5), 'courtr'); add('play', PLAY1, C(-11), 'sand'); add('play', PLAY2, C(-11), 'rub'); add('play', PLAY3, C(float(nat(*c2((600, 952)))[0]) + .1), 'rub')
add('plaza', CI(RINGC, 24), C(20.9), 'turf'); add('path', CI(RINGC, 38), C(20.5), 'pave'); add('plaza', SENT, C(-28.2), 'stripe')
add('yard', GTURF, C(25.3), 'turf'); add('yard', YARD1, C(21.5), 'dry'); add('yard', YARD2, C(21.4), 'dry'); add('lot', APARK, C(16.8), 'asph'); add('lot', CPARK, lambda x, z: fLA(x, z) + .05, 'conc'); add('lot', DPARK, C(19.9), 'conc'); add('lot', MPARK, C(4.4), 'asph'); add('lot', DYARD, C(-2.9), 'conc'); add('front', FRONT, OUT, 'redp'); add('front', RFRONT, OUT, 'pave')
for n, d in DONG.items(): add('terr', TERR[n], C(d['h'] - .05), 'pave' if d['k'] in 'VR' else 'grass')
add('artp', ARTP.buffer(9), C(ARTH - .1), 'redp')
for k, v in NB.items(): add('pad', NBP[k].buffer(1.5), C(v[2] - .05), 'conc')
GREEN = unary_union([unary_union([d['ft'] for d in DONG.values()]).buffer(46).buffer(-14), SB]); add('lawn', GREEN, base_h, 'grass'); add('floor', SITE, base_h, 'floor')
REG = []; used = None
for n, p, f, m in REG0:
    if p.is_empty: continue
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f, m))
[shapely.prepare(r[1]) for r in REG]; shapely.prepare(SITE)
def gha(x, z):                                           # 걷는 바닥 높이
    x, z = A1(x), A1(z); o = OUT(x, z); d = np.zeros(o.shape, bool)
    for n, g, f, m in REG:
        b = g.bounds; k = ~d & (x >= b[0]) & (x <= b[2]) & (z >= b[1]) & (z <= b[3])
        if k.any(): k[k] = shapely.intersects_xy(g, x[k], z[k])
        if k.any(): o[k] = f(x[k], z[k]); d |= k
    r = ~d & shapely.contains_xy(SITE, x, z)
    if r.any(): o[r] = base_h(x[r], z[r])
    return o
gh = lambda x, z: float(gha(x, z)[0])
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; Q = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if Q.intersects(k): yield from geoms(k if Q.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__':
    import cv2; A = gha(gx.ravel(), gz.ravel()).reshape(NZ, NX); gy_, gx_ = np.gradient(A, ST); print(len(REG), '높이', A[ins].min(), A[ins].max())
    sh = np.clip(150 + 60 * (gx_ + gy_), 0, 255); c = cv2.applyColorMap(np.uint8(np.clip((A + 45) * 3.1, 0, 255)), cv2.COLORMAP_TURBO); im = np.uint8(c * (sh[..., None] / 255)); im[~ins] //= 3; im = cv2.resize(im, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
    for n, d in DONG.items(): cv2.polylines(im, [np.int32((np.array(big(d['ft']).exterior.coords) - (GX, GZ)) / ST * 4)], True, (255, 255, 255), 1)
    for i in range(8, NX, 18):
        for j in range(8, NZ, 14): cv2.putText(im, '%.0f' % A[j, i], (i * 4, j * 4), 0, .42, (255, 255, 255), 1)
    cv2.imwrite('/home/claude/w/gr.png', im); print(im.shape)
