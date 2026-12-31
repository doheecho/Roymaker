# 바닥 위 시설: 담·울타리·주차칸·농구대·연못·등나무 시렁·놀이터·나무
PART[0] = '광장·입구'
def hedge(P, h=.9, w=.55, c='#7d9a3a'):
    for a, b in zip(P, P[1:]): v = Wall(a, b); m = YG(*a); v.box('leaf', 0, v.L, -w, w, m - .2, m + h, c, 'frltk')
def edgep(g, z, keep, off=0): return [q for q in geoms(g)]
# ── 경찰서 담 ──
E_ = YP.exterior; n = round(E_.length / 4); PT_ = [(lambda p: (p.x, p.y))(E_.interpolate(i / n, normalized=True)) for i in range(n + 1)]; bl = unary_union([FP[k] for k in ('annexp', 'riot', 'riotlow', 'round', 'polback')]).buffer(1.5); yy = Y(YARD)
for a, b in zip(PT_, PT_[1:]):
    m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if GATE.buffer(1.5).contains(m) or bl.contains(m): continue
    south = m.y > D(0, 1322)[1] and m.x > D(1235, 0)[0]; w = Wall(a, b)
    if south: w.box('creamw', 0, w.L, -.12, .12, yy - .1, yy + .75, None, 'ftk'); fence([a, b], 'latt', 1.15, '#6b4630', [YARD + .75 * S] * 2, .14)
    else: fence([a, b], 'gmesh', 1.6, '#86c45c', [YARD] * 2, .09)
gl, gr = [Wall(D(x, 1306), D(x, 1351)) for x in (1355.6, 1380.4)]; ze = [float(OUT(*D(x, 1351))[0]) for x in (1355, 1381)]
for w, z0 in ((gl, ze[0]), (gr, ze[1])):
    e = w.P(w.L, 0, 0); f = Fr(e[0] * S + OX, e[2] * S + OZ, 0); y0 = Y(z0); box3('gstl', f, -.6, .6, -.6, .6, y0 - .4, y0 + 4.7, None, 'nsewt'); blob(e[0], y0 + 5.0, e[2], .32, .32, .32, '#efe6c9'); v = Wall((e[0] * S + OX - 1, e[2] * S + OZ), (e[0] * S + OX + 1, e[2] * S + OZ)); v.sg('po_g', v.L / 2 - .35, v.L / 2 + .35, .63, y0 + 1.6, y0 + 3.9); w.box('gstl', 0, w.L, -.15, .15, y0 - .4, yy + .7, None, 'frltk')
w = Wall(D(1356, 1350), D(1380, 1350)); w.sg('po_b', .6, w.L - .6, .1, Y(ze[0]) + 4.7, Y(ze[0]) + 6.0, False)
nb_ = Wall(D(1392, 1346.5), D(1410, 1347)); ng = Y(float(OUT(*D(1400, 1347))[0])); nb_.box('paint', .4, 5.4, -.25, .05, ng + .5, ng + 2.7, '#5b6064', 'frltk'); nb_.sg('po_n', .6, 5.2, .08, ng + .7, ng + 2.5, False); nb_.box('paint', .1, 5.7, -.3, .7, ng + 2.7, ng + 2.85, '#b9bec0', 'frltb')
f = Fr(*D(1383.5, 1300), 0); box3('gtile2', f, -1.3, 1.3, -1.6, 1.6, yy - .2, yy + 2.8); box3('paint', f, -1.33, 1.33, -1.2, 1.2, yy + 1, yy + 2.2, '#4a5a62', 'ew'); box3('conc', f, -1.8, 1.8, -2.1, 2.1, yy + 2.8, yy + 3.1, None, 'nsewtb'); bar('paint', V3(D(1358, 1302), yy + 1), V3(D(1378, 1303), yy + 1), .1, '#f1f1ee')
def stalls(p, r, sd, w=2.5, d=4.9, occ=.5, kinds=None):
    p, r = np.array(D(*p)), np.array(D(*r)); L = dist(p, r) / S; n = int(L // w); u = (r - p) / dist(p, r); v = np.array((-u[1], u[0])) * sd
    for i in range(n):
        a = p + u * i * w * S; q = [a, a + u * w * S, a + u * w * S + v * d * S, a + v * d * S]; q = q if sd < 0 else [q[1], q[0], q[3], q[2]]; quad('pstall', *[V3(t, YG(*t) + .05) for t in q], ((0, 1), (1, 1), (1, 0), (0, 0)))
        if R0.random() < occ: c = a + u * w * S / 2 + v * d * S / 2; car(*c, atan2(v[1], v[0]) + (pi if R0.random() < .6 else 0), kinds and R0.choice(kinds))
PC = ['#f1f2f2', '#f1f2f2', '#e6e7e8', '#25272a', '#274a7e']
for p, r, s in (((1262, 1282), (1342, 1290), 1), ((1260, 1312), (1338, 1319), -1), ((1256, 1262), (1304, 1267), -1), ((1236, 1312), (1246, 1268), -1), ((1262, 1336), (1312, 1339), -1)): stalls(p, r, s, kinds=PC)
stalls((1438, 497), (1484, 502), -1, occ=.5)
def bus(px, py, ang, c, c2):
    q = D(px, py); y = YG(*q) + .05; f = Fr(*q, ang); box3('paint', f, -5.4, 5.4, -1.2, 1.2, y + .45, y + 3.2, c); box3('paint', f, -5.42, 5.42, -1.22, 1.22, y + 1.5, y + 2.6, '#22282c', 'nsew'); box3('paint', f, -5.43, 5.43, -1.23, 1.23, y + .45, y + .95, c2, 'nsew'); [cyl('paint', *f(a, b, 0)[::2], y, y + .02, .1, n=4, col='#222') for a in (-3.5, 3.4) for b in (-1, 1)]; [box3('paint', f, a - .45, a + .45, b - .12, b + .12, y, y + .9, '#17181a', 'nsew') for a in (-3.5, 3.4) for b in (-1.14, 1.14)]
bus(1514, 553, radians(-4), '#f3f4f2', '#7fb342'); bus(1515, 541, radians(-4), '#f3f4f2', '#b52a4c'); bus(1518, 529, radians(-4), '#e8e1cf', '#b9a78a')
# ── 농구장 반코트·골대 ──
q = [D(1419, 590.5), D(1448.6, 592.4), D(1446, 626.6), D(1416.4, 624)]; quad('courtp', *[V3(p, YG(*p) + .06) for p in (q[3], q[2], q[1], q[0])], ((0, 1), (1, 1), (1, 0), (0, 0))) if 0 else quad('courtp', V3(q[2], YG(*q[2]) + .06), V3(q[1], YG(*q[1]) + .06), V3(q[0], YG(*q[0]) + .06), V3(q[3], YG(*q[3]) + .06), ((1, 1), (1, 0), (0, 0), (0, 1)))
def hoop(px, py, ang): q = D(px, py); y = YG(*q); f = Fr(*q, ang); box3('paint', f, -.5, .5, -.45, .45, y, y + 1.5, '#2b55a8'); bar('paint', f(0, 0, y + 1.4), f(1.0, 0, y + 3.3), .16, '#dfe2e2'); box3('paint', f, 1.0, 1.06, -.9, .9, y + 2.8, y + 3.9, '#eef1f1', 'nsewtb'); box3('paint', f, 1.06, 1.5, -.22, .22, y + 3.0, y + 3.05, '#d8622a', 'nsewtb')
hoop(1451, 609, pi)
# ── 연못·원형 돌판, 등나무 시렁 ──
y = YG(*D(1372, 850)); [cyl('gran1', *V3(D(px, py), 0)[::2], y - .1, y + .22, .75, n=10) for px, py in ((1364, 842), (1370, 846), (1376, 851), (1382, 856))]
def trellis(a, b, w=3.6, h=2.9, vine=True):
    a, b = np.array(D(*a)), np.array(D(*b)); v = Wall(a, b); n = max(1, round(v.L / 4)); y = max(YG(*a), YG(*b)); g = min(YG(*a), YG(*b))
    for i in range(n + 1):
        for o in (-w / 2, w / 2): p = v.P(v.L * i / n, o, 0); cyl('paint', p[0], p[2], g - .2, y + h, .13, n=6, col='#4a5157'); cyl('paint', p[0], p[2], y + 1.2, y + h - .3, .16, n=6, col='#a88a5c')
    v.box('paint', -.6, v.L + .6, -w / 2 - .3, w / 2 + .3, y + h, y + h + .16, '#c9cccb', 'frltbk')
    if vine: [blob(*v.P(R0.uniform(0, v.L), R0.uniform(-w / 2, w / 2), y + h + .4), 1.6, .5, 1.4, R0.choice(['#86b04a', '#7aa544', '#93ba55'])) for _ in range(int(v.L * .8))]
trellis((1346, 786), (1342, 832)); trellis((1355, 902), (1384, 905), vine=False)
for px, py, a in ((1345, 772, 0), (1360, 790, 1.5), (1360, 812, 1.5)): f = Fr(*D(px, py), a); y = YG(*D(px, py)); box3('wood', f, -1.1, 1.1, -.3, .3, y + .4, y + .5, None, 'nsewtb'); [box3('paint', f, s - .06, s + .06, -.25, .25, y, y + .4, '#3a3d40', 'nsew') for s in (-.9, .9)]
# ── 광장 조형물·시계탑·안내 기둥 ──
gx, _, gz = V3(D(1420, 777), 0); y = YG(*D(1420, 777)); box3('gran1', Fr(*D(1420, 777), 0), -3.2, 3.2, -4, 4, y - .2, y + .35)
for o, r, z0 in ((-1.3, 1.5, 0), (1.4, 1.8, .6)):
    n = 18; K_ = [(gx + o + r * cos(t), y + .5 + r + r * sin(t), gz + z0) for t in np.linspace(-1.1, 2 * pi - 1.9, n)]; [bar('gstl', a, b, .8) for a, b in zip(K_, K_[1:])]
def pylon(px, py, k, c, wd=1.0, h=4.6, y1=.9, ang=0, lg=None):
    q = D(px, py); y = YG(*q); f = Fr(*q, ang); box3('paint', f, -.14, .14, -wd / 2, wd / 2, y - .2, y + h, c)
    for sg in (1, -1): p, r = [(v[0], v[2]) for v in (f(.17 * sg, wd / 2 * .9 * sg, 0), f(.17 * sg, -wd / 2 * .9 * sg, 0))]; sign(k, p, r, y + y1, y + h - .12, 0); lg and sign(lg, tuple(np.array(p) * .7 + np.array(r) * .3), tuple(np.array(p) * .3 + np.array(r) * .7), y + h - .95, y + h - .4, .02)
pylon(1330, 636, 'pyl', '#8f959b', 1.5, 5.0, .7, pi, 'lg_pyl'); pylon(1330, 727, 'bankv', '#1f3f94', 1.0, 4.6, .7, 0, 'lg_bank'); pylon(1378, 268, 'ed_v', '#4f9fc8', 1.0, 6.0, 2.0, -pi / 2)
q = D(1330, 731); y = YG(*q); cyl('paint', X(q[0]), Z(q[1]), y, y + 5.2, .1, n=6, col='#b9bdbf'); box3('paint', Fr(*q, 0), -.2, .2, -.75, .75, y + 5.0, y + 6.5, '#d5d8d8'); [oriented('paint', [(X(q[0]) + s * .22, y + 5.2, Z(q[1]) - .55), (X(q[0]) + s * .22, y + 5.2, Z(q[1]) + .55), (X(q[0]) + s * .22, y + 6.3, Z(q[1]) + .55), (X(q[0]) + s * .22, y + 6.3, Z(q[1]) - .55)], (s, 0, 0), None, '#f7f7f2') for s in (1, -1)]
for i in range(3): q = D(1352 + i * 7, 598); y = YG(*q); p = V3(q, 0); cyl('paint', p[0], p[2], y, y + 9, .09, .06, 6, '#e2e5e5'); fl = Wall(q, (q[0] + 3.4, q[1])); [fl.box('paint', 0, 2.1, -.02, .02, y + 7.4, y + 8.8, ('#f2f3f1', '#e8efc0', '#dfe9f4')[i], 'fk')]
# ── 공중화장실(청록 원통 두 개) ──
q = D(1296, 946); f = Fr(*q, radians(95)); y = YG(*q); [cyl('paint', *f(a, 0, 0)[::2], y - .2, y + 3.0, 1.15, n=14, col='#4fa38e') for a in (-2.1, 2.1)]; box3('paint', f, -1.6, 1.6, -1.0, 1.0, y - .2, y + 2.8, '#5a5f63'); [cyl('paint', *f(a, 0, 0)[::2], y + 3.0, y + 3.4, 1.0, .3, 12, '#7fbca9') for a in (-2.1, 2.1)]
for sg in (1, -1): p, r = [(v[0], v[2]) for v in (f(-.7 * sg, 1.04 * sg, 0), f(.7 * sg, 1.04 * sg, 0))]; sign('wc', p, r, y + 1.0, y + 1.9, 0); sign('lg_wc', tuple(np.array(p) * .7 + np.array(r) * .3), tuple(np.array(p) * .3 + np.array(r) * .7), y + 2.05, y + 2.6, 0)
# ── 청소년센터 지하주차장 입구 ──
n_ = np.array((-RU[1], RU[0]))
for sg in (1, -1): P = [tuple(RA0 + n_ * sg * (RW + .4) + RU * t) for t in np.linspace(0, RL, 8)]; w = Wall(P[0], P[-1]); yt = max(YG(*P[0]), YG(*P[-1])) + .9; w.box('gstl', 0, w.L, -.15, .15, Y(RH0) - .4, yt, None, 'frltk')
w = Wall(RA1 + n_ * RW, RA1 - n_ * RW); w = w if w.n @ RU < 0 else Wall(RA1 - n_ * RW, RA1 + n_ * RW); yd = Y(RH0 - 5.4); w.box('gstl', -.5, w.L + .5, -.6, .3, yd - .3, Y(RH0) + 1.0, None, 'frltk'); w.box('paint', .2, w.L - .2, .3, .34, yd, yd + 2.4, '#15171a', 'f'); lab(w, 'pin', w.L / 2, yd + 3.0, .7, .36); lab(w, 'h23', w.L / 2, yd + 2.5, .36, .36)
# ── 놀이터: 둔덕·미끄럼틀·그네·트램펄린 ──
for g, h in MOUND:
    c = np.array(g.centroid.coords[0]); R_ = [np.array(p) for p in list(g.exterior.segmentize(2).coords)]; pr = [(1, 0), (.72, .55), (.42, .9), (0, 1)]
    for (k0, h0), (k1, h1) in zip(pr, pr[1:]):
        for a, b in zip(R_, R_[1:]): q = [V3(c + (a - c) * k0, YG(*c) + .05 + h * h0), V3(c + (b - c) * k0, YG(*c) + .05 + h * h0), V3(c + (b - c) * k1, YG(*c) + .05 + h * h1), V3(c + (a - c) * k1, YG(*c) + .05 + h * h1)]; oriented('rubteal', q, (0, 1, 0)) if k1 else tri('rubteal', *(q[:3] if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0 else [q[1], q[0], q[2]]), ((0, 0), (1, 0), (.5, 1)))
q = D(1467, 1038); y = YG(*q) + 2.3; f = Fr(*q, radians(20))
for a, l in ((-1.6, 4.5), (1.5, 4.0)):
    s = 1 if a > 0 else -1; A_, B_ = [f(a, b, y + .4) for b in (-.4, .4)], [f(a + s * l, b, y - 1.95) for b in (-.4, .4)]; [oriented('paint', [A_[0], A_[1], B_[1], B_[0]], (0, t, 0), None, '#e5803a') for t in (1, -1)]; [(lambda z: (quad('paint', *z, None, '#d9722f'), quad('paint', *z[::-1], None, '#d9722f')))([A_[j], B_[j], tuple(np.add(B_[j], (0, .3, 0))), tuple(np.add(A_[j], (0, .3, 0)))]) for j in (0, 1)]
[box3('paint', f, i - .12, i + .12, j - .04, j + .04, y, y + R0.uniform(1.2, 1.7), R0.choice(['#c9683a', '#8a5a3a', '#d98248']), 'nsewt') for i in np.arange(-1.8, 1.9, .3) for j in (-1.4, 1.4)]
for px, py in ((1488, 1024), (1489, 1033)): p = V3(D(px, py), YG(*D(px, py))); cyl('paint', p[0], p[2], p[1], p[1] + .07, 1.25, n=14, col='#8d3a4c'); cyl('paint', p[0], p[2], p[1] + .07, p[1] + .09, .95, n=14, col='#c23a62')
swing(*D(1496, 1046), .4)
for px, py in ((1452, 1006), (1482, 1003)): p = V3(D(px, py), YG(*D(px, py))); cyl('paint', p[0], p[2], p[1], p[1] + 3.6, .09, n=6, col='#5fbf4a'); [blob(p[0] + s * .45, p[1] + 3.8, p[2], .5, .2, .25, '#7fd05a') for s in (1, -1)]
for px, py in ((1447, 1085), (1475, 1090)): f = Fr(*D(px, py), .2); y = YG(*D(px, py)); box3('paint', f, -.2, .2, -.2, .2, y, y + 2.9, '#3a4043'); box3('paint', f, -2.6, 2.6, -1.1, 1.1, y + 2.9, y + 3.15, '#24504a', 'nsewtb')      # 그늘막
# ── 흰 울타리·나무 난간·생울타리 ──
fence(along(LineString([D(1497, 895), D(1508, 930), D(1510, 958)]), 4), 'wpick', 1.1, '#e9ebeb', None, .1); fence(along(LineString([D(1495, 806), D(1512, 818)]), 4), 'wpick', 1.1, '#e9ebeb', None, .1)
INA = SITE_A.buffer(-1.2); inl = LineString(_big(INA).exterior.coords); wl = [(lambda p: (p.x, p.y))(inl.interpolate(d)) for d in np.arange(0, inl.length, 3.5)]
for a, b in zip(wl, wl[1:]):                             # 고산자로 쪽 갈색 난간(화단 구간만)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if m[0] < G1.line.interpolate(G1.line.project(Point(m))).x + 31 and (D(0, 772)[1] < m[1] < D(0, 868)[1] or D(0, 900)[1] < m[1] < D(0, 935)[1] or D(0, 672)[1] < m[1] < D(0, 736)[1]) and m[0] > G1.line.interpolate(G1.line.project(Point(m))).x: fence([a, b], 'wrail', 1.0, None)
def lampb(px, py, h=4.2): p = V3(D(px, py), YG(*D(px, py))); cyl('paint', p[0], p[2], p[1] - .1, p[1] + h, .08, n=6, col='#6f7679'); blob(p[0], p[1] + h + .2, p[2], .32, .28, .32, '#f3eedb')
for px, py in ((1368, 600), (1440, 575), (1355, 652), (1366, 735), (1406, 790), (1448, 798), (1396, 880), (1404, 930), (1416, 985), (1412, 1040), (1428, 1062), (1500, 1070), (1440, 482), (1350, 1290), (1250, 1262)): lampb(px, py)
# ── 나무(시야를 가리지 않게 적당히) ──
av = unary_union([g.buffer(4.2) for g in FP.values()] + [r[1].buffer(1.2) for r in REG if r[0] in ('plaza', 'walk', 'lot', 'lot2', 'court', 'redw', 'pond', 'deck', 'play', 'yard', 'gate', 'ramp', 'ypath', 'kidy', 'bed')] + [GATE.buffer(4)]); T = []
def plant(poly, n, kinds, gap, s=(.75, 1.0)):
    poly = poly.intersection(SITE.buffer(-2)).difference(av); b = poly.bounds; k = 0; shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n or not b or poly.is_empty: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
BXP = lambda x0, x1, y0, y1: box(*D(x0, y0), *D(x1, y1)); K1 = ['round', 'round', 'ginkgo', 'pine']
plant(BXP(1310, 1500, 200, 428), 20, ['pine', 'pine', 'round', 'round'], 11, (.8, 1.1)); plant(BXP(1310, 1385, 428, 545), 6, K1, 11); plant(BXP(1440, 1510, 400, 470), 5, ['pine', 'round'], 10); plant(BXP(1480, 1540, 480, 520), 3, K1, 9); plant(BXP(1480, 1505, 505, 600), 4, ['round', 'maple'], 9)
plant(BXP(1310, 1370, 592, 650), 6, ['pine', 'round', 'maple'], 9.5); plant(BXP(1310, 1372, 662, 750), 7, ['pine', 'round', 'pine'], 9.5); plant(BXP(1310, 1366, 768, 900), 9, ['round', 'pine', 'maple'], 10, (.65, .9)); plant(BXP(1450, 1480, 740, 800), 4, ['round', 'maple'], 8, (.6, .8)); plant(BXP(1300, 1405, 895, 978), 9, K1, 10, (.65, .9))
plant(BXP(1480, 1520, 800, 960), 7, ['pine', 'round', 'ginkgo'], 9.5, (.65, .85)); plant(BXP(1255, 1300, 1000, 1090), 4, ['round'], 13); plant(BXP(1420, 1520, 1050, 1165), 7, ['round', 'pine', 'round'], 10, (.7, .95)); plant(SITE_B.intersection(BXP(1170, 1260, 1190, 1380)), 10, ['round', 'round', 'pine', 'ginkgo'], 9.5, (.75, 1.0)); plant(SITE_B.intersection(BXP(1250, 1440, 1330, 1375)), 5, ['pine'], 14, (.45, .6))
gr = unary_union([r[1] for r in REG if r[3] == 'grass']).buffer(-1.4).difference(av.buffer(-1)); shapely.prepare(gr); bb = gr.bounds; k = 0
for i in range(1500):
    p = (R0.uniform(bb[0], bb[2]), R0.uniform(bb[1], bb[3]))
    if k < 150 and shapely.contains_xy(gr, *p): k += 1; bush(*p, R0.uniform(.45, .8), '#c85aa0' if D(0, 760)[1] < p[1] < D(0, 880)[1] and p[0] < D(1366, 0)[0] else R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#a8a83a']))
print('나무', len(T))
