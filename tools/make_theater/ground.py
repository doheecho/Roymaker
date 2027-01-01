# 바닥 구역과 높이. REG = [(이름, 다각형, 높이함수, 무늬)], 앞에 있는 것이 이긴다. 남는 땅은 매끈한 막(숲 비탈)으로 잇는다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
T = 39.1                                                # 문화광장·해오름 바닥(교차로보다 약 2m 위)
TP, TM = 40.6, 42.3                                     # 주차장 · 공연예술박물관(별별실감극장)
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
def along(L, d, h): f = PchipInterpolator(np.array(d) * L.length, h); return lambda x, z: f(shapely.line_locate_point(L, shapely.points(A1(x), A1(z))))
def steps(L, h0, h1, n): return lambda x, z: h0 + (h1 - h0) * np.minimum(n, np.floor(np.clip(shapely.line_locate_point(L, shapely.points(A1(x), A1(z))) / L.length, 0, 1) * n + 1)) / n
at = lambda L, *p: L.project(Point(N(p)[0])) / L.length
hp = lambda f, *p: float(f(*p)[0])
fLOOP = along(LOOP, [0, .12, .5, .9, 1], [38.75, 38.95, T, 39.4, 39.8]); fFRONT = along(FRONT, [0, .3, 1], [39.8, 40.1, TP])
fBACK = along(BACK, [0, .3, .5, .75, .92, 1], [TP, 40.4, 40.1, 39.6, 39.05, 38.75])
fPARK = lambda x, z: np.where(A1(z) < 150, TP + (TM - .1 - TP) * sm((146 - A1(z)) / 36), TP - .8 * sm((A1(z) - 262) / 26))
D_LOOP = LOOP.buffer(5.2, cap_style=2); D_FRONT = FRONT.buffer(7.2, cap_style=2); D_BACK = BACK.buffer(7.4, cap_style=2).difference(unary_union([HAE, DAL, BAK, ANX, MECH, MECH2]).buffer(.6)); D_N = NLANE.buffer(7.6, cap_style=2); D_RB = Point(RB).buffer(17.6, 24)
BLD = unary_union([HAE, FLY, AUD, DAL, BAK]).buffer(.2).buffer(-.2)
CROW = PG((3422, 246), (3352, 196), (3340, 210), (3354, 226), (3412, 280), (3470, 318), (3482, 308))       # 달오름 뒤 주차 칸까지 넓힌 아스팔트
PAVE = unary_union([PARK, D_FRONT, D_N, D_RB])
fPAVE = lambda x, z: fPARK(x, z)
# 바탕에 박아 두는 높이
fCPV = lambda x, z: np.interp(A1(z), [60, 115, 150, 190, 222], [8.4, 9.9, 11.6, 12.4, 12.8])
from shapely.ops import substring as _sub
STP = _sub(STP, STP.project(STP.intersection(SITE.buffer(-.4)).interpolate(0)) if STP.intersection(SITE.buffer(-.4)).geom_type == 'LineString' else STP.project(Point(STP.intersection(SITE.buffer(-.4)).geoms[0].coords[0])), STP.length)      # 보도 끝에서 시작
hS0 = hp(OUT, *STP.coords[0]); nST = 72; fSTP = steps(STP, hS0, hp(fLOOP, *N((3196, 354))[0]) + .15, nST); fSTL = along(STP, [0, 1], [hS0, hp(fLOOP, *N((3196, 354))[0]) + .1])
WDS = [R_J.line.project(Point(N(p)[0])) for p in ((3074, 392), (3088, 410), (3120, 450), (3156, 480), (3192, 502), (3214, 520), (3234, 540))]; WHF = PchipInterpolator(WDS, [8.4, 9.2, 9.0, 6.6, 4.4, 2.4, .5])
from shapely.ops import substring
WSTR = substring(R_J.line, WDS[0], WDS[-1]).buffer(24, cap_style=2).intersection(R_J.buf(2.4)).difference(R_J.buf(.02)).difference(R_E.buf(1)).difference(STP.buffer(4.4, cap_style=2)).intersection(SITE)
RIDG = LN((3160, 388), (3166, 420), (3176, 450), (3192, 474), (3214, 494), (3244, 506)); fRIDG = along(RIDG, [0, .25, .5, .7, .85, 1], [41.2, 42.8, 42.8, 42.2, 41.2, 39.9])
fWS = lambda x, z: OUT(x, z) + WHF(np.clip(shapely.line_locate_point(R_J.line, shapely.points(A1(x), A1(z))), WDS[0], WDS[-1]))
STC = LN((3243, 556), (3252, 541), (3256, 528), (3250, 514)); _q = STC.intersection(SITE.buffer(-.4)); STC = _sub(STC, STC.project(Point(getattr(_q, 'geoms', [_q])[0].coords[0])), STC.length); hC = hp(OUT, *STC.coords[0]); fSTC = steps(STC, hC, 39.9, 16); WSTR = big(WSTR.difference(STC.buffer(4, cap_style=2)))      # 교차로 모퉁이 자연석 계단
PADS = [(STC.buffer(4, cap_style=2), along(STC, [0, 1], [hC, 39.9])), (MUS.buffer(2), C(TM)), (MUSB.buffer(2), C(TM)), (PLZ.buffer(.5), C(T)), (BLD.buffer(3), C(T)), (ANX.buffer(1.5), C(39.5)), (MECH.buffer(3), C(40.4)), (MECH2.buffer(2), C(40.4)), (D_LOOP, fLOOP), (D_FRONT, fFRONT), (PARK.union(D_N), fPARK), (D_RB, C(39.8)), (D_BACK, fBACK), (CAFE, C(39.5)), (TURF, C(39.7)),
        (WSTR, fWS), (RIDG.buffer(3.5), fRIDG), (STP.buffer(4.4, cap_style=2), fSTL), (MON.buffer(2), C(18.4)), (MWALL.buffer(1.6), C(19.0)), (MPLZ, OUT), *[(c.buffer(.5), C(h)) for c, h in zip(CT, CTH)], (CCS, C(CCH)), (CPV, fCPV), (FOUNT, C(42.6))]
PIN = [(p, 15.6) for p in N((3052, 318), (3050, 300))] + [(p, 17.6) for p in N((3066, 330), (3070, 300))]
ST = 2.0; b0 = SITE.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST) + 8, int((b0[3] - GZ) / ST) + 8
gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); ins = shapely.contains(SITE, PT)
EH = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX); H = EH.copy(); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins & ~(fix & ins); H[k] = h(gx[k], gz[k]); fix |= k
for (x, z), h in PIN: i, j = round((x - GX) / ST), round((z - GZ) / ST); H[j - 1:j + 2, i - 1:i + 2] = h; fix[j - 1:j + 2, i - 1:i + 2] = True
free = ins & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n0); dg = np.zeros(n0)
NA = nat(gx.ravel(), gz.ravel()).reshape(NZ, NX); lam = .0006      # 먼 숲은 원래 산 모양을 조금 따라간다
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
dg += lam; b += lam * NA[fj, fi]
H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
up = lambda d: (lambda x, z: base_h(x, z) + d)
REG0 = []; add = lambda n, g, f, m: REG0.append((n, g, f, m))
add('wtop', WSTR, fWS, 'gran')
add('pit', PIT, C(T - 6.2), 'wood')
add('isl', Point(RB).buffer(5.4, 16), C(40.5), 'grass'); add('isl', Point(RB).buffer(11.8, 20), C(39.95), 'redp')
add('bld', MUS, C(TM), 'conc'); add('bld', MUSB, C(TM), 'conc')
MPX = LN((3265.7, 151), (3265.7, 140)); add('mstair', MUSP.union(PG((3274, 148), (3258, 148), (3258, 152), (3274, 152))), steps(MPX, TP, TM, 7), 'gran')
add('bld', BLD, C(T), 'conc'); add('bld', ANX, C(39.5), 'conc'); add('bld', MECH, C(40.4), 'conc'); add('bld', MECH2, C(40.4), 'conc')
for g in (GARD + [EG1, EG2]): add('gard', g, lambda x, z: fPARK(x, z) + .5, 'grass')
for g in GR2: add('gard', g, C(T + .55), 'grass')
add('drive', D_RB, C(39.8), 'asph'); add('drive', PARK.union(D_N), fPARK, 'asph'); add('drive', D_FRONT, fFRONT, 'asph'); add('drive', D_LOOP, fLOOP, 'asph'); add('drive', D_BACK, fBACK, 'asph'); add('drive', CROW.difference(DAL.buffer(1)).difference(BAK.buffer(1)), lambda x, z: fBACK(x, z), 'asph')
add('walk', unary_union([LOOP.buffer(8.6, cap_style=2)]).difference(D_LOOP), lambda x, z: fLOOP(x, z) + .22, 'brickr')
add('plaza', PLZ, C(T), 'plz')
add('turf', TURF, C(39.7), 'turf'); add('cafe', CAFE, C(39.5), 'stonep')
add('fount', FOUNT, C(42.75), 'gran')
add('stp', STP.buffer(3.3, cap_style=2, join_style=1), fSTP, 'brick')
add('stc', STC.buffer(3.4, cap_style=2, join_style=1), fSTC, 'rock'); add('mon', MON, C(18.5), 'stonep'); add('mpath', unary_union([l.buffer(2.6, cap_style=2) for l in MPATH]), up(.06), 'stonep'); add('mpath', MPLZ, up(.05), 'stonep')
for c, h in zip(CT, CTH): add('court', c, C(h), 'court')
add('court', CC, C(CCH), 'court'); add('stand', CC.buffer(2.4).difference(CC), C(CCH + .9), 'conc'); add('stand', CC.buffer(4.5).difference(CC), C(CCH + 1.8), 'conc'); add('stand', CCS.difference(CC), C(CCH + 2.7), 'conc')
add('cpv', CPV, fCPV, 'conc')
LAWN = smooth(PG((3120, 320), (3096, 300), (3070, 268), (3040, 262), (3000, 280), (3010, 320), (3040, 380), (3066, 384), (3100, 380), (3118, 350)), 4); add('lawn', LAWN, base_h, 'grass')
MLAWN = unary_union([MND, FOUNT.buffer(16), LOOP.buffer(16), PG((3236, 560), (3190, 520), (3100, 440), (3080, 400), (3120, 400), (3180, 470), (3250, 500), (3276, 506), (3262, 545))]); add('lawn', MLAWN, base_h, 'dry')
add('lawn', unary_union([BLD.buffer(14), MUS.buffer(5), PARK.buffer(5), MECH.buffer(3), CAFE.buffer(10)]), base_h, 'grass')
add('floor', SITE, base_h, 'floor')
REG = []; used = None
for n, p, f, m in REG0:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f, m))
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
if __name__ == '__main__':
    import cv2; A = gha(gx.ravel(), gz.ravel()).reshape(NZ, NX); gy_, gx_ = np.gradient(A, ST); print(len(REG), '높이', A.min(), A.max(), '계단', hS0, hp(fSTL, *N((3196, 354))[0]))
    sh = np.clip(150 + 90 * (gx_ + gy_), 0, 255); c = cv2.applyColorMap(np.uint8(np.clip((A - 0) * 4, 0, 255)), cv2.COLORMAP_TURBO); im = np.uint8(c * (sh[..., None] / 255)); im[~ins] //= 3; im = cv2.resize(im, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
    for x in range(-3540, -2930, 30):
        for z in range(20, 560, 30): i, j = int((x - GX) / ST), int((z - GZ) / ST); cv2.putText(im, '%.0f' % A[j, i], (i * 4, j * 4), 0, .45, (255, 255, 255), 1)
    cv2.imwrite('/home/claude/nt/gr.png', im)
