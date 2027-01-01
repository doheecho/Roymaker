# 바닥 구역과 높이. REG = [(이름, 다각형, 높이함수, 무늬)], 앞에 있는 것이 이긴다. 남는 땅은 원래 산 모양을 따르는 매끈한 막으로 잇는다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
pos = lambda L, x, z: shapely.line_locate_point(L, shapely.points(A1(x), A1(z)))
def along(L, d, h): f = PchipInterpolator(np.array(d, float), h); return lambda x, z: f(np.clip(pos(L, x, z), d[0], d[-1]))
def steps(L, h0, h1, n): return lambda x, z: h0 + (h1 - h0) * np.minimum(n, np.floor(np.clip(pos(L, x, z) / L.length, 0, 1) * n + 1)) / n
hp = lambda f, *p: float(f(*p)[0])
inS = lambda L: max(geoms_l(L.intersection(SITE.buffer(-.3))), key=lambda q: q.length)
geoms_l = lambda g: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'LineString']
# ── 길: 원래 지형을 매끈하게 ──
_ls = SL((1328, 772), (1352, 785), (1386, 805)); FSFC = along(_ls, [0, 16, _ls.length], [HSFC, HSFC, -12.6])      # 의열사 앞마당은 동쪽으로 내려간다
PT = {}
FIX = [(MPRK, HPRK), (MPLZ, HPLZ), (SFC, FSFC), (CYP, HCY), (SENY, HSEN), *[(t.frame, t.ht) for t in TOMBS.values()]]
TRH = along(SL((1296, 792), (1330, 806), (1366, 831), (1398, 848)), [0, 38, 80, 117], [-8.2, -10.6, -14.6, -17.4])
for n, q, w, m, fx in PATHS:
    L0 = SL(*q); L = inS(L0); s = np.linspace(0, L.length, max(4, round(L.length / 5)) + 1); p = np.array([L.interpolate(v).coords[0] for v in s]); h = nat(p[:, 0], p[:, 1]); h = gaussian_filter1d(h, 2.2, mode='nearest')
    for g, v in FIX: k = shapely.distance(g, shapely.points(p)); h = h + ((v(p[:, 0], p[:, 1]) if callable(v) else v) - h) * (1 - sm(k / 20))
    k = shapely.distance(TRI, shapely.points(p)); h = h + (TRH(p[:, 0], p[:, 1]) - h) * (1 - sm(k / 16))
    for i, v in fx.items(): d = np.abs(s - L.project(Point(D(*q[i])))); h = h + (v - h) * (1 - sm(d / 26))
    e = shapely.distance(SITE.exterior, shapely.points(p)); h = h + (OUT(p[:, 0], p[:, 1]) - h) * (1 - sm(e / 9)) * (np.minimum(s, L.length - s) < 12)
    h1 = gaussian_filter1d(h, 1.3, mode='nearest'); h1[0], h1[-1] = h[0], h[-1]; PT[n] = dict(L=L, w=w, m=m, f=along(L, s, h1), s=s, h=h1, g=L.buffer(w / 2, cap_style=2 if w > 6 else 1).intersection(SITE))
def stairify(n, a, b, k):                               # 길의 a~b 구간(길이 비)을 k단 계단으로
    P = PT[n]; L = substring(P['L'], a * P['L'].length, b * P['L'].length); h0, h1 = hp(P['f'], *L.coords[0]), hp(P['f'], *L.coords[-1]); return dict(L=L, n=k, f=steps(L, h0, h1, k), g=L.buffer(P['w'] / 2, cap_style=2, join_style=1).intersection(SITE), lin=along(L, [0, L.length], [h0, h1]))
def auto(n, a, b): P = PT[n]; d = abs(hp(P['f'], *P['L'].interpolate(a * P['L'].length).coords[0]) - hp(P['f'], *P['L'].interpolate(b * P['L'].length).coords[0])); return stairify(n, a, b, max(2, ceil(d / .28)))
STRS = [auto('백범 묘 길', .2, .62), auto('삼의사 묘 길', .12, .62), auto('임정요인 묘 길', .72, .97), auto('임정요인 묘 길', .1, .34)]
# 의열사 앞 계단(문 앞으로 내려온다), 기념관 앞 계단, 창열문 앞 계단, 운동장 북쪽 들머리 계단
def axis(c, f, a, b): c = np.array(c); return LineString([tuple(c + np.array(f) * a * S), tuple(c + np.array(f) * b * S)])
def rect(c, f, a0, a1, hw): c, f = np.array(c), np.array(f); r = np.array((-f[1], f[0])); return Polygon([tuple(c + f * a * S + r * b * S) for a, b in ((a0, -hw), (a1, -hw), (a1, hw), (a0, hw))])
L_s = axis(SHG, SHF, 2.9, 6.1); ST_S = dict(L=L_s, n=12, f=steps(L_s, HSHR, HSFC, 12), g=rect(SHG, SHF, 2.9, 6.1, 5.2), lin=along(L_s, [0, L_s.length], [HSHR, HSFC])); SHGP = rect(SHG, SHF, -3.2, 2.9, 6.2)      # 문 밑 기단
_c = (np.array(D(1219, 842)) + D(1193, 890)) / 2; _d = (np.array(D(1228, 847)) + D(1202, 895)) / 2; L_m = LineString([tuple(_c), tuple(_d)]); ST_M = dict(L=L_m, n=11, f=steps(L_m, HMUS, HPLZ, 11), g=MSTR, lin=along(L_m, [0, L_m.length], [HMUS, HPLZ]))
HCG = HCY + 2.0; L_c = axis(CYG, CYF, 3.2, 6.0); ST_C = dict(L=L_c, n=7, f=steps(L_c, HCG, HCY, 7), g=rect(CYG, CYF, 3.2, 6.0, 7.0), lin=along(L_c, [0, L_c.length], [HCG, HCY])); CYGP = rect(CYG, CYF, -3.4, 3.2, 7.4)
_a = radians((GAPN[0] + GAPN[1]) / 2); _o, _i = rayhit(STO, degrees(_a)), rayhit(STI, degrees(_a)); L_n = LineString([tuple(_o), tuple(_i)]); HGN = hp(PT['주차장 길']['f'], *_o); ST_N = dict(L=L_n, n=ceil((HGN - FH) / .29), f=None, g=GATEN, lin=along(L_n, [0, L_n.length], [HGN, FH])); ST_N['f'] = steps(L_n, HGN, FH, ST_N['n'])
STRS += [ST_S, ST_M, ST_C, ST_N]
# ── 구역 ──
REG0 = []; add = lambda n, g, f, m: REG0.append((n, g, f, m))
STAND = STO.difference(STI).difference(GATEN).difference(GATEE)
add('grassf', GRASS, C(FH + .03), 'turf'); add('track', STI.difference(GRASS), C(FH), 'track')
for s in STRS: add('stair', s['g'], s['f'], 'gran'); REG0[-1] = (*REG0[-1], s)
add('gate', GATEE, C(FH), 'asph'); add('stand', STAND, C(FH), 'conc'); add('conc', STW, C(CONC), 'concf')
add('bld', MUS, C(HMUS), 'conc'); add('bld', MUH, C(HLWN), 'conc'); add('bld', MGAL, C(HLWN + .25), 'paver'); add('bld', SEN, C(HSEN), 'conc'); add('bld', WEL, C(HWEL), 'conc'); add('bld', OFF2, C(HOFF), 'conc')
add('plz', MPLZ, C(HPLZ), 'plz'); add('mlawn', MLWN, C(HLWN), 'grass'); add('park', MPRK, C(HPRK), 'paverg')
add('shp', SHGP, C(HSHR), 'gran'); SHAX = axis(SHC, SHF, 8.0, 40); add('shw', SHAX.buffer(2.6, cap_style=2).intersection(SHR), C(HSHR + .03), 'stonep'); SHT = rect(SHC, SHF, 3.6, 9.2, 9.6); add('sht', SHT, C(HSHR + .5), 'stonep'); add('shr', SHR, C(HSHR), 'grass'); add('sfc', SFC, FSFC, 'asph')
add('cyp', CYGP, C(HCG), 'gran'); add('cyplz', CYP, C(HCY), 'sandp')
for t in TOMBS.values():
    fr = t.frame; add('tin', fr.buffer(-2.9, join_style=2), C(t.ht - .05), 'lawnt'); add('tfr', fr, C(t.ht), 'stonep'); cb = 3.6 if t is not TIM else 4.4
    t.plat = Polygon([t.p(a, b) for a, b in ((-t.half, -4.5), (t.half, -4.5), (t.half, cb), (-t.half, cb))]); t.cb = cb; add('tplat', t.plat, C(t.hb), 'lawnt')
add('ris', Point(RIS).buffer(5.2, 16), lambda x, z: TRH(x, z) + .4, 'grass'); add('tri', TRI, TRH, 'asph')
add('pond', POND, C(HPON - 1.1), 'dirt'); add('pondr', POND.buffer(1.5), C(HPON + .5), 'rock')
add('court', CRT1.buffer(1), C(-14.2), 'courtg'); add('court', CRT2.buffer(1), C(-14.9), 'courtg'); HPLAY = float(np.mean(nat(*np.array(PLAY.exterior.coords).T))) + .1; add('play', PLAY, C(HPLAY), 'sand')
for g, n in ((BADM, 'badm'), (BAD2, 'badm'), (SAND, 'sandr')): h = float(np.mean(nat(*np.array(g.exterior.coords).T))); add(n, g, C(h), 'sand')
HBRN = hp(nat, *BROWN.centroid.coords[0]); add('brown', BROWN, lambda x, z: nat(x, z) * .5 + HBRN * .5, 'sandp')
add('leep', Point(LEE + LEF * 6).buffer(13, 20).intersection(Point(LEE).buffer(17)), C(-9.9), 'paver'); add('wonp', Point(WON + WOF * 4).buffer(9.5, 20), C(-11.0), 'paver'); HBAN = hp(nat, *BAN); add('banp', Point(BAN + BAF * 3).buffer(11, 20), C(HBAN), 'grass')
L_le = SL((1326, 819), (1338, 823), (1350, 828)); add('leew', L_le.buffer(3.2, cap_style=2), along(L_le, [0, L_le.length], [-9.9, hp(TRH, *D(1350, 828))]), 'paver')
for n, P in PT.items(): add('path', P['g'], P['f'], P['m'])
add('seny', SENY, C(HSEN), 'asph')
OV = lambda cx, cy, a, b, r: shapely.affinity.rotate(shapely.affinity.scale(Point(D(cx, cy)).buffer(1, 20), a * K, b * K), r)
TLAWN = unary_union([OV(1186, 729, 52, 42, 30), OV(1440, 712, 34, 42, -15), OV(1606, 867, 29, 30, 0)]); LAWNS = unary_union([TLAWN, OV(1240, 620, 24, 26, 0), PG((1262, 812), (1285, 812), (1262, 852), (1243, 843)), PG((1204, 899), (1232, 910), (1213, 946), (1186, 930)), MPLZ.buffer(8), MUS.buffer(4), Point(LEE).buffer(26), POND.buffer(20), CYP.buffer(12), BROWN.buffer(9), PLAY.buffer(6), STO.buffer(7)])
# ── 바탕 높이 ──
PADS = [(r[1], r[4]['lin'] if len(r) > 4 else r[2]) for r in REG0]; ORD = PADS
ST = 2.0; b0 = SITE.bounds; GX, GZ = floor(b0[0]) - 8, floor(b0[1]) - 8; NX, NZ = int((b0[2] - GX) / ST) + 8, int((b0[3] - GZ) / ST) + 8
gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PP = shapely.points(gx, gz); ins = shapely.contains(SITE, PP)
NA = nat(gx.ravel(), gz.ravel()).reshape(NZ, NX); H = NA + .45; fix = ~ins
for t in TOMBS.values():                                 # 봉분 뒤로 둥글게 올라가는 언덕
    NA = NA + 2.6 * np.exp(-(((gx - t.c[0] + t.f[0] * 14) ** 2 + (gz - t.c[1] + t.f[1] * 14) ** 2) / 17. ** 2))
for g, h in ORD:
    k = shapely.contains(g, PP) & ins & ~(fix & ins)
    if k.any(): H[k] = h(gx[k], gz[k]); fix |= k
free = ins & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n0); dg = np.zeros(n0); lam = .012
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
dg += lam; b += lam * NA[fj, fi]
H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
for g, m in ((TLAWN, 'lawnt'), (LAWNS, 'grass'), (SITE, 'floor')): add('lawn' if m != 'floor' else 'floor', g, base_h, m)
REG = []; used = None
for r0 in REG0:
    n, p, f, m = r0[:4]; p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f, m, r0[4] if len(r0) > 4 else None))
[shapely.prepare(r[1]) for r in REG]
def gha(x, z):                                          # 걷는 바닥 높이
    x, z = A1(x), A1(z); o = OUT(x, z); d = np.zeros(o.shape, bool)
    for n, g, f, m, _ in REG:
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
    import cv2; A = gha(gx.ravel(), gz.ravel()).reshape(NZ, NX); gy_, gx_ = np.gradient(A, ST); print(len(REG), '높이', A.min(), A.max(), '운동장 꼭대기', CONC)
    for n, P in PT.items(): g = np.abs(np.diff(P['h']) / np.diff(P['s'])); print(n, round(P['L'].length), [round(float(v), 1) for v in P['h'][np.linspace(0, len(P['h']) - 1, 6).astype(int)]], '기울기', round(float(g.max()), 2))
    for s in STRS: print('계단', s['n'], round(hp(s['f'], *s['L'].coords[0]), 1), round(hp(s['f'], *s['L'].coords[-1]), 1), '단높이', round(abs(hp(s['lin'], *s['L'].coords[0]) - hp(s['lin'], *s['L'].coords[-1])) / s['n'], 2), '폭', round(s['L'].length / s['n'], 2))
    sh = np.clip(150 + 90 * (gx_ + gy_), 20, 255); c = cv2.applyColorMap(np.uint8(np.clip((A + 32) * 5.5, 0, 255)), cv2.COLORMAP_TURBO); im = np.uint8(c * (sh[..., None] / 255)); im[~ins] //= 3; im = cv2.resize(im, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
    for x in range(-9150, -8330, 36):
        for z in range(1370, 2140, 30): i, j = int((x - GX) / ST), int((z - GZ) / ST); cv2.putText(im, '%.0f' % A[j, i], (i * 4, j * 4), 0, .45, (255, 255, 255), 1)
    cv2.imwrite('/home/claude/hc/gr.png', im)
