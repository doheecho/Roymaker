# 바닥: 구역(다각형·높이·무늬)과 높이. 남는 땅은 가장자리·평평한 자리·길 높이를 매끈하게 잇는 막으로 채운다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
def along(L, d, h): f = PchipInterpolator(np.array(d, float), np.array(h, float)); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(A1(x), A1(z))), d[0], d[-1]))
def tilt(p, q, hp, hq): p, q = np.array(p, float), np.array(q, float); u = (q - p) / ((q - p) @ (q - p)); return lambda x, z: hp + (hq - hp) * np.clip((A1(x) - p[0]) * u[0] + (A1(z) - p[1]) * u[1], 0, 1)
ccap = lambda g, r, n=16: g.buffer(r, n, cap_style=2)
class Path:                                             # 산책로: 마디(x, z[, 높이]) · 폭 · 무늬. 높이가 없으면 둘레 땅을 따라간다
    def __init__(s, n, q, w, m, kind='path'): s.n, s.w, s.m, s.kind = n, w, m, kind; s.l = curve([p[:2] for p in q]); s.q = q; s.L = s.l.length; s.g = ccap(s.l, w / 2); s.f = None
    def setf(s, base=None):
        d = [s.l.project(Point(p[:2])) for p in s.q]
        if all(len(p) > 2 for p in s.q): dd, k = np.unique(np.round(d, 3), return_index=True); s.f = PchipInterpolator(dd, [s.q[i][2] for i in k]); return
        t = np.linspace(0, s.L, max(4, int(s.L / 5))); P = np.array([s.l.interpolate(v).coords[0] for v in t]); h = base(P[:, 0], P[:, 1]); h1 = gaussian_filter1d(h, 2.2, mode='nearest'); h1[0], h1[-1] = h[0], h[-1]; s.f = PchipInterpolator(t, h1)
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.l, shapely.points(A1(x), A1(z))), 0, s.L))
# ── 소월로3길 위를 덮은 땅(굴) ──
TS0, TS1 = R_3.line.project(Point(-6131, 57)), R_3.line.project(Point(-6058, -4)); TUN = substring(R_3.line, TS0, TS1); DECK = TUN.buffer(R_3.w / 2 + R_3.sw + .6, cap_style=2)
DKH = along(R_3.line, [TS0, (TS0 + TS1) / 2, TS1], [44.0, 45.0, 44.4])      # 덮은 땅 윗면
def EDGE(x, z):                                         # 부지 가장자리 높이: 굴 옆은 덮은 땅 높이, 나머지는 바깥 땅
    x, z = A1(x), A1(z); P = shapely.points(x, z); o = OUT(x, z); s = shapely.line_locate_point(R_3.line, P); d = shapely.distance(R_3.line, P); k = sm(1 - np.maximum(0, np.maximum(TS0 - s, s - TS1)) / 16) * (d < R_3.w / 2 + R_3.sw + 6); return o + (DKH(x, z) - o) * k
# ══ A. 백범광장 ══
LAWN = rnd(PG((-6240, -134), (-6218, -128), (-6185, -101), (-6160, -84), (-6140, -68), (-6146, -46), (-6168, -42), (-6197, -45), (-6233, -43), (-6241, -52), (-6252, -74), (-6256, -100), (-6252, -122)), 4)
KIM = PG((-6163, -95), (-6153, -101), (-6138, -99), (-6130, -114), (-6110, -97), (-6121, -79), (-6111, -68), (-6115, -62)); LEE = PG((-6236, -139), (-6226, -146), (-6212, -151), (-6197, -144), (-6195, -121), (-6200, -116)); YUS = PG((-6386, -212), (-6354, -214), (-6360, -176), (-6381, -174))
HAN = PG((-6050, -99), (-6024, -81.5), (-6036, -66), (-6061, -84)); HANY = PG((-6064, -90), (-6050, -103), (-6018, -82), (-6030, -58), (-6052, -62)); HPK = PG((-6044, -59), (-6010, -72), (-5984, -58), (-5978, -50), (-5994, -43), (-6024, -40), (-6044, -33)); HPV = PG((-5984, -58), (-5975, -72), (-5962, -70), (-5960, -56), (-5976, -46), (-5990, -46))
PA = [Path('들머리', [(-6482, -229, -2.2), (-6472, -187, 2.2), (-6457, -167, 5.2), (-6437, -145, 8.4), (-6410, -127, 11.4), (-6400, -110, 13), (-6387, -97, 14.6), (-6375, -87, 15.6), (-6350, -75, 18), (-6310, -54, 21), (-6295, -51, 22), (-6275, -61, 23.4), (-6262, -77, 24.8), (-6264, -100, 26), (-6266, -117, 26.6), (-6257, -131, 27.2), (-6241, -138, 27.6)], 8, 'pave'),
      Path('분홍 벽돌길', [(-6250, -38, 26.4), (-6236, -37.5, 27.2), (-6201, -39.5, 28.4), (-6166, -36, 31), (-6140, -26, 34.8), (-6123, -17, 38), (-6101, -4, 43.2), (-6090, 3, 45)], 6.4, 'brick'),
      Path('오르막 굽이길', [(-6268, -120), (-6271, -140), (-6269, -167), (-6277, -176), (-6286, -170), (-6300, -130), (-6314, -95), (-6322, -84), (-6335, -85), (-6340, -97), (-6332, -117), (-6324, -135), (-6329, -147), (-6340, -140), (-6355, -120), (-6375, -100), (-6386, -96)], 4.6, 'pave'),
      Path('김유신상 길', [(-6386, -98), (-6380, -125), (-6365, -147), (-6350, -170), (-6358, -190)], 4.2, 'pave'), Path('성곽 윗길', [(-6506, -157.5), (-6490, -157), (-6475, -150), (-6437, -143)], 3.6, 'pave'), Path('가로길', [(-6411, -125), (-6430, -101)], 3.2, 'pave'), Path('가로길2', [(-6408, -129), (-6400, -147), (-6377, -156)], 3, 'dirt'),
      Path('성곽 아랫길', [(-6506, -94), (-6477, -80), (-6440, -69), (-6420, -66), (-6390, -45), (-6350, -17), (-6325, -1), (-6302, 1), (-6265, -9), (-6227, -15), (-6212, -9), (-6187, 5), (-6168, 6), (-6144, 1), (-6130, -14)], 5, 'pave'),
      Path('잇는 길', [(-6217, -38), (-6225, -14)], 4, 'dirt'), Path('남쪽 고리', [(-6184, 6), (-6207, 20), (-6224, 39), (-6214, 63), (-6203, 84), (-6190, 98), (-6181, 104)], 3.8, 'dirt'), Path('비탈길', [(-6226, -13), (-6228, 6), (-6232, 24)], 3.6, 'dirt'),
      Path('광장 둘레길', [(-6197, -113, 28), (-6181, -109, 28.2), (-6157, -89, 29), (-6131, -70, 30.6), (-6107, -54, 32.6), (-6090, -65, 32.6), (-6079, -74, 32.2), (-6078, -91, 31), (-6081, -105, 30)], 4.6, 'pave'), Path('광장 동쪽길', [(-6106, -54, 32.6), (-6110, -35, 35.6), (-6119, -20, 38)], 3.6, 'dirt'),
      Path('윗길', [(-6195, -114, 28), (-6179, -115, 28), (-6164, -125, 27.6), (-6149, -130, 27.2), (-6131, -128, 27.4), (-6116, -116, 28.6), (-6101, -109, 29.6), (-6079, -105, 30), (-6053, -106, 29.8), (-6033, -99, 30), (-6012, -82, 30.8), (-5983, -61, 32.8)], 3.8, 'pave')]
# ══ B. 위 광장·기념관·도서관·유적전시관·오름길 ══
L_ = 52.5; F_ = T - 2.5                                # 남산도서관 바닥, 안중근의사기념관 바닥(한 단 낮음)
E_ = lambda mx, mz: (EDU[0] + mx * S, EDU[1] + mz * S)          # 정보원 GLB 좌표 → raw
PLAZA = unary_union([PG(E_(-37.5, -5), (-5954, 45), (-5988, 126), (-5978, 142), (-5975, 166), (-5925, 171), (-5888, 152), (-5889, 122), (-5901, 105), (-5894, 78), (-5866, 62), E_(38, 11), E_(31, 9), E_(33, -20), E_(-31, -20), E_(-31, -7)), PG(E_(-39.6, 3.8), E_(-35.2, -5.8), E_(-25, -4), (-5950, 40), (-5956, 50), (-5972, 50)), Point(-5957.7, 155.7).buffer(18)])
AHN = [(-6069, 161), (-6006, 188), (-6027, 236), (-6090, 205)]; AHNP = PG(*AHN); AYARD = PG((-6005, 186), (-5980, 176), (-5968, 196), (-5980, 222), (-6000, 250), (-6030, 240)); ALAWN = PG((-6061, 160), (-6038, 108), (-6008, 127), (-5990, 134), (-5982, 168), (-6004, 181))
LIB = [(-5929.6, 236.5), (-5872, 269), (-5904, 328), (-5962.7, 294.6)]; LIBP = PG(*LIB); LPK = PG((-5908, 213), (-5819, 253), (-5864, 332), (-5874, 324), (-5846, 282), (-5874, 241)); LYARD = unary_union([LIBP.buffer(3, join_style=2), LPK, PG((-5896, 229), (-5874, 241.5), (-5846, 281), (-5858, 303), (-5869, 322), (-5900, 332))])
LANE = Path('순환 찻길', [(-5802, 438, 45.6), (-5796, 403, 47.4), (-5792, 361, 49.1), (-5773, 303, 51.4), (-5766, 268, 52.7), (-5773, 253, 53.2), (-5792, 232, 53.9), (-5815, 215, 54.4), (-5846, 199, 54.8), (-5869, 188, 55), (-5896, 175, 55), (-5925, 158, 55)], 10.5, 'asph')
DRIVE = Path('도서관 진입로', [(-5912, 402, 46.9), (-5896, 372, 48.6), (-5880, 346, 50.9), (-5868, 325, 52.5), (-5862, 314, 52.5)], 13, 'asph')
FTN = Point(-5827, 113).buffer(14.6, 24); JOS = PG((-5784, 128), (-5765, 124), (-5757, 143), (-5776, 150)); INFO = PG((-5884, 53), (-5866, 50), (-5852, 76), (-5866, 80))
CANO = [[(-5892, 121.5), (-5848, 114.6), (-5854, 145), (-5888.5, 149)], [(-5848, 114.6), (-5731, 176), (-5744, 200), (-5854, 145)]]; CANP = unary_union([PG(*q).buffer(.1) for q in CANO])
CAX = LineString([(-5890, 135), (-5851, 130), (-5738, 188)]); fCAN = along(CAX, [0, 20, 39, CAX.length], [55.1, 55.4, 56.2, 60.6])
RUIN = curve([(-5738, 188, ), (-5731, 191), (-5696, 205), (-5669, 213), (-5646, 228), (-5619, 243), (-5592, 251), (-5569, 255), (-5541, 259)]); fRUIN = along(RUIN, [0, 45, 75, 102, 133, 161, 184, RUIN.length], [60.6, 62.6, 64.3, 66, 68.2, 70.2, 71.8, 73.6])
_ch = [74.5, 75, 75, 74.2, 73, 72.4, 72.8, 74, 75.2, 76.2, 77.6, 79.6, 83.4, 89.2, 98.6, 109.2]; _cp = np.array(CLIMB); _nh = nat(_cp[:, 0], _cp[:, 1]); _nh = np.maximum.accumulate(gaussian_filter1d(_nh, 1.0)); _hh = _ch + list(np.maximum.accumulate(np.maximum(_nh[16:], 112))); _hh[-2:] = [165.9, 167.1]; _hh = list(np.minimum(_hh, 167.1))
STEPS = Path('오름 계단', [(p[0], p[1], h) for p, h in zip(CLIMB, _hh)], 5.2, 'stepg', 'climb')
JAM = Point(-5392, 62).buffer(15, 16).union(PG((-5402, 84), (-5383, 84), (-5383, 66), (-5402, 66))); JH = 79.8                                       # 잠두봉 전망대
STEPS.setf(); _pv = STEPS.l.project(Point(-5240, 220)); PAV = (-5221.5, 213.5); PVH = float(STEPS.f(_pv)) + .2; PVP = unary_union([Point(PAV).buffer(13, 16), LineString([PAV, STEPS.l.interpolate(_pv).coords[0]]).buffer(3.2)])      # 팔각정 쉼터
PB = [LANE, DRIVE, STEPS, Path('기념관 오름길', [(-6074, 15, 45.1), (-6066, 22, 45.6), (-6055, 37, 47.6), (-6043, 52, 49.2), (-6027, 80, 52), (-6004, 111, 54.6), (-5986, 124, 55)], 6.4, 'brick'),
      Path('전시관 윗길', [(-5898, 78, 55), (-5869, 88, 55.6), (-5831, 89, 56.8), (-5792, 103, 58.4), (-5738, 126, 60.4), (-5692, 149, 62), (-5673, 165, 62.8), (-5657, 189, 63.8), (-5619, 209, 66), (-5608, 226, 67.4), (-5588, 240, 69.8), (-5550, 247.5, 73), (-5527, 248, 74), (-5508, 244, 74.5)], 6, 'pave'),
      Path('가로 산책로', [(-5740, 127, 60.3), (-5758, 157, 58.9)], 4, 'dirt'), Path('전시관 고리', [(-5741, 171, 60.4), (-5729, 169, 60.8), (-5715, 176, 61.4), (-5703, 198, 62), (-5704, 223, 61.6)], 4, 'dirt'), Path('성벽 가로길', [(-5694, 241), (-5681, 218), (-5665, 199), (-5652, 192)], 4.4, 'dirt'),
      Path('성벽 아랫길', [(-5692, 241), (-5668, 246), (-5640, 245), (-5608, 256), (-5574, 265), (-5548, 269)], 4, 'dirt'), Path('도서관 숲길', [(-5776, 372), (-5756, 334), (-5726, 282), (-5697, 242)], 3.6, 'dirt'), Path('정보원 옆길', [(-5889, 62, 55), (-5880, 52, 55)], 4, 'pave')]
ramp = lambda a, b, ha, hb, w: (LineString([a, b]).buffer(w, cap_style=2), tilt(a, b, ha, hb))
WSTR = ramp(E_(-65.9, -14), E_(-37.2, -1), ST0 - .7, T - .7, 7.6); NSTR = ramp(E_(46, -19), E_(32.3, 10.9), ST0 - .7, T - .7, 6.6)      # 정보원 GLB 계단 밑
FRONT = unary_union([PG(E_(-36, -26.2), E_(40, -26.2), E_(44, -31), E_(40, -50), E_(-40, -50), E_(-58, -24), E_(-50, -20)), Point(E_(-38.4, -16)).buffer(15.5 * S)]).difference(unary_union([PLAZA, WSTR[0].buffer(1), PG(E_(-34, -26.2), E_(36, -26.2), E_(36, 0), E_(-30, 0))]))      # 정보원 북쪽 돌벽 앞(길 높이)
PADS = dict(a=[(LAWN, C(27.6)), (KIM, C(31)), (LEE, C(28.4)), (HANY, C(31.4)), (HPK, tilt((-6040, -50), (-5982, -56), 31.6, 33.2)), (HPV, tilt((-5988, -56), (-5962, -62), 33, 32.2))],
            b=[(PLAZA, C(T)), WSTR, NSTR, (FRONT, C(ST0)), (ALAWN, C(T)), (AHNP.buffer(5, join_style=2), C(F_)), (AYARD, tilt((-5976, 188), (-6014, 212), T, F_)), (LYARD, C(L_)), (FTN, C(57.4)), (JOS, C(58.8)), (INFO, C(55.4)), (CANP.buffer(1.5), fCAN), (ccap(RUIN, 7), fRUIN), (JAM, C(JH)), (PVP, C(PVH))])
# ── 부지마다 막 풀기 ──
ST = 2.
class Ground:
    def __init__(s, site, pads, paths):
        s.site, s.pads, s.paths = site, pads, paths; b = site.bounds; s.x0, s.z0 = floor(b[0]) - 8, floor(b[1]) - 8; s.nx, s.nz = int((b[2] - s.x0) / ST) + 8, int((b[3] - s.z0) / ST) + 8; gx, gz = np.meshgrid(s.x0 + ST * np.arange(s.nx), s.z0 + ST * np.arange(s.nz)); s.gx, s.gz = gx, gz; s.pt = shapely.points(gx, gz); s.ins = shapely.contains(site, s.pt); s.eh = EDGE(gx.ravel(), gz.ravel()).reshape(gx.shape); s.na = nat(gx.ravel(), gz.ravel()).reshape(gx.shape)
        for p in paths:
            if all(len(q) > 2 for q in p.q): p.setf()
        s.solve([p for p in paths if p.f]); [p.setf(s.base) for p in paths if not p.f]; s.solve(paths)
    def solve(s, paths):
        H = s.eh.copy(); fix = ~s.ins; done = fix.copy()
        for g, h in s.pads + [(ccap(p.l, p.w / 2 + .8), p.h) for p in paths]:
            k = shapely.contains(g, s.pt) & ~done; H[k] = h(s.gx[k], s.gz[k]); done |= k
        fj, fi = np.nonzero(~done); ids = -np.ones(H.shape, int); ids[fj, fi] = range(len(fj)); n = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n); dg = np.zeros(n); lam = .004
        for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
        dg += lam; b += lam * s.na[fj, fi]; H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n)]), np.concatenate(Ac + [np.arange(n)]))), shape=(n, n)), b); s.H = H
    def base(s, x, z): return map_coordinates(s.H, [np.clip((A1(z) - s.z0) / ST, 0, s.nz - 1), np.clip((A1(x) - s.x0) / ST, 0, s.nx - 1)], order=1)
    def regions(s, R0):                                 # 앞에 있는 것이 이긴다
        R, used = [], None
        for n, p, f, m in R0:
            p = p.intersection(s.site).buffer(0); r = (p if used is None else p.difference(used)).buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
            R += [(n, g.simplify(.04), f, m) for g in geoms(r, .4)]
        [shapely.prepare(r[1]) for r in R]; s.reg = R
    def gha(s, x, z):                                   # 걷는 바닥 높이
        x, z = A1(x), A1(z); o = EDGE(x, z); d = np.zeros(o.shape, bool)
        for n, g, f, m in s.reg:
            k = ~d & shapely.intersects_xy(g, x, z)
            if k.any(): o[k] = f(x[k], z[k]); d |= k
        r = ~d & shapely.contains_xy(s.site, x, z)
        if r.any(): o[r] = s.base(x[r], z[r])
        return o
GA, GB = Ground(SA, PADS['a'], PA), Ground(SB, PADS['b'], PB)
pr_ = lambda G, kinds=None: [('path', p.g, p.h, p.m) for p in G.paths if p.m not in ('asph', 'stepg')]
GA.regions([('pl', KIM, C(31), 'gran'), ('pl', LEE, C(28.4), 'gran'), ('pl', HAN, C(31.4), 'gran'), ('pl', HANY, C(31.4), 'sand')] + [('pk', HPK, PADS['a'][4][1], 'gran'), ('pk', HPV, PADS['a'][5][1], 'gran')] + pr_(GA) + [('yu', YUS, GA.base, 'gran'), ('lawn', LAWN, C(27.6), 'lawn'), ('lawn2', unary_union([LAWN.buffer(9), ccap(PA[1].l, 14), ccap(LineString([(-6506.8, -155.7), (-6503.5, -134), (-6489.6, -116.8), (-6460, -101), (-6396, -75.5), (-6339, -35.4), (-6314, -18.5), (-6289, -17.7), (-6245.5, -30)]), 20), ccap(PA[0].l, 11)]), GA.base, 'grass'), ('forest', SA, GA.base, 'forest')])
APAD = AHNP.buffer(5, join_style=2); STOOL = PG((-6044, 168), (-6030, 174), (-6034, 183), (-6048, 177))
GB.regions([('asph', LANE.g, LANE.h, 'asph'), ('ahn', AHNP, C(F_), 'conc'), ('ahny', APAD.difference(AHNP), C(F_), 'gravel'), ('ahnyd', AYARD, PADS['b'][6][1], 'gran'), ('front', FRONT, C(ST0), 'paver'), ('wst', WSTR[0], WSTR[1], 'conc'), ('nst', NSTR[0], NSTR[1], 'conc'), ('park', PG((-5949, 52), (-5903, 50), (-5898, 72), (-5905, 104), (-5896, 122), (-5900, 138), (-5948, 138), (-5980, 122)), C(T), 'paver'), ('plaza', PLAZA, C(T), 'gran'),
            ('fount', FTN, C(57.4), 'gran'), ('josen', JOS, C(58.8), 'conc'), ('info', INFO, C(55.4), 'paver'), ('can', CANP, fCAN, 'earth'), ('lib', LIBP, C(L_), 'conc'), ('asph', unary_union([DRIVE.g.difference(LYARD)]), DRIVE.h, 'asph'), ('asph', LPK, C(L_), 'asph'), ('asph', DRIVE.g, C(L_), 'asph'), ('lyard', LYARD, C(L_), 'paver'), ('jam', JAM, C(JH), 'deck'), ('pav', PVP, C(PVH), 'deck')] + pr_(GB)
           + [('ahnl', ALAWN, C(T), 'grass'), ('climb', STEPS.g, lambda x, z: STEPS.h(x, z) - .9, 'dirt'), ('lawn', unary_union([PG((-5900, 76), (-5869, 80), (-5831, 80), (-5792, 94), (-5736, 118), (-5668, 156), (-5650, 184), (-5612, 202), (-5600, 232), (-5545, 240), (-5545, 275), (-5600, 268), (-5660, 250), (-5700, 250), (-5760, 222), (-5800, 200), (-5850, 180), (-5900, 158))]), GB.base, 'dry'), ('grass', unary_union([LYARD.buffer(8), PLAZA.buffer(7), ccap(LANE.l, 9), ccap(DRIVE.l, 12)]), GB.base, 'grass'), ('forest', SB, GB.base, 'forest')])
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__':
    import cv2
    for k, G in (('a', GA), ('b', GB)):
        A = G.gha(G.gx.ravel(), G.gz.ravel()).reshape(G.gx.shape); gy, gx = np.gradient(A, ST); sh = np.clip(150 + 90 * (gx + gy), 40, 255); c = cv2.applyColorMap(np.uint8(np.clip((A - A.min()) * 255 / (A.max() - A.min()), 0, 255)), cv2.COLORMAP_TURBO); im = np.uint8(c * (sh[..., None] / 255)); im[~G.ins] //= 3; z = 4 if k == 'a' else 3; im = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
        for x in range(int(G.x0) // 40 * 40 + 40, int(G.gx.max()), 40):
            for y in range(int(G.z0) // 40 * 40 + 40, int(G.gz.max()), 40): i, j = int((x - G.x0) / ST), int((y - G.z0) / ST); cv2.putText(im, '%.0f' % A[j, i], (i * z, j * z), 0, .42, (255, 255, 255), 1)
        cv2.imwrite(f'/home/claude/work/gr_{k}.png', im); print(k, A.min(), A.max(), im.shape, len(G.reg))
        for p in G.paths: d = np.arange(0, p.L, 3); g = np.diff(p.f(d)) / 3; print('  ', p.n, round(p.L), '높이', round(float(p.f(0)), 1), '→', round(float(p.f(p.L)), 1), '기울기', round(float(np.abs(g).max()), 2), '땅깎기/쌓기', round(float((p.f(d) - nat(*np.array([p.l.interpolate(v).coords[0] for v in d]).T)).min()), 1), round(float((p.f(d) - nat(*np.array([p.l.interpolate(v).coords[0] for v in d]).T)).max()), 1))
