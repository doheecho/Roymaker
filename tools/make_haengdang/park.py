# 땅과 시설물: 어린이꿈공원·소월아트홀 앞마당·주차장·9번 출구·나무 (build.py가 이어서 돌린다)
kit.R0 = R0 = random.Random(8); PART[0] = '공원·안내판'; ground()
def bx3(px, py, ang, a, b_, h, m='paint', col=None, y0=0): f = Fr(*E(px, py), ang); y = YG(*E(px, py)); box3(m, f, -a / 2, a / 2, -b_ / 2, b_ / 2, y - .15 + y0, y + y0 + h, col); return f, y
def bench(px, py, a=0): f = Fr(*E(px, py), a); y = YG(*E(px, py)); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .25, y + .55, y + .9, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .25, y, y + .85, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def face2(k, f, w_, y0, y1, o=.1, lo=0):                # 앞뒤 양면 간판(앞 = +a)
    for s in (1, -1): p, q = f(s * o, s * w_ / 2, 0), f(s * o, -s * w_ / 2, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y1, 0)
def letters(px0, py0, px1, py1):                        # "어린이꿈공원" 글자 조형물
    w = Wall(E(px0, py0), E(px1, py1)); w = w if w.n[1] > 0 or w.n[0] > .5 else Wall(E(px1, py1), E(px0, py0)); y = min(YG(*E(px0, py0)), YG(*E(px1, py1))); w.box('paint', 0, w.L, -.3, .3, y - .3, y + .5, '#35383a', 'frltk'); lab(w, 'dream', w.L / 2, y + .55, w.L * .92 * 190 / 900, .06)
    p, q = w.P(w.L * .96, -.06, 0), w.P(w.L * .04, -.06, 0); _sign0('dream', (p[0], p[2]), (q[0], q[2]), y + .55, y + .55 + w.L * .92 * 190 / 900, 0)
def pstalls(p, r, side, w=2.5, d=4.9, occ=.6, m='pstall'):
    p, r = np.array(E(*p)), np.array(E(*r)); L = dist(p, r) / S; n = int(L // w); u = (r - p) / dist(p, r); v = np.array((-u[1], u[0])) * side
    for i in range(n):
        a = p + u * i * w * S; q = [a, a + u * w * S, a + u * w * S + v * d * S, a + v * d * S]; q = q if side < 0 else [q[1], q[0], q[3], q[2]]; quad(m, *[V3(t, YG(*t) + .045) for t in q], ((0, 1), (1, 1), (1, 0), (0, 0)))
        if R0.random() < occ: c = a + u * w * S / 2 + v * d * S / 2; car(*c, atan2(v[1], v[0]) + (pi if R0.random() < .6 else 0))
for a in (((1505, 893), (1590, 906), -1), ((1605, 905), (1770, 882), -1), ((1205, 1172), (1222, 1238), -1), ((1376, 1138), (1392, 1230), 1), ((1306, 1160), (1320, 1205), 1), ((1252, 1166), (1262, 1212), 1), ((1300, 1258), (1362, 1244), -1), ((1662, 940), (1742, 926), 1), ((622, 1148), (752, 1140), 1), ((660, 1118), (782, 1118), -1), ((690, 760), (800, 806), -1), ((1215, 372), (1262, 418), -1), ((1300, 300), (1382, 402), 1), ((1555, 798), (1592, 800), 1)): pstalls(*a)
for px, py, a in ((836, 1120, .75), (866, 1148, .75), (892, 1178, .8), (922, 1212, .85), (862, 868, .4), (900, 884, .4)): car(*E(px + (-9 if px < 930 and py > 1000 else 0), py + (9 if py > 1000 else 0)), a)
# 횡단보도(노란 줄)·색 보도
for (x0, y0), (x1, y1), n in (((1182, 1322), (1214, 1316), 7), ((1040, 1356), (1086, 1338), 9)):
    for i in range(n): c = np.array(E(x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * i / (n - 1))); u = np.array((x1 - x0, y1 - y0)) / hypot(x1 - x0, y1 - y0); v = np.array((-u[1], u[0])); q = [c + u * a + v * b_ for a, b_ in ((-.42, 3), (.42, 3), (.42, -3), (-.42, -3))]; q = [p for p in q]; all(SITE.contains(Point(p)) for p in q) and flat_('paint', Polygon(q), 0, '#eab21c', lambda x, z: YG(x, z) + .05)
def gate_bar(px, py, ang, L=3.4): f = Fr(*E(px, py), ang); y = YG(*E(px, py)); box3('paint', f, -.25, .25, -.25, .25, y - .1, y + 1.1, '#f0a01c'); bar('paint', f(0, 0, y + .95), f(0, L, y + 1.05), .09, '#f1f2f2'); [bar('paint', f(0, L * t, y + .95 + .1 * t), f(0, L * (t + .12), y + .95 + .1 * (t + .12)), .11, '#d23a2f') for t in (.2, .5, .8)]
gate_bar(1206, 1298, 1.3); gate_bar(1212, 1296, -1.9); gate_bar(1812, 884, .4); gate_bar(1806, 892, 3.6); gate_bar(822, 1096, 2.4)
# 소월아트홀 주차장 기둥 간판, 현수막
f, y = bx3(1838, 860, .55, .35, 1.3, 4.3, col='#4b4f54'); face2('artp', f, 1.2, y + .15, y + 4.15, .19); f, y = bx3(1846, 846, .55, .12, 6.0, .9, col='#e9b9c6', y0=.6); face2('postw', f, 5.6, y + .65, y + 1.45, .08)
# 문화회관 파란 돛 모양 표지판
f = Fr(*E(1246, 1322), -.95); y = YG(*E(1246, 1322))
def sail(f, b0, b1, y0, y1, col, o, tip):                # 위로 갈수록 좁아지는 판
    for s in (1, -1): q = [f(s * o, b0, y0), f(s * o, b1, y0), f(s * o, b1, y1 * .55 + y0 * .45), f(s * o, tip, y1), f(s * o, b0, y1)]; T_ = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]; [tri('paint', *[q[i] for i in (t if s < 0 else t[::-1])], ((0, 0),) * 3, col) for t in T_]
    for p, q in (((b0, y0), (b0, y1)), ((b1, y0), (b1, y1 * .55 + y0 * .45)), ((b1, y1 * .55 + y0 * .45), (tip, y1))): a, b_, c, d = f(o, *p), f(-o, *p), f(-o, *q), f(o, *q); quad('paint', a, b_, c, d, None, col); quad('paint', d, c, b_, a, None, col)
sail(f, 0, -1.25, y - .2, y + 7.6, '#6fa9d8', .16, -.2); sail(f, .02, 1.1, y - .2, y + 5.0, '#b9bec2', .13, .15); face2('mun', Fr(*E(1246, 1322), -.95).sub(0, -.42), .72, y + 4.0, y + 6.7, .19); face2('mun2', Fr(*E(1246, 1322), -.95).sub(0, .42), .62, y + 1.6, y + 3.25, .16); face2('munr', Fr(*E(1246, 1322), -.95).sub(0, -.75), 1.65, y + 3.3, y + 4.4, .24)
letters(1450, 1384, 1512, 1400); letters(1918, 1176, 1952, 1130)
f, y = bx3(1896, 1196, -.6, .1, 1.7, .95, col='#f0a61f', y0=1.5); face2('quake', f, 1.65, y + 1.52, y + 2.38, .07); [cyl('paint', *f(0, s, 0)[::2], y - .1, y + 1.6, .05, n=5, col='#8d9396') for s in (-.7, .7)]
# 동쪽 입구 돌 문 조형물(엇갈린 두 틀)
f = Fr(*E(1908, 1076), -.98); y = YG(*E(1908, 1076)); box3('gran', f, -1.2, 1.2, -3.4, 3.4, y - .2, y + .5)
for b0, b1, h, c, a in ((-2.7, .5, 3.1, '#b98f86', -.3), (-.3, 1.7, 3.8, '#3a3b3e', .35)): [box3('paint', f, a - .35, a + .35, s, s + .6, y + .4, y + h, c) for s in (b0, b1)]; box3('paint', f, a - .35, a + .35, b0, b1 + .6, y + h - .55, y + h, c, 'nsewtb')
# 원반 가로등
def disc(px, py): x, z = X(E(px, py)[0]), Z(E(px, py)[1]); y = YG(*E(px, py)); cyl('paint', x, z, y - .1, y + .6, .16, .1, 8, '#4f6468', False); cyl('paint', x, z, y + .5, y + 4.6, .08, n=7, col='#c9cfd2'); cyl('paint', x, z, y + 4.6, y + 4.72, .55, n=14, col='#dfe4e6'); cyl('paint', x, z, y + 4.45, y + 4.6, .3, n=10, col='#f4f1e0')
for i in range(6): t = i / 5; disc(1872 - t * 190, 1166 + t * 62); disc(1862 - t * 150, 1136 + t * 26)
for px, py in ((1480, 1240), (1580, 1225), (1390, 1290), (1280, 1312), (1430, 1330), (1740, 1000), (1800, 1024), (1330, 1300), (1690, 1100)): disc(px, py)
# 놀이터: 파랑·노랑 조합 놀이대, 초록 고리, 버섯, 모래밭 통나무 그네, 낮은 언덕
def deck(f, a, b_, y, h, col, roof=None):
    for i in (-a, a):
        for j in (-b_, b_): p = f(i, j, 0); cyl('paint', p[0], p[2], y - .1, y + h + (2.4 if roof else 1), .11, n=6, col='#22409a', cap=False)
    box3('paint', f, -a, a, -b_, b_, y + h, y + h + .14, '#2f4fae', 'nsewtb'); [box3('paint', f, -a, a, s * b_ - .04, s * b_ + .04, y + h + .14, y + h + .95, col, 'nsewt') for s in (-1, 1)]
    if roof: q = [f(-a - .25, -b_ - .25, y + h + 2.3), f(a + .25, -b_ - .25, y + h + 2.3), f(a + .25, b_ + .25, y + h + 2.3), f(-a - .25, b_ + .25, y + h + 2.3)]; r0, r1 = f(-a - .25, 0, y + h + 3.5), f(a + .25, 0, y + h + 3.5); [quad('paint', *t, None, roof) for t in ((q[3], q[2], r1, r0), (q[1], q[0], r0, r1), (r0, r1, q[2], q[3]), (r1, r0, q[0], q[1]))]; [tri('paint', *t, ((0, 0),) * 3, roof) for t in ((q[2], q[1], r1), (q[0], q[3], r0), (q[1], q[2], r1), (q[3], q[0], r0))]
F0 = Fr(*E(1625, 1338), .42); y = YG(*E(1625, 1338)); deck(F0.sub(-6.5, 0), 1.4, 1.4, y, 1.7, '#2f4fae', '#2546a8'); deck(F0.sub(-2.2, 0), 2.6, .8, y, 1.7, '#e8c61f'); deck(F0.sub(2.4, 0), 1.5, 1.5, y, 2.1, '#e8c61f', '#f0cf22'); deck(F0.sub(6.6, 0), 2.6, .8, y, 1.6, '#e8c61f'); deck(F0.sub(10.4, 0), 1.2, 1.2, y, 1.6, '#2f4fae', '#2546a8')
for b0, c, x0, h in ((-1.4, '#e8762c', -6.5, 1.7), (-1.5, '#2f9a5a', 2.4, 2.1), (-1.3, '#d8323c', 10.4, 1.6)):
    s = 1 if b0 > 0 else -1; A_ = [F0(x0 + d, b0, y + h + .12) for d in (-.35, .35)]; B_ = [F0(x0 + d, b0 + s * 3.1, y + .2) for d in (-.35, .35)]
    for q in ([A_[0], A_[1], B_[1], B_[0]], [B_[0], B_[1], A_[1], A_[0]]): quad('paint', *q, None, c)
    for j in (0, 1): bar('paint', tuple(np.add(A_[j], (0, .15, 0))), tuple(np.add(B_[j], (0, .15, 0))), .16, c)
for i in range(3):
    f = Fr(*E(1496 + i * 11, 1330 - i * 5), -.5); y = YG(*E(1496 + i * 11, 1330 - i * 5)); P = [f(0, cos(t) * 1.0, y + 1.15 + sin(t) * 1.45) for t in np.linspace(-.9, pi + .9, 14)]; [bar('paint', a, b_, .13, '#4fb88a') for a, b_ in zip(P, P[1:])]
x, z = [f_(v) for f_, v in zip((X, Z), E(1493, 1345))]; y = YG(*E(1493, 1345)); cyl('paint', x, z, y, y + 1.9, .25, n=8, col='#f2e6d0'); blob(x, y + 2.1, z, 1.5, .55, 1.5, '#e8623a'); x, z = [f_(v) for f_, v in zip((X, Z), E(1558, 1336))]; yb = YG(*E(1558, 1336)); dm = lambda i, j: (x + 2.9 * cos(i * pi / 6) * cos(j * pi / 6), yb - .1 + 1.3 * sin(j * pi / 6), z - 2.5 * sin(i * pi / 6) * cos(j * pi / 6)); [quad('bconc', dm(i, j), dm(i + 1, j), dm(i + 1, j + 1), dm(i, j + 1)) for i in range(12) for j in range(3)]
f = Fr(*E(1770, 1246), .72); y = YG(*E(1770, 1246)); bar('wood', f(-3.4, 0, y + 3.1), f(3.4, 0, y + 3.1), .28); [bar('wood', f(s * 3.0, t, y - .1), f(s * 3.0, 0, y + 3.3), .24) for s in (-1, 1) for t in (-1.2, 1.2)]
for s in (-1.4, 1.4): [bar('paint', f(s + d, 0, y + 3.0), f(s + d, 0, y + .55), .035, '#6a6e70') for d in (-.28, .28)]; box3('paint', f, s - .34, s + .34, -.15, .15, y + .5, y + .57, '#2a2c2e', 'nsewtb')
sd = [tuple(p) for p in np.array(SAND.intersection(SITE.buffer(-1)).exterior.coords)]; [bar('wood', V3(a, YG(*a) + .1), V3(b_, YG(*b_) + .1), .26) for a, b_ in zip(sd, sd[1:])]
# 풋살장: 줄·골대·그물 울타리
fc = np.array(ring(FUT)[1]); fcx = [tuple(p) for p in fc] + [tuple(fc[0])]; in_ = Polygon(fc).buffer(-1.4, join_style=2); il = list(in_.exterior.coords); [bar('paint', V3(a, YG(*a) + .03), V3(b_, YG(*b_) + .03), .09, '#e9e9f2') for a, b_ in zip(il, il[1:])]
cx_, cz_ = in_.centroid.x, in_.centroid.y; C_ = [(cx_ + cos(t) * 3.4, cz_ + sin(t) * 3.4) for t in np.linspace(0, 2 * pi, 17)]; [bar('paint', V3(a, YG(*a) + .03), V3(b_, YG(*b_) + .03), .09, '#e9e9f2') for a, b_ in zip(C_, C_[1:])]
for a, b_ in zip(fcx, fcx[1:]): P = along(LineString([a, b_]), 5); fence(P, 'bfence', 1.1, None); fence(P, 'wire', 3.6, '#2f3234', None, .09)
for a, b_ in ((il[0], il[1]), (il[1], il[2]), (il[2], il[3]), (il[3], il[0])):
    if dist(a, b_) < 13: m_ = (np.array(a) + b_) / 2; u = (np.array(b_) - a) / dist(a, b_); y = YG(*m_); p, q = m_ - u * 2.2, m_ + u * 2.2; [bar('paint', V3(t, y), V3(t, y + 1.9), .1, '#f1f1ee') for t in (p, q)]; bar('paint', V3(p, y + 1.9), V3(q, y + 1.9), .1, '#f1f1ee')
# 고산자로10길 쪽 검은 울타리(어린이보호구역 띠), 돌담 긴의자
se = SITE.exterior; inn1 = LineString(max(geoms(SITE.buffer(-.7)), key=lambda t: t.area).exterior.coords)
def edge(a, b_, st=5): L = inn1.length; s, t = inn1.project(Point(E(*a))), inn1.project(Point(E(*b_))); d = (t - s + L / 2) % L - L / 2; n = max(1, round(abs(d) / st)); return [(lambda p: (p.x, p.y))(inn1.interpolate((s + d * i / n) % L)) for i in range(n + 1)]
for a, b_ in (((1246, 1360), (1430, 1412)), ((1490, 1416), (1700, 1340)), ((1705, 1338), (1900, 1230)), ((1920, 1215), (1960, 1180))):
    P = edge(a, b_); fence(P, 'bfence', 1.05, None)
    for i in range(3, len(P) - 1, 6): w = Wall(P[i], P[i + 1]); [_sign0('school', *t, YG(*P[i]) + .55, YG(*P[i]) + .92, .06) for t in (((w.P(.3, 0, 0)[0], w.P(.3, 0, 0)[2]), (w.P(2.6, 0, 0)[0], w.P(2.6, 0, 0)[2])), ((w.P(2.6, 0, 0)[0], w.P(2.6, 0, 0)[2]), (w.P(.3, 0, 0)[0], w.P(.3, 0, 0)[2])))]
lowwall(el(5, (1240, 1276), (1300, 1266), (1400, 1240), (1412, 1258)), 'conc', .45, .4, '#b9b5ad'); lowwall(el(5, (1346, 844), (1440, 862), (1560, 880), (1700, 870), (1790, 848)), 'conc', .5, .3, '#b9b5ad'); lowwall(el(6, (1702, 1060), (1800, 1040), (1880, 1022), (1905, 1032)), 'gran', .55, .5, '#d9d6cf')
for px, py, a in ((1290, 1306, .2), (1340, 1296, .2), (1390, 1280, .3), (1470, 1300, .9), (1700, 1192, .5), (1740, 1180, .5), (1790, 1160, .4), (1836, 1170, .4), (1560, 1210, .25), (1650, 1235, .6)): bench(px, py, a)
# 왕십리역 9번 출구
f = Fr(*E(1231, 161), 0); y = YG(*E(1231, 161)); l, w_ = 10.8, 5.2; [box3('gran', f, -l / 2, l / 2, s * w_ / 2 - .2, s * w_ / 2 + .2, y - .2, y + 1.0) for s in (-1, 1)]; box3('gran', f, l / 2 - .3, l / 2, -w_ / 2, w_ / 2, y - .2, y + 1.0)
[box3('paint', f, -l / 2 + i * .98, -l / 2 + (i + 1) * .98, -w_ / 2 + .2, w_ / 2 - .2, y + .02, y + .05, c, 't') for i, c in enumerate(['#8d8b86', '#7a7874', '#605f5c', '#474644', '#2f2f2e', '#1f1f1f', '#161616', '#111111', '#0d0d0d', '#0b0b0b'])]; [box3('paint', f, i - .12, i + .12, s * w_ / 2 - .12, s * w_ / 2 + .12, y + 1, y + 3.0, '#d9d6cf', 'nsew') for i in (-l / 2 + .2, 0, l / 2 - .2) for s in (-1, 1)]; box3('white', f, -l / 2 - .5, l / 2 + .3, -w_ / 2 - .4, w_ / 2 + .4, y + 3.0, y + 3.7, None, 'nsewtb')
for s, p, q in ((1, (-3.2, 1), (3.2, 1)), (-1, (3.2, -1), (-3.2, -1))): a, b_ = f(p[0], s * (w_ / 2 + .44), 0), f(q[0], s * (w_ / 2 + .44), 0); sign('ex9', (a[0], a[2]), (b_[0], b_[2]), y + 3.02, y + 3.68, 0)
a, b_ = f(-l / 2 - .54, -1.35, 0), f(-l / 2 - .54, 1.35, 0); sign('ex9', (a[0], a[2]), (b_[0], b_[2]), y + 3.03, y + 3.67, 0)
for i in range(17): bush(*E(1192 + i * 5, 186 + (i % 2)), .8); i < 9 and bush(*E(1270, 140 + i * 6), .8)
# PC 기둥 간판(나래타워 옆)
f, y = bx3(1282, 238, .6, .7, .7, 5.4, col='#e4e5e5'); [face2('npil', g_, .66, y + 3.4, y + 5.2, .37) for g_ in (f, f.sub(0, 0, pi / 2))]
def hlamp(px, py, a, h=8): p = V3(E(px, py), YG(*E(px, py))); f = Fr(*E(px, py), a); cyl('paint', p[0], p[2], p[1] - .1, p[1] + h, .12, .08, 7, '#2f3336', False); bar('paint', (p[0], p[1] + h - .1, p[2]), f(1.6, 0, p[1] + h + .5), .1, '#2f3336'); bar('paint', f(1.5, 0, p[1] + h + .5), f(2.4, 0, p[1] + h + .6), .24, '#4a4e52')
hlamp(1160, 190, 1.2); hlamp(1290, 330, 3.6, 6); hlamp(1420, 880, 1.5, 6); hlamp(1255, 1250, 1.8, 6); hlamp(940, 1270, .6, 6)
for px, py in ((1160, 742), (1010, 612), (1300, 784), (1430, 852), (1190, 830), (1130, 915), (1262, 660), (890, 452)):      # 골목 전봇대
    x, z = X(E(px, py)[0]), Z(E(px, py)[1]); y = YG(*E(px, py)); cyl('paint', x, z, y - .1, y + 9, .17, .12, 7, '#9a9892'); bar('paint', (x - .8, y + 8.3, z), (x + .8, y + 8.3, z), .1, '#7a7872'); cyl('paint', x + .35, z, y + 6.6, y + 7.5, .25, n=7, col='#8d9194')
# ── 나무: 시야를 가리지 않게 공원 위주로 알맞게 ──
T = []; av = unary_union([BLD.buffer(3.5), ALLEY.buffer(1.5), HLOT, WLOT, NLOT, BLOT, KLOT, PLZ.buffer(.5), EPL.buffer(.5), PLAY.buffer(1.5), FUT.buffer(2), SAND.buffer(.5), PATH.buffer(1.2), STEPS.buffer(2), Point(E(1246, 1322)).buffer(6), ROT.buffer(5)])
def plant(poly, n, kinds, gap, s=(.8, 1.05)):
    poly = poly.intersection(SITE.buffer(-2)).difference(av)
    if poly.is_empty: return
    b = poly.bounds; k = 0; shapely.prepare(poly)
    for _ in range(n * 50):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if shapely.contains_xy(poly, *p) and all(dist(p, q) > gap for q in T): T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
plant(PP((1600, 1100), (1700, 1050), (1910, 1030), (1960, 1100), (1900, 1160), (1700, 1220)), 20, ['round', 'round', 'pine', 'ginkgo'], 11, (.9, 1.15)); plant(PP((1500, 1330), (1720, 1262), (1990, 1130), (2010, 1160), (1720, 1400), (1480, 1440)), 16, ['pine', 'pine', 'round'], 11, (.85, 1.1)); plant(PP((1236, 1330), (1440, 1330), (1440, 1430), (1200, 1400)), 9, ['pine', 'round'], 10); plant(PP((900, 1240), (1010, 1330), (990, 1420), (560, 1480), (600, 1400), (900, 1380)), 12, ['ginkgo', 'round', 'pine'], 10, (.7, .95)); plant(GRN.difference(PARK), 16, ['round', 'ginkgo', 'maple'], 11, (.65, .9))
for i in range(5): p = E(566 + i * 3, 1215 + i * 38); tree(p[0] + 3.2, p[1], 'round', .75) if SITE.contains(Point(p[0] + 3.2, p[1])) else None
sh = unary_union([GRN, PARK]).intersection(SITE.buffer(-1)).difference(unary_union([PLZ, EPL, PLAY, FUT.buffer(1), SAND.buffer(1), PATH, BLD.buffer(1), ALLEY.buffer(.6)])); shapely.prepare(sh); b0 = SITE.bounds
for i in range(420):
    p = (R0.uniform(b0[0], b0[2]), R0.uniform(b0[1], b0[3])); shapely.contains_xy(sh, *p) and bush(*p, R0.uniform(.5, .85), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#8a9a3c']))
for g, x0, x1, y0 in ((None, 1350, 1780, 0),):
    for i in range(34): t = i / 33; q = AL['12길'][0].interpolate(.55 + .42 * t, normalized=True); r = AL['12길'][0].interpolate(.551 + .42 * t, normalized=True); d = np.array((r.x - q.x, r.y - q.y)); d /= np.hypot(*d); p = (q.x - d[1] * 5.6, q.y + d[0] * 5.6); not BLD.buffer(.8).contains(Point(p)) and SITE.contains(Point(p)) and bush(*p, .7, R0.choice(['#c94f8f', '#5f8a3c', '#6d9a43', '#d8d4dc']))
out('danji', 'HaengdangGround')
