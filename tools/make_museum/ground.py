# 바닥 구역과 높이. REG = [(이름, 다각형, 높이함수, 무늬)], 앞에 있는 것이 이긴다. 남는 땅은 매끈한 막(숲 비탈)으로 잇는다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
LP, WL, RW, P0, DK, NG, NR, HL, RL = -43.3, -44.5, -43.5, -35.4, -26.7, -35.0, -36.2, -42.6, -41.6      # 아래 광장 · 못 물 · 못가 길 · 열린마당 · 북쪽 높은 마당 · 북쪽 정원 · 북쪽 찻길 · 한글박물관 · 거울못식당
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
def along(L, kv):                                       # 선을 따라 정한 높이: [(px점, 높이)...]
    d = [L.project(Point(R(*p))) for p, _ in kv]; o = np.argsort(d); f = PchipInterpolator(np.array(d)[o], np.array([h for _, h in kv])[o])
    lo, hi = min(d), max(d); return lambda x, z: f(np.clip(shapely.line_locate_point(L, shapely.points(A1(x), A1(z))), lo, hi))
hp = lambda f, *p: float(f(*p)[0])
road_d = lambda x, z: shapely.distance(ROADB, shapely.points(A1(x), A1(z)))
_sh = lambda x, z: nat(x, z)
OUT = lambda x, z: nat(x, z) + .06 + .39 * sm(1 - road_d(x, z) / 5)      # 길가는 보도 윗면(+.45), 숲 쪽은 원래 땅 바로 위
# ── 찻길 높이 ──
G0 = hp(OUT, *R(583, 1305)); G1 = hp(OUT, *R(550, 1305))
fENT = along(ENT, [((560, 755), -40.2), ((575, 800), -40.6), ((612, 890), -41.8), ((650, 990), -42.9), ((660, 1090), -43.6), ((616, 1215), -44.6), ((583, 1305), G0)])
fENTW = along(ENTW, [((559, 872), -41.9), ((597, 960), -42.5), ((616, 1080), -43.5), ((569, 1205), -44.6), ((550, 1305), G1)])
fNRD = along(NRD, [((556, 745), -40.2), ((600, 615), -39.4), ((668, 380), -38.0), ((735, 150), -36.6), ((1045, 139), NR), ((1750, 212), NR), ((2045, 250), -36.6), ((2064, 560), -37.0), ((2070, 735), -37.4), ((1965, 775), -37.0)])
fBLOT = lambda x, z: np.interp(A1(z), [R(0, 100)[1], R(0, 400)[1], R(0, 700)[1]], [-37.3, -39.0, -41.0])
fBLK = along(BLK, [((462, 690), -41.0), ((520, 785), -41.5), ((559, 872), -41.9)])
fWRK = along(WRK, [((565, 752), -40.2), ((660, 716), -40.4), ((900, 720), -41.2), ((1040, 716), -43.0), ((1106, 716), -43.4)])
fWRK2 = along(WRK2, [((772, 712), -40.7), ((778, 628), -37.6)])
fUPK = along(UPK, [((598, 832), -41.2), ((640, 767), -42.0), ((690, 753), -44.0), ((775, 764), -47.5)])
# ── 광장 ──
GATEZ = [R(0, 1210)[1], R(0, 1400)[1]]
fLPL = lambda x, z: LP + (np.minimum(OUT(x, z), LP) - LP) * sm((A1(z) - GATEZ[0]) / (GATEZ[1] - GATEZ[0]))
# 거울못을 끼고 도는 오름 광장: 계단 세 번 + 완만한 비탈. 각도(도)로 높이를 정한다
T0_, T1_ = 191., 246.; NS = 8; DS = .155 * S; FL_ = [(199., 201.6), (218., 220.6), (236., 238.6)]; RISE = P0 - LP; SLP = RISE - 3 * NS * DS; assert SLP > 0
ang = lambda x, z: np.degrees(np.arctan2(A1(z) - FC[1], A1(x) - FC[0])) % 360
def hfan(t):
    t = A1(t).astype(float); fl = np.zeros(t.shape); gone = np.zeros(t.shape)
    for a, b in FL_: fl += np.clip(np.ceil((t - a) / (b - a) * NS), 0, NS); gone += np.clip(t - a, 0, b - a)
    tot = T1_ - T0_ - sum(b - a for a, b in FL_); return LP + fl * DS + np.clip((t - T0_ - gone) / tot, 0, 1) * SLP
fFAN = lambda x, z: hfan(ang(x, z))
def wedge(a, b, r=420): q = [(FC[0] + r * cos(radians(t)), FC[1] + r * sin(radians(t))) for t in np.linspace(a, b, max(2, int((b - a) / 3) + 2))]; return Polygon([FC] + q)
FANP = []; cut = [T0_ - 20]
for a, b in FL_: FANP.append((wedge(cut[-1], a), None)); [FANP.append((wedge(a + (b - a) * i / NS, a + (b - a) * (i + 1) / NS), float(hfan(a + (b - a) * (i + .5) / NS)[0]))) for i in range(NS)]; cut.append(b)
FANP.append((wedge(cut[-1], 275), None))
# 북쪽 큰 계단
NG_ = 36; GA, GB = R(1193, 474), R(1196, 423); gu = np.array(GB) - GA; GLn = np.hypot(*gu); gu /= GLn; gn = np.array((-gu[1], gu[0]))
def slab(a, b, w=80): p = [np.array(GA) + gu * a - gn * w, np.array(GA) + gu * b - gn * w, np.array(GA) + gu * b + gn * w, np.array(GA) + gu * a + gn * w]; return Polygon(p)
GSTP = [(slab(-20 if i == 0 else GLn * i / NG_, GLn * (i + 1) / NG_ if i < NG_ - 1 else GLn + 20), P0 + (DK - P0) * (i + 1) / NG_) for i in range(NG_)]
fGST = lambda x, z: P0 + (DK - P0) * np.clip(np.ceil(((A1(x) - GA[0]) * gu[0] + (A1(z) - GA[1]) * gu[1]) / GLn * NG_), 1, NG_) / NG_
fDR = lambda x, z: NG + (DK - NG) * np.clip((A1(x) - R(1272, 0)[0]) / (R(1408, 0)[0] - R(1272, 0)[0]), 0, 1)
fNPL = lambda x, z: np.where(A1(x) < R(830, 0)[0], NG - 2.6 * sm((A1(z) - R(0, 420)[1]) / (R(0, 640)[1] - R(0, 420)[1])), NG + (NR + .2 - NG) * sm((R(0, 230)[1] - A1(z)) / 30))
fPRM = lambda x, z: np.interp(A1(x), [R(1380, 0)[0], R(1470, 0)[0], R(1870, 0)[0]], [P0, P0, -36.8])
fLOW = lambda x, z: np.interp(A1(x), [R(1420, 0)[0], R(1560, 0)[0], R(1680, 0)[0]], [RL, -40.6, -38.4])
fMAL = lambda x, z: np.interp(A1(x), [R(1210, 0)[0], R(1360, 0)[0]], [LP, HL])
fHP = along(HPATH, [((1370, 1487), HL), ((1317, 1535), -43.2), ((1290, 1600), hp(OUT, *R(1290, 1600)))])
D = lambda l, w, cap=2: l.buffer(w * K / 2, cap_style=cap)
D_ENT, D_ENTW, D_NRD, D_SRV, D_BLK, D_WRK, D_WRK2, D_UPK = D(ENT, 21), D(ENTW, 20), D(NRD, 13.5), D(SRV, 12), D(BLK, 12), D(WRK, 14), D(WRK2, 13), D(UPK, 11)
D_RING = D(RING, 15); CITY = unary_union([WING, WLOW, WGRID, WG2, EAST, EASTN, ETER, SEB, SEC, ANNEX, ROOF])
# 못 북쪽·서쪽 비탈: 광장 밑 첫 단(나무 심은 단)과 아랫단
TOPS = unary_union([PLZ, FAN]); POL = POND.buffer(8.5); _nb = PG(c3((420, 420), (500, 200), (800, 120), (1480, 110), (1480, 180), (1180, 185), (1080, 250), (1060, 330), (560, 330), (560, 700), (470, 560)))
def fTOP(x, z): x, z = A1(x), A1(z); return np.where(shapely.distance(PLZ, shapely.points(x, z)) < shapely.distance(FAN, shapely.points(x, z)), P0, fFAN(x, z))
TER1 = TOPS.buffer(13).difference(TOPS).intersection(_nb).difference(POL.buffer(4)).difference(REST.buffer(6)); fTER1 = lambda x, z: np.maximum(np.minimum(fTOP(x, z) - 1.0, -38.6), RW + .6)
RTER = PG(c3((1085, 262), (1136, 218), (1262, 370), (1235, 400), (1180, 360)))                     # 거울못식당 앞마루
ISLH = lambda f: (lambda x, z: f(x, z) + .35)
PADS = [(CITY.buffer(3).difference(PLZ), C(P0)), (PLZ.buffer(.4), C(P0)), (D_UPK, fUPK), (D_WRK, fWRK), (D_WRK2, fWRK2), (D_ENT, fENT), (D_ENTW, fENTW), (D_BLK, fBLK), (D_NRD, fNRD), (D_SRV, C(NR)), (BLOT.buffer(1), fBLOT), (unary_union(ISL), fENT),
        (DECK.buffer(.4), C(DK)), (DRMP, fDR), (NPLZ, fNPL), (DRMP.union(DECK).buffer(9), C(NG)), (FAN, fFAN), (RTER.union(REST.buffer(1)), C(RL)), (POL, C(RW)), (D_RING.buffer(2), C(RW + .1)), (TER1, fTER1), (PROM, fPRM), (BELLY, C(-36.8)), (LOWP, fLOW), (LPL.buffer(.4), fLPL), (INFO.buffer(4), C(LP)), (BRK, C(LP)), (MALL, fMAL), (unary_union([HANP, HAN.buffer(6), HANX.buffer(3), HLAWN]), C(HL)),
        (NSOIL, C(NG)), (MORAN.buffer(3), C(NG)), (SAND, C(NG)), (SYARD, C(NR)), (CONS.buffer(5), C(-36.4)), (TOIL.buffer(3), C(-36.5)), (unary_union([GLS, GLS2]).buffer(2), C(LP)), (STN, C(-42.6)), (MIR.buffer(2), C(-42.8)), (LOT1.buffer(1.5), C(-43.9)), (LOT2.buffer(1.5), C(-43.9)), (unary_union([PART1, PART2]), C(-43.5))]
PIN = [(R(1650, 870), -38.6), (R(1750, 870), -38.2), (R(1850, 900), -38.0), (R(2000, 860), -39.4), (R(1880, 1000), -40.4), (R(1700, 960), -41.0), (R(1560, 940), -41.8), (R(1120, 1120), -42.6)]
ST = 2.; b0 = SITE0.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST) + 8, int((b0[3] - GZ) / ST) + 8
gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); shapely.prepare(SITE0); ins = shapely.contains(SITE0, PT)
EH = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX); H = EH.copy(); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins & ~(fix & ins); H[k] = h(gx[k], gz[k]); fix |= k
for (x, z), h in PIN: i, j = round((x - GX) / ST), round((z - GZ) / ST); H[j - 1:j + 2, i - 1:i + 2] = h; fix[j - 1:j + 2, i - 1:i + 2] = True
free = ins & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n0); dg = np.zeros(n0)
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
up = lambda d: (lambda x, z: base_h(x, z) + d)
REG0 = []; add = lambda n, g, f, m: REG0.append((n, g, f, m))
# 찻길·주차장
for g in ISL: add('isl', g, lambda x, z: np.maximum(fENT(x, z), fENTW(x, z) - .2) + .3, 'grass')
for g in BISL: add('isl', g, ISLH(fBLOT), 'grass')
add('drive', D_UPK, fUPK, 'asph'); add('drive', D_WRK2, fWRK2, 'asph')
add('bld', CITY.difference(ROOF).buffer(.01), C(P0), 'conc'); add('bld', CONS, C(-36.4), 'conc'); add('bld', TOIL, C(-36.5), 'conc'); add('bld', INFO, C(LP), 'conc'); add('bld', REST, C(RL), 'conc'); add('bld', HAN, C(HL), 'stonep'); add('bld', HANX, C(HL), 'conc')
for g, h in GSTP: add('gst', g.intersection(GST), C(h), 'gran')
SL_ = [PG(c2(*q)) for q in (((-162, 700), (18, 712), (16, 753), (-165, 743)), ((42, 715), (98, 718), (95, 758), (40, 755)), ((102, 695), (243, 722), (241, 767), (99, 757)), ((388, 738), (455, 741), (452, 783), (385, 779)), ((466, 745), (522, 748), (519, 798), (462, 795)), ((534, 740), (636, 755), (634, 795), (531, 790)), ((650, 768), (737, 774), (735, 802), (648, 798)), ((985, 770), (1008, 771), (1006, 808), (983, 806)))]
for g in SL_: add('lawn2', g, C(P0 + .22), 'turf2')
add('drive', D_WRK.difference(PLZ), fWRK, 'asph')
add('plaza', PLZ, C(P0), 'plz2'); add('deck', DECK, C(DK), 'gslab'); add('dramp', DRMP, fDR, 'gslab')
add('podi', PODI, C(P0), 'gslab'); add('gard', GSUN, C(P0 - 2.6), 'grass')
for w, h in FANP: add('fan' if h is None else 'fstep', w.intersection(FAN), fFAN if h is None else C(h), 'gslab' if h is None else 'gran')
add('drive', D_ENT, fENT, 'asph'); add('drive', D_ENTW, fENTW, 'asph'); add('drive', D_BLK, fBLK, 'asph'); add('canop', CANO.buffer(1.5), lambda x, z: fNRD(x, z) + .22, 'gslab'); add('drive', D_NRD, fNRD, 'asph'); add('drive', D_SRV, C(NR), 'asph'); add('drive', BLOT, fBLOT, 'asph'); add('drive', SYARD, C(NR), 'asph')
add('walk', unary_union([ENT.buffer(21 * K / 2 + 3.4, cap_style=2), ENTW.buffer(20 * K / 2 + 2.2, cap_style=2)]), lambda x, z: np.where(shapely.distance(ENT, shapely.points(A1(x), A1(z))) < shapely.distance(ENTW, shapely.points(A1(x), A1(z))), fENT(x, z), fENTW(x, z)) + .22, 'brickr')
add('walk', NRD.buffer(13.5 * K / 2 + 2.6, cap_style=2).intersection(SITE0), lambda x, z: fNRD(x, z) + .22, 'gslab')
add('npl', NPLZ, fNPL, 'gslab'); add('lpl', LPL, fLPL, 'gslab'); add('brk', BRK, C(LP + .02), 'brickr')
add('prom', PROM, fPRM, 'gslab'); add('belly', BELLY, C(-36.8), 'gslab'); add('lowp', LOWP, fLOW, 'gslab'); add('rter', RTER, C(RL), 'deckw')
add('ring', POND.buffer(8.5).difference(POND).difference(PENI), C(RW), 'gslab'); add('ring', D_RING, C(RW + .1), 'cobble')
add('ter', TER1, fTER1, 'grass')
add('mall', MALL, fMAL, 'gslab'); add('hanp', HANP, C(HL), 'brickr')
add('wat', MORAN, C(NG - .9), 'bed'); add('soil', NSOIL, C(NG), 'soil'); add('soil', SAND, C(NG + .05), 'sand')
add('wat', MIR, C(-43.6), 'bed'); add('wat', LOT1, C(-44.9), 'bed'); add('wat', LOT2, C(-44.9), 'bed')
add('part', PART1, C(-43.35), 'latt'); add('part', PART2, C(-43.35), 'latt')
for l in (OP1, OP2, OP3, OP4): add('path', l.buffer(1.9, cap_style=1), up(.05), 'ochre')
add('path', HPATH.buffer(3.4, cap_style=1), lambda x, z: fHP(x, z) + .03, 'brickr'); add('path', HPATH2.buffer(1.8, cap_style=1), up(.05), 'ochre')
add('lawn', STN, base_h, 'grass'); add('lawn', HLAWN, base_h, 'dry'); add('lawn', PENI, base_h, 'dry')
LAWN = unary_union([CITY.buffer(12), NSOIL.buffer(24), SAND.buffer(30), TOPS.buffer(20), LPL.buffer(5), HAN.buffer(14), HANX.buffer(8), BELLY.buffer(6), D_ENT.buffer(7), D_RING.buffer(8), CONS.buffer(8), LOT1.buffer(5), PART1.buffer(4), PART2.buffer(4)]); add('lawn', LAWN, base_h, 'grass')
add('floor', SITE0, base_h, 'floor')
REG = []; used = None
for n, p, f, m in REG0:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.008), f, m))
[shapely.prepare(r[1]) for r in REG]; shapely.prepare(SITE); _BX = np.array([r[1].bounds for r in REG])
def gha(x, z):                                          # 걷는 바닥 높이
    x, z = A1(x).ravel(), A1(z).ravel(); o = OUT(x, z); d = np.zeros(o.shape, bool); xa, xb, za, zb = x.min(), x.max(), z.min(), z.max()
    for (n, g, f, m), bb in zip(REG, _BX):
        if bb[0] > xb or bb[2] < xa or bb[1] > zb or bb[3] < za: continue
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
    import cv2; A = gha(gx.ravel(), gz.ravel()).reshape(NZ, NX); gy_, gx_ = np.gradient(A, ST); print(len(REG), '높이', A[ins].min(), A[ins].max())
    sh = np.clip(150 + 90 * (gx_ + gy_), 0, 255); c = cv2.applyColorMap(np.uint8(np.clip((A + 48) * 11, 0, 255)), cv2.COLORMAP_TURBO); im = np.uint8(c * (sh[..., None] / 255)); im[~ins] //= 3; im = cv2.resize(im, None, fx=3.4, fy=3.4, interpolation=cv2.INTER_NEAREST)
    for x in range(int(b0[0]), int(b0[2]), 40):
        for z in range(int(b0[1]), int(b0[3]), 36): i, j = int((x - GX) / ST), int((z - GZ) / ST); cv2.putText(im, '%.0f' % A[j, i], (int(i * 3.4), int(j * 3.4)), 0, .4, (255, 255, 255), 1)
    cv2.imwrite('/home/claude/w/gr.png', im)
