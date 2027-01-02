# 땅·길·광장·계단·운동장·정문·나무. python3 campus.py 출력폴더 → ground.glb, yard.glb(시설), trees.glb
from buildings import *
FH = fh; CS = 3.                                                       # 땅을 쪼개는 칸(m)
def drape(m, g, dy=0., col='#ffffff', uvf=None, yf=None):               # 다각형을 땅에 씌운다: 칸으로 잘라 꼭짓점마다 FG 높이
    if g.is_empty: return
    t = tsz(m)
    for q in geoms(g, .02):
        x0, z0, x1, z1 = q.bounds; ix, iz = np.meshgrid(np.arange(floor(x0 / CS), ceil(x1 / CS)), np.arange(floor(z0 / CS), ceil(z1 / CS))); ix, iz = ix.ravel(), iz.ravel(); C = shapely.box(ix * CS, iz * CS, (ix + 1) * CS, (iz + 1) * CS); shapely.prepare(q); full = shapely.contains_properly(q, C); part = shapely.intersects(q, C) & ~full
        V = []
        if full.any(): a, b_ = ix[full] * CS, iz[full] * CS; o = np.zeros(len(a)); V.append(np.stack([np.stack([a + dx, b_ + dz], -1) for dx, dz in ((0, 0), (0, CS), (CS, CS), (0, 0), (CS, CS), (CS, 0))], 1).reshape(-1, 2))
        for r in shapely.intersection(C[part], q):
            for p in geoms(r, .003):
                R = [np.array(k.coords)[:-1, :2] for k in [p.exterior, *p.interiors]]; W_ = np.vstack(R); I = earcut.triangulate_float64(W_, np.cumsum([len(k) for k in R]).astype(np.uint32)).reshape(-1, 3)
                if len(I): T_ = W_[I]; s = (T_[:, 1, 0] - T_[:, 0, 0]) * (T_[:, 2, 1] - T_[:, 0, 1]) - (T_[:, 1, 1] - T_[:, 0, 1]) * (T_[:, 2, 0] - T_[:, 0, 0]); T_[s > 0] = T_[s > 0][:, ::-1]; V.append(T_[abs(s) > 1e-6].reshape(-1, 2))
        if not V: continue
        V = np.vstack(V); fh = yf or FH; y = fh(V[:, 0], V[:, 1]) + dy; gx = fh(V[:, 0] + .7, V[:, 1]) - fh(V[:, 0] - .7, V[:, 1]); gz = fh(V[:, 0], V[:, 1] + .7) - fh(V[:, 0], V[:, 1] - .7); N = np.c_[-gx / 1.4, np.ones(len(V)), -gz / 1.4]; N /= np.linalg.norm(N, axis=1, keepdims=True)
        put(m, np.c_[V[:, 0], y, V[:, 1]], N, np.array([uvf(*p) for p in V]) if uvf else V / t, np.tile(hx(col), (len(V), 1)), np.arange(len(V)))
def curb(g, h=.13, col='#b9b5ac'):
    for q in geoms(g, 1): walls('conc', q.simplify(.05).segmentize(3.), lambda x, z: fh(x, z) - .1, lambda x, z: fh(x, z) + h, col)
# ── 구역 나누기 ──
NB = BLD.buffer(-.25)
FR = frame(*[tuple(p) for p in (U(-11, 133), U(982, -439))])[0]                                      # 운동장 자리표: u = 긴 변, 안쪽(-o) = 북동
fa, fb, fd = [A(p[0], 0, p[1]) for p in (U(-11, 133), U(982, -439), U(368, 539))]; fL, fW = np.linalg.norm(fb - fa), np.linalg.norm(fd - fa); fu, fv = (fb - fa) / fL, (fd - fa) / fW
ff = lambda u, v, y=31.2: fa + fu * u + fv * v + A(0, y, 0); fq = lambda u0, u1, v0, v1: PG([ff(u, v)[[0, 2]] for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
TURF = fq(4.5, fL - 4.5, 4.2, fW - 4.2); TRK = fq(0, fL, 0, fW)
bc = A(*U(-232, 646)); BK = PG(W('-232,646 41,690 241,557 -80,243 -430,442')).buffer(1.5, join_style=2)
TN = PG(W('-1059,1002 -1353,547 -1009,407 -715,863')); TN2 = PG(W('-1388,512 -1450,415 -1084,283 -1011,373')); TNG = PADS['tennis'][0]
SD = STAND.buffer(.05); STGB = STG.buffer(-.03)
ROADN = ROAD.difference(NB).difference(STGB)
PLZ = PG(W('1690,540 1800,640 1920,790 2030,850 2190,690 2510,515 2425,385 2260,215 2150,300 2050,330 1750,440')).difference(ROADN).difference(NB)
TERR = PG(W('1745,1380 1990,1310 2033,1161 2230,1040 1980,1090 1700,1225 1580,1215')).difference(ROADN).difference(NB)
LIBP = PG(W('-1480,1900 -1400,1740 -1440,1660 -1560,1590 -1640,1650 -1690,1800 -1600,1870')).difference(ROADN).difference(NB)
MIRP = PADS['mirae'][0].difference(NB).difference(ROADN); GPLZ = PG(W('-900,40 -843,175 -700,105 -500,-10 -540,-140 -610,-200')).intersection(SITE.buffer(-.02)).difference(ROADN)
WELP = unary_union([PADS['welf'][0], DECK]).difference(NB).difference(TRK).difference(BK).difference(SD).difference(ROADN).difference(MIRP).difference(STGB).intersection(SITE)
GUK = unary_union([PG(W('1337,622 1760,379 1925,232 1990,290 1760,430 1380,655')), PG(W('1175,446 1598,202 1781,75 1750,35 1500,175 1130,390'))]).difference(ROADN).difference(NB)
SWK = unary_union([SWALK.difference(ROADN), RB['rear'].buffer(2).difference(ROADN)]).difference(NB).difference(STGB).difference(SD)
def parts():
    used = unary_union([NB, ROADN, STGB, SD]); out = []
    for n, m, g, dy in (('track', 'track', TRK.difference(TURF), 0), ('bk', 'cgreen', BK, 0), ('terr', 'terr', TERR, .12), ('plz', 'plaza', PLZ, .12), ('lib', 'plaza', LIBP, .12), ('mir', 'ipave', MIRP, .1), ('gplz', 'pave', GPLZ, .13), ('wel', 'pave', WELP, .0), ('guk', 'pave', GUK, .12), ('tn', 'cgreen', TNG.difference(TN), 0), ('swk', 'pave', SWK, .12)):
        g = g.intersection(SITE).difference(used).buffer(-.01).buffer(.01); used = unary_union([used, g, *([TURF] if n == 'track' else []), *([TN] if n == 'tn' else [])]); out.append((n, m, g, dy))
    return out, used
def ground():
    P, used = parts(); rest = SITE.difference(used)
    drape('asph', ROADN)
    for n, m, g, dy in P: drape(m, g, dy); dy > .05 and curb(g, dy)
    HILL = unary_union([PG(W('-3200,300 -3200,3000 -1000,3000 -900,2000 -200,1185 120,1160 480,1200 1200,1890 2000,1880 2400,1650 2700,1260 3200,1060 4400,1060 4400,2600 -900,2800')).buffer(0), PG(W('-3200,300 -3200,2600 -2300,2200 -2420,700 -2300,420'))])
    sb = band(WELED, .05, 9).intersection(SITE); rest = rest.difference(band(WELED, .05, -2.5)).difference(sb); drape('grass', sb, .05, yf=nat)
    gx = np.hypot(*np.gradient(FG)); st = [shapely.box(X0 + i * 3, Z0 + j * 3, X0 + i * 3 + 3, Z0 + j * 3 + 3) for j in range(NZ // 3) for i in range(NX // 3) if gx[j * 3:j * 3 + 3, i * 3:i * 3 + 3].mean() > .95]
    RK = unary_union(st).buffer(1).buffer(-1) if st else Polygon(); wl = rest.intersection(RK); rest = rest.difference(RK)
    drape('rubble', wl, .05); drape('forest', rest.intersection(HILL), .05); drape('grass', rest.difference(HILL), .05); curb(unary_union([rest, wl]), .05, '#8f8a6c')
    # 운동장·코트 그림
    c = [ff(4.5, 4.2), ff(fL - 4.5, 4.2), ff(fL - 4.5, fW - 4.2), ff(4.5, fW - 4.2)]; quad('turf', *c, '#ffffff', ((0, 1), (1, 1), (1, 0), (0, 0)))
    for a in (1.3, 2.5, 3.6): [flat('line', g.buffer(.06), 31.22, '#efe6df') for g in [fq(a, fL - a, a, fW - a).exterior]]
    t = [A(x, 32., z) for x, z in W('-1353,547 -1009,407 -715,863 -1059,1002')]; quad('clay', t[0], t[1], t[2], t[3], '#ffffff', ((0, 0), (0, 1), (1, 1), (1, 0)))
    hoop(K('mid', (528, 225), (590, 134), (658, 180), (594, 272))); hoop(K('mid', (600, 268), (666, 190), (728, 232), (664, 318))); ca = K('mid', (650, 160), (668, 128), (700, 150), (680, 182)); hoop(ca, False); hoop(K('mid', (686, 186), (708, 144), (772, 178), (745, 222)), False)
    quad('hoop', *[A(x, 32.05, z) for x, z in W('-1420,505 -1450,430 -1100,300 -1050,370')][::-1], '#b9f0c0')
    for a, b_, w, h0, h1 in ST: stairs(a, b_, w, h0, h1)
    stands()
    # 부지 둘레 치마
    for p, q in zip(SITE.exterior.segmentize(3).coords, list(SITE.exterior.segmentize(3).coords)[1:]): ya, yb = fh(*p), fh(*q); both('rubble', (p[0], ya - 2.2, p[1]), (q[0], yb - 2.2, q[1]), (q[0], yb + .06, q[1]), (p[0], ya + .06, p[1]), '#ffffff', ((0, .5), (.6, .5), (.6, 0), (0, 0)))
def hoop(c, full=True):
    c = [A(x, 31.24, z) for x, z in c]; n = np.cross(c[1] - c[0], c[2] - c[0]); c = c if n[1] > 0 else c[::-1]; l1, l2 = np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[1]); uv = ((0, 1), (1, 1), (1, 0), (0, 0)) if l1 > l2 else ((0, 0), (0, 1), (1, 1), (1, 0)); quad('hoop', *c, '#ffffff', uv)
    if not full: return
    a, b_ = ((c[0] + c[3]) / 2, (c[1] + c[2]) / 2) if l1 > l2 else ((c[0] + c[1]) / 2, (c[2] + c[3]) / 2); d = (b_ - a) / np.linalg.norm(b_ - a)
    for p, s in ((a, 1), (b_, -1)): q = p + d * s * .4; e = np.cross(d, (0, 1, 0)); bar(q, q + A(0, 3.6, 0), .22, '#3c4a66', 'steel'); bar(q + A(0, 3.5, 0), q + d * s * 1.1 + A(0, 3.3, 0), .14, '#3c4a66', 'steel'); w = q + d * s * 1.15; both('paint', w - e * .9 + A(0, 2.9, 0), w + e * .9 + A(0, 2.9, 0), w + e * .9 + A(0, 4., 0), w - e * .9 + A(0, 4., 0), '#f6f6f4'); h = w + d * s * .35 + A(0, 3.05, 0); P = [h + d * .24 * cos(t) + e * .24 * sin(t) for t in np.linspace(0, 2 * pi, 9)]; [bar(x, y, .05, '#e0622c', 'steel', 3) for x, y in zip(P, P[1:])]
def stairs(a, b_, w, h0, h1, m='step', rail=True):             # a(아래) → b_(위). 챌면 0.17m, 묻힌 면 없이
    L = dist(a, b_); n = max(2, ceil((h1 - h0) / .17)); d = A(b_[0] - a[0], 0, b_[1] - a[1]) / L; e = np.cross(d, (0, 1, 0)); O = A(a[0], 0, a[1]); r = (h1 - h0) / n; t = L / n; w2 = w / 2
    for i in range(n):
        y = h0 + r * (i + 1); p = O + d * t * i; q = p + d * t; quad(m, p - e * w2 + A(0, y - r, 0), p + e * w2 + A(0, y - r, 0), p + e * w2 + A(0, y, 0), p - e * w2 + A(0, y, 0), '#d8d2c6'); quad(m, p - e * w2 + A(0, y, 0), p + e * w2 + A(0, y, 0), q + e * w2 + A(0, y, 0), q - e * w2 + A(0, y, 0))
    for s in (-1, 1):
        o = e * s * (w2 + .18); P0, P1 = O + o + A(0, h0, 0), O + d * L + o + A(0, h1, 0); z = e * .18
        for k in (-1, 1): p, q = P0 + z * k, P1 + z * k; f = (p + A(0, -1.2, 0), q + A(0, -1.2, 0), q + A(0, .35, 0), p + A(0, .35, 0)); quad('conc', *(f if k > 0 else (f[1], f[0], f[3], f[2])))
        quad('conc', P0 - z + A(0, .35, 0), P0 + z + A(0, .35, 0), P1 + z + A(0, .35, 0), P1 - z + A(0, .35, 0)) ; rail and (bar(P0 + A(0, 1.15, 0), P1 + A(0, 1.15, 0), .06, '#9aa2a6', 'steel'), [bar(P0 + (P1 - P0) * k + A(0, .3, 0), P0 + (P1 - P0) * k + A(0, 1.15, 0), .05, '#9aa2a6', 'steel') for k in np.linspace(.02, .98, max(2, round(L / 2.5)))])
def stands():                                                  # 북동쪽 계단 관람석 + 그늘 시렁
    c = list(STAND.exterior.coords); L = fL; W0_ = dist(U(1348, -31), U(1438, 62)); n = 8; rise = (34.35 - 31.2) / n
    for i in range(n):
        v0, v1, y = fW + W0_ * i / n, fW + W0_ * (i + 1) / n, 31.2 + rise * (i + 1); quad('step', ff(L, v0, y - rise)[[0, 1, 2]], ff(0, v0, y - rise), ff(0, v0, y), ff(L, v0, y), '#cfc8bb') if False else quad('step', ff(0, v0, y - rise), ff(L, v0, y - rise), ff(L, v0, y), ff(0, v0, y), '#cfc8bb'); quad('step', ff(0, v0, y), ff(L, v0, y), ff(L, v1, y), ff(0, v1, y)) if i % 2 else quad('ipave', ff(0, v0, y), ff(L, v0, y), ff(L, v1, y), ff(0, v1, y))
    for u, s in ((0, 0), (L, 1)): a, b_ = ff(u, fW, 30.5), ff(u, fW + W0_, 30.5); q = (a, b_, b_ + A(0, 3.85, 0), a + A(0, .7, 0)); both('brick', *q)
    y = 34.35; v = fW + W0_ - 1.2
    for u0 in np.arange(8, L - 10, 15.5):                     # 원기둥 시렁
        if abs(u0 + 6 - L * .55) < 9: continue
        for u in np.linspace(u0, u0 + 11, 4): p = ff(u, v, 0); cyl(p[0], p[2], y - .5, y + 4.2, .24, .24, 8, '#8d979c', 'steel'); cyl(p[0], p[2], y + 4.2, y + 4.4, .42, .42, 8, '#8d979c', 'steel')
        a, b_ = ff(u0 - 1, v - 2.6, y + 3.), ff(u0 + 12, v - 2.6, y + 3.); c_2, d_ = ff(u0 + 12, v + 1., y + 3.2), ff(u0 - 1, v + 1., y + 3.2); both('curtw', a, b_, c_2, d_, '#ffffff', ((0, 1), (2.6, 1), (2.6, 0), (0, 0))); [bar(a + (b_ - a) * k, d_ + (c_2 - d_) * k, .12, '#9aa4a8', 'steel') for k in np.linspace(0, 1, 7)]; bar(a, b_, .14, '#9aa4a8', 'steel'); bar(d_, c_2, .14, '#9aa4a8', 'steel')
    q = PG(W('860,388 997,312 927,233 789,309')); C_ = shapely.minimum_rotated_rectangle(q).exterior.coords[:-1]; flat('space', q, 37.2); flat('space', q, 37.05, '#8a9298', False); walls('steel', q, 37.05, 37.2, '#dfe3e4'); [cyl(*(np.array(c_(q)) + (np.array(p) - c_(q)) * .9), 31.2, 37.1, .2, .2, 8, '#c9cfd1', 'steel') for p in C_]
def yard():
    # 유리 지붕 보행로(운동장 짧은 변 둘)
    for u in (-3.6, fL + 3.6):
        a, b_ = [ff(u, v, 31.2) for v in (-3, fW + 1)]; d = (b_ - a) / np.linalg.norm(b_ - a); e = np.cross(d, (0, 1, 0)); n = 17
        both('curtw', a - e * 1.9 + A(0, 3.1, 0), b_ - e * 1.9 + A(0, 3.1, 0), b_ + e * 1.9 + A(0, 3.1, 0), a + e * 1.9 + A(0, 3.1, 0), '#ffffff', ((0, 0), (14, 0), (14, .8), (0, .8)))
        for k in np.linspace(0, 1, n): p = a + (b_ - a) * k; [bar(p + e * s, p + e * s + A(0, 3.1, 0), .13, '#eef1f2', 'steel') for s in (-1.8, 1.8)]; bar(p - e * 1.9 + A(0, 3.1, 0), p + e * 1.9 + A(0, 3.1, 0), .13, '#eef1f2', 'steel')
        [bar(a + e * s + A(0, 3.1, 0), b_ + e * s + A(0, 3.1, 0), .15, '#eef1f2', 'steel') for s in (-1.9, 1.9)]
    # 벽돌 승강기탑 둘
    for s, h in (('350,679 414,640 375,600 311,640', 40.2), ('1430,22 1500,-18 1462,-60 1392,-20', 40.2)):
        g = PG(W(s)); q = shapely.minimum_rotated_rectangle(g).buffer(-.2, join_style=2); c0 = Point(*ST[2][1]).distance(g); g2 = shapely.affinity.translate(q, *(np.array((fu * (-5.2 if h and '350' in s else 5.2))[[0, 2]]))); walls('bricko', g2, 30.8, 37.6); walls('white', g2.buffer(.05), 37.6, h - .5); flat('roofw', g2.buffer(.3), h); walls('conc', g2.buffer(.3), h - .5, h); flat('conc', g2.buffer(.3), h - .5, '#b9b5ac', False)
    # 정문: 경비실·차단기·현판·깃발
    f = Fr(*U(-905, 395), radians(-46)); y = fh(*U(-905, 395)); box('granite', f, -3.6, 3.6, -2, 2, y - 1, y + 1.1); box('curtw', f, -3.5, 3.5, -1.9, 1.9, y + 1.1, y + 2.5, '#9fb4bb', 'nsew'); box('white', f, -3.6, 3.6, -2, 2, y + 2.5, y + 3.); box('white', f, -6.5, 8.5, -3.6, 4.2, y + 3., y + 3.65, '#ffffff', 'nsewtb'); [box('conc', f, u - .3, u + .3, -3, 3.4, y - 1, y + 3., '#e6e4de', 'nsew') for u in (-5.6, 7.6)]
    g = Fr(*U(-770, 400), radians(-46)); yy = fh(*U(-770, 400)); box('paint', g, -.35, .35, -.35, .35, yy, yy + 1.2, '#e8b92c'); bar(g(0, 0, yy + 1.05), g(-3.9, 0, yy + 1.05), .12, '#f4e9d2'); bar(g(0, 0, yy + 1.05), g(3.9, 0, yy + 1.05), .12, '#f4e9d2'); [bar(g(u, 0, yy + 1.05), g(u + .5, 0, yy + 1.05), .14, '#d2402e') for u in (-3.6, -2.4, -1.2, .8, 2., 3.2)]
    a, b_ = U(-700, 130), U(-560, 30); P, L = frame(a, b_); y0 = 28.3; quad('granite', P(0, y0 - 1), P(L, y0 - 1), P(L, y0 + 3.4, 1.), P(0, y0 + 1.6, .5)); quad('granite', P(L, y0 - 1, 1.6), P(0, y0 - 1, 1.6), P(0, y0 + 1.6, .5), P(L, y0 + 3.4, 1.)); tri('granite', P(L, y0 - 1), P(L, y0 - 1, 1.6), P(L, y0 + 3.4, 1.))
    text3('국민대학교', on_wall((P(0, 0)[0], P(0, 0)[2]), (P(L, 0)[0], P(L, 0)[2]), y0 + .55, .0), .75, .1, '#f2efe6', '#b9b5a8', 'paint', KR)
    for k, s in (('gate', 1), ('gate', -1), ('lib', -1)):
        L_ = RL[k]; w = ROADS[k][2] / 2 + 1.6
        for t in np.arange(46 if k == 'gate' else 12, L_.length - 6, 11.): p, q = [np.array(L_.interpolate(t + o).coords[0]) for o in (0, .5)]; d = (q - p) / .5; x = p + np.array((-d[1], d[0])) * s * w; y = fh(*x); cyl(*x, y, y + 5.2, .07, .05, 6, '#dfe3e6', 'steel'); o = A(-d[1], 0, d[0]) * -s; b0 = A(x[0], y, x[1]); both('flag', b0 + o * .1 + A(0, 2.7, 0), b0 + o * .95 + A(0, 2.7, 0), b0 + o * .95 + A(0, 4.9, 0), b0 + o * .1 + A(0, 4.9, 0), '#ffffff', ((0, 1), (1, 1), (1, 0), (0, 0)))
    # 들머리 광장: 둥근 화단
    for c, r in ((U(-735, 20), 3.), (U(-800, 65), 2.2), (U(-655, -60), 2.2)): y = fh(*c); cyl(*c, y, y + .5, r, r, 20, '#c9c4ba', 'conc'); [bush(c[0] + cos(t) * r * .5, c[1] + sin(t) * r * .5, .9, y=y + .4) for t in np.linspace(0, 6.28, 6)[:-1]]
    # 용두리: 계단식 흰 옹벽과 표지석(조형물 자체는 작품이라 만들지 않는다)
    f = Fr(*U(-175, 1195), radians(20)); y = fh(*U(-160, 1120))
    for i, (w, d, h) in enumerate(((9.5, 0, 1.5), (7.5, 2.2, 2.9), (5.5, 4.4, 4.3))): box('white', f, -w, w, -d - .5, -d, y - 2, y + h); flat('shrub', PG([tuple(f(a, b_)[[0, 2]]) for a, b_ in ((-w, -d - .5), (w, -d - .5), (w - 1, -d - 2.3), (-w + 1, -d - 2.3))]), y + h - .25)
    box('granite', f, -1.5, 1.5, .8, 1.8, y - .5, y + 2.6); text3('용두리', (lambda o, n: lambda u, v: (o + A(f.c, 0, f.s) * u + A(0, v, 0), n))(f(0, 1.81, y + 1.5), A(-f.s, 0, f.c)), .55, .05, '#f2efe6', '#b9b5a8', 'paint', KR); [bush(*f(u, 3.2)[[0, 2]], .7, y=y) for u in np.linspace(-9, 9, 11)]
    # 본관 앞 광장 화단
    for c, rx in (('2010,500', 7.2), ('2120,430', 7.2)): x, z = W(c)[0]; g = Point(x, z).buffer(rx, 12).difference(Point(*W('2065,465')[0]).buffer(4.6, 8)); walls('conc', g, 38.8, 39.55, '#d3ccbf'); flat('shrub', g, 39.55)
    for s in ('1930,420 1985,388 1960,355 1905,387', '2035,362 2090,330 2068,300 2012,332'): g = PG(W(s)); walls('conc', g, 38.8, 39.5, '#d3ccbf'); flat('shrub', g, 39.5)
    x, z = W('2065,465')[0]; cyl(x, z, 39., 39.35, 2.9, 2.9, 20, '#cfc8ba', 'conc'); cyl(x, z, 39.35, 39.75, 2., 2., 20, '#d9d3c6', 'conc')
    # 민주광장 둘레 생울타리·벤치
    mj = PADS['minju'][0]; E = mj.exterior; [bush(*E.interpolate(t).coords[0], .6, y=fh(*E.interpolate(t).coords[0])) for t in np.arange(0, E.length, 1.7) if int(t / 1.7) % 9]
    for t in np.arange(6, E.length, 13): p = E.interpolate(t); q = np.array(p.coords[0]) * .9 + np.array(c_(mj)) * .1; f = Fr(*q, t); box('paint', f, -.9, .9, -.25, .25, fh(*q) + .4, fh(*q) + .5, '#9a7248', 'nsewtb'); [box('conc', f, u - .1, u + .1, -.2, .2, fh(*q) - .1, fh(*q) + .4) for u in (-.7, .7)]
    # 가로등(둥근 등 둘)
    for k in ('up', 'low', 'rear', 'gym', 'back', 'dorm', 'hill'):
        L_ = RL[k]; w = ROADS[k][2] / 2 + .7
        for i, t in enumerate(np.arange(9, L_.length - 4, 24)):
            p, q = [np.array(L_.interpolate(t + o).coords[0]) for o in (0, .5)]; d = (q - p) / .5; x = p + np.array((-d[1], d[0])) * (w if i % 2 else -w)
            if NB.buffer(.6).contains(Point(x)) or ROADN.contains(Point(x)) or STGB.contains(Point(x)): continue
            y = fh(*x); cyl(*x, y, y + 4.2, .09, .07, 6, '#2f3336', 'steel')
            for s in (-1, 1): e = A(d[0], 0, d[1]) * .45 * s; c = A(x[0], y + 4.1, x[1]); bar(c, c + e + A(0, .15, 0), .05, '#2f3336', 'steel'); blob(*(c + e + A(0, .02, 0)), .24, .24, .24, '#fff6e0', 'lamp')
    # 차선·횡단보도·주차칸
    def paintline(P, w=.13, col='#e8c23a', dash=None):
        L_ = LineString(P); s = [(0, L_.length)] if not dash else [(t, t + dash[0]) for t in np.arange(0, L_.length - dash[0], sum(dash))]
        for a, b_ in s: g = shapely.ops.substring(L_, a, b_).buffer(w / 2, cap_style=2); drape('line', g, .035, col)
    for k in ('gate', 'lib', 'up', 'low', 'hill', 'buk'): paintline(ROADS[k][0], dash=(3, 3) if k in ('up', 'buk', 'hill') else None)
    def zebra(k, t, w=3.2):
        L_ = RL[k]; p, q = [np.array(L_.interpolate(t + o).coords[0]) for o in (0, .5)]; d = (q - p) / .5; n = np.array((-d[1], d[0])); W2 = ROADS[k][2] / 2
        for o in np.arange(-W2 + .5, W2 - .3, .95): c = p + n * o; drape('line', PG([c - d * w / 2, c + d * w / 2, c + d * w / 2 + n * .5, c - d * w / 2 + n * .5]), .04, '#f1f0ea')
    for k, t in (('gate', 33), ('gate', 44), ('up', 40), ('low', 52), ('low', 150), ('hill', 150), ('lib', 60)): zebra(k, t)
    for k, t0, t1, s in (('back', 14, 60, 1), ('rear', 130, 180, -1), ('yard', 12, 44, 1)):
        L_ = RL[k]; W2 = ROADS[k][2] / 2
        for t in np.arange(t0, t1, 2.5): p, q = [np.array(L_.interpolate(t + o).coords[0]) for o in (0, .5)]; d = (q - p) / .5; n = np.array((-d[1], d[0])) * s; a = p + n * (W2 - .2); b_ = p + n * (W2 - (4.6 if k != 'rear' else 2.2)); drape('line', LineString([a, b_]).buffer(.06, cap_style=2), .035, '#f1f0ea')
    overpass()
def overpass():                                                # 정릉로 육교(붉은 녹빛 판·비막이 계단)
    a, b_ = U(735, -770), U(570, -1005); P, L = frame(a, b_); n0, n1 = nat(a[0], a[1]), nat(b_[0], b_[1]); Y = max(n0, n1) + 6.; w = 1.7
    for s in (-1, 1): q = [P(0, Y - .9, s * w), P(L, Y - .9, s * w), P(L, Y + 1.15, s * w), P(0, Y + 1.15, s * w)]; both('bricko', *q, '#b98a70', ((0, 1), (L / 2.9, 1), (L / 2.9, 0), (0, 0)))
    quad('pave', P(0, Y, -w), P(L, Y, -w), P(L, Y, w), P(0, Y, w)) ; quad('metal', P(0, Y - .9, w), P(L, Y - .9, w), P(L, Y - .9, -w), P(0, Y - .9, -w), '#7a6a60')
    for u in np.linspace(0, L, 12): [bar(P(u, Y + 1.1, s * w), P(u, Y + 2.7, s * w), .1, '#8f5a44', 'steel') for s in (-1, 1)]
    both('clear', P(0, Y + 2.7, -w - .2), P(L, Y + 2.7, -w - .2), P(L, Y + 2.7, w + .2), P(0, Y + 2.7, w + .2), '#bcd3d6')
    for u, g0, s in ((.6, n0, 1), (L - .6, n1, -1)):
        for t in (1, -1): c = P(u, 0, t * 0); cyl(c[0], c[2], g0 - 1, Y - .9, .45, .45, 10, '#b7b4ac', 'conc')
        d = P(1, 0) - P(0, 0); e = np.cross(d, (0, 1, 0)); k0 = P(u + s * -.4, 0, 0) ; side = -1 if s > 0 else -1; run = (Y - g0) / .17 * .31; st = k0 + e * side * (w + 0); en = st + e * side * run; stairs((en[0], en[2]), (st[0], st[2]), 2.2, float(nat(en[0], en[2])), Y)
        x = st + e * side * run / 2; [bar(st + e * side * run * k + d * v + A(0, Y + (float(nat(en[0], en[2])) - Y) * k + 1, 0), st + e * side * run * k + d * v + A(0, Y + (float(nat(en[0], en[2])) - Y) * k + 2.7, 0), .08, '#8f5a44', 'steel') for k in (0, .33, .66, 1) for v in (-1.2, 1.2)]; A0, A1 = Y + 2.7, float(nat(en[0], en[2])) + 2.7; both('clear', st - d * 1.4 + A(0, A0, 0), st + d * 1.4 + A(0, A0, 0), en + d * 1.4 + A(0, A1, 0), en - d * 1.4 + A(0, A1, 0), '#bcd3d6')
def trees():
    [f() for fs in SETS.values() for f in fs]; M_.clear(); dz = [srect(p, (p[0] + 9 * cos(radians(a)), p[1] + 9 * sin(radians(a))), 9) for p, a in DOORS]
    kit.rq.seed(11); bad = unary_union([*dz, NB.buffer(2.6), ROADN.buffer(1.), STG.buffer(1.5), SD.buffer(1), DECK.difference(PG(W('-500,480 -430,442 -80,243 -40,222 -120,190 -520,300'))), TNG.buffer(1), PADS['plaza'][0], PADS['mirae'][0].buffer(-6), PADS['lib'][0], PADS['welf'][0], GPLZ, TERR, PLZ]); ok = SITE.buffer(-1.5).difference(bad); shapely.prepare(ok); T = []
    def add(x, z, k='round', s=1., gap=7.):
        p = Point(x, z)
        if ok.contains(p) and all(dist((x, z), q[:2]) > gap for q in T): T.append((x, z, k, s))
    def row(k, side, off_, kind, step, t0=4, t1=None, s=1.):
        L_ = RL[k]
        for t in np.arange(t0, t1 or L_.length - 3, step): p, q = [np.array(L_.interpolate(t + o).coords[0]) for o in (0, .5)]; d = (q - p) / .5; x = p + np.array((-d[1], d[0])) * side * (ROADS[k][2] / 2 + off_); add(*x, kind, s, step * .7)
    row('low', 1, 2.3, 'meta', 8., 24, 190); row('gate', -1, 3.6, 'ginkgo', 9., 50); row('gate', 1, 3.6, 'ginkgo', 9., 50); row('lib', 1, 4., 'ginkgo', 9.); row('lib', -1, 4., 'ginkgo', 9.); row('up', 1, 4., 'pine', 9., 150, 232); row('rear', 1, 3.4, 'round', 9.); row('rear', -1, 3., 'ginkgo', 9.); row('curl', 1, 2.6, 'pine', 8.); row('hill', -1, 2.6, 'ginkgo', 9.); row('low', -1, 3.4, 'pine', 9., 200)
    for s in ('1830,560 1960,620 2300,320 2360,350', '-700,760 -560,900 -420,620'): [add(*p, 'pine', .9) for p in W(s)]
    b0 = ok.bounds; hill = PG(W('-3200,300 -3200,3000 -1000,3000 -900,2000 -200,1240 120,1230 480,1270 1200,1930 2000,1930 2450,1720 2760,1310 3200,1110 4400,1130 4400,2600'))
    jr = random.Random(5)
    for x in np.arange(b0[0], b0[2], 8.6):
        for z in np.arange(b0[1], b0[3], 8.6):
            X, Z = x + jr.uniform(-2.6, 2.6), z + jr.uniform(-2.6, 2.6); h = hill.contains(Point(X, Z)) or X < U(-2330, 0)[0]
            if h or jr.random() < .5: add(X, Z, jr.choice(['round', 'round', 'pine', 'pine', 'blossom'] if h else ['round', 'pine', 'round', 'ginkgo', 'round', 'pine', 'maple']), 1. if h else .9)
    for x, z, k, s in T:
        y = fh(x, z); s *= kit.rq.uniform(.9, 1.12)
        if k in ('round', 'maple'): tree(x, z, k, s * .95, y)
        elif k == 'blossom': h = 6.2 * s; cyl(x, z, y - .3, y + h * .55, .17 * s, .1 * s, 5, '#6b5a49', cap=False); blob(x, y + h * .66, z, 2.4 * s, 1.7 * s, 2.4 * s, '#efd9df'); blob(x + .6, y + h * .86, z + .4, 1.5 * s, 1.1 * s, 1.5 * s, '#f4e4e8')
        elif k == 'ginkgo': h = 8. * s; cyl(x, z, y - .3, y + h * .5, .17 * s, .1 * s, 5, '#7a6b58', cap=False); c = kit.rq.choice(['#9fb84a', '#a9be52', '#93ad45']); blob(x, y + h * .58, z, 1.8 * s, 2.1 * s, 1.8 * s, c); blob(x, y + h * .86, z, 1.15 * s, 1.5 * s, 1.15 * s, c)
        else:
            h, rs, c = (8.2 * s, ((2.3, .3, .62), (1.85, .5, .82), (1.2, .7, 1.)), kit.rq.choice(['#4d7a45', '#456f45', '#55803f'])) if k == 'pine' else (13 * s, ((1.9, .16, .58), (1.5, .42, .82), (.95, .66, 1.)), kit.rq.choice(['#6f9147', '#66883f', '#7a9a4e']))
            cyl(x, z, y - .3, y + h * .7, .2 * s, .1 * s, 5, '#8a5a40' if k == 'pine' else '#7d5b45', cap=False)
            for r, a, b_ in rs: t = kit.rq.random() * 6; P = [(x + r * s * cos(i * 2 * pi / 5 + t), y + h * a, z - r * s * sin(i * 2 * pi / 5 + t)) for i in range(5)]; [(tri('leaf', P[i], P[(i + 1) % 5], (x, y + h * b_, z), c), tri('leaf', P[(i + 1) % 5], P[i], (x, y + h * (a + .03), z), '#33502f')) for i in range(5)]
    print('나무', len(T)); return T
if __name__ == '__main__':
    O = sys.argv[1]; w = sys.argv[2].split(',') if len(sys.argv) > 2 else ['ground', 'yard', 'trees']
    if 'ground' in w: ground(); save(f'{O}/ground.glb', 'ground')
    if 'yard' in w: kit.rq.seed(3); yard(); save(f'{O}/yard.glb', 'yard')
    if 'trees' in w: trees(); save(f'{O}/trees.glb', 'trees')
